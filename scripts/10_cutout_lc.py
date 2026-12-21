#!/usr/bin/env python
"""Light curve of one star from TESS full-frame-image cutouts (MAST TESScut),
for sectors in which the star was observed but no pipeline light curve
(TESS-SPOC, QLP) exists.

Simple aperture photometry on a 15 x 15 pixel cutout:
  - cadences with a quality flag or non-finite pixels are dropped
  - sky per cadence = median of the faintest 40 % of the pixels of the
    median image (FFI cutouts are not background-subtracted)
  - aperture = n x n pixels around the brightest pixel within 2 pixels of the
    cutout centre (n = 3 by default; 2 and 5 are also extracted so that a
    result can be checked against the aperture choice)
  - the 20 % of cadences with the highest sky level relative to the star
    are flagged (scattered light near the ends of each orbit)

The result is saved as data/tesscut/<TIC>/lc_s<sector>.npz and can be read
with load(tic, sectors) as a light-curve dict (time, flux, sector) like the
ones of pipeline.lcio. `--compare` prints, for a sector that also has a
TESS-SPOC light curve, the scatter of both after the same detrending and the
depth of a box at a given time in both (and in the QLP light curve, if there
is one): the check that this photometry recovers a known dip, or that a dip
in the pipeline light curve is in the pixels at all.

  python -W ignore scripts/10_cutout_lc.py --tic 269130683 --ra 299.624333 --dec 42.804442 --sectors 54 74 75
  python -W ignore scripts/10_cutout_lc.py --tic 269130683 --sectors 54 --compare 2787.140 --duration-h 4.76
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
from astropy.io import fits

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, detrend as dt  # noqa: E402

SIZE = 15
APERTURES = (3, 2, 5)


def cut_dir(tic):
    return cfg.DATA / "tesscut" / str(tic)


def download(tic, ra, dec, sector, tries=4):
    d = cut_dir(tic)
    d.mkdir(parents=True, exist_ok=True)
    have = sorted(d.glob(f"tess-s{int(sector):04d}-*_astrocut.fits"))
    if have:
        return have[0]
    from astropy.coordinates import SkyCoord
    from astroquery.mast import Tesscut
    c = SkyCoord(ra, dec, unit="deg")
    for k in range(tries):
        try:
            Tesscut.download_cutouts(coordinates=c, size=SIZE, sector=int(sector), path=str(d), inflate=True)
            break
        except Exception as e:  # noqa: BLE001
            print(f"  sector {sector}: TESScut request failed ({repr(e)[:120]}), try {k + 1}")
            time.sleep(10 * (k + 1))
    for z in d.glob("tesscut_*.zip"):
        z.unlink()
    have = sorted(d.glob(f"tess-s{int(sector):04d}-*_astrocut.fits"))
    return have[0] if have else None


def extract(path, sector):
    with fits.open(path) as h:
        d = h[1].data
        t, cube, q = np.asarray(d["TIME"], float), np.asarray(d["FLUX"], float), np.asarray(d["QUALITY"])
    ok = np.isfinite(t) & (q == 0) & np.isfinite(cube).all(axis=(1, 2)) & (cube.sum(axis=(1, 2)) > 0)
    t, cube = t[ok], cube[ok]
    med = np.median(cube, axis=0)
    faint = med <= np.percentile(med, 40)
    sky = np.median(cube[:, faint], axis=1)
    c = SIZE // 2
    sub = med[c - 2:c + 3, c - 2:c + 3]
    iy, ix = np.unravel_index(np.argmax(sub), sub.shape)
    y0, x0 = iy + c - 2, ix + c - 2
    out = dict(time=t, sky=sky, peak_pixel=np.array([y0, x0]), n_dropped=int((~ok).sum()))
    for n in APERTURES:
        if n % 2:
            ys, xs = slice(y0 - n // 2, y0 + n // 2 + 1), slice(x0 - n // 2, x0 + n // 2 + 1)
        else:        # 2 x 2: the brightest 2 x 2 block containing the peak pixel
            best = max(((med[y:y + 2, x:x + 2].sum(), y, x) for y in (y0 - 1, y0) for x in (x0 - 1, x0)))
            ys, xs = slice(best[1], best[1] + 2), slice(best[2], best[2] + 2)
        f = cube[:, ys, xs].sum(axis=(1, 2)) - sky * n * n
        out[f"flux{n}"] = f / np.median(f)
        out[f"skyfrac{n}"] = sky * n * n / np.median(f)
    # scattered light: cadences where the sky under the default aperture is highest
    sf = out[f"skyfrac{APERTURES[0]}"]
    out["bright_sky"] = sf > np.percentile(sf, 80)
    out["sector"] = np.full(len(t), int(sector), np.int16)
    return out


def build(tic, ra, dec, sectors):
    for s in sectors:
        p = download(tic, ra, dec, s)
        if p is None:
            print(f"  sector {s}: no cutout")
            continue
        o = extract(p, s)
        np.savez(cut_dir(tic) / f"lc_s{int(s):04d}.npz", **o)
        cad = np.median(np.diff(o["time"])) * 86400
        print(f"  sector {s}: {len(o['time'])} cadences of {cad:.0f} s, BTJD {o['time'].min():.2f} to {o['time'].max():.2f}, "
              f"{o['n_dropped']} dropped; peak pixel {tuple(int(v) for v in o['peak_pixel'])}; "
              f"median sky under the 3x3 aperture {100 * np.median(o['skyfrac3']):.0f} % of the star, "
              f"up to {100 * np.percentile(o['skyfrac3'], 99):.0f} %")


def load(tic, sectors, aperture=APERTURES[0], drop_bright_sky=False):
    """Stitched light-curve dict (time, flux, sector, sectors) from the saved cutout light curves."""
    T, F, S, got = [], [], [], []
    for s in sectors:
        p = cut_dir(tic) / f"lc_s{int(s):04d}.npz"
        if not p.exists():
            continue
        o = np.load(p)
        k = ~o["bright_sky"] if drop_bright_sky else np.ones(len(o["time"]), bool)
        T.append(o["time"][k]); F.append(o[f"flux{aperture}"][k]); S.append(o["sector"][k])
        got.append(int(s))
    if not T:
        return None
    o = np.argsort(np.concatenate(T))
    return dict(time=np.concatenate(T)[o], flux=np.concatenate(F)[o], sector=np.concatenate(S)[o], sectors=got)


def flat(lc, hide=(), half=0.35):
    """Pipeline detrending, with the given times hidden from the trend."""
    t, sec = lc["time"], lc["sector"]
    m = np.zeros(len(t), bool)
    for e in hide:
        m |= np.abs(t - e) < half
    f, _ = dt.detrend(t, lc["flux"], sec, mask=m)
    k = dt.clip_upward(t, f, sec) & np.isfinite(f)
    return t[k], f[k], sec[k]


def box(t, f, tc, dur):
    inn = np.abs(t - tc) < 0.5 * dur
    out = (np.abs(t - tc) > dur) & (np.abs(t - tc) < 3 * dur)
    if inn.sum() < 3 or out.sum() < 8:
        return None
    return 1e6 * (np.mean(f[out]) - np.mean(f[inn])), int(inn.sum())


def box_noise(t, f, dur, avoid=(), step=0.25):
    """Scatter of the same box placed all over the light curve (1.48 x MAD, ppm):
    the empirical error of one box depth, red noise included."""
    d = []
    for tc in np.arange(t.min() + 3 * dur, t.max() - 3 * dur, step * dur):
        if any(abs(tc - a) < 2 * dur for a in avoid):
            continue
        r = box(t, f, tc, dur)
        if r and r[1] > 0.6 * dur / np.median(np.diff(t)):
            d.append(r[0])
    d = np.array(d)
    return float(1.4826 * np.median(np.abs(d - np.median(d)))), len(d)


def compare(tic, sector, tc, dur):
    from pipeline import lcio
    ref = lcio.load_stitched(tic, verbose=False)
    j = ref["sector"] == sector
    ref = dict(time=ref["time"][j], flux=ref["flux"][j], sector=ref["sector"][j])
    tr, fr, _ = flat(ref, [tc])
    print(f"  sector {sector}, box of {dur * 24:.2f} h at BTJD {tc:.3f}")
    r, (n, _) = box(tr, fr, tc, dur), box_noise(tr, fr, dur, [tc])
    print(f"    TESS-SPOC light curve : {r[0]:6.0f} +- {n:.0f} ppm; point scatter {1e6 * np.std(fr):.0f} ppm")
    import importlib.util
    sp = importlib.util.spec_from_file_location("followup_ffi", Path(__file__).with_name("07_followup_ffi.py"))
    fu = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(fu)
    q = fu.load_qlp(tic, [sector])
    if q is not None:
        tq, fq, _ = flat(q, [tc])
        r, (n, _) = box(tq, fq, tc, dur), box_noise(tq, fq, dur, [tc])
        print(f"    QLP light curve       : {r[0]:6.0f} +- {n:.0f} ppm; point scatter {1e6 * np.std(fq):.0f} ppm" if r else
              "    QLP light curve       : no data at that time")
    else:
        print("    QLP light curve       : none")
    for ap in APERTURES:
        for drop in (True, False):
            lc = load(tic, [sector], ap, drop)
            t, f, _ = flat(lc, [tc])
            r, (n, _) = box(t, f, tc, dur), box_noise(t, f, dur, [tc])
            print(f"    cutout, {ap}x{ap} aperture, {'bright-sky cadences dropped' if drop else 'all cadences':27s}: "
                  f"{r[0]:6.0f} +- {n:.0f} ppm; point scatter {1e6 * np.std(f):.0f} ppm" if r else
                  f"    cutout, {ap}x{ap}: no data at that time")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tic", type=int, required=True)
    ap.add_argument("--ra", type=float, help="degrees (needed to download)")
    ap.add_argument("--dec", type=float)
    ap.add_argument("--sectors", type=int, nargs="+", required=True)
    ap.add_argument("--compare", type=float, help="BTJD of a known dip: compare with the TESS-SPOC light curve of the same sector")
    ap.add_argument("--duration-h", type=float, default=4.0)
    a = ap.parse_args()
    if a.compare is None:
        build(a.tic, a.ra, a.dec, a.sectors)
    else:
        for s in a.sectors:
            compare(a.tic, s, a.compare, a.duration_h / 24.0)


if __name__ == "__main__":
    main()
