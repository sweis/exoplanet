"""Target selection: hosts of a single TOI, ranked by the available light curves."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import catalogs, config as cfg

MAX_2MIN_SECTORS = 2        # "ffi" sample: at most this many sectors of 2-min data
MIN_200S_SECTORS = 3        # "ffi" sample: stars with at least this many 200-s sectors are ranked first


def single_toi_hosts(refresh: bool = False, log: list | None = None) -> pd.DataFrame:
    """ExoFOP hosts with one TOI of disposition CP, KP or PC, Tmag < TMAG_MAX, a complete
    ephemeris, at most one confirmed planet, and no CTOI at another period."""
    log = log if log is not None else []
    toi, ctoi, nea = catalogs.exofop_toi(refresh), catalogs.exofop_ctoi(refresh), catalogs.nea_planets(refresh)
    toi["n_toi"] = toi.groupby("TIC ID")["TOI"].transform("count")
    log.append(f"TOIs: {len(toi)} on {toi['TIC ID'].nunique()} stars")
    s = toi[toi["n_toi"] == 1].copy()
    log.append(f"stars with one TOI: {len(s)}")
    s = s[s["TFOPWG Disposition"].isin(cfg.GOOD_DISPOSITIONS)]
    log.append(f"  disposition {', '.join(cfg.GOOD_DISPOSITIONS)}: {len(s)}")
    s = s[s["TESS Mag"] < cfg.TMAG_MAX]
    log.append(f"  Tmag < {cfg.TMAG_MAX:g}: {len(s)}")
    s = s[np.isfinite(s["Period (days)"]) & (s["Period (days)"] > 0)
          & np.isfinite(s["Epoch (BJD)"]) & np.isfinite(s["Duration (hours)"])]
    log.append(f"  with period, epoch and duration: {len(s)}")
    npl = nea.groupby("tic").agg(nea_n_planets=("pl_name", "count"), nea_sy_pnum=("sy_pnum", "max"),
                                 nea_names=("pl_name", lambda x: ";".join(x)))
    s = s.merge(npl, left_on="TIC ID", right_index=True, how="left")
    s = s[(s["nea_n_planets"].fillna(0) <= 1) & (s["nea_sy_pnum"].fillna(0) <= 1)]
    log.append(f"  at most one confirmed planet: {len(s)}")
    c = ctoi[ctoi["Promoted to TOI"].isna()][["TIC ID", "CTOI", "Period (days)"]]
    c = c.merge(s[["TIC ID", "Period (days)"]], on="TIC ID", suffixes=("_ctoi", "_toi"))
    r = c["Period (days)_ctoi"] / c["Period (days)_toi"]
    same = (np.abs(r - 1) < 0.02) | (np.abs(r - 2) < 0.04) | (np.abs(r - 0.5) < 0.01)
    s = s[~s["TIC ID"].isin(set(c.loc[~same.fillna(False), "TIC ID"]))]
    log.append(f"  no CTOI at another period: {len(s)}")
    s["exofop_n_sectors"] = s["Sectors"].astype(str).str.split(",").str.len()
    s = s[s["exofop_n_sectors"] >= cfg.MIN_SECTORS]
    log.append(f"  observed in at least {cfg.MIN_SECTORS} sectors: {len(s)}")
    return s


def coverage(tics, refresh: bool = False) -> pd.DataFrame:
    """Sectors with SPOC 2-min and TESS-SPOC full-frame-image light curves of each star."""
    obs = catalogs.mast_spoc_sectors(list(tics), refresh)
    rows = []
    for tic, g in obs.groupby("tic"):
        two = g[(g["provenance"] == "SPOC") & (g["exptime"] == 120)]
        ffi = catalogs.single_sector(g[g["provenance"] == "TESS-SPOC"])
        s120 = set(two["sector"].astype(int))
        f200 = ffi[ffi["exptime"].round() == 200]
        s200 = set(f200["sector"].astype(int))
        sffi = set(ffi["sector"].astype(int))

        def span(*parts):
            p = pd.concat(parts)
            return round(float(p["t_max"].max() - p["t_min"].min()), 1) if len(p) else 0.0

        rows.append(dict(tic=int(tic), sectors_2min=s120, sectors_200s=s200, sectors_ffi=sffi,
                         n_2min=len(s120), n_200s=len(s200), n_ffi=len(sffi), n_short=len(s120 | s200),
                         baseline_short=span(two, f200), baseline_ffi=span(ffi)))
    return pd.DataFrame(rows)


def select(sample: str, n: int, refresh: bool = False, prefilter: int = 400) -> tuple[pd.DataFrame, list[str]]:
    """Target list of one sample, and the number of stars left after each cut.

    2min: at least MIN_SECTORS sectors of SPOC 2-min or TESS-SPOC 200-s light curves,
          ranked by number of sectors, baseline and brightness.
    ffi:  at most MAX_2MIN_SECTORS sectors of 2-min data and at least MIN_SECTORS sectors
          of TESS-SPOC light curves; stars with MIN_200S_SECTORS sectors at 200 s first,
          then ranked by fewest 2-min sectors, number of sectors, baseline and brightness.
    """
    log: list[str] = []
    s = single_toi_hosts(refresh, log)
    if sample == "2min":        # query MAST only for the stars observed most often
        s = s.sort_values("exofop_n_sectors", ascending=False).head(prefilter)
        log.append(f"  MAST coverage checked for the {len(s)} stars with most sectors")
    s = s.merge(coverage(s["TIC ID"].tolist(), refresh), left_on="TIC ID", right_on="tic", how="inner")
    if sample == "2min":
        s = s[s["n_short"] >= cfg.MIN_SECTORS]
        log.append(f"  at least {cfg.MIN_SECTORS} sectors of 2-min or 200-s light curves: {len(s)}")
        s = s.sort_values(["n_short", "baseline_short", "TESS Mag"], ascending=[False, False, True])
        source, secs, base = "SPOC", s["sectors_2min"], s["baseline_short"]
    elif sample == "ffi":
        s = s[s["n_2min"] <= MAX_2MIN_SECTORS]
        log.append(f"  at most {MAX_2MIN_SECTORS} sectors of 2-min data: {len(s)}")
        s = s[s["n_ffi"] >= cfg.MIN_SECTORS]
        log.append(f"  at least {cfg.MIN_SECTORS} sectors of TESS-SPOC light curves: {len(s)}")
        s["rank_200s"] = (s["n_200s"] < MIN_200S_SECTORS).astype(int)
        s = s.sort_values(["rank_200s", "n_2min", "n_ffi", "baseline_ffi", "TESS Mag"],
                          ascending=[True, True, False, False, True])
        source, secs, base = "TESS-SPOC", s["sectors_ffi"], s["baseline_ffi"]
    else:
        raise ValueError("sample must be '2min' or 'ffi'")
    out = pd.DataFrame(dict(
        tic=s["TIC ID"].astype("int64"), toi=s["TOI"], disposition=s["TFOPWG Disposition"],
        planet_name=s["nea_names"].fillna(""), tmag=s["TESS Mag"].round(3), ra=s["RA"], dec=s["Dec"],
        period_d=s["Period (days)"], epoch_btjd=(s["Epoch (BJD)"] - 2457000.0).round(6),
        duration_h=s["Duration (hours)"].round(4), depth_ppm=s["Depth (ppm)"].round(1),
        sample=sample, lc_source=source, n_sectors=[len(x) for x in secs], baseline_d=base,
        sectors=[" ".join(str(q) for q in sorted(x)) for x in secs]))
    log.append(f"  selected: {min(n, len(out))}")
    return out.head(n).reset_index(drop=True), log
