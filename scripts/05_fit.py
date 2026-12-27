#!/usr/bin/env python
"""Fit a transit model to every candidate (disposition PC or APC in dispositions.csv).

    python scripts/05_fit.py
    python scripts/05_fit.py --tics 269130683 --qlp 75 81 --edge-cut 0.25     # add sectors from QLP

Writes data/products/<TIC>/fit_<tce>.json (parameters) and .npz (posterior samples).
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, lightcurves, transit_fit, vetting  # noqa: E402
from pipeline.utils import read_json, write_json  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tics", type=int, nargs="*")
    ap.add_argument("--qlp", type=int, nargs="*", default=[], help="sectors to add from the QLP light curves")
    ap.add_argument("--edge-cut", type=float, help="days removed at the ends of every segment (default: as in the search)")
    ap.add_argument("--steps", type=int, default=6000, help="MCMC steps after 2000 burn-in steps")
    a = ap.parse_args()
    for rec in vetting.candidates(a.tics):
        tic, dur = rec["tic"], rec["duration_h"] / 24
        out = read_json(cfg.PRODUCTS / str(tic) / "search.json")
        lc = lightcurves.load_stitched(tic, verbose=False)
        cand = dict(period=rec["period"], t0=rec["t0"], duration_d=dur)
        if a.qlp:
            lc = lightcurves.append(lc, lightcurves.load_qlp(tic, a.qlp))
        v = vetting.signal_lightcurve(lc, out, rec, cand, a.edge_cut)
        d = transit_fit.transit_data(v, rec["period"], rec["t0"], dur)
        star = transit_fit.star_parameters(tic, rec["star"]["u"])
        res = transit_fit.fit(d, rec["period"], rec["t0"], dur, star, n_steps=a.steps)
        par = transit_fit.derived(res, d, star)
        path = cfg.PRODUCTS / str(tic) / f"fit_{rec['id']}.json"
        write_json(path, dict(
            tic=tic, tce=rec["id"], parameters={k: dict(value=m, err_plus=p, err_minus=q) for k, (m, p, q) in par.items()},
            star=star, n_transits=int(len(np.unique(d["n"]))), sectors=sorted({int(s) for s in d["sector"]}),
            qlp_sectors=a.qlp, edge_cut_d=a.edge_cut, red_noise_factor=d["beta"], n_points=int(len(d["t"])), n_effective=res["n_eff"],
            acceptance=res["acceptance"]))
        keep = np.random.default_rng(0).choice(len(res["chain"]), min(20000, len(res["chain"])), replace=False)
        best = int(np.argmax(res["log_prob"]))
        np.savez_compressed(path.with_suffix(".npz"), chain=res["chain"][keep].astype(np.float64),
                            log_prob=res["log_prob"][keep], best=res["chain"][best], half_range=res["half_range"],
                            names=np.array(transit_fit.PARAMS))
        print(f"TIC {tic} {rec['id']}: " + ", ".join(f"{k} {m:.5g} (+{p:.2g} -{q:.2g})" for k, (m, p, q) in par.items()
                                                     if k in ("period_d", "rp_rs", "b", "t14_h", "depth_ppm", "rp_rearth"))
              + f"; {res['n_eff']:.0f} independent samples", flush=True)
