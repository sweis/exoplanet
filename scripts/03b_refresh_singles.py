#!/usr/bin/env python
"""Redo the single-dip search of targets that already have a finished search,
without rerunning TLS.

Why this exists: the first 2-min run searched for single dips only in data
left unmasked by the periodic search, so the dips that TLS had reported as
one- or two-event "periodic" peaks (which can never pass the >= 3 transit
cut) were hidden from the single-event search and never vetted. The runner
now keeps those cadences (pipeline/runner.py: single_search_mask); this script
applies the same rule to existing data/products/<TIC>/search.json files.

  python scripts/03b_refresh_singles.py                       # targets.csv
  python scripts/03b_refresh_singles.py --targets targets_ffi.csv
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, runner, search  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", default=str(cfg.ROOT / "targets.csv"))
    a = ap.parse_args()
    for tic in pd.read_csv(a.targets).tic:
        sp = cfg.PRODUCTS / str(tic) / "search.json"
        fp = cfg.PRODUCTS / str(tic) / "flat_binned.npz"
        if not (sp.exists() and fp.exists()):
            print(f"TIC {tic}: no finished search", flush=True)
            continue
        out = json.loads(sp.read_text())
        with np.load(fp) as z:
            tb, fb, sb = z["tb"], z["fb"].astype(float), z["sb"]
            cb = z["cb"].astype(float) if "cb" in z.files else None
        k = runner.single_search_mask(tb, out["signals"])
        new = search.single_event_search(tb[k], fb[k], sb[k], cb=None if cb is None else cb[k])
        old = out["singles"]
        n_old = sum(e["sign"] < 0 and e["snr"] >= 7 for e in old)
        n_new = sum(e["sign"] < 0 and e["snr"] >= 7 for e in new)
        out["singles"] = new
        out["singles_rule"] = "all data except transits of periodic detections with >= 3 events"
        sp.write_text(json.dumps(out, indent=1))
        print(f"TIC {tic}: dips with S/N >= 7: {n_old} -> {n_new}", flush=True)


if __name__ == "__main__":
    main()
