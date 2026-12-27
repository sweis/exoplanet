"""Download (cached), quality-mask, normalise and stitch TESS light curves."""
from __future__ import annotations

import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from . import catalogs, config as cfg

MAST_DL = "https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/{name}"


def download(url: str, dest: Path, tries: int = 4) -> bool:
    """Sequential, cached download with backoff. Returns True if file is on disk."""
    if dest.exists() and dest.stat().st_size > 0:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    for k in range(tries):
        try:
            with requests.get(url, headers=cfg.USER_AGENT, timeout=120, stream=True) as r:
                if r.status_code == 404:
                    return False
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            tmp.rename(dest)
            time.sleep(0.25)
            return True
        except Exception as e:  # noqa: BLE001
            wait = 2 ** (k + 1)
            print(f"    download failed ({e!r}); retry in {wait}s")
            time.sleep(wait)
    return False


# "SPOC": 2-min target light curves. "TESS-SPOC": HLSP light curves from the full-frame
# images (30-min cadence in sectors 1-26, 10-min in 27-55, 200-s from 56).
SOURCES = ("SPOC", "TESS-SPOC")
HLSP_DL = ("https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:HLSP/tess-spoc/"
           "s{sector:04d}/target/{a}/{b}/{c}/{d}/{name}")


def lc_source(tic: int) -> str:
    """Light-curve source of this target (default: SPOC 2-min)."""
    f = cfg.PRODUCTS / str(tic) / "lc_source.txt"
    return f.read_text().strip() if f.exists() else "SPOC"


def set_source(tic: int, source: str) -> None:
    if source not in SOURCES:
        raise ValueError(f"unknown light-curve source {source!r}; use one of {SOURCES}")
    f = cfg.PRODUCTS / str(tic) / "lc_source.txt"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(source)


def sector_table(tic: int, source: str | None = None) -> pd.DataFrame:
    """One row per observed sector of this target, from cached MAST metadata."""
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
        ok = download(url, dest)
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
    return dest if download(url, dest) else None


def load_stitched(tic: int, refresh: bool = False, verbose: bool = True, source: str | None = None) -> dict:
    """Stitched PDCSAP light curve of the target, each sector divided by its median.

    Returns a dict of arrays (time in BTJD):
      time, flux, flux_err, sector, cx, cy (flux-weighted centroids, px),
      bkg (SAP background, e-/s), sap (normalised SAP flux), dump_times (momentum dumps),
      crowdsap, sectors, sector_cadence_d (one value per sector; cadence in days)
    """
    source = source or lc_source(tic)
    cache = cfg.PRODUCTS / str(tic) / ("lc_stitched.npz" if source == "SPOC" else "lc_stitched_ffi.npz")
    if cache.exists() and not refresh:
        with np.load(cache) as z:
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
        # reaction-wheel desaturation (momentum dump): quality flag 32
        dumps.append(t[((q & 32) > 0) & np.isfinite(t)])
        good = TessQualityFlags.create_quality_mask(q, bitmask="default")
        f = np.asarray(lc.flux.value, dtype=float)
        e = np.asarray(lc.flux_err.value, dtype=float)
        good &= np.isfinite(t) & np.isfinite(f) & np.isfinite(e) & (e > 0)
        tt = t[np.isfinite(t)]
        cad = float(np.median(np.diff(tt))) if len(tt) > 10 else 2.0 / 1440.0
        if good.sum() < max(100, 0.7 / cad):      # less than about 0.7 d of usable data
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
    tmp.replace(cache)
    if verbose:
        print(f"  TIC {tic}: {len(secs)} sectors, {len(out['time'])} cadences, "
              f"span {out['time'][-1] - out['time'][0]:.0f} d")
    return out


QLP_DL = ("https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:HLSP/qlp/s{sector:04d}/{a}/{b}/{c}/{d}/"
          "hlsp_qlp_tess_ffi_s{sector:04d}-{t16}_tess_{version}_llc.fits")
QLP_VERSIONS = ("v01", "v02")       # sectors 74-79 are available as v02 only


def load_qlp(tic: int, sectors) -> dict | None:
    """QLP simple-aperture light curves of the given sectors (quality flag 0),
    in the same format as load_stitched; sectors without one are skipped."""
    from astropy.io import fits

    t16 = f"{int(tic):016d}"
    parts, got = {k: [] for k in ("time", "flux", "sector")}, []
    for s in sectors:
        for version in QLP_VERSIONS:
            url = QLP_DL.format(sector=int(s), a=t16[0:4], b=t16[4:8], c=t16[8:12], d=t16[12:16], t16=t16, version=version)
            dest = cfg.LC_CACHE / str(tic) / "qlp" / url.rsplit("/", 1)[-1]
            if download(url, dest):
                break
        else:
            continue
        d = fits.getdata(dest, 1)
        t, f = np.asarray(d["TIME"], float), np.asarray(d["SAP_FLUX"], float)
        ok = (d["QUALITY"] == 0) & np.isfinite(t) & np.isfinite(f) & (f > 0)
        if ok.sum() < 100:
            continue
        parts["time"].append(t[ok])
        parts["flux"].append(f[ok] / np.nanmedian(f[ok]))
        parts["sector"].append(np.full(ok.sum(), int(s), np.int16))
        got.append(int(s))
    if not got:
        return None
    out = {k: np.concatenate(v) for k, v in parts.items()}
    order = np.argsort(out["time"])
    out = {k: v[order] for k, v in out.items()}
    out["sectors"] = np.array(got, np.int16)
    out["sector_cadence_d"] = np.array([np.median(np.diff(out["time"][out["sector"] == s])) for s in got])
    return out


def append(lc: dict, extra: dict | None) -> dict:
    """Light curve `lc` with the sectors of `extra` added (time, flux and sector only)."""
    keys = ("time", "flux", "sector")
    if extra is None:
        return {k: lc[k] for k in (*keys, "sectors", "sector_cadence_d")}
    out = {k: np.concatenate([lc[k], extra[k]]) for k in (*keys, "sectors", "sector_cadence_d")}
    order = np.argsort(out["time"])
    out.update({k: out[k][order] for k in keys})
    return out
