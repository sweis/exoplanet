#!/usr/bin/env python
"""Has SPOC's own multi-sector transit search already flagged a signal?

For each signal that survived the automated vetting (or for --tics), download
the SPOC multi-sector Data Validation xml (cached in data/dv/<TIC>/), list the
threshold-crossing events and say whether one matches the signal's period.
Also lists the TESS-SPOC full-frame Data Validation products MAST has for the
star (multi-sector searches of the FFI light curves; their threshold-crossing
events are not parsed).
Writes results/spoc_tce_crossmatch.json (results/spoc_tce_crossmatch_<list>.json for other target lists).
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, crossmatch  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tics", type=int, nargs="*")
    ap.add_argument("--targets", default=str(cfg.ROOT / "targets.csv"))
    a = ap.parse_args()
    tag = cfg.list_tag(a.targets)
    s = pd.read_csv(cfg.RESULTS / f"signals{tag}.csv")
    s = s[s.tic.isin(a.tics)] if a.tics else s[s.disposition.str.startswith("survives")]
    out = {}
    for _, r in s.iterrows():
        m = crossmatch.match_spoc_tce(int(r.tic), float(r.period_d))     # period is NaN for a single dip
        out[f"{int(r.tic)}/{r.label}"] = m
        if not m["checked"]:
            print(f"TIC {int(r.tic)} {r.label}: not checked ({m['error']})")
            continue
        ffi = m.get("ffi_dv_runs")
        print(f"TIC {int(r.tic)}: TESS-SPOC full-frame Data Validation products at MAST: "
              + ("listing not available" if ffi is None else (", ".join(ffi) if ffi else "none")))
        if r.kind != "periodic":
            print(f"TIC {int(r.tic)} {r.label} (single dip): {m['n_tces']} TCEs in {m['n_runs']} multi-sector SPOC runs")
            continue
        print(f"TIC {int(r.tic)} P={r.period_d:.4f} d ({r.disposition}): {m['n_tces']} TCEs in {m['n_runs']} multi-sector "
              f"SPOC runs; {len(m['matches'])} match this period")
        for t in m["matches"]:
            off = (f", DV centroid offset {t['dv_centroid_offset_arcsec']:.0f}+-{t['dv_centroid_offset_err']:.0f} arcsec"
                   if "dv_centroid_offset_arcsec" in t else "")
            print(f"     {t['run']} TCE {t['tce']}: P={t['period']:.4f} d, {t['depth_ppm']:.0f} ppm, MES {t['mes']:.1f}, "
                  f"{t['n_transits']} transits{off}")
    (cfg.RESULTS / f"spoc_tce_crossmatch{tag}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
