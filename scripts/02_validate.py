#!/usr/bin/env python
"""Validation of the search and of the vetting tests.

    python scripts/02_validate.py known      # recovery of known TOIs without masking them
    python scripts/02_validate.py periodic   # injection and recovery of periodic transits
    python scripts/02_validate.py single     # injection and recovery of single transits
    python scripts/02_validate.py vetting    # vetting tests on a simulated planet and simulated false positives
    python scripts/02_validate.py pixels     # difference images with sources added on and off the target
    python scripts/02_validate.py depths     # depths of the known TOIs before and after sector 60 (after 03_search.py)
    python scripts/02_validate.py summary    # tables and figure in results/validation/

Finished cases are kept in data/validation/, so that an interrupted run can be continued.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import (config as cfg, detrend as dt, difference_image as di, independent, injection,  # noqa: E402
                      lightcurves, search, style, vetting_tests as vt)
from pipeline.utils import read_json  # noqa: E402

WORK, OUT = cfg.DATA / "validation", cfg.RESULTS / "validation"
# stars and injected signals of each sample
KNOWN = {"2min": (198356533, 260708537, 391904697, 349095149), "ffi": (348899056, 235057120, 420191136, 67181830)}
PERIODIC = {198356533: ((1.7, 7.3, 31.1, 97.3, 211.7), (40, 100, 250, 600)),
            260708537: ((1.7, 7.3, 31.1, 97.3, 211.7), (40, 100, 250, 600)),
            391904697: ((1.7, 7.3, 31.1, 97.3, 211.7), (40, 100, 250, 600)),
            235057120: ((1.7, 31.1, 97.3), (400, 1000, 2500)),
            420191136: ((1.7, 7.3, 31.1), (150, 400, 1000, 2500))}
SINGLE_TICS = (198356533, 260708537, 391904697)
SINGLE_DEPTHS, SINGLE_DURATIONS_H, N_SINGLE = (300, 600, 1200, 2500), (2, 5, 10), 12
PIXEL_TARGETS = {198356533: (40, 47, 49, 54, 56, 58, 79, 81), 391904697: (1, 3, 5, 7, 8, 10, 11, 12)}
MIN_EXPECTED_SNR = 3.0      # weaker injections are counted as missed without a search

T = pd.read_csv(cfg.TARGETS).set_index("tic")


def load(tic):
    source = T.loc[tic, "lc_source"]
    lc = lightcurves.load_stitched(tic, verbose=False, source=source)
    r = T.loc[tic]
    known = dict(period=float(r.period_d), t0=float(r.epoch_btjd), duration_d=float(r.duration_h) / 24)
    return lc, search.stellar(tic), known, cfg.FFI_EXTRA_ITERATIONS if source == "TESS-SPOC" else 0


def records(name):
    path = WORK / f"{name}.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def append(name, rec):
    WORK.mkdir(parents=True, exist_ok=True)
    with open(WORK / f"{name}.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")


def phase_offset(t_a, t_b, period):
    return ((t_a - t_b) / period + 0.5) % 1 * period - 0.5 * period


# --------------------------------------------------------------------------
# search
# --------------------------------------------------------------------------
def run_known():
    done = {r["tic"] for r in records("known")}
    for tic in (t for v in KNOWN.values() for t in v if t not in done):
        lc, star, known, _ = load(tic)
        p = dt.prepare(lc, None)
        sigs, _ = search.iterative_search(p["tb"], p["fb"], p["eb"], star, max_iter=1, cb=p["cb"])
        hit = [s for s in sigs if s["period"] and abs(s["period"] / known["period"] - 1) < 1e-3]
        s = (hit or sigs)[0]
        append("known", dict(tic=tic, period=s["period"], t0=s["t0"], sde=s["sde"], snr=s["snr"], depth_ppm=s["depth_ppm"],
                             duration_h=s["duration_d"] * 24, n_transits=s["n_good_transits"],
                             recovered=bool(hit and s["above_threshold"])))


def match(sig, P, t0, dur):
    """'recovered' if the signal has the injected period and epoch, 'alias' for period ratios of 2 or 3, else None."""
    if not sig["period"]:
        return None
    for ratio in (1.0, 0.5, 2.0, 1 / 3, 3.0):
        if abs(sig["period"] / P / ratio - 1) < 0.01:
            same = abs(phase_offset(sig["t0"], t0, min(sig["period"], P))) < max(dur, 0.05)
            return ("recovered" if ratio == 1.0 else "alias") if same else None
    return None


def exposure_averaged(lc, P, t0, depth, star, n=7):
    t, cad = lc["time"], dt.point_cadence(lc)
    return np.mean([injection.transit_model(t + o * cad, P, t0, depth, star) for o in (np.arange(n) + 0.5) / n - 0.5], axis=0)


def run_periodic():
    done = {(r["tic"], r["period_inj"], r["depth_inj_ppm"]) for r in records("periodic")}
    for tic, (periods, depths) in PERIODIC.items():
        if all((tic, P, d) in done for P in periods for d in depths):
            continue
        lc, star, known, extra = load(tic)
        for P in periods:
            rng = np.random.default_rng([tic % 2 ** 32, int(round(P * 1000))])
            t0 = float(lc["time"][0] + rng.uniform(0, P))
            for depth in depths:
                if (tic, P, depth) in done:
                    continue
                p = dt.prepare(lc, [known], flux=lc["flux"] * exposure_averaged(lc, P, t0, depth * 1e-6, star))
                dur = float(injection.duration_d(P, star.get("rho_tic") or 1.0, np.sqrt(depth * 1e-6), 0.3))
                inn = dt.transit_mask(p["tb"], P, t0, dur)
                snr = float(depth * 1e-6 * np.sqrt(np.sum(1 / p["eb"][inn] ** 2)))
                rec = dict(tic=tic, period_inj=P, depth_inj_ppm=depth, t0_inj=t0, duration_h=dur * 24,
                           n_transits=int(len(np.unique(np.round((p["tb"][inn] - t0) / P)))), snr_expected=snr)
                best = {}
                if snr >= MIN_EXPECTED_SNR:
                    def stop(sigs):
                        for s in sigs:
                            m = match(s, P, t0, dur)
                            if m and best.get("match") != "recovered":
                                best.update(match=m, sig=s)
                        return best.get("match") == "recovered"
                    search.iterative_search(p["tb"], p["fb"], p["eb"], star, max_iter=2, verbose=False, cb=p["cb"],
                                            extra_iterations=extra, stop=stop)
                s = best.get("sig")
                status = ("missed" if s is None else "alias" if best["match"] == "alias" else
                          "recovered" if s["above_threshold"] else "below threshold")
                rec.update(status=status, period=s and s["period"], sde=s and s["sde"], snr=s and s["snr"],
                           depth_ppm=s and s["depth_ppm"])
                append("periodic", rec)
                print(f"TIC {tic} P={P} d, {depth} ppm, expected S/N {snr:.1f}: {status}", flush=True)


def run_single():
    done = {(r["tic"], r["depth_inj_ppm"], r["duration_inj_h"], r["k"]) for r in records("single")}
    for tic in SINGLE_TICS:
        lc, star, known, _ = load(tic)
        base = dt.prepare(lc, [known])
        rng = np.random.default_rng((tic + 7) % 2 ** 32)
        for depth in SINGLE_DEPTHS:
            for dur in SINGLE_DURATIONS_H:
                for k in range(N_SINGLE):
                    t0 = float(rng.choice(base["tb"]))
                    if (tic, depth, dur, k) in done:
                        continue
                    j = lc["sector"] == base["sb"][np.argmin(np.abs(base["tb"] - t0))]
                    sub = {q: lc[q][j] for q in ("time", "flux", "sector")}
                    model = injection.single_transit_model(sub["time"], t0, depth * 1e-6, dur / 24, star)
                    p = dt.prepare(sub, [known], flux=sub["flux"] * model)
                    hit = [e for e in search.single_event_search(p["tb"], p["fb"], p["sb"])
                           if e["sign"] < 0 and abs(e["t_mid"] - t0) < max(0.5 * dur / 24, 0.1)]
                    append("single", dict(tic=tic, depth_inj_ppm=depth, duration_inj_h=dur, k=k, t0_inj=t0,
                                          sector=int(sub["sector"][0]), snr=hit[0]["snr"] if hit else None,
                                          recovered=bool(hit and hit[0]["snr"] >= cfg.SINGLE_SNR_MIN)))


# --------------------------------------------------------------------------
# vetting tests
# --------------------------------------------------------------------------
def run_vetting(tic=260708537, P=5.3172, depth=400e-6):
    """Four signals of the same depth added to a real light curve."""
    lc, star, known, _ = load(tic)
    rho, u, t = star.get("rho_tic") or star["M"] / star["R"] ** 3, star["u"], lc["time"]
    t0 = t[0] + 1.2345

    def model(tc, rp, b, dens, period=P):
        return vt._batman_model((t - tc + 0.5 * period) % period - 0.5 * period, period, rp, b, dens, u)

    def dur(dens, rp, b):
        return float(injection.duration_d(P, dens, rp, b))

    rp = np.sqrt(depth)
    grazing, second = model(t0, 0.3, 1.1, rho), model(t0 + 0.5 * P, 0.3, 1.1, rho)
    dil = depth / (1 - grazing.min())
    alternating = (injection.transit_model(t, 2 * P, t0, depth, star) + injection.transit_model(t, 2 * P, t0 + P, 0.375 * depth, star) - 1)
    cases = {
        "planet (b = 0.3)": (injection.transit_model(t, P, t0, depth, star), dur(rho, rp, 0.3),
                             dict(odd_even="pass", secondary="pass", shape="pass", sector_consistency="pass", systematics="pass")),
        "eclipsing binary at 2P (400 and 150 ppm)": (alternating, dur(rho, rp, 0.3), dict(odd_even="fail")),
        "grazing eclipsing binary with secondary": (1 - dil * (1 - grazing) - 0.5 * dil * (1 - second), dur(rho, 0.3, 1.1),
                                                    dict(secondary="fail", shape="fail")),
        "transit three times too long for the star": (model(t0, rp, 0.3, rho / 27), dur(rho / 27, rp, 0.3), dict(shape="warn"))}
    (WORK / "vetting.jsonl").unlink(missing_ok=True)
    for name, (m, d, expected) in cases.items():
        v = vt.prepare(dict(lc, flux=lc["flux"] * m), [known], dict(period=P, t0=t0, duration_d=d))
        p, tc, _ = vt.refine_ephemeris(v, P, t0, d)
        ev = vt.transit_events(v, p, tc, d)
        dep, _, _ = vt.wmean(ev["depth"], ev["err"])
        res = dict(odd_even=vt.test_odd_even(ev), secondary=vt.test_secondary(v, p, tc, d, dep),
                   shape=vt.test_shape(v, p, tc, d, dep, star), sector_consistency=vt.test_sector_consistency(ev),
                   systematics=vt.test_systematics(ev, lc, v, p, d))
        for test, want in expected.items():
            append("vetting", dict(case=name, test=test, expected=want, result=res[test]["status"], note=res[test]["note"]))
            print(f"{name}: {test} {res[test]['status']} (expected {want})", flush=True)


def run_pixels():
    """Difference images at epochs without a transit, with and without an added source."""
    done = {(r["tic"], r["phase_shift"], r["east_arcsec"], r["north_arcsec"]) for r in records("pixels")}
    for tic, sectors in PIXEL_TARGETS.items():
        _, star, known, _ = load(tic)
        depth = float(T.loc[tic].depth_ppm) * 1e-6
        cases = [("known TOI, real transits", 0.0, None)] + [
            (("no source" if o is None else "source on target" if o == (0, 0) else "source off target"), s, o)
            for s in (0.2, 0.37, 0.63, 0.8) for o in (None, (0, 0), (21, 0), (-15, 15), (40, 10))]
        for name, shift, o in cases:
            key = (tic, shift, *(o or (None, None)))
            if key in done:
                continue
            cand = dict(known, t0=known["t0"] + shift * known["period"])
            imgs = [di.difference_image(tic, s, cand, [known] if shift else [], star["ra"], star["dec"],
                                        inject=o and dict(east=o[0], north=o[1], depth=depth)) for s in sectors]
            r, _ = di.localise([i for i in imgs if i is not None])
            append("pixels", dict(tic=tic, case=name, phase_shift=shift, east_arcsec=key[2], north_arcsec=key[3],
                                  depth_ppm=depth * 1e6, result=r["status"], detection_sigma=r.get("detection_sigma"),
                                  best_offset_arcsec=r.get("best_offset_arcsec")))
            print(f"TIC {tic} {name}: {r['status']}", flush=True)


# --------------------------------------------------------------------------
# tables and figure
# --------------------------------------------------------------------------
def run_depths(split=60):
    """Depths of the known TOIs in two parts of the TESS-SPOC light curves, with the ephemerides
    refined by scripts/03_search.py (those of ExoFOP can be inaccurate in early sectors)."""
    done = {r["tic"] for r in records("depths")}
    for tic in T.index[T.lc_source == "TESS-SPOC"]:
        sectors = [int(s) for s in T.loc[tic, "sectors"].split()]
        parts = [s for s in sectors if s <= split], [s for s in sectors if s > split]
        if tic in done or not all(parts):
            continue
        known = read_json(cfg.PRODUCTS / str(tic) / "search.json")["known"]
        lc = lightcurves.load_stitched(tic, verbose=False)
        a, b = (independent.mean_depth(lc, [], known, sectors=p) for p in parts)
        if a and b:
            append("depths", dict(tic=int(tic), n_early=a["n_transits"], depth_early_ppm=a["depth_ppm"], err_early_ppm=a["err_ppm"],
                                  n_late=b["n_transits"], depth_late_ppm=b["depth_ppm"], err_late_ppm=b["err_ppm"]))


def summary():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = T[["toi", "sample", "tmag"]]
    k = pd.DataFrame(records("known")).join(T[["toi", "sample", "tmag", "n_sectors", "period_d", "duration_h", "depth_ppm"]]
                                            .add_suffix("_cat"), on="tic")
    k = pd.DataFrame(dict(tic=k.tic, toi=k.toi_cat, sample=k.sample_cat, tmag=k.tmag_cat, n_sectors=k.n_sectors_cat,
                          period_catalogue_d=k.period_d_cat, period_tls_d=k.period.round(6), sde=k.sde.round(1),
                          snr=k.snr.round(1), depth_catalogue_ppm=k.depth_ppm_cat, depth_tls_ppm=k.depth_ppm.round(0),
                          duration_catalogue_h=k.duration_h_cat, duration_tls_h=k.duration_h.round(2),
                          n_transits=k.n_transits, recovered=k.recovered))
    k.to_csv(OUT / "known_planets.csv", index=False)
    p = pd.DataFrame(records("periodic")).join(meta, on="tic")
    p = p[["tic", "sample", "tmag", "period_inj", "depth_inj_ppm", "duration_h", "n_transits", "snr_expected", "status",
           "period", "sde", "snr", "depth_ppm"]].round(dict(duration_h=2, snr_expected=1, period=5, sde=1, snr=1, depth_ppm=0))
    p.to_csv(OUT / "injections_periodic.csv", index=False)
    s = pd.DataFrame(records("single")).join(meta["tmag"], on="tic")
    s = s[["tic", "tmag", "sector", "t0_inj", "depth_inj_ppm", "duration_inj_h", "snr", "recovered"]].round(dict(t0_inj=3, snr=1))
    s.to_csv(OUT / "injections_single.csv", index=False)
    pd.DataFrame(records("vetting")).to_csv(OUT / "vetting_tests.csv", index=False)
    x = pd.DataFrame(records("pixels")).round(dict(depth_ppm=0, detection_sigma=1, best_offset_arcsec=0))
    x.to_csv(OUT / "difference_images.csv", index=False)
    d = pd.DataFrame(records("depths")).join(T[["toi", "tmag", "period_d"]], on="tic")
    d = d[["tic", "toi", "tmag", "period_d", *[c for c in d if c.endswith("early") or "_early_" in c or "late" in c]]]
    d.round({c: 1 for c in d if c.endswith("ppm")}).to_csv(OUT / "toi_depths.csv", index=False)
    figure(p, s)
    print(f"known TOIs recovered: {k.recovered.sum()} of {len(k)}")
    for lo, hi in ((12, np.inf), (7, 12), (0, 7)):
        q = p[(p.snr_expected >= lo) & (p.snr_expected < hi)]
        print(f"periodic, expected S/N {lo:g}-{hi:g}: {(q.status == 'recovered').sum()} of {len(q)}")
    print(s.groupby(["tic", "duration_inj_h", "depth_inj_ppm"]).recovered.mean().unstack().round(2).to_string())
    print(x.groupby(["case", "result"]).size().unstack(fill_value=0).to_string())
    d = d[d.depth_early_ppm > 5 * d.err_early_ppm]
    ratio = d.depth_late_ppm / d.depth_early_ppm
    w = 1 / (np.hypot(d.err_late_ppm, ratio * d.err_early_ppm) / d.depth_early_ppm) ** 2
    print(f"depth of {len(d)} known TOIs after sector 60 relative to earlier sectors: "
          f"{(w * ratio).sum() / w.sum():.3f} +- {w.sum() ** -0.5:.3f}")


def figure(p, s):
    plt = style.apply()
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw=dict(width_ratios=[1.25, 1], wspace=0.24))
    rng = np.random.default_rng(3)
    names = ("missed", "below threshold", "recovered")
    level = p.status.replace("alias", "missed").map({n: i for i, n in enumerate(names)}) + rng.uniform(-0.22, 0.22, len(p))
    for smp, col, lab in (("2min", style.BLUE, "2-min light curves"), ("ffi", style.ORANGE, "FFI light curves")):
        j = p["sample"] == smp
        a.scatter(p.snr_expected[j], level[j], s=26, color=col, edgecolor="white", lw=0.6, label=lab, zorder=3)
    a.axvline(cfg.SNR_MIN, color=style.TEXT2, lw=0.9, ls=":")
    a.set_xscale("log")
    a.set_xticks([3, 7, 12, 30, 100, 200], ["3", "7", "12", "30", "100", "200"])
    a.set_yticks(range(3), names)
    a.set_ylim(-0.5, 2.5)
    a.grid(axis="y", visible=False)
    a.set_xlabel("expected S/N of the injected signal")
    a.set_title("Periodic transits (dotted: S/N = 7)")
    a.legend(loc="upper left", frameon=True, framealpha=0.9)
    for tic, col in zip(SINGLE_TICS, (style.BLUE, style.ORANGE, style.AQUA)):
        g = s[s.tic == tic].groupby("depth_inj_ppm").recovered.mean()
        b.plot(g.index, 100 * g.values, "o-", ms=5, color=col, label=f"Tmag {T.loc[tic].tmag:.1f}")
    b.set_xscale("log")
    b.set_xticks(SINGLE_DEPTHS, [str(d) for d in SINGLE_DEPTHS])
    b.minorticks_off()
    b.set_ylim(-3, 103)
    b.set_xlabel("injected depth (ppm)")
    b.set_ylabel("recovered (%)")
    b.set_title("Single transits, S/N ≥ 7 (durations 2-10 h)")
    b.legend(loc="lower right")
    fig.savefig(OUT / "detection_efficiency.png")
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    steps = dict(known=run_known, periodic=run_periodic, single=run_single, vetting=run_vetting, pixels=run_pixels,
                 depths=run_depths, summary=summary)
    ap.add_argument("step", choices=[*steps, "all"])
    a = ap.parse_args()
    for name in steps if a.step == "all" else (a.step,):
        steps[name]()
