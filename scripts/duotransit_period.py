#!/usr/bin/env python
"""Period aliases of two single-transit events of the same star.

Two transits separated by dT allow the periods dT / N. For every N the transit depth is
measured at each predicted time in all available light curves (pipeline light curves, QLP,
and FFI cutouts of the sectors given with --cutouts). An alias is excluded if at a
predicted time with data the depth is less than half of the expected one, and more than
4 sigma below it.

    python scripts/duotransit_period.py --tic 269130683 --events 1728.128 2787.143 \\
        --duration 4.76 --cutouts 74 75 81 82

Writes results/<TIC>/period_aliases.csv and transits.csv.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, cutouts, detrend as dt, lightcurves, vetting_tests as vt  # noqa: E402
from pipeline.utils import read_json  # noqa: E402

MIN_PERIOD, SIGMA = 10.0, 4.0
MIN_COVERAGE = 0.6          # fraction of the transit window with data needed to exclude an alias


def light_curves(tic, star, sectors_cutout):
    """{name: light curve} of all reductions."""
    lc = lightcurves.load_stitched(tic, verbose=False)
    secs = sorted({int(s) for s in lc["sectors"]} | set(sectors_cutout))
    sets = {lightcurves.lc_source(tic): lc, "QLP": lightcurves.load_qlp(tic, secs),
            "FFI cutout": cutouts.load(tic, secs, star["ra"], star["dec"])}
    return {k: v for k, v in sets.items() if v is not None}


def box_noise(v, sector, dur, avoid):
    """Scatter of box depths measured across one sector, away from the times in `avoid`."""
    j = v["sector"] == sector
    t = v["t"][j]
    d = []
    for tc in np.arange(t[0] + dur, t[-1] - dur, 0.25 * dur):
        if np.min(np.abs(avoid - tc)) < 1.5 * dur:
            continue
        r = depth_at(v, tc, dur, None)
        if r and r[1] > 0.7:
            d.append(r[0])
    return dt.robust_sigma(np.array(d)) if len(d) > 10 else np.nan


def depth_at(v, tc, dur, noise):
    """(depth, coverage[, error, sector]) at time tc, or None without data."""
    x = v["t"] - tc
    inn, out = np.abs(x) < 0.5 * dur, (np.abs(x) > 0.75 * dur) & (np.abs(x) < 2.5 * dur)
    if inn.sum() < 2 or out.sum() < 4:
        return None
    cov = min(inn.sum() * float(np.median(v["cad"][inn])) / dur, 1.0)
    c = np.polyfit(x[out], v["f"][out], 1)
    d = float(np.mean(np.polyval(c, x[inn]) - v["f"][inn]))
    if noise is None:
        return d, cov
    s = int(np.median(v["sector"][inn]))
    return d, cov, noise[s], s


def predicted(P, t0, tmin, tmax):
    return t0 + np.arange(np.floor((tmin - t0) / P), np.ceil((tmax - t0) / P) + 1) * P


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tic", type=int, required=True)
    ap.add_argument("--events", type=float, nargs=2, required=True, help="mid-times (BTJD)")
    ap.add_argument("--duration", type=float, required=True, help="hours")
    ap.add_argument("--cutouts", type=int, nargs="*", default=[], help="sectors to add from FFI cutouts")
    a = ap.parse_args()
    out = read_json(cfg.PRODUCTS / str(a.tic) / "search.json")
    (e1, e2), dur = a.events, a.duration / 24
    dT = e2 - e1
    sets = light_curves(a.tic, out["star"], a.cutouts)
    tmin, tmax = min(v["time"].min() for v in sets.values()), max(v["time"].max() for v in sets.values())

    aliases = [(n, dT / n) for n in range(1, int(dT / MIN_PERIOD) + 1)]
    # mask the two events and the known transits in the detrending
    events = dict(period=dT, t0=e1, duration_d=dur)
    known = np.concatenate([predicted(m["period"], m["t0"], tmin, tmax) for m in out["masks"]])
    data = {}
    for name, lc in sets.items():
        v = vt.prepare(lc, out["masks"], events, edge_cut=dt.EDGE_CUT_D)      # smaller than in the search of FFI data
        avoid = np.concatenate([predicted(dT, e1, tmin, tmax), known])
        data[name] = (v, {int(s): box_noise(v, s, dur, avoid) for s in np.unique(v["sector"])})
    expected = np.mean([depth_at(data[lightcurves.lc_source(a.tic)][0], e, dur, None)[0] for e in (e1, e2)])
    print(f"TIC {a.tic}: depth of the two events {expected * 1e6:.0f} ppm, separation {dT:.4f} d")
    rows, tests = [], []
    for n, P in aliases:
        excluded = seen = None
        for tc in predicted(P, e1, tmin, tmax):
            for name, (v, noise) in data.items():
                r = depth_at(v, tc, dur, noise)
                if r is None or r[1] < 0.3:
                    continue
                d, cov, err, sec = r
                tests.append(dict(n=n, epoch=int(round((tc - e1) / P)), t_btjd=tc, sector=sec, data=name, coverage=cov,
                                  depth_ppm=d * 1e6, err_ppm=err * 1e6))
                if cov < MIN_COVERAGE or min(abs(tc - e1), abs(tc - e2)) < 0.5:
                    continue
                if d < 0.5 * expected and (expected - d) / err > SIGMA:
                    excluded = excluded or tests[-1]
                elif d > 0.5 * expected and d / err > SIGMA:
                    seen = seen or tests[-1]
        x = excluded or seen             # the observation that decides
        rows.append(dict(n=n, period_d=round(P, 4), status="excluded" if excluded else "further transit" if seen else "allowed",
                         **({} if x is None else dict(t_btjd=round(x["t_btjd"], 3), sector=x["sector"], data=x["data"],
                                                      depth_ppm=round(x["depth_ppm"]), err_ppm=round(x["err_ppm"])))))
    res = cfg.RESULTS / str(a.tic)
    res.mkdir(parents=True, exist_ok=True)
    R = pd.DataFrame(rows)
    R.to_csv(res / "period_aliases.csv", index=False)
    print(R.groupby("status").size().to_string())
    left = R[R.status != "excluded"]
    print("not excluded: " + ", ".join(f"{r.period_d:.4f} d ({r.status})" for r in left.itertuples()))
    best = left[left.status == "further transit"]
    if len(best) == 1:
        P = dT / int(best.n.iloc[0])
        t = pd.DataFrame([x for x in tests if x["n"] == int(best.n.iloc[0])]).drop(columns="n")
        t = t.round(dict(t_btjd=3, coverage=2, depth_ppm=0, err_ppm=0))
        t.to_csv(res / "transits.csv", index=False)
        print(f"P = {P:.4f} d\n{t.to_string(index=False)}")


if __name__ == "__main__":
    main()
