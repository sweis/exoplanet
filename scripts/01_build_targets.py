#!/usr/bin/env python
"""Phase 1: build targets.csv.

Selection
  * host has exactly one TOI on ExoFOP, disposition CP/KP/PC (FP/FA/APC dropped)
  * host has <= 1 confirmed planet in the NASA Exoplanet Archive (pscomppars)
  * host has no un-promoted ExoFOP CTOI at a different period (someone already
    reported a second signal there)
  * Tmag < 12
  * >= 3 sectors of SPOC 2-min (120 s) or TESS-SPOC 200-s light curves at MAST
Ranking: number of usable sectors, then time baseline.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import catalogs, config as cfg  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=cfg.N_TARGETS)
    ap.add_argument("--prefilter", type=int, default=400,
                    help="number of top hosts (by ExoFOP 'Sectors' count) to verify at MAST")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("-o", default=str(cfg.ROOT / "targets.csv"))
    a = ap.parse_args()

    toi = catalogs.exofop_toi(a.refresh)
    ctoi = catalogs.exofop_ctoi(a.refresh)
    nea = catalogs.nea_planets(a.refresh)
    log = []

    toi["n_toi"] = toi.groupby("TIC ID")["TOI"].transform("count")
    log.append(f"ExoFOP TOIs: {len(toi)} rows, {toi['TIC ID'].nunique()} hosts")
    s = toi[toi["n_toi"] == 1].copy()
    log.append(f"hosts with exactly one TOI: {len(s)}")
    s = s[s["TFOPWG Disposition"].isin(cfg.GOOD_DISPOSITIONS)]
    log.append(f"  ... disposition in {cfg.GOOD_DISPOSITIONS}: {len(s)}")
    s = s[s["TESS Mag"] < cfg.TMAG_MAX]
    log.append(f"  ... Tmag < {cfg.TMAG_MAX}: {len(s)}")
    s = s[np.isfinite(s["Period (days)"]) & (s["Period (days)"] > 0)
          & np.isfinite(s["Epoch (BJD)"]) & np.isfinite(s["Duration (hours)"])]
    log.append(f"  ... with a usable period/epoch/duration (drops single-transit TOIs): {len(s)}")

    # NASA Exoplanet Archive: number of confirmed planets per TIC
    npl = nea.groupby("tic").agg(nea_n_planets=("pl_name", "count"),
                                 nea_sy_pnum=("sy_pnum", "max"),
                                 nea_names=("pl_name", lambda x: ";".join(x)))
    s = s.merge(npl, left_on="TIC ID", right_index=True, how="left")
    s["nea_n_planets"] = s["nea_n_planets"].fillna(0).astype(int)
    s["nea_sy_pnum"] = s["nea_sy_pnum"].fillna(0).astype(int)
    s = s[(s["nea_n_planets"] <= 1) & (s["nea_sy_pnum"] <= 1)]
    log.append(f"  ... <= 1 confirmed planet in NASA Exoplanet Archive: {len(s)}")

    # CTOIs at a different period that were never promoted
    c = ctoi[ctoi["Promoted to TOI"].isna()][["TIC ID", "CTOI", "Period (days)"]]
    c = c.merge(s[["TIC ID", "Period (days)"]], on="TIC ID", suffixes=("_ctoi", "_toi"))
    pc, pt = c["Period (days)_ctoi"], c["Period (days)_toi"]
    same = (np.abs(pc / pt - 1) < 0.02) | (np.abs(pc / pt - 2) < 0.04) | (np.abs(pc / pt - 0.5) < 0.01)
    extra = set(c.loc[~same.fillna(False), "TIC ID"])
    s = s[~s["TIC ID"].isin(extra)]
    log.append(f"  ... no independent un-promoted CTOI: {len(s)}")

    s["exofop_n_sectors"] = s["Sectors"].astype(str).str.split(",").str.len()
    s = s[s["exofop_n_sectors"] >= cfg.MIN_SECTORS]
    log.append(f"  ... ExoFOP lists >= {cfg.MIN_SECTORS} observed sectors: {len(s)}")

    # Verify real SPOC coverage at MAST for the best-observed hosts only
    pre = s.sort_values("exofop_n_sectors", ascending=False).head(a.prefilter)
    log.append(f"verifying SPOC 2-min / 200-s coverage at MAST for top {len(pre)} hosts")
    obs = catalogs.mast_spoc_sectors(pre["TIC ID"].tolist(), a.refresh)
    use = obs[((obs["provenance"] == "SPOC") & (obs["exptime"] == 120))
              | ((obs["provenance"] == "TESS-SPOC") & (obs["exptime"] == 200))]
    rows = []
    for tic, g in use.groupby("tic"):
        s120 = set(g.loc[g["exptime"] == 120, "sector"].astype(int))
        s200 = set(g.loc[g["exptime"] == 200, "sector"].astype(int)) - s120
        allsec = sorted(s120 | s200)
        rows.append(dict(tic=tic, n_sectors=len(allsec), n_sectors_120s=len(s120),
                         n_sectors_200s_only=len(s200),
                         baseline_days=round(float(g["t_max"].max() - g["t_min"].min()), 1),
                         sectors=" ".join(str(x) for x in allsec)))
    cov = pd.DataFrame(rows)
    s = pre.merge(cov, left_on="TIC ID", right_on="tic", how="inner")
    s = s[s["n_sectors"] >= cfg.MIN_SECTORS]
    log.append(f"  ... >= {cfg.MIN_SECTORS} sectors of SPOC 120-s or TESS-SPOC 200-s data: {len(s)}")

    s = s.sort_values(["n_sectors", "baseline_days", "TESS Mag"], ascending=[False, False, True])
    out = pd.DataFrame({
        "tic": s["TIC ID"].astype("int64"),
        "toi": s["TOI"],
        "planet_name": s["nea_names"].fillna(""),
        "disposition": s["TFOPWG Disposition"],
        "tmag": s["TESS Mag"].round(3),
        "period_d": s["Period (days)"],
        "epoch_bjd": s["Epoch (BJD)"],
        "epoch_btjd": s["Epoch (BJD)"] - 2457000.0,
        "duration_h": s["Duration (hours)"].round(4),
        "depth_ppm": s["Depth (ppm)"].round(1),
        "rp_rearth": s["Planet Radius (R_Earth)"].round(2),
        "st_rad": s["Stellar Radius (R_Sun)"],
        "st_mass": s["Stellar Mass (M_Sun)"],
        "st_teff": s["Stellar Eff Temp (K)"],
        "n_sectors": s["n_sectors"],
        "n_sectors_120s": s["n_sectors_120s"],
        "n_sectors_200s_only": s["n_sectors_200s_only"],
        "baseline_days": s["baseline_days"],
        "sectors": s["sectors"],
        "ra": s["RA"], "dec": s["Dec"],
        "toi_source": s["Source"],
        "toi_snr": s["Planet SNR"].round(1),
        "toi_comment": s["Comments"].fillna(""),
    })
    out.to_csv(cfg.CATALOGS / "targets_all_ranked.csv", index=False)
    out.head(a.n).to_csv(a.o, index=False)
    log.append(f"wrote top {min(a.n, len(out))} of {len(out)} eligible hosts to {a.o}")
    (cfg.ROOT / "results" / "phase1_selection_log.txt").write_text("\n".join(log) + "\n")
    print("\n".join(log))
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(out.head(a.n)[["tic", "toi", "planet_name", "disposition", "tmag", "period_d",
                              "duration_h", "depth_ppm", "n_sectors", "n_sectors_120s",
                              "baseline_days"]].to_string(index=False))


if __name__ == "__main__":
    main()
