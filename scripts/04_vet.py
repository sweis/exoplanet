#!/usr/bin/env python
"""Vet all threshold-crossing events of the searched targets.

    python scripts/04_vet.py                    # targets.csv
    python scripts/04_vet.py --tics 229155120 --force
    python scripts/04_vet.py --no-pixels        # light-curve tests only

A period other than that of the TLS peak, or one derived from single-transit events
(scripts/duotransit_period.py), is vetted with

    python scripts/04_vet.py --tics 395745531 --tce 2 --period 51.4187 --t0 1633.22 --duration 4.3
    python scripts/04_vet.py --tics 269130683 --tce 1+2 --period 81.4637 --t0 1728.128 --duration 4.76

Reports are written to data/vetting/<TIC>/tce_<NN>.json. Existing reports are kept unless
--force is given or their TRICERATOPS run failed.
"""
import argparse
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, lightcurves, vetting  # noqa: E402
from pipeline.utils import read_json  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--targets", type=Path, default=cfg.TARGETS)
    ap.add_argument("--tics", type=int, nargs="*")
    ap.add_argument("--no-pixels", action="store_true", help="skip the pixel-level tests and TRICERATOPS")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--tce", help="with --period: number of the TCE, or 1+2 for two single-transit events")
    ap.add_argument("--period", type=float, help="days")
    ap.add_argument("--t0", type=float, help="BTJD")
    ap.add_argument("--duration", type=float, help="hours")
    a = ap.parse_args()
    for tic in a.tics or pd.read_csv(a.targets)["tic"]:
        path = cfg.PRODUCTS / str(tic) / "search.json"
        if not path.exists():
            print(f"TIC {tic}: not searched yet", flush=True)
            continue
        out = read_json(path)
        if a.period:
            tls = [t["signal"] for t in vetting.list_tces(int(tic), out) if str(t["tce"]) == a.tce and t["kind"] == "periodic"]
            sig = dict(tls[0], period_tls=tls[0]["period"]) if tls else dict(sde=np.nan, snr=np.nan, iteration=0, period_tls=None)
            sig.update(period=a.period, t0=a.t0, duration_d=a.duration / 24)
            tces = [dict(kind="periodic", signal=sig, tce=a.tce)]
        else:
            tces = vetting.list_tces(int(tic), out)
        print(f"TIC {tic} (TOI-{out['toi']}): {len(tces)} TCEs", flush=True)
        lc = None
        for t in tces:
            name = vetting.tce_name(t["tce"])
            if t.get("vetted") is False or (vetting.is_complete(tic, name) and not (a.force or a.period)):
                continue
            lc = lc or lightcurves.load_stitched(int(tic), verbose=False)
            vet = vetting.vet_periodic if t["kind"] == "periodic" else vetting.vet_single
            try:
                r = vet(int(tic), out, t["signal"], name, lc=lc, pixels=not a.no_pixels)
            except Exception:  # noqa: BLE001
                print(f"    {name}: vetting failed\n{traceback.format_exc()}", flush=True)
                continue
            what = f"P = {r['period']:.4f} d" if r["period"] else f"single event at BTJD {r['t0']:.2f}"
            bad = [k for k, v in r["tests"].items() if v["status"] == "fail"]
            print(f"    {name}: {what}, {r['disposition']}" + (f", failed: {', '.join(bad)}" if bad else ""), flush=True)


if __name__ == "__main__":
    main()
