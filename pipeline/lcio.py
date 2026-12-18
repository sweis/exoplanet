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


def sector_table(tic: int) -> pd.DataFrame:
    """SPOC 2-min observations for this TIC (one row per sector), from cached
    MAST metadata."""
    obs = catalogs.mast_spoc_sectors([tic])
    o = obs[(obs["provenance"] == "SPOC") & (obs["exptime"] == 120)].copy()
    o["sector"] = o["sector"].astype(int)
    return o.drop_duplicates("sector").sort_values("sector").reset_index(drop=True)


def download_lcs(tic: int, verbose: bool = True) -> list[tuple[int, Path]]:
    out = []
    tab = sector_table(tic)
    for _, r in tab.iterrows():
        name = f"{r['obs_id']}_lc.fits"
        dest = cfg.LC_CACHE / str(tic) / name
        ok = _download(MAST_DL.format(name=name), dest)
        if ok:
            out.append((int(r["sector"]), dest))
        elif verbose:
            print(f"    TIC {tic} sector {r['sector']}: light curve not available")
    return out


def download_tpf(tic: int, sector: int) -> Path | None:
    tab = sector_table(tic)
    r = tab[tab["sector"] == sector]
    if not len(r):
        return None
    name = f"{r.iloc[0]['obs_id']}_tp.fits"
    dest = cfg.TPF_CACHE / str(tic) / name
    return dest if _download(MAST_DL.format(name=name), dest) else None


def load_stitched(tic: int, refresh: bool = False, verbose: bool = True) -> dict:
    """Download (if needed), quality-mask, per-sector normalise and stitch all
    SPOC 2-min PDCSAP light curves.

    Returns a dict of numpy arrays (time in BTJD):
      time, flux, flux_err, sector, cx, cy (flux-weighted centroids, px),
      bkg (SAP background, e-/s), sap (normalised SAP flux), dump_times (momentum-dump cadence times),
      crowdsap (per sector), sectors
    """
    cache = cfg.PRODUCTS / str(tic) / "lc_stitched.npz"
    if cache.exists() and not refresh:
        with np.load(cache) as z:
            if "sap" in z.files:          # older caches lack SAP flux: rebuild
                return {k: z[k] for k in z.files}

    import lightkurve as lk
    from lightkurve.utils import TessQualityFlags

    files = download_lcs(tic, verbose)
    parts = {k: [] for k in ("time", "flux", "flux_err", "sector", "cx", "cy", "bkg", "sap")}
    dumps, crowd, secs = [], [], []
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
        if good.sum() < 500:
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
    out = {k: np.concatenate(v) for k, v in parts.items()}
    order = np.argsort(out["time"])
    out = {k: v[order] for k, v in out.items()}
    out["dump_times"] = np.sort(np.concatenate(dumps)) if dumps else np.array([])
    out["crowdsap"] = np.array(crowd)
    out["sectors"] = np.array(secs, dtype=np.int16)
    cache.parent.mkdir(parents=True, exist_ok=True)
    tmp = cache.with_name("lc_stitched.tmp.npz")
    np.savez_compressed(tmp, **out)
    tmp.replace(cache)                    # atomic: readers never see a partial file
    if verbose:
        print(f"  TIC {tic}: {len(secs)} sectors, {len(out['time'])} cadences, "
              f"span {out['time'][-1] - out['time'][0]:.0f} d")
    return out
