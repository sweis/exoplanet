"""Target-pool selection shared by the target-list builders."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import catalogs, config as cfg


def single_toi_hosts(refresh: bool = False, log: list | None = None) -> pd.DataFrame:
    """ExoFOP hosts with exactly one TOI (CP/KP/PC), Tmag < limit, a usable
    ephemeris, at most one confirmed planet and no independent CTOI.
    Same cuts as scripts/01_build_targets.py, before any coverage check."""
    log = log if log is not None else []
    toi = catalogs.exofop_toi(refresh)
    ctoi = catalogs.exofop_ctoi(refresh)
    nea = catalogs.nea_planets(refresh)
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
    log.append(f"  ... with a usable period/epoch/duration: {len(s)}")
    npl = nea.groupby("tic").agg(nea_n_planets=("pl_name", "count"), nea_sy_pnum=("sy_pnum", "max"),
                                 nea_names=("pl_name", lambda x: ";".join(x)))
    s = s.merge(npl, left_on="TIC ID", right_index=True, how="left")
    s["nea_n_planets"] = s["nea_n_planets"].fillna(0).astype(int)
    s["nea_sy_pnum"] = s["nea_sy_pnum"].fillna(0).astype(int)
    s = s[(s["nea_n_planets"] <= 1) & (s["nea_sy_pnum"] <= 1)]
    log.append(f"  ... <= 1 confirmed planet in NASA Exoplanet Archive: {len(s)}")
    c = ctoi[ctoi["Promoted to TOI"].isna()][["TIC ID", "CTOI", "Period (days)"]]
    c = c.merge(s[["TIC ID", "Period (days)"]], on="TIC ID", suffixes=("_ctoi", "_toi"))
    pc, pt = c["Period (days)_ctoi"], c["Period (days)_toi"]
    same = (np.abs(pc / pt - 1) < 0.02) | (np.abs(pc / pt - 2) < 0.04) | (np.abs(pc / pt - 0.5) < 0.01)
    s = s[~s["TIC ID"].isin(set(c.loc[~same.fillna(False), "TIC ID"]))]
    log.append(f"  ... no independent un-promoted CTOI: {len(s)}")
    s["exofop_n_sectors"] = s["Sectors"].astype(str).str.split(",").str.len()
    return s


def coverage(tics, refresh: bool = False) -> pd.DataFrame:
    """Per-TIC count of SPOC 2-min sectors and TESS-SPOC FFI sectors by cadence."""
    obs = catalogs.mast_spoc_sectors(list(tics), refresh)
    rows = []
    for tic, g in obs.groupby("tic"):
        spoc = g[(g["provenance"] == "SPOC") & (g["exptime"] == 120)]
        ffi = catalogs.single_sector(g[g["provenance"] == "TESS-SPOC"])
        f = {int(e): set(ffi.loc[ffi["exptime"].round() == e, "sector"].astype(int)) for e in (1800, 600, 200)}
        allffi = sorted(f[1800] | f[600] | f[200])
        rows.append(dict(tic=int(tic), n_120s=spoc["sector"].nunique(), n_ffi=len(allffi),
                         n_ffi_1800s=len(f[1800]), n_ffi_600s=len(f[600]), n_ffi_200s=len(f[200]),
                         ffi_baseline_days=round(float(ffi["t_max"].max() - ffi["t_min"].min()), 1) if len(ffi) else 0.0,
                         ffi_sectors=" ".join(str(x) for x in allffi)))
    return pd.DataFrame(rows)
