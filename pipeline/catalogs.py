"""Catalog access with on-disk caching.

Everything here writes to data/catalogs/ and re-reads from there on later
calls, so a rerun makes no network requests unless refresh=True.
"""
from __future__ import annotations

import io
import time
import warnings

import numpy as np
import pandas as pd
import requests

from . import config as cfg

EXOFOP_TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"
EXOFOP_CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv"
UA = {"User-Agent": "tess-residual-search/0.1 (python-requests)"}


def _fetch_csv(url: str, path, refresh: bool = False) -> pd.DataFrame:
    if refresh or not path.exists():
        r = requests.get(url, headers=UA, timeout=180)
        r.raise_for_status()
        path.write_bytes(r.content)
    return pd.read_csv(path, low_memory=False)


def exofop_toi(refresh: bool = False) -> pd.DataFrame:
    return _fetch_csv(EXOFOP_TOI_URL, cfg.CATALOGS / "exofop_toi.csv", refresh)


def exofop_ctoi(refresh: bool = False) -> pd.DataFrame:
    return _fetch_csv(EXOFOP_CTOI_URL, cfg.CATALOGS / "exofop_ctoi.csv", refresh)


def nea_planets(refresh: bool = False) -> pd.DataFrame:
    """Confirmed planets (pscomppars) that carry a TIC ID."""
    path = cfg.CATALOGS / "nea_pscomppars.csv"
    if refresh or not path.exists():
        from astroquery.ipac.nexsci.nasa_exoplanet_archive import NasaExoplanetArchive

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tab = NasaExoplanetArchive.query_criteria(
                table="pscomppars",
                select=(
                    "pl_name,hostname,tic_id,sy_pnum,sy_snum,pl_orbper,pl_tranmid,"
                    "pl_trandur,pl_trandep,pl_rade,tran_flag,discoverymethod,"
                    "disc_facility,sy_tmag,st_rad,st_mass,st_teff"
                ),
                where="tic_id is not null",
            )
        df = tab.to_pandas()
        df = df.drop(columns=[c for c in df.columns if c == "sky_coord"], errors="ignore")
        df.to_csv(path, index=False)
    df = pd.read_csv(path)
    df["tic"] = df["tic_id"].astype(str).str.replace("TIC ", "", regex=False).astype("int64")
    return df


def mast_spoc_sectors(tics: list[int], refresh: bool = False) -> pd.DataFrame:
    """One row per (TIC, sector, product) for SPOC 2-min/20-s light curves and
    TESS-SPOC FFI (HLSP) light curves.

    Uses batched CAOM metadata queries (cfg.MAST_BATCH names per request, with
    a pause between requests) rather than one request per star.
    """
    from astroquery.mast import Observations

    path = cfg.CATALOGS / "mast_spoc_obs.csv"
    cols = ["tic", "sector", "exptime", "provenance", "t_min", "t_max", "obs_id"]
    have = pd.read_csv(path) if path.exists() and not refresh else pd.DataFrame(columns=cols)
    done_path = cfg.CATALOGS / "mast_spoc_obs_queried.txt"
    done = set()
    if done_path.exists() and not refresh:
        done = {int(x) for x in done_path.read_text().split()}
    todo = [int(t) for t in tics if int(t) not in done]

    for i in range(0, len(todo), cfg.MAST_BATCH):
        chunk = todo[i : i + cfg.MAST_BATCH]
        names = [str(t) for t in chunk]
        rows = []
        for coll, prov in (("TESS", "SPOC"), ("HLSP", "TESS-SPOC")):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tab = Observations.query_criteria(
                    obs_collection=coll,
                    provenance_name=prov,
                    dataproduct_type="timeseries",
                    target_name=names,
                )
            time.sleep(cfg.MAST_SLEEP_S)
            if len(tab) == 0:
                continue
            d = tab[
                ["target_name", "sequence_number", "t_exptime", "provenance_name", "t_min", "t_max", "obs_id"]
            ].to_pandas()
            d.columns = cols
            if prov == "SPOC":
                # keep single-sector light-curve observations only; the same
                # query also returns multi-sector DV time series (sXXXX-sYYYY)
                d = d[d["obs_id"].str.contains(r"-s\d{4}-\d{16}-\d{4}-(?:s|a_fast)$", regex=True)]
            rows.append(d)
        if rows:
            new = pd.concat(rows, ignore_index=True)
            new["tic"] = new["tic"].astype("int64")
            have = pd.concat([have, new], ignore_index=True)
        have.to_csv(path, index=False)
        done |= set(chunk)
        done_path.write_text("\n".join(str(x) for x in sorted(done)))
        print(f"  MAST metadata: {min(i + cfg.MAST_BATCH, len(todo))}/{len(todo)} targets queried")
    have["tic"] = have["tic"].astype("int64")
    return have[have["tic"].isin([int(t) for t in tics])].reset_index(drop=True)


MULTISECTOR = r"-s\d{4}-s\d{4}[-_]"      # obs_id of a multi-sector Data Validation product, not a light curve


def single_sector(obs: pd.DataFrame) -> pd.DataFrame:
    """Drop multi-sector Data Validation products from a MAST listing. The
    TESS-SPOC (HLSP) query returns them next to the light curves, labelled
    with the last sector of the run."""
    return obs[~obs["obs_id"].astype(str).str.contains(MULTISECTOR, regex=True)]


def tess_spoc_dv_runs(tic: int) -> list[str]:
    """Sector ranges (e.g. 's0056-s0069') of the TESS-SPOC full-frame Data
    Validation products MAST lists for this star: multi-sector transit
    searches of the FFI light curves that produced a threshold-crossing event."""
    import re

    obs = mast_spoc_sectors([tic])
    obs = obs[(obs["tic"] == int(tic)) & (obs["provenance"] == "TESS-SPOC")]
    runs = [re.search(r"-(s\d{4}-s\d{4})[-_]", str(o)) for o in obs["obs_id"]]
    return sorted({m.group(1) for m in runs if m})


def tic_params(tic: int, refresh: bool = False) -> dict:
    """TIC-8 stellar parameters for one star (cached as JSON)."""
    import json

    path = cfg.CATALOGS / "tic" / f"{tic}.json"
    path.parent.mkdir(exist_ok=True)
    if path.exists() and not refresh:
        return json.loads(path.read_text())
    from astroquery.mast import Catalogs

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tab = Catalogs.query_criteria(catalog="TIC", ID=int(tic))
    time.sleep(cfg.MAST_SLEEP_S)
    keys = ["ID", "ra", "dec", "Tmag", "Teff", "logg", "rad", "mass", "rho", "lumclass",
            "contratio", "d", "GAIA", "plx", "Vmag", "e_rad", "e_mass", "e_rho"]
    out = {}
    if len(tab):
        row = tab[0]
        for k in keys:
            v = row[k]
            try:
                v = float(v)
                if not np.isfinite(v):
                    v = None
            except (TypeError, ValueError):
                v = None if np.ma.is_masked(v) else str(v)
            out[k] = v
    path.write_text(json.dumps(out, indent=1))
    return out
