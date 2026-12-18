"""Pixel-level checks from target pixel files: difference images and centroids."""
from __future__ import annotations

import warnings

import numpy as np
from scipy.optimize import least_squares

from . import detrend as dt, lcio

TESS_PIX_ARCSEC = 21.0
MAX_SIGMA = 3.0
MIN_FAIL_ARCSEC = 10.5          # never fail on an offset smaller than half a pixel
SYS_FLOOR_PX = 0.1              # systematic floor on centroid precision


def _gauss_fit(img, err, x0, y0, box=2):
    """Fit a circular Gaussian + constant to img around (x0, y0) (pixel indices).
    Returns (x, y, amp, sigma, bkg) or None."""
    ny, nx = img.shape
    xi, yi = int(round(x0)), int(round(y0))
    xs = slice(max(xi - box, 0), min(xi + box + 1, nx))
    ys = slice(max(yi - box, 0), min(yi + box + 1, ny))
    yy, xx = np.mgrid[ys, xs]
    z, e = img[ys, xs], err[ys, xs]
    ok = np.isfinite(z) & np.isfinite(e) & (e > 0)
    if ok.sum() < 8:
        return None

    def resid(p):
        x, y, a, s, b = p
        m = a * np.exp(-0.5 * ((xx - x) ** 2 + (yy - y) ** 2) / s ** 2) + b
        return ((z - m) / e)[ok]

    a0 = float(np.nanmax(z) - np.nanmedian(z))
    p0 = [x0, y0, max(a0, 1e-6), 0.8, float(np.nanmedian(z))]
    lo = [xs.start - 0.5, ys.start - 0.5, 0.0, 0.45, -np.inf]
    hi = [xs.stop - 0.5, ys.stop - 0.5, np.inf, 1.6, np.inf]
    p0[0] = float(np.clip(p0[0], lo[0] + 1e-3, hi[0] - 1e-3))
    p0[1] = float(np.clip(p0[1], lo[1] + 1e-3, hi[1] - 1e-3))
    try:
        r = least_squares(resid, p0, bounds=(lo, hi))
    except Exception:  # noqa: BLE001
        return None
    return r.x


def difference_image(tic: int, sector: int, cand: dict, masks: list[dict], ra: float, dec: float,
                     n_mc=200, seed=0) -> dict | None:
    """Mean out-of-transit minus mean in-transit image for one sector.

    Out-of-transit frames are taken symmetrically on both sides of each
    transit (1-2.5 durations from mid-transit) so slow trends cancel.
    """
    import lightkurve as lk

    path = lcio.download_tpf(tic, sector)
    if path is None:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tpf = lk.read(path, quality_bitmask="default")
    t = np.asarray(tpf.time.value, float)
    flux = np.asarray(tpf.flux.value, float)
    good = np.isfinite(t) & np.isfinite(flux).any(axis=(1, 2))
    t, flux = t[good], flux[good]
    period, t0, dur = cand.get("period", np.nan), cand["t0"], cand["duration_d"]
    known = np.zeros(len(t), bool)
    for k in masks:
        known |= dt.transit_mask(t, k["period"], k["t0"], k["duration_d"], 1.5)
    if np.isfinite(period) and period > 0:
        n = np.round((t - t0) / period).astype(int)
        x = t - t0 - n * period
    else:
        n, x = np.zeros(len(t), int), t - t0
    out_hi = 2.5 * dur if not np.isfinite(period) else min(2.5 * dur, 0.45 * period)
    inn = (np.abs(x) < 0.4 * dur) & ~known
    out = (np.abs(x) > min(1.0 * dur, 0.6 * out_hi)) & (np.abs(x) < out_hi) & ~known
    expect = 0.8 * dur / (2.0 / 1440.0)
    diffs, oots, used = [], [], []
    for k in np.unique(n[inn]):
        i, o = inn & (n == k), out & (n == k)
        left, right = o & (x < 0), o & (x > 0)
        if i.sum() < 0.6 * expect or left.sum() < 0.3 * expect or right.sum() < 0.3 * expect:
            continue
        # equal weight to both sides so that a linear trend cancels
        oot = 0.5 * (np.nanmean(flux[left], axis=0) + np.nanmean(flux[right], axis=0))
        diffs.append(oot - np.nanmean(flux[i], axis=0))
        oots.append(oot)
        used.append(int(k))
    if not diffs:
        return None
    diff = np.nanmean(diffs, axis=0)
    oot = np.nanmean(oots, axis=0)
    # per-pixel noise of the difference image from the temporal scatter of each pixel
    # (first differences -> insensitive to slow trends)
    d1 = np.diff(flux, axis=0)
    sig_pix = 1.4826 * np.nanmedian(np.abs(d1 - np.nanmedian(d1, axis=0)), axis=0) / np.sqrt(2)
    n_in = max(int(np.sum(inn & np.isin(n, used))), 1)
    n_out = max(int(np.sum(out & np.isin(n, used))), 1)
    err = sig_pix * np.sqrt(1.0 / n_in + 1.0 / n_out)
    err[~np.isfinite(err) | (err <= 0)] = np.nanmedian(err[np.isfinite(err) & (err > 0)])
    snr_img = diff / err

    # catalogue position of the target in pixel indices
    try:
        px, py = tpf.wcs.all_world2pix([[ra, dec]], 0)[0]
    except Exception:  # noqa: BLE001
        py, px = np.unravel_index(np.nanargmax(oot), oot.shape)
    ap = np.asarray(tpf.pipeline_mask, bool)
    ap_snr = float(np.nansum(diff[ap]) / np.sqrt(np.nansum(err[ap] ** 2))) if ap.any() else np.nan

    f_oot = _gauss_fit(oot, np.full_like(oot, np.nanmedian(err)), px, py)
    try:
        cd = tpf.wcs.pixel_scale_matrix * 3600.0          # arcsec / px: (east, north) = cd @ (dx, dy)
    except Exception:  # noqa: BLE001
        cd = np.array([[-TESS_PIX_ARCSEC, 0], [0, TESS_PIX_ARCSEC]])
    # start the difference-image fit at its brightest pixel near the target
    yy, xx = np.mgrid[: diff.shape[0], : diff.shape[1]]
    near = (np.hypot(xx - px, yy - py) < 4.5) & np.isfinite(snr_img)
    res = dict(sector=int(sector), n_transits=len(used), n_in=n_in, n_out=n_out,
               diff=diff, oot=oot, err=err, snr_img=snr_img, target_px=(float(px), float(py)),
               aperture=ap, aperture_snr=ap_snr, cd=cd.tolist(),
               peak_snr=float(np.nanmax(snr_img[near])) if near.any() else np.nan)
    if f_oot is not None:
        res.update(oot_xy=(float(f_oot[0]), float(f_oot[1])), oot_sigma=float(f_oot[3]))
    if not near.any():
        return res
    jy, jx = np.unravel_index(np.nanargmax(np.where(near, snr_img, -np.inf)), diff.shape)
    f_diff = _gauss_fit(diff, err, jx, jy)
    if f_diff is None or f_oot is None:
        return res
    rng = np.random.default_rng(seed + sector)
    mc = []
    for _ in range(n_mc):
        f = _gauss_fit(diff + rng.normal(0, err), err, jx, jy)
        if f is not None:
            mc.append(f[:2])
    mc = np.array(mc) if mc else np.zeros((0, 2))
    ex = float(np.hypot(np.std(mc[:, 0]), SYS_FLOOR_PX)) if len(mc) > 10 else np.nan
    ey = float(np.hypot(np.std(mc[:, 1]), SYS_FLOOR_PX)) if len(mc) > 10 else np.nan

    def sky(dx, dy):
        v = cd @ np.array([dx, dy])
        return float(v[0]), float(v[1])       # (east, north) arcsec

    res.update(
        oot_sigma=float(f_oot[3]),
        diff_xy=(float(f_diff[0]), float(f_diff[1])), oot_xy=(float(f_oot[0]), float(f_oot[1])),
        xy_err=(ex, ey),
        off_oot_px=(float(f_diff[0] - f_oot[0]), float(f_diff[1] - f_oot[1])),
        off_cat_px=(float(f_diff[0] - px), float(f_diff[1] - py)),
        off_oot_sky=sky(f_diff[0] - f_oot[0], f_diff[1] - f_oot[1]),
        off_cat_sky=sky(f_diff[0] - px, f_diff[1] - py),
        err_sky=tuple(float(abs(v)) for v in (np.abs(cd) @ np.array([ex, ey]))),
        cd=cd.tolist(),
    )
    return res


def joint_localisation(imgs: list[dict], half_width_arcsec=84.0, step_arcsec=3.0, box_px=4.5) -> dict | None:
    """Fit ONE sky offset (east, north) of the dimming source to the difference
    images of all sectors simultaneously.

    Per sector the model is amp * Gaussian(PRF width from that sector's
    out-of-transit image) + constant, with amp and constant solved linearly;
    the only non-linear parameters are the common sky offsets, which are
    mapped on a grid. Returns the chi2 map and derived quantities.
    """
    g = np.arange(-half_width_arcsec, half_width_arcsec + 0.5 * step_arcsec, step_arcsec)
    E, N = np.meshgrid(g, g)
    chi = np.zeros_like(E)
    chi_null = 0.0
    used = 0
    for r in imgs:
        diff, err = r["diff"], r["err"]
        px, py = r["target_px"]
        ox, oy = r.get("oot_xy", (px, py))
        if np.hypot(ox - px, oy - py) > 1.0:        # OOT fit wandered (crowding): trust the WCS
            ox, oy = px, py
        sig = float(np.clip(r.get("oot_sigma", 0.8), 0.5, 1.5))
        cd = np.array(r.get("cd", [[-TESS_PIX_ARCSEC, 0], [0, TESS_PIX_ARCSEC]]))
        inv = np.linalg.inv(cd)
        yy, xx = np.mgrid[: diff.shape[0], : diff.shape[1]]
        sel = (np.hypot(xx - ox, yy - oy) < box_px) & np.isfinite(diff) & np.isfinite(err) & (err > 0)
        if sel.sum() < 12:
            continue
        used += 1
        d, e, x, y = diff[sel], err[sel], xx[sel], yy[sel]
        w = 1 / e ** 2
        dx = inv[0, 0] * E + inv[0, 1] * N
        dy = inv[1, 0] * E + inv[1, 1] * N
        gm = np.exp(-0.5 * ((x[None, None, :] - ox - dx[..., None]) ** 2
                            + (y[None, None, :] - oy - dy[..., None]) ** 2) / sig ** 2)
        # weighted linear least squares for d = a*g + b at every grid point
        Sw, Sd = w.sum(), (w * d).sum()
        Sg, Sgg, Sgd = (w * gm).sum(-1), (w * gm * gm).sum(-1), (w * gm * d).sum(-1)
        det = Sgg * Sw - Sg ** 2
        with np.errstate(invalid="ignore", divide="ignore"):
            a = (Sgd * Sw - Sg * Sd) / det
        b0 = Sd / Sw
        c0 = float((w * (d - b0) ** 2).sum())
        a = np.where(np.isfinite(a) & (a > 0), a, 0.0)       # a dimming source only
        b = (Sd - a * Sg) / Sw
        c = (w * d * d).sum() - 2 * a * Sgd - 2 * b * Sd + a * a * Sgg + 2 * a * b * Sg + b * b * Sw
        chi += np.where(a > 0, c, c0)
        chi_null += c0
    if used == 0:
        return None
    j = np.unravel_index(np.argmin(chi), chi.shape)
    cmin = float(chi[j])
    i0 = (len(g) // 2, len(g) // 2)
    dchi = chi - cmin
    one = dchi < 2.30
    r1 = float(np.sqrt(one.sum() * step_arcsec ** 2 / np.pi))        # equivalent 1-sigma radius
    return dict(grid=g, dchi2=dchi, best_east=float(E[j]), best_north=float(N[j]),
                best_offset_arcsec=float(np.hypot(E[j], N[j])), radius_1sigma_arcsec=r1,
                dchi2_at_target=float(dchi[i0]), detection_sigma=float(np.sqrt(max(chi_null - cmin, 0.0))),
                n_sectors=used)


def dchi2_at(loc: dict, east, north):
    g = loc["grid"]
    if abs(east) > g[-1] or abs(north) > g[-1]:
        return np.inf
    i = int(np.argmin(np.abs(g - north)))
    j = int(np.argmin(np.abs(g - east)))
    return float(loc["dchi2"][i, j])


DCHI2_3SIGMA_2D = 11.83


def test_difference_images(tic, sectors, cand, masks, ra, dec, neighbours=None,
                           min_detection_sigma=4.0) -> tuple[dict, list, dict | None]:
    """Pixel-level localisation of the dimming source from all given sectors.

    neighbours: list of dicts with d_east_arcsec, d_north_arcsec, tic, tmag
    (stars bright enough to cause the signal); each is tested against the
    localisation map.
    """
    imgs = []
    for s in sectors:
        try:
            r = difference_image(tic, s, cand, masks, ra, dec)
        except Exception as e:  # noqa: BLE001
            print(f"      difference image failed for sector {s}: {e!r}")
            r = None
        if r is not None:
            imgs.append(r)
    summary = dict(sectors_tried=[int(s) for s in sectors], n_images=len(imgs),
                   n_transits=int(sum(r["n_transits"] for r in imgs)))
    loc = joint_localisation(imgs) if imgs else None
    if loc is None:
        summary.update(status="n/a", note="no usable difference images")
        return summary, imgs, None
    summary.update({k: v for k, v in loc.items() if k not in ("grid", "dchi2")})
    not_excluded = []
    for nb in neighbours or []:
        dc = dchi2_at(loc, nb["d_east_arcsec"], nb["d_north_arcsec"])
        if dc < DCHI2_3SIGMA_2D:
            not_excluded.append(dict(tic=nb["tic"], sep_arcsec=nb["sep_arcsec"], tmag=nb["tmag"],
                                     dchi2=round(dc, 1)))
    summary["neighbours_not_excluded"] = not_excluded
    if loc["detection_sigma"] < min_detection_sigma:
        summary.update(status="n/a", note=(
            f"signal too weak at pixel level even with {loc['n_sectors']} sectors combined "
            f"(difference-image detection {loc['detection_sigma']:.1f} sigma); no localisation"))
        return summary, imgs, loc
    on_target = loc["dchi2_at_target"] < DCHI2_3SIGMA_2D
    note = (f"difference images ({loc['n_sectors']} sectors, {summary['n_transits']} transits, "
            f"{loc['detection_sigma']:.1f} sigma): best source position {loc['best_offset_arcsec']:.0f} arcsec "
            f"from target (1-sigma radius ~{loc['radius_1sigma_arcsec']:.0f} arcsec); "
            f"target position dchi2={loc['dchi2_at_target']:.1f}")
    if not on_target:
        status = "fail"
        note += " -> source is NOT on the target"
    elif not_excluded:
        status = "warn"
        note += (f"; on target within 3 sigma but {len(not_excluded)} neighbour(s) bright enough to cause "
                 f"the signal cannot be excluded (nearest at {min(n['sep_arcsec'] for n in not_excluded):.0f} arcsec)")
    else:
        status = "pass"
        note += "; consistent with the target, all capable neighbours excluded at 3 sigma"
    summary.update(status=status, note=note)
    return summary, imgs, loc
