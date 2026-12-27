#!/usr/bin/env python
"""Tests of two neighbours of TIC 198206613 as the source of the 198.3 d signal.

TIC 198206610 is a red giant (Tmag 9.9, 93 arcsec away). The SPOC Data Validation reports give
a centroid offset towards it.

1. The light curve of the giant at the transit times, and the fraction of its variability
   that leaks into the light curve of the target.
2. For each full transit, the light curve of every pixel is fitted with a quadratic
   baseline, the light curve of the giant and a box of the duration of the transit. The
   maps of the box depth are fitted with a point source at every offset from the target.

TIC 198206622 is an eclipsing binary with a similar period (202.7 d in VSX; Tmag 12.1, 126 arcsec away).

3. The light curve of the binary at the transit times.

Writes results/198206613/neighbours.json and neighbours.png.
"""
import argparse
import re
import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, lightcurves, style, vetting  # noqa: E402
from pipeline.utils import read_json, write_json  # noqa: E402

TIC, GIANT, BINARY = 198206613, 198206610, 198206622
RA_GIANT, DEC_GIANT = 247.006950720204, 63.4790480547536
PRF_SIGMA_PX = (0.76, 1.0)
WINDOW_D = 1.5                  # data used on each side of mid-transit


def neighbour_lightcurve(tic, sectors):
    """{sector: (time, normalised flux, detrended flux)} from TESS-SPOC, else QLP."""
    from astropy.io import fits
    from astroquery.mast import Observations
    from wotan import flatten

    d = cfg.DATA / "neighbours" / str(tic)
    d.mkdir(parents=True, exist_ok=True)
    if not list(d.glob("*.fits")):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tab = Observations.query_criteria(target_name=str(tic), obs_collection="HLSP", dataproduct_type="timeseries",
                                              provenance_name=["QLP", "TESS-SPOC"])
            for p in Observations.get_product_list(tab[[int(x) in sectors for x in tab["sequence_number"]]]):
                if re.search(r"_ll?c\.fits$", str(p["productFilename"])):
                    Observations.download_file(p["dataURI"], local_path=str(d / p["productFilename"]))
                    time.sleep(cfg.MAST_SLEEP_S)
    out = {}
    for f in sorted(d.glob("*.fits"), key=lambda f: "tess-spoc" in f.name):       # TESS-SPOC replaces QLP
        with fits.open(f) as h:
            x, sec = h[1].data, int(h[0].header["SECTOR"])
            y = np.asarray(x["PDCSAP_FLUX" if "tess-spoc" in f.name else "SAP_FLUX"], float)
            t, q = np.asarray(x["TIME"], float), np.asarray(x["QUALITY"])
        ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
        t, y = t[ok], y[ok] / np.median(y[ok])
        out[sec] = (t, y, flatten(t, y, method="biweight", window_length=1.5, break_tolerance=0.5))
    return out


def depth_at(t, y, tc, dur):
    """Depth at time tc relative to a quadratic baseline, and its error; NaN without data."""
    x = t - tc
    inn, out = np.abs(x) < dur / 2, (np.abs(x) > dur) & (np.abs(x) < 3 * dur)
    if inn.sum() <= 3 or out.sum() <= 6:
        return np.nan, np.nan
    c = np.polyfit(x[out], y[out], 2)
    return float(np.mean(np.polyval(c, x[inn]) - y[inn])), float(np.std(y[out] - np.polyval(c, x[out])) / np.sqrt(inn.sum()))


def leakage(giant, v, transits, dur):
    """Depth of the giant at each transit time, and the leakage of its light into the target."""
    rows = []
    for tc, sec in transits:
        if sec not in giant:
            continue
        t, y, flat = giant[sec]
        depth, _ = depth_at(t, y, tc, dur)
        j = (v["sector"] == sec) & (np.abs(v["t"] - tc) > dur)
        g = np.interp(v["t"][j], t, flat) - 1
        i = np.clip(np.searchsorted(t, v["t"][j])[:, None] + [-1, 0], 0, len(t) - 1)      # neighbouring cadences
        near = (np.min(np.abs(v["t"][j][:, None] - t[i]), axis=1) < 0.015) & np.isfinite(g)
        g, f = g[near], v["f"][j][near] - 1
        b = float(np.sum(g * f) / np.sum(g * g))
        days = np.floor(v["t"][j][near]).astype(int)
        parts = [(np.sum((g * f)[days == q]), np.sum((g * g)[days == q])) for q in np.unique(days)]
        rng = np.random.default_rng(1)
        boot = [np.divide(*np.sum([parts[i] for i in rng.integers(0, len(parts), len(parts))], axis=0)) for _ in range(300)]
        rows.append(dict(sector=sec, scatter_ppm=float(np.std(g) * 1e6), depth_giant_ppm=depth * 1e6, leakage=b,
                         leakage_err=float(np.std(boot)), leaked_depth_ppm=b * depth * 1e6))
    return rows


def depth_maps(transits, dur, known):
    """Box depth of every pixel in each full transit, with the light of the giant as a free term."""
    from astropy.io import fits
    from astropy.wcs import WCS

    maps = []
    for tc, sec in transits:
        with fits.open(lightcurves.download_tpf(TIC, sec)) as h:
            d, w, aperture = h[1].data, WCS(h[2].header), (h[2].data & 2) > 0
            t, F = np.asarray(d["TIME"], float), np.asarray(d["FLUX"], float)
            k = np.isfinite(t) & (d["QUALITY"] == 0) & np.isfinite(F).all(axis=(1, 2)) & (np.abs(t - tc) < WINDOW_D)
        k &= np.abs((t - known["t0"] + 0.5 * known["period"]) % known["period"] - 0.5 * known["period"]) > known["duration_d"]
        x, F = t[k] - tc, F[k]
        box = (np.abs(x) < dur / 2).astype(float)
        if box.sum() < 0.8 * dur * 720 or (x < -dur).sum() < 0.8 * dur * 720 or (x > dur).sum() < 0.8 * dur * 720:
            continue                    # partial transit
        yy, xx = np.mgrid[:F.shape[1], :F.shape[2]]
        gx, gy = w.all_world2pix(RA_GIANT, DEC_GIANT, 0)
        terms = [np.ones_like(x), x, x ** 2]
        near = np.hypot(xx - gx, yy - gy) < 1.6
        if near.sum() >= 2:
            g = F[:, near].sum(axis=1)
            terms.append((g - np.polyval(np.polyfit(x, g, 2), x)) / np.median(g))
        A = np.vstack([*terms, box]).T
        Y = F.reshape(len(x), -1)
        coef = np.linalg.lstsq(A, Y, rcond=None)[0]
        e = np.sqrt(np.linalg.inv(A.T @ A)[-1, -1]) * np.std(Y - A @ coef, axis=0)
        maps.append(dict(sector=int(sec), wcs=w, aperture=aperture, depth=-coef[-1].reshape(yy.shape), err=e.reshape(yy.shape)))
    return maps


def chi2_at(maps, east, north, sigma, ra, dec):
    """Chi2 of the depth maps for a point source at this offset, amplitude free in each transit."""
    c = 0.0
    for m in maps:
        x, y = m["wcs"].all_world2pix(ra + east / 3600 / np.cos(np.radians(dec)), dec + north / 3600, 0)
        yy, xx = np.mgrid[:m["depth"].shape[0], :m["depth"].shape[1]]
        g, w = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sigma ** 2)), m["err"] ** -2.0
        c += float(np.sum(w * (m["depth"] - (w * g * m["depth"]).sum() / (w * g * g).sum() * g) ** 2))
    return c


def localise(maps, sigma, ra, dec, giant_offset, half=45.0, step=3.0):
    grid = np.arange(-half, half + 0.1, step)
    C = np.array([[chi2_at(maps, e, n, sigma, ra, dec) for e in grid] for n in grid])
    empty = sum(float(np.sum((m["depth"] / m["err"]) ** 2)) for m in maps)
    scale = max(1.0, C.min() / (sum(m["depth"].size for m in maps) - len(maps) - 2))
    c0 = chi2_at(maps, 0, 0, sigma, ra, dec)
    i, j = np.unravel_index(np.argmin(C), C.shape)
    return dict(prf_sigma_px=sigma, n_transits=len(maps), detection_sigma_at_target=float(np.sqrt((empty - c0) / scale)),
                best_offset_arcsec=float(np.hypot(grid[j], grid[i])), best_east_arcsec=float(grid[j]),
                best_north_arcsec=float(grid[i]), dchi2_target=float((c0 - C.min()) / scale),
                dchi2_giant=float((chi2_at(maps, *giant_offset, sigma, ra, dec) - C.min()) / scale))


def figure(maps, ra, dec, path):
    plt = style.apply()
    fig, axes = plt.subplots(1, len(maps), figsize=(3.0 * len(maps), 3.3))
    m0 = max(float(np.nanmax(np.abs(m["depth"] / m["err"]))) for m in maps)
    for ax, m in zip(axes, maps):
        im = ax.imshow(m["depth"] / m["err"], origin="lower", cmap=style.DIV, vmin=-m0, vmax=m0)
        ax.plot(*m["wcs"].all_world2pix(ra, dec, 0), "+", color=style.TEXT, ms=12, mew=1.6, label="target")
        ax.plot(*m["wcs"].all_world2pix(RA_GIANT, DEC_GIANT, 0), "x", color=style.TEXT, ms=8, mew=1.6, label="TIC 198206610")
        ax.contour(m["aperture"].astype(float), levels=[0.5], colors=[style.TEXT2], linewidths=0.9)
        ax.set_title(f"Sector {m['sector']}")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
    axes[0].legend(loc="upper left", fontsize=7, frameon=True, framealpha=0.85)
    fig.colorbar(im, ax=list(axes), shrink=0.8, label="transit depth / error")
    fig.savefig(path)
    plt.close(fig)


def main():
    rec = next(r for r in vetting.candidates([TIC]))
    P, t0, dur = rec["period"], rec["t0"], rec["duration_h"] / 24
    out = read_json(cfg.PRODUCTS / str(TIC) / "search.json")
    lc = lightcurves.load_stitched(TIC, verbose=False)
    v = vetting.signal_lightcurve(lc, out, rec, dict(period=P, t0=t0, duration_d=dur))
    ra, dec = rec["star"]["ra"], rec["star"]["dec"]
    transits = []
    for n in range(int((v["t"][0] - t0) // P), int((v["t"][-1] - t0) // P) + 2):
        j = np.abs(v["t"] - t0 - n * P) < dur / 2
        if j.any():
            transits.append((t0 + n * P, int(np.median(v["sector"][j]))))
    offset = ((RA_GIANT - ra) * np.cos(np.radians(dec)) * 3600, (DEC_GIANT - dec) * 3600)
    maps = depth_maps(transits, dur, out["known"])
    sectors = {s for _, s in transits}
    binary = neighbour_lightcurve(BINARY, sectors)
    depths = [(s, *depth_at(*binary[s][:2], tc, dur)) for tc, s in transits if s in binary]
    res = dict(tic=TIC,
               giant=dict(tic=GIANT, separation_arcsec=float(np.hypot(*offset)),
                          leakage=leakage(neighbour_lightcurve(GIANT, sectors), v, transits, dur),
                          localisation=[localise(maps, s, ra, dec, offset) for s in PRF_SIGMA_PX]),
               eclipsing_binary=dict(tic=BINARY, transit_times=[dict(sector=s, depth_ppm=d * 1e6, err_ppm=e * 1e6)
                                                                for s, d, e in depths if np.isfinite(d)]))
    write_json(cfg.RESULTS / str(TIC) / "neighbours.json", res)
    figure(maps, ra, dec, cfg.RESULTS / str(TIC) / "neighbours.png")
    for r in res["giant"]["leakage"]:
        print(f"sector {r['sector']}: scatter of the giant {r['scatter_ppm']:.0f} ppm, its depth at the transit time "
              f"{r['depth_giant_ppm']:.0f} ppm, leakage {r['leakage']:.3f} +- {r['leakage_err']:.3f}, "
              f"leaked depth {r['leaked_depth_ppm']:.0f} ppm")
    for r in res["giant"]["localisation"]:
        print(f"PRF sigma {r['prf_sigma_px']} px: {r['detection_sigma_at_target']:.1f} sigma at the target in {r['n_transits']} "
              f"transits, best position {r['best_offset_arcsec']:.0f} arcsec away; dchi2 {r['dchi2_target']:.1f} at the target, "
              f"{r['dchi2_giant']:.1f} at the giant")
    for r in res["eclipsing_binary"]["transit_times"]:
        print(f"sector {r['sector']}: depth of the eclipsing binary at the transit time {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm")


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    main()
