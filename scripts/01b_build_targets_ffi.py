#!/usr/bin/env python
"""Second target list: single-TOI hosts that have NOT been heavily searched.

Same host cuts as scripts/01_build_targets.py (exactly one TOI with
disposition CP/KP/PC, Tmag < 12, usable ephemeris, <= 1 confirmed planet, no
independent CTOI), but selected for little attention instead of most data:

  * at most MAX_2MIN sectors of SPOC 2-min data (so the star has barely or
    never been through the SPOC 2-min transit search or the 2-min-based
    community searches), and
  * >= 3 sectors of TESS-SPOC 200-s FFI light curves (HLSP).

Ranked by fewest 2-min sectors, then most TESS-SPOC FFI sectors (any cadence),
then longest baseline. Writes targets_ffi.csv.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, selection  # noqa: E402

MAX_2MIN = 2
MIN_200S = 3

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=cfg.N_TARGETS)
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("-o", default=str(cfg.ROOT / "targets_ffi.csv"))
    a = ap.parse_args()
    log = []
    s = selection.single_toi_hosts(a.refresh, log)
    s = s[s["exofop_n_sectors"] >= cfg.MIN_SECTORS]
    log.append(f"  ... ExoFOP lists >= {cfg.MIN_SECTORS} observed sectors: {len(s)}")
    cov = selection.coverage(s["TIC ID"].tolist(), a.refresh)
    s = s.merge(cov, left_on="TIC ID", right_on="tic", how="inner")
    log.append(f"  ... with SPOC or TESS-SPOC light curves at MAST: {len(s)}")
    s = s[s["n_120s"] <= MAX_2MIN]
    log.append(f"  ... <= {MAX_2MIN} sectors of SPOC 2-min data: {len(s)} ({int((s['n_120s'] == 0).sum())} with none)")
    s = s[s["n_ffi_200s"] >= MIN_200S]
    log.append(f"  ... >= {MIN_200S} sectors of TESS-SPOC 200-s FFI light curves: {len(s)}")
    s = s.sort_values(["n_120s", "n_ffi", "ffi_baseline_days", "TESS Mag"], ascending=[True, False, False, True])
    out = pd.DataFrame({
        "tic": s["TIC ID"].astype("int64"), "toi": s["TOI"], "planet_name": s["nea_names"].fillna(""),
        "disposition": s["TFOPWG Disposition"], "tmag": s["TESS Mag"].round(3),
        "period_d": s["Period (days)"], "epoch_bjd": s["Epoch (BJD)"], "epoch_btjd": s["Epoch (BJD)"] - 2457000.0,
        "duration_h": s["Duration (hours)"].round(4), "depth_ppm": s["Depth (ppm)"].round(1),
        "rp_rearth": s["Planet Radius (R_Earth)"].round(2), "st_rad": s["Stellar Radius (R_Sun)"],
        "st_mass": s["Stellar Mass (M_Sun)"], "st_teff": s["Stellar Eff Temp (K)"],
        "n_sectors": s["n_ffi"].astype(int), "n_sectors_120s": s["n_120s"].astype(int),
        "n_ffi_1800s": s["n_ffi_1800s"].astype(int), "n_ffi_600s": s["n_ffi_600s"].astype(int),
        "n_ffi_200s": s["n_ffi_200s"].astype(int), "baseline_days": s["ffi_baseline_days"],
        "sectors": s["ffi_sectors"], "ra": s["RA"], "dec": s["Dec"], "toi_source": s["Source"],
        "toi_snr": s["Planet SNR"].round(1), "toi_comment": s["Comments"].fillna(""),
        "lc_source": "TESS-SPOC",
    })
    out.to_csv(cfg.CATALOGS / "targets_ffi_all_ranked.csv", index=False)
    out.head(a.n).to_csv(a.o, index=False)
    log.append(f"wrote top {min(a.n, len(out))} of {len(out)} eligible hosts to {a.o}")
    (cfg.ROOT / "results" / "phase1b_selection_log.txt").write_text("\n".join(log) + "\n")
    print("\n".join(log))
