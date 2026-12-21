#!/usr/bin/env python
"""Run the standard periodic vetting (pipeline/vetting.py) on a period that did
not come from the TLS search, e.g. the period of a duo-transit candidate found
with scripts/11_duo_period.py. The tests use the TESS-SPOC light curve only,
so events seen only in cutout or QLP data are not part of them.

  python -W ignore scripts/11b_vet_manual_period.py --tic 269130683 --targets targets_ffi2.csv \\
      --period 81.4637 --t0 1728.1280 --duration-h 4.76 --depth-ppm 3490

Writes results/<TIC>/periodic_manual_P<period>d/ like any vetted signal. The
record is not in results/signals*.csv (it is not a search detection).
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, lcio, vetting  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tic", type=int, required=True)
ap.add_argument("--targets", required=True)
ap.add_argument("--period", type=float, required=True)
ap.add_argument("--t0", type=float, required=True)
ap.add_argument("--duration-h", type=float, required=True)
ap.add_argument("--depth-ppm", type=float, required=True)
a = ap.parse_args()
row = pd.read_csv(a.targets).set_index("tic").loc[a.tic]
out = json.loads((cfg.PRODUCTS / str(a.tic) / "search.json").read_text())
# iteration 0: no other search signal is treated as found before this one, so none of them masks its transits
sig = dict(period=a.period, t0=a.t0, duration_d=a.duration_h / 24.0, depth_ppm=a.depth_ppm, sde=float("nan"),
           snr=float("nan"), iteration=0, regime="manual", n_good_transits=None, detected=True, above_threshold=True)
label = f"periodic_manual_P{a.period:.3f}d"
rec = vetting.vet_periodic(a.tic, row, out, sig, label, lc=lcio.load_stitched(a.tic, verbose=False))
# the inverted-light-curve control compares TLS statistics; it does not apply to a period derived from single events
p = cfg.RESULTS / str(a.tic) / label / "candidate.json"
rec = json.loads(p.read_text())
rec["tests"]["inverted_control"] = dict(status="n/a", note="not applicable: the period comes from single events, not from a TLS peak")
rec["manual_period"] = True
p.write_text(json.dumps(rec, indent=1))
print(rec["disposition"], rec.get("disposition_reasons"))
for k, v in rec["tests"].items():
    print(f"  {k}: {v.get('status')} - {str(v.get('note'))[:400]}")
