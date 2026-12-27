"""Vetting of the threshold-crossing events (TCEs) of one target.

TCEs are numbered per target: periodic signals in the order of detection, followed by
single-transit events in order of decreasing S/N. The result of each TCE is written to
data/vetting/<TIC>/tce_<NN>.json.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import (config as cfg, crossmatch as xm, detrend as dt, difference_image as di, fpp, lightcurves, search,
               vetting_tests as vt)
from .utils import read_json, write_json

MAX_PIXEL_SECTORS = 10          # sectors used for the difference images, most transits first
MAX_FPP_SECTORS = 3
FPP_FAIL, NFPP_FAIL = 0.5, 0.1
FPP_PASS, NFPP_PASS = 0.015, 1e-3           # validation thresholds of Giacalone et al. (2021)

# False-positive flags as in the NASA Exoplanet Archive KOI table:
# NT not transit-like, SS stellar eclipse, CO centroid offset, EC ephemeris match with another source
FLAG_OF_TEST = dict(
    transit_snr="NT", sector_consistency="NT", systematics="NT", coverage="NT", sap="NT", background="NT",
    coincident_events="NT", sector_noise="NT", odd_even="SS", secondary="SS", shape="SS", centroid="CO",
    difference_image="CO", ephemeris_match="EC")


def flags(tests: dict) -> list[str]:
    """False-positive flags raised by the failed tests."""
    out = {FLAG_OF_TEST[k] for k, v in tests.items() if v["status"] == "fail" and k in FLAG_OF_TEST}
    t = tests.get("triceratops", {})
    if t.get("status") == "fail":
        out.add("CO" if t["nfpp"] > NFPP_FAIL else "SS")
    return [f for f in ("NT", "SS", "CO", "EC") if f in out]


def disposition(tests: dict) -> str:
    """TFOPWG-style disposition from the automated tests alone.

    TOI  the known TOI again (residual transits, or an alias of its period)
    FP   false positive: an astrophysical false-positive flag (SS, CO or EC)
    FA   false alarm: only the not-transit-like flag
    PC   planet candidate: no failed test
    """
    if tests.get("period_alias", {}).get("status") == "fail":
        return "TOI"
    f = flags(tests)
    if not f:
        return "PC"
    return "FA" if f == ["NT"] else "FP"


def list_tces(tic: int, out: dict) -> list[dict]:
    """TCEs of a target from its search results.

    Periodic signals must exceed the SDE, S/N and transit-number thresholds. A signal
    with SDE above, but S/N below threshold is included if the RAVEN catalogue lists it.
    """
    tces = []
    for s in out["signals"]:
        if not (s.get("detected") and s.get("period")):
            continue
        listed = (not s["above_threshold"] and not s.get("known_alias")
                  and bool(xm.match_raven(tic, s["period"]).get("matches")))
        if s["above_threshold"] or listed:
            tces.append(dict(kind="periodic", signal=s, below_snr_threshold=not s["above_threshold"]))
    single = [e for e in out["singles"] if e["sign"] < 0 and e["snr"] >= cfg.SINGLE_SNR_MIN]
    single.sort(key=lambda e: -e["snr"])
    tces += [dict(kind="single", signal=e, vetted=i < cfg.MAX_SINGLES) for i, e in enumerate(single)]
    for n, t in enumerate(tces, 1):
        t["tce"] = n
    return tces


def report_path(tic: int, name: str):
    return cfg.VETTING / str(tic) / f"{name}.json"


def is_complete(tic: int, name: str) -> bool:
    """Is there a report of this TCE, and did its TRICERATOPS run not fail (server errors)?"""
    path = report_path(tic, name)
    return path.exists() and read_json(path)["tests"].get("triceratops", {}).get("status") != "error"


def dispositions():
    """Manually reviewed dispositions (dispositions.csv): columns tic, tce, disposition, comment."""
    return pd.read_csv(cfg.DISPOSITIONS, dtype=dict(tce=str), comment="#")


def candidates(tics=None) -> list[dict]:
    """Vetting reports of the periodic signals with disposition PC or APC in dispositions.csv."""
    recs, missing = [], []
    for r in dispositions().itertuples():
        if r.disposition not in ("PC", "APC") or (tics and r.tic not in tics):
            continue
        path = report_path(r.tic, tce_name(r.tce))
        if path.exists():
            recs.append(dict(read_json(path), disposition=r.disposition, tce=r.tce, comment=r.comment))
        else:
            missing.append(f"TIC {r.tic} TCE {r.tce}")
    if missing:
        print("skipped, no vetting report in data/vetting/: " + ", ".join(missing))
    return [r for r in recs if r["kind"] == "periodic"]


def tce_name(tce) -> str:
    """File name of a TCE: 1 -> tce_01; 1+2 (a period from single events) -> tce_01+02."""
    return "tce_" + "+".join(f"{int(x):02d}" for x in str(tce).split("+"))


# --------------------------------------------------------------------------
# periodic signals
# --------------------------------------------------------------------------
def other_signals(out: dict, sig: dict) -> tuple[list[dict], list[dict]]:
    """Other signals of the target, found before `sig` and with or after it (see vetting_tests.prepare)."""
    own = [sig["period"], sig.get("period_tls") or sig["period"]]        # period_tls: TLS peak, if another period was adopted
    others = [s for s in out["signals"] if s["detected"] and s["period"] and all(abs(s["period"] / p - 1) > 0.01 for p in own)]
    return tuple([dict(period=s["period"], t0=s["t0"], duration_d=s["duration_d"]) for s in others
                  if (s["iteration"] < sig["iteration"]) == earlier] for earlier in (True, False))


def signal_lightcurve(lc: dict, out: dict, sig: dict, cand: dict | None = None, edge_cut=None) -> dict:
    """Detrended light curve for vetting `sig`, with the other signals of the target removed
    (edge_cut: see vetting_tests.prepare)."""
    cand = cand or dict(period=sig["period"], t0=sig["t0"], duration_d=sig["duration_d"])
    return vt.prepare(lc, out["masks"], cand, *other_signals(out, sig), edge_cut=edge_cut)


def test_period_alias(P, t0, dur, known) -> dict:
    """Is this the known planet again: a low-order ratio of the periods with coinciding epochs?"""
    alias = search.known_alias(P, known["period"])
    if not alias:
        return dict(status="pass", note=f"period ratio to the known TOI {P / known['period']:.4f}")
    base = known["period"] / int(alias.split(":")[1])
    off = abs((t0 - known["t0"] + 0.5 * base) % base - 0.5 * base)
    same = off < 1.5 * max(dur, known["duration_d"])
    return dict(status="fail" if same else "pass", alias=alias, epoch_offset_d=float(off),
                note=f"period is {alias} of the known TOI's ({known['period']:.5f} d), epochs "
                     + (f"coincide within {off * 24:.1f} h" if same else f"differ by {off:.1f} d"))


def test_ephemeris_match(tic, star, period, known_toi) -> dict:
    """Match with an ExoFOP TOI or CTOI, or with a catalogued variable or eclipsing binary."""
    ex = xm.exofop(tic, star["ra"], star["dec"], period=period, known_toi=known_toi)
    try:
        var = xm.variables(tic, star["ra"], star["dec"], period=period)
    except Exception as e:  # noqa: BLE001
        var = dict(status={"query": repr(e)[:150]}, entries=[], matches=[], eb_within_cone=[])
    status, notes = "pass", []
    if ex["matches"]:
        status = "fail"
        notes.append("same period as " + ", ".join(
            f"{m['kind']} {m['id']} (TIC {m['tic']}, {m['sep_arcsec']:.0f} arcsec, P={m['period']:.4f} d)"
            for m in ex["matches"]))
    if var["matches"]:
        status = "fail"
        notes.append("same period as catalogued variable " + ", ".join(
            f"{m['id']} ({m['catalog']}, {m['type']}, {m['sep_arcsec']} arcsec, P={m['period']} d)" for m in var["matches"]))
    elif var["eb_within_cone"]:
        status = "warn" if status == "pass" else status
        notes.append(f"{len(var['eb_within_cone'])} catalogued eclipsing binaries within {xm.CONE_ARCMIN:.0f} arcmin at "
                     "other periods: " + ", ".join(f"{m['id']} ({m['sep_arcsec']} arcsec, P={m['period']} d)"
                                                   for m in var["eb_within_cone"][:3]))
    failed = [k for k, v in var["status"].items() if not str(v).startswith("ok")]
    if failed:
        status = "warn" if status == "pass" else status
        notes.append(f"catalogue query failed: {', '.join(failed)}")
    return dict(status=status, exofop_same_star=ex["same_star"], exofop_neighbours=ex["neighbours"],
                variables_in_cone=var["entries"], catalogue_status=var["status"],
                note="; ".join(notes) or f"no TOI, CTOI, variable star or eclipsing binary at this period within "
                                         f"{xm.CONE_ARCMIN:.0f} arcmin")


def inverted_search(tic: int, star: dict) -> dict:
    """Strongest TLS peaks of the inverted light curve in the two period ranges (cached)."""
    path = cfg.PRODUCTS / str(tic) / "inverted_search.json"
    if path.exists():
        return read_json(path)
    with np.load(cfg.PRODUCTS / str(tic) / "flat_binned.npz") as z:
        tb, fb, sb, cb = z["tb"], z["fb"].astype(float), z["sb"], z["cb"].astype(float) if "cb" in z.files else None
    eb = np.empty_like(fb)
    for s in np.unique(sb):
        eb[sb == s] = dt.robust_sigma(fb[sb == s])
    sigs, _, _ = search.search_once(tb, 2.0 - fb, eb, star, search.split_period(tb, cb=cb), verbose=False, cb=cb)
    res = {s["period_range"]: dict(period=s["period"], sde=s["sde"], snr=s["snr"], depth_ppm=s["depth_ppm"],
                                   n_good_transits=s["n_good_transits"]) for s in sigs if s.get("period")}
    write_json(path, res)
    return res


def test_inversion(tic, star, sig) -> dict:
    """Is the signal stronger than the strongest peak found in the inverted light curve?"""
    if not sig.get("period_range"):
        return dict(status="n/a", note="not applicable: the period does not come from a TLS peak")
    try:
        inv = inverted_search(tic, star).get(sig["period_range"])
    except Exception as e:  # noqa: BLE001
        return dict(status="n/a", note=f"search of the inverted light curve failed: {e!r}"[:200])
    if inv is None:
        return dict(status="pass", note="no peak with SDE > 9 in the inverted light curve")
    weaker = sig["snr"] < 1.2 * inv["snr"] or sig["sde"] < inv["sde"]
    return dict(status="warn" if weaker else "pass", inverted=inv,
                note=f"strongest peak of the inverted light curve: P={inv['period']:.2f} d, SDE {inv['sde']:.1f}, "
                     f"S/N {inv['snr']:.1f}; this signal: SDE {sig['sde']:.1f}, S/N {sig['snr']:.1f}")


def sectors_by_transits(ev, max_n=MAX_PIXEL_SECTORS):
    """Sectors in order of decreasing number of transits."""
    secs, counts = np.unique(ev["sector"], return_counts=True)
    return [int(s) for s in secs[np.argsort(-counts, kind="stable")][:max_n]]


def _contaminants(tic, star, depth):
    try:
        return xm.contaminants(tic, star["ra"], star["dec"], star["tmag"], max(depth, 1e-6))
    except Exception as e:  # noqa: BLE001
        return dict(neighbours=[], error=repr(e)[:150])


def _save_images(path, imgs, loc):
    """Difference image of the sector with the highest S/N, and the localisation map."""
    if not imgs:
        return
    r = max(imgs, key=lambda r: np.nan_to_num(r["aperture_snr"], nan=-np.inf))
    arrays = dict(sector=r["sector"], oot=r["oot"], snr=r["snr_img"], aperture=r["aperture"], target_px=r["target_px"],
                  cd=np.array(r["cd"]))
    if loc is not None:
        arrays.update(grid=loc["grid"], dchi2=loc["dchi2"], best=[loc["best_east"], loc["best_north"]])
    np.savez_compressed(path, **arrays)


def vet_periodic(tic: int, out: dict, sig: dict, name: str, lc=None, pixels=True) -> dict:
    """All tests on one periodic signal; `out` is the content of the target's search.json.

    The pixel-level tests and TRICERATOPS run only if no light-curve test fails.
    """
    star, masks, known = out["star"], out["masks"], out["known"]
    lc = lc if lc is not None else lightcurves.load_stitched(tic, verbose=False)
    P, t0, dur = sig["period"], sig["t0"], sig["duration_d"]
    v = signal_lightcurve(lc, out, sig)
    P_r, t0_r, eph = vt.refine_ephemeris(v, P, t0, dur)
    if eph["refined"]:
        P, t0 = P_r, t0_r
    cand = dict(period=P, t0=t0, duration_d=dur)
    if eph["refined"] and eph["end_shift_in_durations"] > 0.3:      # transit windows moved: detrend again
        v = signal_lightcurve(lc, out, sig, cand)
    ev = vt.transit_events(v, P, t0, dur)
    depth, depth_err, _ = vt.wmean(ev["depth"], ev["err"])
    tests = dict(
        period_alias=test_period_alias(P, t0, dur, known),
        transit_snr=vt.test_transit_snr(ev, sig["snr"]),
        odd_even=vt.test_odd_even(ev),
        secondary=vt.test_secondary(v, P, t0, dur, depth),
        shape=vt.test_shape(v, P, t0, dur, max(depth, 1e-6), star),
        sector_consistency=vt.test_sector_consistency(ev),
        systematics=vt.test_systematics(ev, lc, v, P, dur),
        centroid=vt.test_centroid(lc, v, cand, depth),
        ephemeris_match=test_ephemeris_match(tic, star, P, known.get("toi")))
    contam = _contaminants(tic, star, depth)
    failed = [k for k, t in tests.items() if t["status"] == "fail"]
    folder = cfg.VETTING / str(tic)
    folder.mkdir(parents=True, exist_ok=True)
    if failed or not pixels:
        skipped = dict(status="n/a", note="not run: " + (f"failed {', '.join(failed)}" if failed else "light-curve tests only"))
        tests.update(inversion=skipped, difference_image=skipped, triceratops=skipped)
    else:
        tests["inversion"] = test_inversion(tic, star, sig)
        secs = sectors_by_transits(ev, MAX_PIXEL_SECTORS)
        tests["difference_image"], imgs, loc = di.test_difference_image(
            tic, secs, cand, masks, star["ra"], star["dec"], neighbours=contam["neighbours"])
        _save_images(folder / f"{name}.npz", imgs, loc)
        if tests["difference_image"]["status"] == "fail":
            tests["triceratops"] = dict(status="n/a", note="not run: failed difference_image")
        else:
            r = fpp.run(tic, star["ra"], star["dec"], secs[:MAX_FPP_SECTORS], v, P, t0, dur, depth)
            if r["status"] == "done":
                r["status"] = ("fail" if r["nfpp"] > NFPP_FAIL or r["fpp"] > FPP_FAIL else
                               "pass" if r["fpp"] < FPP_PASS and r["nfpp"] < NFPP_PASS else "warn")
            tests["triceratops"] = r
    rec = dict(
        tic=int(tic), id=name, kind="periodic", toi=known.get("toi"), period=P, t0=t0, duration_h=dur * 24,
        depth_ppm=depth * 1e6, depth_err_ppm=depth_err * 1e6, sde=sig["sde"], snr=sig["snr"],
        n_transits=int(len(ev["tc"])), period_tls=sig.get("period_tls", sig["period"]), iteration=sig["iteration"],
        period_range=sig.get("period_range"), flags=flags(tests), disposition=disposition(tests), tests=tests,
        transits=dict(tc=ev["tc"], depth_ppm=ev["depth"] * 1e6, err_ppm=ev["err"] * 1e6, sector=ev["sector"]),
        star=star, known=known, neighbours=contam)
    write_json(folder / f"{name}.json", rec)
    return rec


# --------------------------------------------------------------------------
# single-transit events
# --------------------------------------------------------------------------
def _box_snr_at(tb, fb, sb, t0, dur_d, cb=None):
    """Matched-filter S/N of a box at t0 in the light curve of another star."""
    j = np.argmin(np.abs(tb - t0))
    if abs(tb[j] - t0) > 0.05:
        return None
    i = sb == sb[j]
    cad = float(np.median(cb[i])) if cb is not None else 10 / 1440.0
    if dur_d < 1.99 * cad:
        return None
    depth, _, cov, _, _ = search._box_stat(tb[i], fb[i], dur_d, cad)
    ok = cov >= 0.7
    k = np.argmin(np.abs(tb[i] - t0))
    if ok.sum() < 50 or not ok[k]:
        return None
    sig = dt.robust_sigma(depth[ok])
    return float(depth[k] / sig) if sig > 0 else None


def test_coincident_events(tic, t0, dur_d) -> dict:
    """Do other searched stars show an event at the same time (a common systematic)?"""
    vals = []
    for f in sorted(cfg.PRODUCTS.glob("*/flat_binned.npz")):
        if f.parent.name == str(tic):
            continue
        with np.load(f) as z:
            s = _box_snr_at(z["tb"], z["fb"].astype(float), z["sb"], t0, dur_d,
                            z["cb"].astype(float) if "cb" in z.files else None)
        if s is not None:
            vals.append((int(f.parent.name), s))
    if not vals:
        return dict(status="n/a", note="no other searched star observed at that time", n_stars=0)
    snr = np.array([x[1] for x in vals])
    n_low, n_any = int(np.sum(snr > 3.0)), int(np.sum(np.abs(snr) > 3.0))
    status = "fail" if n_low >= 2 or snr.max() > 4.0 else ("warn" if n_any else "pass")
    return dict(status=status, n_stars=len(vals), n_events=n_low, max_snr=float(snr.max()),
                note=f"{n_low} of {len(vals)} other stars show a > 3 sigma event at the same time "
                     f"(largest {snr.max():.1f} sigma)")


def _local_shift(t, y, t0, dur):
    """In-event minus out-of-event mean of y and its significance."""
    x = t - t0
    ok = np.isfinite(y)
    inn, out = (np.abs(x) < 0.5 * dur) & ok, (np.abs(x) > dur) & (np.abs(x) < 3.0 * dur) & ok
    if inn.sum() < 3 or out.sum() < 6:
        return None, None
    d = np.mean(y[inn]) - np.mean(y[out])
    # error of the mean from the scatter of blocks a quarter of the event long
    n_in, yo = int(inn.sum()), y[out]
    n_blocks = len(yo) // max(n_in // 4, 1)
    s = (np.std([b.mean() for b in np.array_split(yo, n_blocks)]) / 2.0 if n_blocks >= 4
         else np.std(yo) / np.sqrt(n_in))
    return float(d), float(d / s) if s > 0 else None


def vet_single(tic: int, out: dict, evt: dict, name: str, lc=None, pixels=True) -> dict:
    """All tests on one single-transit event."""
    star, masks, known = out["star"], out["masks"], out["known"]
    lc = lc if lc is not None else lightcurves.load_stitched(tic, verbose=False)
    t0, dur = evt["t_mid"], evt["duration_h"] / 24.0
    cand = dict(period=np.nan, t0=t0, duration_d=dur)
    v = vt.prepare(lc, masks, cand)
    ev = vt.transit_events(v, np.nan, t0, dur)
    depth = float(ev["depth"][0]) if len(ev["depth"]) else np.nan
    depth_err = float(ev["err"][0]) if len(ev["err"]) else np.nan
    tests = {}
    # event of a periodic signal with at least MIN_TRANSITS transits?
    periodic = [s for s in out["signals"] if s["detected"] and s["period"] and s["n_good_transits"] >= cfg.MIN_TRANSITS
                and abs(((t0 - s["t0"]) / s["period"] + 0.5) % 1 - 0.5) * s["period"] < max(s["duration_d"], dur)]
    tests["periodic_overlap"] = (
        dict(status="warn", note="coincides with a transit of the periodic signal(s) at "
                                 + ", ".join(f"P={s['period']:.3f} d" for s in periodic)) if periodic
        else dict(status="pass", note="not part of a periodic signal"))
    # half-period epoch of the known planet: catalogued period twice the true one, or a secondary eclipse
    off = abs(((t0 - known["t0"]) / known["period"] * 2 + 0.5) % 1 - 0.5) * known["period"] / 2
    tests["period_alias"] = dict(status="fail" if off < max(dur, known["duration_d"]) else "pass",
                                 note=f"{off * 24:.1f} h from the nearest epoch or half-period epoch of the known TOI")
    tests["systematics"] = (vt.test_systematics(ev, lc, v, np.nan, dur) if len(ev["tc"]) else
                            dict(status="fail", note="too little data around the event to measure a depth"))
    covered = evt["cov_left"] >= 0.6 and evt["cov_right"] >= 0.6 and evt["cov_in"] >= 0.8
    tests["coverage"] = dict(status="pass" if covered else "fail",
                             note=f"fraction of data in the event {evt['cov_in']:.2f}, before {evt['cov_left']:.2f}, "
                                  f"after {evt['cov_right']:.2f}")
    j = np.abs(lc["time"] - t0) < max(6 * dur, 1.5)
    tt = lc["time"][j]
    d_sap = None
    if j.sum() > 60:
        sap, _ = dt.detrend(tt, lc["sap"][j], lc["sector"][j], mask=np.abs(tt - t0) < dur)
        d_sap, _ = _local_shift(tt, sap, t0, dur)
    tests["sap"] = (dict(status="n/a", note="too little SAP data around the event") if d_sap is None else
                    dict(status="pass" if -d_sap > 0.5 * depth else "fail", depth_sap_ppm=-d_sap * 1e6,
                         note=f"depth {-d_sap * 1e6:.0f} ppm in SAP flux, {depth * 1e6:.0f} ppm in PDCSAP flux"))
    d_b, s_b = _local_shift(tt, lc["bkg"][j], t0, dur)
    tests["background"] = (dict(status="n/a", note="no background data") if s_b is None else
                           dict(status="fail" if abs(s_b) > 4 else "pass", sigma=s_b,
                                note=f"background change {d_b:+.1f} e-/s ({s_b:+.1f} sigma)"))
    shift = [_local_shift(tt, lc[k][j], t0, dur) for k in ("cx", "cy")]
    if any(c[1] is None for c in shift):
        tests["centroid"] = dict(status="n/a", note="no centroid data")
    else:
        largest = max(abs(c[1]) for c in shift)
        tests["centroid"] = dict(status="fail" if largest > 4 else "pass", sigma=largest,
                                 note=f"centroid shift {shift[0][0] * 1e3:+.2f} mpx ({shift[0][1]:+.1f} sigma) in column, "
                                      f"{shift[1][0] * 1e3:+.2f} mpx ({shift[1][1]:+.1f} sigma) in row")
    tests["coincident_events"] = test_coincident_events(tic, t0, dur)
    same = [e for e in out["singles"] if e["sector"] == evt["sector"] and e is not evt]
    n_up = sum(1 for e in same if e["sign"] > 0 and e["snr"] >= 0.8 * evt["snr"])
    n_down = sum(1 for e in same if e["sign"] < 0 and e["snr"] >= cfg.SINGLE_SNR_LIST)
    tests["sector_noise"] = dict(status="fail" if n_up >= 1 or n_down >= 2 else "pass",
                                 note=f"{n_up} flux increments of similar S/N and {n_down} other decrements with "
                                      f"S/N >= {cfg.SINGLE_SNR_LIST:.0f} in the same sector")
    if star.get("rho_tic"):
        # circular orbit, b = 0: T14 = (P / pi) / (a / Rs)
        p_circ = (dur * np.pi * 4.2066 * star["rho_tic"] ** (1 / 3)) ** 3
        tests["duration"] = dict(status="pass" if p_circ < 5 * out["span_d"] else "warn", period_circular_d=float(p_circ),
                                 note=f"duration corresponds to P = {p_circ:.0f} d for a central transit and a circular orbit")
    contam = _contaminants(tic, star, depth) if np.isfinite(depth) else dict(neighbours=[])
    failed = [k for k, t in tests.items() if t["status"] == "fail"]
    folder = cfg.VETTING / str(tic)
    folder.mkdir(parents=True, exist_ok=True)
    if failed or not pixels:
        tests["difference_image"] = dict(status="n/a", note="not run: " + (f"failed {', '.join(failed)}" if failed else
                                                                           "light-curve tests only"))
    else:
        tests["difference_image"], imgs, loc = di.test_difference_image(
            tic, [evt["sector"]], cand, masks, star["ra"], star["dec"], neighbours=contam["neighbours"])
        _save_images(folder / f"{name}.npz", imgs, loc)
    rec = dict(tic=int(tic), id=name, kind="single", toi=known.get("toi"), period=None, t0=t0, sector=evt["sector"],
               duration_h=evt["duration_h"], depth_ppm=depth * 1e6, depth_err_ppm=depth_err * 1e6, sde=None,
               snr=evt["snr"], n_transits=1, flags=flags(tests), disposition=disposition(tests), tests=tests,
               star=star, known=known, neighbours=contam)
    write_json(folder / f"{name}.json", rec)
    return rec
