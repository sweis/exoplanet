"""Light-curve download (cached), quality masking and stitching."""
from __future__ import annotations

import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from . import catalogs, config as cfg

MAST_DL = "https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/{name}"
UA = {"User-Agent": "tess-residual-search/0.1 (python-requests)"}


def _download(url: str, dest: Path, tries: int = 4) -> bool:
    """Sequential, cached download with backoff. Returns True if file is on disk."""
    if dest.exists() and dest.stat().st_size > 0:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    for k in range(tries):
        try:
            with requests.get(url, headers=UA, timeout=120, stream=True) as r:
                if r.status_code == 404:
                    return False
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            tmp.rename(dest)
            time.sleep(0.25)  # be polite: no bursts
            return True
        except Exception as e:  # noqa: BLE001
            wait = 2 ** (k + 1)
            print(f"    download failed ({e!r}); retry in {wait}s")
            time.sleep(wait)
    return False


# Light-curve sources.  "SPOC": 2-min target light curves (the default).
# "TESS-SPOC": the HLSP light curves SPOC makes from the full-frame images
# (30-min cadence in sectors 1-26, 10-min in 27-55, 200-s from 56 on).
SOURCES = ("SPOC", "TESS-SPOC")
HLSP_DL = ("https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:HLSP/tess-spoc/"
           "s{sector:04d}/target/{a}/{b}/{c}/{d}/{name}")


def lc_source(tic: int) -> str:
    """Which light curves this target uses (set once by set_source; default SPOC 2-min)."""
    f = cfg.PRODUCTS / str(tic) / "lc_source.txt"
    return f.read_text().strip() if f.exists() else "SPOC"


def set_source(tic: int, source: str) -> None:
    if source not in SOURCES:
        raise ValueError(f"unknown light-curve source {source!r}; use one of {SOURCES}")
    f = cfg.PRODUCTS / str(tic) / "lc_source.txt"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(source)


def sector_table(tic: int, source: str | None = None) -> pd.DataFrame:
    """Observations of this TIC from the chosen source (one row per sector),
    from cached MAST metadata."""
    source = source or lc_source(tic)
    obs = catalogs.mast_spoc_sectors([tic])
    obs = obs[obs["tic"] == tic]
    if source == "SPOC":
        o = obs[(obs["provenance"] == "SPOC") & (obs["exptime"] == 120)].copy()
    else:
        o = catalogs.single_sector(obs[obs["provenance"] == "TESS-SPOC"]).copy()
    o["sector"] = o["sector"].astype(int)
    return o.drop_duplicates("sector").sort_values("sector").reset_index(drop=True)


def _product(tic: int, row, kind: str, source: str) -> tuple[str, str]:
    """(file name, download URL) of the light curve ('lc') or pixel file ('tp') of one sector."""
    if source == "SPOC":
        name = f"{row['obs_id']}_{kind}.fits"
        return name, MAST_DL.format(name=name)
    base = str(row["obs_id"])
    for suffix in ("_tp", "_lc"):
        if base.endswith(suffix):
            base = base[: -len(suffix)]
    name = f"{base}_{kind}.fits"
    t16 = f"{int(tic):016d}"
    return name, HLSP_DL.format(sector=int(row["sector"]), a=t16[0:4], b=t16[4:8], c=t16[8:12], d=t16[12:16], name=name)


def download_lcs(tic: int, verbose: bool = True, source: str | None = None) -> list[tuple[int, Path]]:
    source = source or lc_source(tic)
    out = []
    tab = sector_table(tic, source)
    for _, r in tab.iterrows():
        name, url = _product(tic, r, "lc", source)
        dest = cfg.LC_CACHE / str(tic) / name
        ok = _download(url, dest)
        if ok:
            out.append((int(r["sector"]), dest))
        elif verbose:
            print(f"    TIC {tic} sector {r['sector']}: light curve not available")
    return out


def download_tpf(tic: int, sector: int, source: str | None = None) -> Path | None:
    source = source or lc_source(tic)
    tab = sector_table(tic, source)
    r = tab[tab["sector"] == sector]
    if not len(r):
        return None
    name, url = _product(tic, r.iloc[0], "tp", source)
    dest = cfg.TPF_CACHE / str(tic) / name
    return dest if _download(url, dest) else None


def load_stitched(tic: int, refresh: bool = False, verbose: bool = True, source: str | None = None) -> dict:
    """Download (if needed), quality-mask, per-sector normalise and stitch all
    PDCSAP light curves of the target's source (SPOC 2-min by default, or the
    TESS-SPOC full-frame-image light curves).

    Returns a dict of numpy arrays (time in BTJD):
      time, flux, flux_err, sector, cx, cy (flux-weighted centroids, px),
      bkg (SAP background, e-/s), sap (normalised SAP flux), dump_times (momentum-dump cadence times),
      crowdsap (per sector), sectors, sector_cadence_d (per sector, days)
    """
    source = source or lc_source(tic)
    cache = cfg.PRODUCTS / str(tic) / ("lc_stitched.npz" if source == "SPOC" else "lc_stitched_ffi.npz")
    if cache.exists() and not refresh:
        with np.load(cache) as z:
            if "sap" in z.files:          # older caches lack SAP flux: rebuild
                return {k: z[k] for k in z.files}

    import lightkurve as lk
    from lightkurve.utils import TessQualityFlags

    files = download_lcs(tic, verbose, source)
    parts = {k: [] for k in ("time", "flux", "flux_err", "sector", "cx", "cy", "bkg", "sap")}
    dumps, crowd, secs, cads = [], [], [], []
    for sector, path in files:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            lc = lk.read(path, quality_bitmask="none", flux_column="pdcsap_flux")
        q = np.asarray(lc.quality.value, dtype=int)
        t = np.asarray(lc.time.value, dtype=float)
        # momentum dumps: reaction-wheel desaturation flag (bit 6, value 32)
        dumps.append(t[((q & 32) > 0) & np.isfinite(t)])
        good = TessQualityFlags.create_quality_mask(q, bitmask="default")
        f = np.asarray(lc.flux.value, dtype=float)
        e = np.asarray(lc.flux_err.value, dtype=float)
        good &= np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (e > 0)
        tt = t[np.isfinite(t)]
        cad = float(np.median(np.diff(tt))) if len(tt) > 10 else 2.0 / 1440.0
        if good.sum() < max(100, 0.7 / cad):      # less than ~0.7 d of usable data
            continue
        med = np.nanmedian(f[good])
        if not np.isfinite(med) or med <= 0:
            continue
        parts["time"].append(t[good])
        parts["flux"].append(f[good] / med)
        parts["flux_err"].append(e[good] / med)
        parts["sector"].append(np.full(good.sum(), sector, dtype=np.int16))
        parts["cx"].append(np.asarray(lc["mom_centr1"].value, dtype=float)[good])
        parts["cy"].append(np.asarray(lc["mom_centr2"].value, dtype=float)[good])
        parts["bkg"].append(np.asarray(lc["sap_bkg"].value, dtype=float)[good])
        sap = np.asarray(lc["sap_flux"].value, dtype=float)[good]
        parts["sap"].append(sap / np.nanmedian(sap))
        crowd.append(float(lc.meta.get("CROWDSAP", np.nan)))
        secs.append(sector)
        cads.append(cad)
    out = {k: np.concatenate(v) for k, v in parts.items()}
    order = np.argsort(out["time"])
    out = {k: v[order] for k, v in out.items()}
    out["dump_times"] = np.sort(np.concatenate(dumps)) if dumps else np.array([])
    out["crowdsap"] = np.array(crowd)
    out["sectors"] = np.array(secs, dtype=np.int16)
    out["sector_cadence_d"] = np.array(cads, dtype=float)
    cache.parent.mkdir(parents=True, exist_ok=True)
    tmp = cache.with_name(cache.stem + ".tmp.npz")
    np.savez_compressed(tmp, **out)
    tmp.replace(cache)                    # atomic: readers never see a partial file
    if verbose:
        print(f"  TIC {tic}: {len(secs)} sectors, {len(out['time'])} cadences, "
              f"span {out['time'][-1] - out['time'][0]:.0f} d")
    return out
