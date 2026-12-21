#!/usr/bin/env python
"""Redo only the TRICERATOPS step for candidates where it ended in an error.

TRICERATOPS fetches a TIC cone and one TESScut cutout per sector from MAST; if
any of these requests drops, the package fails with an IndexError. This script
repeats the step (all sectors first, then fewer sectors) without redoing the
light-curve tests or the difference images, updates candidate.json and the
disposition, and then `scripts/04_vet.py --targets ...` (no --force) rebuilds
the signal table from the stored records.

  python -W ignore scripts/04c_retry_fpp.py --targets targets_ffi2.csv
"""
import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, fpp, lcio, vet, vetting  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", default=str(cfg.ROOT / "targets.csv"))
    ap.add_argument("--tics", type=int, nargs="*")
    ap.add_argument("--tries", type=int, default=3)
    a = ap.parse_args()
    T = pd.read_csv(a.targets)
    for tic in a.tics or list(T.tic):
        for cj in sorted((cfg.RESULTS / str(tic)).glob("periodic_*/candidate.json")):
            rec = json.loads(cj.read_text())
            if rec["tests"].get("triceratops", {}).get("status") != "error":
                continue
            out = json.loads((cfg.PRODUCTS / str(tic) / "search.json").read_text())
            sig = next(s for s in out["signals"] if s.get("detected") and
                       f"periodic_it{s['iteration']}_{s.get('regime', 'all')}_P{s['period']:.3f}d" == rec["label"])

            def others(prior):
                return [dict(period=s["period"], t0=s["t0"], duration_d=s["duration_d"]) for s in out["signals"]
                        if s is not sig and s["detected"] and s["period"] and abs(s["period"] / sig["period"] - 1) > 0.01
                        and ((s["iteration"] < sig["iteration"]) == prior)]

            P, t0, dur = rec["period"], rec["t0"], rec["duration_h"] / 24.0
            cand = dict(period=P, t0=t0, duration_d=dur)
            lc = lcio.load_stitched(int(tic), verbose=False)
            v = vet.vet_lightcurve(lc, out["masks"], cand, others(True), others(False))
            ev = vet.transit_events(v, P, t0, dur)
            secs = vetting._sectors_with_transits(ev, vetting.MAX_TPF_SECTORS)[:vetting.TRICERATOPS_SECTORS]
            # all sectors first; then leave one out (a single sector's cutout is the usual culprit); then one at a time
            subsets = [secs] * a.tries + [[s for s in secs if s != x] for x in reversed(secs) if len(secs) > 2] \
                + [[s] for s in secs]
            r = None
            for sub in subsets:
                print(f"TIC {tic} {rec['label']}: TRICERATOPS with sectors {sub}", flush=True)
                r = fpp.run(int(tic), sub, v, P, t0, dur, rec["depth_ppm"] * 1e-6)
                if r.get("status") == "done":
                    break
                print("    ", r.get("note"), flush=True)
                time.sleep(30)
            if r.get("status") == "done":
                r["status"] = ("fail" if r["nfpp"] > 0.1 or r["fpp"] > 0.5 else
                               ("pass" if r["fpp"] < 0.015 and r["nfpp"] < 1e-3 else "warn"))
                if len(r["sectors"]) < len(secs):
                    r["note"] += f" [apertures of sectors {r['sectors']} only: the cutouts of the others could not be fetched]"
            rec["tests"]["triceratops"] = r
            rec["status"] = vetting._status_list(rec["tests"])
            rec["disposition"], rec["disposition_reasons"] = vetting._overall(rec["tests"])
            vetting._dump(cj, rec)
            print(f"    -> {r.get('status')}: {r.get('note')}\n    disposition: {rec['disposition']} {rec['disposition_reasons']}",
                  flush=True)
