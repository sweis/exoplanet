"""Vetting drivers: run every test on a periodic candidate or a single event,
write plots + JSON into results/<TIC>/<label>/, return a summary record."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import config as cfg, crossmatch as xm, detrend as dt, fpp, lcio, pixel, plots, search, vet

MAX_TPF_SECTORS = 10          # pixel files downloaded per candidate for difference imaging
TRICERATOPS_SECTORS = 3
SINGLE_SNR_MIN = 7.0
DEPTH_SNR_FAIL, DEPTH_SNR_WARN = 5.0, 7.0   # independent depth S/N from individual transits

CHEAP_TESTS = ("known_alias", "depth_snr", "odd_even", "secondary", "shape", "sectors", "systematics",
               "centroid_moments", "crossmatch")


class _Enc(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, (np.floating,)):
            return float(o) if np.isfinite(o) else None
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        return str(o)


def _dump(path: Path, obj):
    path.write_text(json.dumps(obj, indent=1, cls=_Enc))


def _status_list(tests: dict, names=None):
    return {k: v["status"] for k, v in tests.items() if (names is None or k in names)}


def test_crossmatch(tic, star, period, known_toi):
    """Is this signal (or an EB that could cause it) already catalogued?"""
    ex = xm.exofop(tic, star["ra"], star["dec"], period=period, known_toi=known_toi)
    try:
        var = xm.variables(tic, star["ra"], star["dec"], period=period)
    except Exception as e:  # noqa: BLE001
        var = dict(status={"error": repr(e)[:150]}, entries=[], matches=[], eb_within_cone=[])
    notes, status = [], "pass"
    same = [m for m in ex["matches"] if m["tic"] == int(tic)]
    neigh = [m for m in ex["matches"] if m["tic"] != int(tic)]
    if same:
        status = "fail"
        notes.append("already on ExoFOP for this star: " + ", ".join(f"{m['kind']} {m['id']} (P={m['period']:.4f} d)" for m in same))
    if neigh:
        status = "fail"
        notes.append("period matches an ExoFOP object on a neighbouring star: " + ", ".join(
            f"{m['kind']} {m['id']} on TIC {m['tic']} at {m['sep_arcsec']:.0f} arcsec" for m in neigh))
    if var["matches"]:
        status = "fail"
        notes.append("period matches a catalogued variable/EB: " + ", ".join(
            f"{m['catalog']} {m['id']} ({m['type']}, P={m['period']}, {m['sep_arcsec']} arcsec)" for m in var["matches"]))
    elif var["eb_within_cone"]:
        if status == "pass":
            status = "warn"
        notes.append(f"{len(var['eb_within_cone'])} catalogued EB(s) within {xm.CONE_ARCMIN:.0f} arcmin "
                     "(period does not match): " + ", ".join(
            f"{m['catalog']} {m['id']} P={m['period']} at {m['sep_arcsec']} arcsec" for m in var["eb_within_cone"][:3]))
    failed = [k for k, v in var["status"].items() if not str(v).startswith("ok")]
    if failed:
        if status == "pass":
            status = "warn"
        notes.append(f"catalogue query failed for {failed}")
    if not notes:
        notes.append(f"no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching "
                     f"period within {xm.CONE_ARCMIN:.0f} arcmin; {len(ex['neighbours'])} other ExoFOP object(s) and "
                     f"{len(var['entries'])} catalogued variable(s) in the cone")
    return dict(status=status, note="; ".join(notes), exofop_same_star=ex["same_star"],
                exofop_neighbours=ex["neighbours"], variables_in_cone=var["entries"],
                catalog_status=var["status"])


def _sectors_with_transits(ev, max_n):
    secs, counts = np.unique(ev["sector"], return_counts=True)
    order = np.argsort(-counts, kind="stable")
    return [int(s) for s in secs[order][:max_n]]


def _overall(tests: dict) -> tuple[str, list[str]]:
    fails = [k for k, v in tests.items() if v.get("status") == "fail"]
    warns = [k for k, v in tests.items() if v.get("status") == "warn"]
    if fails:
        return "false positive / not credible", fails
    if warns:
        return "survives automated vetting with warnings", warns
    return "survives automated vetting", []


def test_known_alias(P, t0, dur, known) -> dict:
    """Is the signal the known planet again (a residual, or the same transits at a harmonic)?

    A commensurate period alone is not enough: the transit epochs must also
    coincide with the known planet's. For period ratio n:m the two share
    epochs only if the offset between the reference epochs is a multiple of
    P_known / m.
    """
    alias = search.known_alias(P, known["period"])
    ratio = P / known["period"]
    if not alias:
        return dict(status="pass", note=f"period ratio to the known planet {ratio:.4f}: not a low-order alias")
    m = int(alias.split(":")[1])
    base = known["period"] / m
    off = abs((t0 - known["t0"] + 0.5 * base) % base - 0.5 * base)
    tol = 1.5 * max(dur, known["duration_d"])
    if off < tol:
        return dict(status="fail", alias=alias, epoch_offset_d=float(off),
                    note=f"period is {alias} x the known planet's period ({known['period']:.5f} d) and the "
                         f"transit epochs coincide (offset {off * 24:.1f} h): the known signal again (residual, "
                         f"or the known planet's true period is a sub-multiple of the catalog value)")
    return dict(status="pass", alias=alias, epoch_offset_d=float(off),
                note=f"period is within 1% of {alias} x the known planet's period, but the transit epochs do "
                     f"not coincide (offset {off:.1f} d, tolerance {tol:.1f} d): not the known signal")


def inverted_control(tic: int, star: dict, verbose=True) -> dict:
    """Best 'transit' in each period regime of the INVERTED residual light curve.

    Brightenings cannot be transits, so whatever TLS finds in the flipped
    light curve is what noise and systematics of this particular star produce.
    A candidate that is no stronger than that is not distinguishable from
    noise. Cached per target.
    """
    path = cfg.PRODUCTS / str(tic) / "inverted_search.json"
    if path.exists():
        return json.loads(path.read_text())
    z = np.load(cfg.PRODUCTS / str(tic) / "flat_binned.npz")
    tb, fb, sb = z["tb"], z["fb"].astype(float), z["sb"]
    cb = z["cb"].astype(float) if "cb" in z.files else None      # per-point cadence (FFI light curves)
    eb = np.empty_like(fb)
    for s_ in np.unique(sb):
        j = sb == s_
        eb[j] = dt.robust_sigma(fb[j])
    if verbose:
        print("      inverted-light-curve control search ...", flush=True)
    sigs, _, _ = search.search_once(tb, 2.0 - fb, eb, star, search.split_period(tb, cb=cb), it=1, verbose=False,
                                    cb=cb)
    out = {s_["regime"]: dict(period=s_["period"], sde=s_["sde"], snr=s_["snr"], depth_ppm=s_["depth_ppm"],
                              n_good_transits=s_["n_good_transits"]) for s_ in sigs if s_.get("period")}
    path.write_text(json.dumps(out, indent=1, cls=_Enc))
    return out


def test_inverted(tic, star, sig) -> dict:
    try:
        inv = inverted_control(tic, star)
    except Exception as e:  # noqa: BLE001
        return dict(status="n/a", note=f"inverted control failed: {e!r}"[:200])
    regime = sig.get("regime") or "long"
    c = inv.get(regime)
    if c is None:
        return dict(status="pass", control=inv, note=f"no brightening 'signal' with SDE > 9 in the {regime}-period "
                    "regime of the inverted light curve")
    weaker = sig["snr"] < 1.2 * c["snr"] or sig["sde"] < c["sde"]
    note = (f"strongest fake 'transit' in the inverted light curve ({regime}-period regime): P={c['period']:.2f} d, "
            f"SDE {c['sde']:.1f}, S/N {c['snr']:.1f}, {c['n_good_transits']} events; this signal: SDE "
            f"{sig['sde']:.1f}, S/N {sig['snr']:.1f}")
    note += (" -> NOT clearly stronger than what noise alone produces in this light curve" if weaker
             else " -> stronger than the noise peaks of this light curve")
    return dict(status="warn" if weaker else "pass", control=inv, note=note)


def vet_periodic(tic: int, row, out: dict, sig: dict, label: str, lc=None, deep=True, verbose=True) -> dict:
    """Full vetting of one periodic signal. `out` is the target's search.json."""
    star, masks, known = out["star"], out["masks"], out["known"]
    lc = lc if lc is not None else lcio.load_stitched(tic, verbose=False)
    rdir = cfg.RESULTS / str(tic) / label
    rdir.mkdir(parents=True, exist_ok=True)
    cand = dict(period=sig["period"], t0=sig["t0"], duration_d=sig["duration_d"])
    def _others(prior):
        return [dict(period=s["period"], t0=s["t0"], duration_d=s["duration_d"]) for s in out["signals"]
                if s is not sig and s["detected"] and s["period"] and abs(s["period"] / sig["period"] - 1) > 0.01
                and ((s["iteration"] < sig["iteration"]) == prior)]
    # signals masked before this one was found are removed outright; signals found with or after
    # it are removed only outside this candidate's own transit windows (see vet.vet_lightcurve)
    others, others_soft = _others(True), _others(False)
    v = vet.vet_lightcurve(lc, masks, cand, others, others_soft)
    P, t0, dur = cand["period"], cand["t0"], cand["duration_d"]
    P_r, t0_r, eph = vet.refine_ephemeris(v, P, t0, dur)
    eph.update(period_tls=float(P), t0_tls=float(t0))
    if eph["refined"]:
        P, t0 = P_r, t0_r
        cand = dict(cand, period=P, t0=t0)
        if eph["end_shift_in_durations"] > 0.3:    # transit windows moved: redo the candidate-masked detrending
            v = vet.vet_lightcurve(lc, masks, cand, others, others_soft)
    ev = vet.transit_events(v, P, t0, dur)
    depth, depth_err, chi2r = vet.wmean(ev["depth"], ev["err"])
    tests = {}
    tests["known_alias"] = test_known_alias(P, t0, dur, known)
    # independent significance: weighted mean of the individual transit depths measured on
    # the native-cadence data, its error inflated by the transit-to-transit scatter
    snr_v = depth / depth_err if depth_err and np.isfinite(depth_err) and depth_err > 0 else np.nan
    note = (f"depth from {len(ev['tc'])} individual transits {depth * 1e6:.0f}+-{depth_err * 1e6:.0f} ppm "
            f"(error includes transit-to-transit scatter, chi2_red={chi2r:.1f}): {snr_v:.1f} sigma; "
            f"TLS S/N {sig['snr']:.1f}")
    tests["depth_snr"] = dict(
        status="fail" if not np.isfinite(snr_v) or snr_v < DEPTH_SNR_FAIL else
        ("warn" if snr_v < DEPTH_SNR_WARN else "pass"), snr=float(snr_v) if np.isfinite(snr_v) else None,
        note=note + (" -> not a significant dimming once the scatter between transits is accounted for"
                     if not np.isfinite(snr_v) or snr_v < DEPTH_SNR_FAIL else ""))
    tests["odd_even"] = vet.test_odd_even(ev)
    tests["secondary"] = vet.test_secondary(v, P, t0, dur, depth)
    tests["shape"] = vet.test_shape(v, P, t0, dur, max(depth, 1e-6), star)
    tests["sectors"] = vet.test_sectors(ev)
    tests["systematics"] = vet.test_systematics(ev, lc, v, P, dur)
    tests["centroid_moments"] = vet.test_centroid_moments(lc, v, cand, depth)
    tests["crossmatch"] = test_crossmatch(tic, star, P, known.get("toi"))
    try:
        contam = xm.contaminants(tic, star["ra"], star["dec"], star["tmag"], max(depth, 1e-6))
    except Exception as e:  # noqa: BLE001
        contam = dict(n_capable=None, capable=[], error=repr(e)[:150])
    cheap_fail = [k for k in CHEAP_TESTS if tests[k]["status"] == "fail"]
    tests["inverted_control"] = (test_inverted(tic, star, sig) if deep and not cheap_fail else
                                 dict(status="n/a", note="not run"))

    imgs, loc = None, None
    if deep and not cheap_fail:
        secs = _sectors_with_transits(ev, MAX_TPF_SECTORS)
        if verbose:
            print(f"      survivor of light-curve tests -> difference images for sectors {secs}", flush=True)
        summ, imgs, loc = pixel.test_difference_images(tic, secs, cand, masks, star["ra"], star["dec"],
                                                       neighbours=contam.get("capable"))
        tests["difference_image"] = summ
        if summ["status"] != "fail":
            if verbose:
                print("      -> TRICERATOPS", flush=True)
            tests["triceratops"] = fpp.run(tic, secs[:TRICERATOPS_SECTORS], v, P, t0, dur, depth)
            if tests["triceratops"].get("status") == "done":
                r = tests["triceratops"]
                r["status"] = "fail" if r["nfpp"] > 0.1 or r["fpp"] > 0.5 else ("pass" if r["fpp"] < 0.015 and r["nfpp"] < 1e-3 else "warn")
        else:
            tests["triceratops"] = dict(status="n/a", note="not run: failed the difference-image test")
    else:
        why = ("failed " + ", ".join(cheap_fail)) if cheap_fail else "deep vetting disabled"
        tests["difference_image"] = dict(status="n/a", note=f"not run: {why}")
        tests["triceratops"] = dict(status="n/a", note=f"not run: {why}")

    disposition, reasons = _overall(tests)
    # ---- plots
    try:
        plots.lightcurve_panels(rdir, tic, lc, v, cand, masks)
        plots.phase_folded(rdir, tic, v, cand, tests["shape"], star)
        plots.odd_even(rdir, tic, v, cand, tests["odd_even"])
        plots.per_sector(rdir, tic, cand, tests["sectors"], depth * 1e6)
        plots.transit_gallery(rdir, tic, lc, v, cand, ev)
        pg = cfg.PRODUCTS / str(tic) / f"periodogram_tls{sig['iteration']}.npz"
        if pg.exists():
            with np.load(pg) as z:
                plots.periodogram(rdir, tic, cand, z["periods"], z["power"], known["period"],
                                  sig["iteration"], sig["sde"])
        plots.centroid(rdir, tic, lc, v, cand, tests["centroid_moments"],
                       tests["difference_image"] if imgs else None, imgs, loc, contam.get("capable"))
    except Exception as e:  # noqa: BLE001
        print(f"      plotting failed: {e!r}")
    rec = dict(
        tic=int(tic), label=label, kind="periodic", toi_known=known.get("toi"),
        period=P, period_unc=sig.get("period_unc"), t0=t0, duration_h=dur * 24, ephemeris_refinement=eph,
        depth_ppm=depth * 1e6, depth_err_ppm=depth_err * 1e6, snr_vet=depth / depth_err if depth_err else None,
        depth_tls_ppm=sig["depth_ppm"], sde=sig["sde"], snr_tls=sig["snr"], regime=sig.get("regime"),
        iteration=sig["iteration"], n_transits=int(len(ev["tc"])), n_good_transits_tls=sig["n_good_transits"],
        rp_rs=float(np.sqrt(max(depth, 0))), rp_rearth=float(np.sqrt(max(depth, 0)) * star["R"] * 109.2),
        transit_chi2_red=chi2r,
        transits=dict(tc=ev["tc"], depth_ppm=ev["depth"] * 1e6, err_ppm=ev["err"] * 1e6, sector=ev["sector"]),
        star=star, known_planet=known, contaminants={k: v_ for k, v_ in contam.items() if k != "capable"},
        capable_neighbours=contam.get("capable", [])[:15],
        tests=tests, status=_status_list(tests), disposition=disposition, disposition_reasons=reasons,
    )
    _dump(rdir / "candidate.json", rec)
    return rec


# --------------------------------------------------------------------------
# single events
# --------------------------------------------------------------------------
def _box_snr_at(tb, fb, sb, t0, dur_d, cb=None):
    """Matched-filter S/N of a box at t0 in another light curve (same sector)."""
    j = np.argmin(np.abs(tb - t0))
    if abs(tb[j] - t0) > 0.05:
        return None
    i = sb == sb[j]
    cad = float(np.median(cb[i])) if cb is not None else 10 / 1440.0
    if dur_d < 1.99 * cad:
        return None
    depth, _, cov, _, _ = search._box_stat(tb[i], fb[i], dur_d, cad)
    ok = cov >= 0.7
    if ok.sum() < 50:
        return None
    k = np.argmin(np.abs(tb[i] - t0))
    if not ok[k]:
        return None
    sig = dt.robust_sigma(depth[ok])
    return float(depth[k] / sig) if sig > 0 else None


def test_common_mode(tic, t0, dur_d):
    """Do other targets of this project dim (or brighten) at the same time?"""
    vals = []
    for d in sorted(cfg.PRODUCTS.iterdir()):
        if not d.is_dir() or d.name == str(tic):
            continue
        f = d / "flat_binned.npz"
        if not f.exists():
            continue
        with np.load(f) as z:
            s = _box_snr_at(z["tb"], z["fb"].astype(float), z["sb"], t0, dur_d,
                            z["cb"].astype(float) if "cb" in z.files else None)
        if s is not None:
            vals.append((int(d.name), s))
    if not vals:
        return dict(status="n/a", note="no other target observed at that time", n_compared=0)
    arr = np.array([x[1] for x in vals])
    n_dip = int(np.sum(arr > 3.0))
    n_any = int(np.sum(np.abs(arr) > 3.0))
    status = "fail" if n_dip >= 1 and (n_dip >= 2 or arr.max() > 4.0) else ("warn" if n_any else "pass")
    return dict(status=status, n_compared=len(vals), n_dips_gt3=n_dip, n_excursions_gt3=n_any,
                max_snr=float(arr.max()), others=[dict(tic=a, snr=round(b, 2)) for a, b in vals],
                note=f"{n_dip}/{len(vals)} other targets show a >3 sigma dip at the same time "
                     f"(max {arr.max():.1f} sigma; {n_any} with any >3 sigma excursion)")


def _local_stat(t, y, t0, dur):
    """(in - out) and its significance for a quantity y around t0."""
    x = t - t0
    inn = np.abs(x) < 0.5 * dur
    out = (np.abs(x) > 1.0 * dur) & (np.abs(x) < 3.0 * dur)
    ok = np.isfinite(y)
    if (inn & ok).sum() < 3 or (out & ok).sum() < 6:
        return None, None
    d = np.nanmean(y[inn & ok]) - np.nanmean(y[out & ok])
    # noise of a mean over n_in points estimated from the scatter of same-length chunks of the flanks
    n_in = int((inn & ok).sum())
    yo = y[out & ok]
    nchunk = len(yo) // max(n_in // 4, 1)
    if nchunk >= 4:
        ch = np.array_split(yo, nchunk)
        s = np.std([c.mean() for c in ch]) / 2.0     # chunks are n_in/4 long -> /sqrt(4)
    else:
        s = np.std(yo) / np.sqrt(n_in)
    return float(d), float(d / s) if s > 0 else None


def vet_single(tic: int, row, out: dict, evt: dict, label: str, lc=None, deep=True, verbose=True) -> dict:
    star, masks, known = out["star"], out["masks"], out["known"]
    lc = lc if lc is not None else lcio.load_stitched(tic, verbose=False)
    rdir = cfg.RESULTS / str(tic) / label
    rdir.mkdir(parents=True, exist_ok=True)
    dur = evt["duration_h"] / 24.0
    cand = dict(period=np.nan, t0=evt["t_mid"], duration_d=dur)
    others = [dict(period=s["period"], t0=s["t0"], duration_d=s["duration_d"], n=s["n_good_transits"])
              for s in out["signals"] if s["detected"] and s["period"]]
    v = vet.vet_lightcurve(lc, masks, cand, None)
    ev = vet.transit_events(v, np.nan, cand["t0"], dur)
    depth = float(ev["depth"][0]) if len(ev["depth"]) else np.nan
    derr = float(ev["err"][0]) if len(ev["err"]) else np.nan
    tests = {}
    # belongs to a detected periodic signal? Peaks with one or two events on data are not
    # periodic candidates: their dips are single events by construction, so only note them.
    hit = [o for o in others if abs(((cand["t0"] - o["t0"]) / o["period"] + 0.5) % 1 - 0.5) * o["period"]
           < max(o["duration_d"], dur)]
    multi = [o for o in hit if o["n"] >= cfg.MIN_TRANSITS]
    few = [o for o in hit if o["n"] < cfg.MIN_TRANSITS]
    few_note = ("; the periodic search reported this dip as part of " + ", ".join(
        f"a {o['n']}-event peak at P={o['period']:.2f} d" for o in few)) if few else ""
    tests["periodic_overlap"] = (dict(status="warn", note="event coincides with a transit of periodic signal(s) "
                                      + ", ".join(f"P={o['period']:.3f} d" for o in multi) + few_note)
                                 if multi else dict(status="pass", note="not part of a multi-event periodic signal"
                                                    + few_note))
    # is it a missed transit of the known planet at an alias of its period?
    kph = abs(((cand["t0"] - known["t0"]) / known["period"] * 2 + 0.5) % 1 - 0.5) * known["period"] / 2
    tests["known_alias"] = (dict(status="fail", note=f"event falls {kph * 24:.1f} h from a half-period epoch of "
                                 f"the known planet (P={known['period']:.4f} d): the catalogued period is probably "
                                 "twice the true one, or this is its secondary eclipse")
                            if kph < max(dur, known["duration_d"]) else
                            dict(status="pass", note="not at a half-period epoch of the known planet"))
    tests["systematics"] = vet.test_systematics(ev, lc, v, np.nan, dur) if len(ev["tc"]) else \
        dict(status="fail", note="event has too little data on its flanks to measure a depth")
    cov_ok = evt["cov_left"] >= 0.6 and evt["cov_right"] >= 0.6 and evt["cov_in"] >= 0.8
    tests["coverage"] = dict(status="pass" if cov_ok else "fail",
                             note=f"data coverage in/left/right = {evt['cov_in']:.2f}/{evt['cov_left']:.2f}/"
                                  f"{evt['cov_right']:.2f}" + ("" if cov_ok else " (event not fully bracketed by data)"))
    # SAP: is the dip present before PDC?
    j = np.abs(lc["time"] - cand["t0"]) < max(6 * dur, 1.5)
    tt = lc["time"][j]
    sap_flat, _ = dt.detrend(tt, lc["sap"][j], lc["sector"][j],
                             mask=np.abs(tt - cand["t0"]) < 1.0 * dur) if j.sum() > 60 else (None, None)
    if sap_flat is not None:
        d_sap, s_sap = _local_stat(tt, sap_flat, cand["t0"], dur)
        if d_sap is None:
            tests["sap"] = dict(status="n/a", note="SAP flux unusable around the event")
        else:
            ok = (-d_sap) > 0.5 * depth
            tests["sap"] = dict(status="pass" if ok else "fail", depth_sap_ppm=-d_sap * 1e6,
                                note=f"SAP depth {-d_sap * 1e6:.0f} ppm vs PDCSAP {depth * 1e6:.0f} ppm"
                                     + ("" if ok else " (dip absent before PDC: likely a PDC artefact)"))
    else:
        tests["sap"] = dict(status="n/a", note="too little data for the SAP check")
    # background and centroid excursions
    d_b, s_b = _local_stat(tt, lc["bkg"][j], cand["t0"], dur)
    tests["background"] = (dict(status="n/a", note="background unusable") if s_b is None else
                           dict(status="fail" if abs(s_b) > 4 else "pass", sigma=s_b,
                                note=f"background changes by {d_b:+.1f} e-/s during the event ({s_b:+.1f} sigma)"))
    cs = []
    for name in ("cx", "cy"):
        d_c, s_c = _local_stat(tt, lc[name][j], cand["t0"], dur)
        cs.append((d_c, s_c))
    if any(c[1] is None for c in cs):
        tests["centroid_moments"] = dict(status="n/a", note="centroids unusable")
    else:
        smax = max(abs(cs[0][1]), abs(cs[1][1]))
        tests["centroid_moments"] = dict(status="fail" if smax > 4 else "pass", sigma=smax,
                                         note=f"centroid shift col {cs[0][0] * 1e3:+.2f} mpx ({cs[0][1]:+.1f} sigma), "
                                              f"row {cs[1][0] * 1e3:+.2f} mpx ({cs[1][1]:+.1f} sigma)")
    tests["common_mode"] = test_common_mode(tic, cand["t0"], dur)
    # symmetric-noise control: brightenings of similar strength in the same sector
    same = [e for e in out["singles"] if e["sector"] == evt["sector"] and e is not evt]
    n_up = sum(1 for e in same if e["sign"] > 0 and e["snr"] >= 0.8 * evt["snr"])
    n_dn = sum(1 for e in same if e["sign"] < 0 and e["snr"] >= 6.0)
    tests["sector_noise"] = dict(status="fail" if n_up >= 1 or n_dn >= 2 else "pass",
                                 note=f"same sector has {n_up} brightening(s) of comparable significance and "
                                      f"{n_dn} other dip(s) with S/N >= 6")
    # duration vs stellar density: implied circular period
    rho = star.get("rho_tic")
    if rho:
        # T14 ~ (P/pi) * (1/a_rs) for b=0 -> P = (T14 * pi * 4.2066 * rho^(1/3))^3
        p_impl = (dur * np.pi * 4.2066 * rho ** (1 / 3)) ** 3
        span_ok = p_impl < 5 * out["span_d"]
        tests["duration"] = dict(status="pass" if span_ok else "warn", implied_period_d=float(p_impl),
                                 note=f"a central transit of this duration on a circular orbit implies P ~ {p_impl:.0f} d "
                                      f"(longer if grazing)")
    cheap_fail = [k for k, t in tests.items() if t["status"] == "fail"]
    imgs, loc = None, None
    try:
        contam = xm.contaminants(tic, star["ra"], star["dec"], star["tmag"], max(depth, 1e-6)) \
            if np.isfinite(depth) else dict(capable=[])
    except Exception as e:  # noqa: BLE001
        contam = dict(capable=[], error=repr(e)[:150])
    if deep and not cheap_fail:
        if verbose:
            print(f"      clean single event -> difference image, sector {evt['sector']}", flush=True)
        summ, imgs, loc = pixel.test_difference_images(tic, [evt["sector"]], cand, masks, star["ra"], star["dec"],
                                                       neighbours=contam.get("capable"))
        tests["difference_image"] = summ
    else:
        tests["difference_image"] = dict(status="n/a", note="not run: " + (", ".join(cheap_fail) or "disabled"))
    tests["triceratops"] = dict(status="n/a", note="not applicable: no period for a single event")
    disposition, reasons = _overall(tests)
    try:
        oth = []
        for d in sorted(cfg.PRODUCTS.iterdir()):
            f = d / "flat_binned.npz"
            if d.is_dir() and d.name != str(tic) and f.exists():
                with np.load(f) as z:
                    if np.min(np.abs(z["tb"] - cand["t0"])) < 0.05:
                        oth.append((int(d.name), z["tb"], z["fb"].astype(float)))
        plots.single_event(rdir, tic, lc, v, cand, oth[:12])
        plots.lightcurve_panels(rdir, tic, lc, v, cand, masks)
        cm = dict(status=tests["centroid_moments"]["status"], note=tests["centroid_moments"]["note"])
        plots.centroid(rdir, tic, lc, v, cand, cm, tests["difference_image"] if imgs else None, imgs, loc,
                       contam.get("capable"))
    except Exception as e:  # noqa: BLE001
        print(f"      plotting failed: {e!r}")
    rec = dict(tic=int(tic), label=label, kind="single", toi_known=known.get("toi"), period=None,
               t0=cand["t0"], sector=evt["sector"], duration_h=evt["duration_h"], depth_ppm=depth * 1e6,
               depth_err_ppm=derr * 1e6, snr_matched_filter=evt["snr"], depth_filter_ppm=evt["depth_ppm"],
               rp_rearth=float(np.sqrt(max(depth, 0)) * star["R"] * 109.2) if np.isfinite(depth) else None,
               star=star, known_planet=known, tests=tests, status=_status_list(tests),
               disposition=disposition, disposition_reasons=reasons,
               capable_neighbours=contam.get("capable", [])[:15])
    _dump(rdir / "candidate.json", rec)
    return rec
