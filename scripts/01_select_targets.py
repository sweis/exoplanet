#!/usr/bin/env python
"""Select single-TOI hosts and write a target list.

    python scripts/01_select_targets.py --sample 2min -n 25  -o targets_2min.csv
    python scripts/01_select_targets.py --sample ffi  -n 100 -o targets_ffi.csv

Any CSV with the columns tic, toi, period_d, epoch_btjd, duration_h, depth_ppm and
lc_source (SPOC or TESS-SPOC) can be used as a target list instead.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, selection  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sample", choices=("2min", "ffi"), default="2min")
    ap.add_argument("-n", type=int, default=cfg.N_TARGETS, help="number of stars")
    ap.add_argument("-o", type=Path, required=True, help="output CSV file")
    ap.add_argument("--exclude", type=Path, nargs="*", default=[], help="target lists whose stars are left out")
    ap.add_argument("--refresh", action="store_true", help="download the ExoFOP and archive tables again")
    a = ap.parse_args()
    out, log = selection.select(a.sample, 10 ** 9, a.refresh)
    for f in a.exclude:
        out = out[~out["tic"].isin(pd.read_csv(f)["tic"])]
        log[-1] = f"  not in {f.name}: {len(out)}"
    out.head(a.n).to_csv(a.o, index=False)
    print("\n".join(log))
    print(f"{min(a.n, len(out))} of {len(out)} stars written to {a.o}")
