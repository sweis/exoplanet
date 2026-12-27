#!/usr/bin/env python
"""Test every candidate with other reductions of the data, with sectors not searched, and for
changes between observing seasons (after 05_fit.py, which gives the ephemeris and its uncertainty).

    python scripts/06_independent_data.py               # all candidates in dispositions.csv
    python scripts/06_independent_data.py --tics 229155120

Writes data/products/<TIC>/independent_<tce>.json.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, difference_image as di, independent, lightcurves, vetting, vetting_tests as vt  # noqa: E402
from pipeline.utils import read_json, write_json  # noqa: E402


def difference_images(rec, out, lc, v, cand) -> list[dict]:
    """Depth and position of the source in the difference images before and during the last season."""
    tic, star, rows = rec["tic"], rec["star"], []
    order = vetting.sectors_by_transits(vt.transit_events(v, cand["period"], cand["t0"], cand["duration_d"]), 99)
    for part in independent.split_last_season(lc) or ():
        sectors = sorted([s for s in order if s in part][:vetting.MAX_PIXEL_SECTORS])
        if sectors:
            r, _, _ = di.test_difference_image(tic, sectors, cand, out["masks"], star["ra"], star["dec"])
            rows.append(dict(sectors=sectors, **{k: r.get(k) for k in (
                "detection_sigma", "depth_at_target_ppm", "depth_at_target_err_ppm", "best_offset_arcsec", "radius_1sigma_arcsec",
                "dchi2_at_target")}))
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tics", type=int, nargs="*")
    ap.add_argument("--edge-cut", type=float, help="days removed at the ends of every segment in the sectors that were not "
                                                   "searched (default: as in the search)")
    a = ap.parse_args()
    for rec in vetting.candidates(a.tics):
        tic, dur = rec["tic"], rec["duration_h"] / 24
        out = read_json(cfg.PRODUCTS / str(tic) / "search.json")
        fit = read_json(cfg.PRODUCTS / str(tic) / f"fit_{rec['id']}.json")["parameters"]
        P, t0, err = fit["period_d"]["value"], fit["t0_btjd"]["value"], fit["period_d"]
        cand = dict(period=P, t0=t0, duration_d=dur)
        lc = lightcurves.load_stitched(tic, verbose=False)
        v = vetting.signal_lightcurve(lc, out, rec, cand)
        res = dict(tic=tic, tce=rec["id"], last_season=independent.predict_last_season(v, P, t0, dur),
                   depths=independent.depths(tic, out, cand, vetting.other_signals(out, rec),
                                          max(err["err_plus"], err["err_minus"]), a.edge_cut),
                   other_periods=independent.other_periods(v, P, t0, dur))
        res["half_period"] = independent.half_period(tic, out, cand, vetting.other_signals(out, rec))
        res["difference_images"] = difference_images(rec, out, lc, v, cand)
        res["not_searched"] = independent.combine([r for r in res["depths"] if r["data"].endswith("other sectors")])
        write_json(cfg.PRODUCTS / str(tic) / f"independent_{rec['id']}.json", res)
        print(f"TIC {tic} {rec['id']}: P = {P:.5f} d", flush=True)
        for r in res["depths"]:
            print(f"    {r['data']:34s} {r['n_transits']:4d} transits {r['depth_ppm']:7.0f} +- {r['err_ppm']:4.0f} ppm "
                  f"({r['snr']:4.1f} sigma)  sectors {' '.join(map(str, r['sectors']))}"
                  + (f"  period shift {r['period_shift_sigma']:+.1f} sigma" if "period_shift_sigma" in r else ""))
        print("    last season predicted from earlier data:", res["last_season"])
        for r in res["half_period"]:
            print(f"    {r['data']}, {r['at']}: {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm ({r['n_transits']})")
        for r in res["difference_images"]:
            print("    difference images:", r)
        print("    other periods:", res["other_periods"], flush=True)
