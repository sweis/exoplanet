"""Aperture photometry on TESS full-frame-image cutouts (TESScut), for sectors without a
pipeline light curve.

Square apertures of 2, 3 and 5 pixels are centred on the brightest pixel within two pixels
of the target position. The sky level of each cadence is the median of the faintest 40 % of
the pixels of a 15 x 15 pixel cutout. Light curves are saved in data/tesscut/<TIC>/.
"""
from __future__ import annotations

import time

import numpy as np

from . import config as cfg
from .detrend import robust_sigma

SIZE = 15
APERTURES = (3, 2, 5)
MAX_SCATTER = 0.02          # point-to-point scatter above which a sector is not used


def _dir(tic):
    return cfg.DATA / "tesscut" / str(tic)


def download(tic: int, ra: float, dec: float, sector: int, tries=4, size=SIZE):
    """Path of the size x size pixel cutout of one sector (downloaded once), or None."""
    from astropy.coordinates import SkyCoord
    from astroquery.mast import Tesscut

    d = _dir(tic)
    d.mkdir(parents=True, exist_ok=True)
    pattern = f"tess-s{int(sector):04d}-*_{size}x{size}_astrocut.fits"
    for k in range(tries):
        have = sorted(d.glob(pattern))
        if have:
            return have[0]
        try:
            Tesscut.download_cutouts(coordinates=SkyCoord(ra, dec, unit="deg"), size=size, sector=int(sector),
                                     path=str(d), inflate=True)
        except Exception as e:  # noqa: BLE001
            print(f"  sector {sector}: TESScut request failed ({repr(e)[:120]})")
            time.sleep(10 * (k + 1))
        for z in d.glob("tesscut_*.zip"):
            z.unlink()
    return None


def photometry(path, sector: int) -> dict:
    """Sky-subtracted light curves of all apertures from one cutout file."""
    from astropy.io import fits

    with fits.open(path) as h:
        d = h[1].data
        t, cube, q = np.asarray(d["TIME"], float), np.asarray(d["FLUX"], float), np.asarray(d["QUALITY"])
    ok = np.isfinite(t) & (q == 0) & np.isfinite(cube).all(axis=(1, 2)) & (cube.sum(axis=(1, 2)) > 0)
    t, cube = t[ok], cube[ok]
    med = np.median(cube, axis=0)
    sky = np.median(cube[:, med <= np.percentile(med, 40)], axis=1)
    c = SIZE // 2
    centre = med[c - 2:c + 3, c - 2:c + 3]
    iy, ix = np.unravel_index(np.argmax(centre), centre.shape)
    y0, x0 = iy + c - 2, ix + c - 2
    out = dict(time=t, sky=sky, peak_pixel=np.array([y0, x0]), n_dropped=int((~ok).sum()))
    for n in APERTURES:
        if n % 2:
            ys, xs = slice(y0 - n // 2, y0 + n // 2 + 1), slice(x0 - n // 2, x0 + n // 2 + 1)
        else:        # brightest 2 x 2 block that contains the brightest pixel
            _, y, x = max((med[y:y + 2, x:x + 2].sum(), y, x) for y in (y0 - 1, y0) for x in (x0 - 1, x0))
            ys, xs = slice(y, y + 2), slice(x, x + 2)
        f = cube[:, ys, xs].sum(axis=(1, 2)) - sky * n * n
        out[f"flux{n}"] = f / np.median(f)
        out[f"skyfrac{n}"] = sky * n * n / np.median(f)
    out["sector"] = np.full(len(t), int(sector), np.int16)
    return out


def load(tic: int, sectors, ra=None, dec=None, aperture=APERTURES[0]) -> dict | None:
    """Stitched cutout light curve of the given sectors, in the format of
    lightcurves.load_stitched. Missing sectors are extracted if ra and dec are given.
    Sectors in which the star falls on the edge of the detector are left out."""
    parts, got = {k: [] for k in ("time", "flux", "sector")}, []
    for s in sectors:
        f = _dir(tic) / f"lc_s{int(s):04d}.npz"
        if not f.exists() and ra is not None:
            path = download(tic, ra, dec, s)
            if path is not None:
                np.savez(f, **photometry(path, s))
        if not f.exists():
            continue
        with np.load(f) as z:
            if robust_sigma(np.diff(z[f"flux{aperture}"])) / np.sqrt(2) > MAX_SCATTER:
                print(f"  sector {s}: no usable signal of the star in the cutout")
                continue
            parts["time"].append(z["time"])
            parts["flux"].append(z[f"flux{aperture}"])
            parts["sector"].append(z["sector"])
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
