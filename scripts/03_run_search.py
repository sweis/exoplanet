#!/usr/bin/env python
"""Phase 3a: run the residual search on every target in a target list.

Targets are processed one at a time (downloads are sequential and cached);
finished targets are skipped unless --force.
"""
import argparse
import sys
import time
import traceback
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, runner  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", default=str(cfg.ROOT / "targets.csv"))
    ap.add_argument("--tics", type=int, nargs="*")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    T = pd.read_csv(a.targets).set_index("tic")
    tics = a.tics or list(T.index)
    for i, tic in enumerate(tics, 1):
        t0 = time.time()
        print(f"[{i}/{len(tics)}] TIC {tic} (TOI {T.loc[tic].toi})", flush=True)
        try:
            out = runner.process_target(int(tic), T.loc[tic], force=a.force)
            n = sum(1 for s in out["signals"] if s["above_threshold"])
            ns = sum(1 for e in out["singles"] if e["sign"] < 0 and e["snr"] >= 7)
            print(f"    -> {n} periodic signal(s) above threshold, {ns} single dips SNR>=7 "
                  f"[{time.time() - t0:.0f}s]", flush=True)
        except Exception:  # noqa: BLE001
            print(f"    FAILED TIC {tic}\n{traceback.format_exc()}", flush=True)
