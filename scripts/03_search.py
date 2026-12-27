#!/usr/bin/env python
"""Search the targets for additional transit signals.

    python scripts/03_search.py                          # targets.csv
    python scripts/03_search.py --targets my_targets.csv
    python scripts/03_search.py --tics 229155120 --force

Results are stored in data/products/<TIC>/; finished targets are skipped unless --force.
"""
import argparse
import sys
import traceback
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, runner  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--targets", type=Path, default=cfg.TARGETS)
    ap.add_argument("--tics", type=int, nargs="*")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    T = pd.read_csv(a.targets).set_index("tic")
    tics = a.tics or list(T.index)
    for i, tic in enumerate(tics, 1):
        print(f"[{i}/{len(tics)}] TIC {tic} (TOI-{T.loc[tic].toi})", flush=True)
        try:
            out = runner.process_target(int(tic), T.loc[tic], force=a.force)
        except Exception:  # noqa: BLE001
            print(f"    failed\n{traceback.format_exc()}", flush=True)
            continue
        n = sum(s["above_threshold"] for s in out["signals"])
        m = sum(e["sign"] < 0 and e["snr"] >= cfg.SINGLE_SNR_MIN for e in out["singles"])
        print(f"    {n} periodic signals and {m} single-transit events above threshold", flush=True)
