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


NULL_OFFSETS = (3.5, 5.0, 6.5, 8.0, 9.5, 11.0)      # in units of the transit duration, both signs


def difference_image(tic: int, sector: int, cand: dict, masks: list[dict], ra: float, dec: float,
                     inject: dict | None = None) -> dict | None:
    """Mean out-of-transit minus mean in-transit image for one sector.

    Out-of-transit frames are taken symmetrically on both sides of each
    transit (1-2.5 durations from mid-transit) so slow trends cancel.

    The per-pixel noise is measured, not assumed: the same stacking is
    repeated at control epochs shifted by +-3.5 ... +-11 durations from every
    transit ("null" difference images). Their pixel-wise scatter includes the
    pointing-jitter dipoles that dominate the difference images of bright
    stars and that a white-noise estimate misses entirely.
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
    # use only cadences that survive in the PDCSAP light curve: SPOC drops scattered-light
    # stretches there that the TPF quality mask keeps, and those put large background
    # gradients into a difference image
    lc = lcio.load_stitched(tic)
    lt = np.sort(lc["time"][lc["sector"] == sector])
    if len(lt):
        k = np.clip(np.searchsorted(lt, t), 1, len(lt) - 1)
        good &= np.minimum(np.abs(t - lt[k - 1]), np.abs(t - lt[k])) < 0.5 / 1440.0
    dumps = np.asarray(lc.get("dump_times", []), float)
    t, flux = t[good], flux[good]
    period, t0, dur = cand.get("period", np.nan), cand["t0"], cand["duration_d"]
    periodic = bool(np.isfinite(period) and period > 0)
    if inject is not None:
        # validation only: add a PRF-shaped dimming of `depth` x (target flux) at a
        # sky offset (east, north) from the target during the candidate's transits
        px0, py0 = tpf.wcs.all_world2pix([[ra, dec]], 0)[0]
        cdm = tpf.wcs.pixel_scale_matrix * 3600.0
        dx, dy = np.linalg.inv(cdm) @ np.array([inject["east"], inject["north"]])
        yy0, xx0 = np.mgrid[: flux.shape[1], : flux.shape[2]]
        g = np.exp(-0.5 * ((xx0 - px0 - dx) ** 2 + (yy0 - py0 - dy) ** 2) / 0.75 ** 2)
        g /= g.sum()
        ftot = float(np.nansum(np.nanmedian(flux, axis=0)[np.asarray(tpf.pipeline_mask, bool)]))
        intr = dt.transit_mask(t, period, t0, dur, 1.0)
        flux = flux.copy()
        flux[intr] -= inject["depth"] * ftot * g
    known = np.zeros(len(t), bool)
    for k in masks:
        known |= dt.transit_mask(t, k["period"], k["t0"], k["duration_d"], 1.5)
    if periodic:
        n0 = np.arange(np.floor((t[0] - t0) / period) - 1, np.ceil((t[-1] - t0) / period) + 2)
        centres = t0 + n0 * period
        out_hi = min(2.5 * dur, 0.45 * period)
    else:
        centres = np.array([t0])
        out_hi = 2.5 * dur
    out_lo = min(1.0 * dur, 0.6 * out_hi)
    expect = 0.8 * dur / dt.sector_cadence(lc).get(int(sector), 2.0 / 1440.0)
    usable = ~known

    def one(tc):
        """(oot, diff, n_in, n_out) for an event centred at tc, or None."""
        x = t - tc
        # the pointing settles at a slightly different place after a momentum dump: a window
        # that straddles one gives a dipole on the star, so such events are not used
        if len(dumps) and np.any(np.abs(dumps - tc) < out_hi + 0.01):
            return None
        i = (np.abs(x) < 0.4 * dur) & usable
        left = (x < -out_lo) & (x > -out_hi) & usable
        right = (x > out_lo) & (x < out_hi) & usable
        if (i.sum() < max(0.6 * expect, 2) or left.sum() < max(0.3 * expect, 2)
                or right.sum() < max(0.3 * expect, 2)):
            return None
        # equal weight to both sides so that a linear trend cancels
        oot = 0.5 * (np.nanmean(flux[left], axis=0) + np.nanmean(flux[right], axis=0))
        return oot, oot - np.nanmean(flux[i], axis=0), int(i.sum()), int(left.sum() + right.sum())

    real = [(tc, one(tc)) for tc in centres if t[0] < tc < t[-1]]
    real = [(tc, r) for tc, r in real if r is not None]
    if not real:
        return None
    stack = (lambda a: np.nanmedian(a, axis=0)) if len(real) >= 5 else (lambda a: np.nanmean(a, axis=0))
    diff = stack([r[1] for _, r in real])
    oot = np.nanmean([r[0] for _, r in real], axis=0)
    n_in, n_out = sum(r[2] for _, r in real), sum(r[3] for _, r in real)
    tcs = np.array([tc for tc, _ in real])
    # white-noise floor from first differences of each pixel
    d1 = np.diff(flux, axis=0)
    sig_pix = 1.4826 * np.nanmedian(np.abs(d1 - np.nanmedian(d1, axis=0)), axis=0) / np.sqrt(2)
    err_white = sig_pix * np.sqrt(1.0 / n_in + 1.0 / n_out)
    bad = ~np.isfinite(err_white) | (err_white <= 0)
    if bad.any():
        err_white[bad] = np.nanmedian(err_white[~bad])
    # null stacks: same number of events, shifted epochs that avoid every real transit
    nulls = []
    for q in NULL_OFFSETS:
        for sgn in (-1, 1):
            st = []
            for tc in tcs:
                tn = tc + sgn * q * dur
                if periodic:
                    dist = np.min(np.abs((tn - t0 + 0.5 * period) % period - 0.5 * period))
                    if dist < 3.4 * dur:
                        continue
                r = one(tn)
                if r is not None:
                    st.append(r[1])
            if len(st) >= max(1, int(np.ceil(0.5 * len(tcs)))):
                # scale to the same number of stacked events as the real image
                nulls.append(stack(st) * np.sqrt(len(st) / len(tcs)))
    n_null = len(nulls)
    if n_null >= 5:
        err_null = np.nanstd(np.array(nulls), axis=0, ddof=1)
        err = np.sqrt(np.maximum(err_white ** 2, err_null ** 2))
        noise_model = f"empirical ({n_null} null images)"
    else:
        err = err_white * 2.0           # no room for nulls: inflate the white-noise estimate
        noise_model = "white noise x2 (too few null epochs)"
    snr_img = diff / err

    try:
        px, py = tpf.wcs.all_world2pix([[ra, dec]], 0)[0]
    except Exception:  # noqa: BLE001
        py, px = np.unravel_index(np.nanargmax(oot), oot.shape)
    try:
        cd = tpf.wcs.pixel_scale_matrix * 3600.0          # arcsec / px: (east, north) = cd @ (dx, dy)
    except Exception:  # noqa: BLE001
        cd = np.array([[-TESS_PIX_ARCSEC, 0], [0, TESS_PIX_ARCSEC]])
    ap = np.asarray(tpf.pipeline_mask, bool)
    ap_snr = float(np.nansum(diff[ap]) / np.sqrt(np.nansum(err[ap] ** 2))) if ap.any() else np.nan
    yy, xx = np.mgrid[: diff.shape[0], : diff.shape[1]]
    near = (np.hypot(xx - px, yy - py) < 4.5) & np.isfinite(snr_img)
    ftot = float(np.nansum((oot - np.nanpercentile(oot, 10))[ap])) if ap.any() else float(np.nansum(oot))
    res = dict(sector=int(sector), n_transits=len(real), n_in=n_in, n_out=n_out, n_null=n_null,
               nulls=np.array(nulls) if n_null else np.zeros((0,) + diff.shape), ftot=ftot,
               noise_model=noise_model, noise_inflation=float(np.nanmedian(err / err_white)),
               diff=diff, oot=oot, err=err, snr_img=snr_img, target_px=(float(px), float(py)),
               aperture=ap, aperture_snr=ap_snr, cd=np.asarray(cd).tolist(),
               peak_snr=float(np.nanmax(snr_img[near])) if near.any() else np.nan)
    f_oot = _gauss_fit(oot, np.full_like(oot, np.nanmedian(err)), px, py)
    if f_oot is not None:
        res.update(oot_xy=(float(f_oot[0]), float(f_oot[1])), oot_sigma=float(f_oot[3]))
    return res


def _sector_terms(r, E, N, box_px, dipole=True):
    """Per-sector sufficient statistics for the common-depth fit on the grid.

    Nuisance terms profiled out per sector: a background plane (const, x, y)
    and, with dipole=True, the two first derivatives of the PRF at the target,
    which is what a sub-millipixel pointing difference between the in- and
    out-of-transit frames looks like on a bright star.
    """
    diff, err = r["diff"], r["err"]
    px, py = r["target_px"]
    ox, oy = r.get("oot_xy", (px, py))
    if np.hypot(ox - px, oy - py) > 1.0:        # OOT fit wandered (crowding): trust the WCS
        ox, oy = px, py
    sig = float(np.clip(r.get("oot_sigma", 0.8), 0.5, 1.5))
    inv = np.linalg.inv(np.array(r["cd"]))
    yy, xx = np.mgrid[: diff.shape[0], : diff.shape[1]]
    sel = (np.hypot(xx - ox, yy - oy) < box_px) & np.isfinite(diff) & np.isfinite(err) & (err > 0)
    if sel.sum() < 16 or not np.isfinite(r["ftot"]) or r["ftot"] <= 0:
        return None
    e, x, y = err[sel], xx[sel] - ox, yy[sel] - oy
    w = 1 / e ** 2
    cols = [np.ones_like(x, float), x, y]
    if dipole:
        g0 = np.exp(-0.5 * (x ** 2 + y ** 2) / sig ** 2)
        cols += [x * g0, y * g0]
    B = np.array(cols).T                                   # (npix, nnuis)
    BW = B.T * w
    proj = np.linalg.solve(BW @ B, BW)                     # nuisance coefficients = proj @ vector
    dx = inv[0, 0] * E + inv[0, 1] * N
    dy = inv[1, 0] * E + inv[1, 1] * N
    g = np.exp(-0.5 * ((x[None, None, :] - dx[..., None]) ** 2
                       + (y[None, None, :] - dy[..., None]) ** 2) / sig ** 2)
    g *= r["ftot"] / (2 * np.pi * sig ** 2)          # flux deficit per unit fractional depth
    g = g - (g @ proj.T) @ B.T                        # profile out the nuisance terms
    return dict(sel=sel, w=w, g=g, Sgg=(w * g * g).sum(-1), B=B, proj=proj)


def _centred(img, t):
    d = img[t["sel"]]
    return d - t["B"] @ (t["proj"] @ d)


def _gain(terms, key, k=None):
    """chi2 improvement map of the one-source model; key='diff' or the k-th null."""
    Sgg = Sgd = 0.0
    for r, t in terms:
        if k is None:
            img = r[key]
        elif k < len(r["nulls"]):
            img = r["nulls"][k]
        else:
            continue
        Sgg = Sgg + t["Sgg"]
        Sgd = Sgd + (t["w"] * t["g"] * _centred(img, t)).sum(-1)
    if np.isscalar(Sgg):
        return None
    with np.errstate(invalid="ignore", divide="ignore"):
        A = np.where(Sgg > 0, Sgd / Sgg, 0.0)
        gain = np.where(A > 0, Sgd ** 2 / np.where(Sgg > 0, Sgg, np.inf), 0.0)
    return A, gain, Sgg


def joint_localisation(imgs: list[dict], half_width_arcsec=63.0, step_arcsec=3.0, box_px=4.5,
                       dipole=True) -> dict | None:
    """Fit ONE dimming source to the difference images of all sectors.

    Model per sector: depth * F_s * PRF(sky offset) + nuisance terms, where
    F_s is the target's flux in that sector and `depth` (fractional, common to
    all sectors) and the sky offset (east, north) are shared. A single shared
    depth matters: with a free non-negative amplitude per sector, noise alone
    adds up to a spurious "detection".

    Calibration: the same fit is applied to the control (null) difference
    images, which contain no transit. They give (1) the true uncertainty of
    the depth at the target position, (2) the largest "detection" and (3) the
    largest preference for an off-target position that noise alone produces.
    """
    g = np.arange(-half_width_arcsec, half_width_arcsec + 0.5 * step_arcsec, step_arcsec)
    E, N = np.meshgrid(g, g)
    terms = [(r, _sector_terms(r, E, N, box_px, dipole)) for r in imgs]
    terms = [(r, t) for r, t in terms if t is not None]
    if not terms:
        return None
    A, gain, Sgg = _gain(terms, "diff")
    i0 = (len(g) // 2, len(g) // 2)
    sig_formal = 1 / np.sqrt(Sgg[i0])
    a_null, g_null, t_null = [], [], []
    for k in range(max(len(r["nulls"]) for r, _ in terms)):
        out = _gain(terms, None, k)
        if out is None:
            continue
        Ak, gk, Sk = out
        f = Sk[i0] / Sgg[i0]                     # fraction of the full weight in this realisation
        if f < 0.5:
            continue
        a_null.append(float(Ak[i0] if Ak[i0] != 0 else 0.0) * np.sqrt(f))
        # signed depth for the scatter estimate
        a_null[-1] = float(sum((t["w"] * t["g"][i0] * _centred(r["nulls"][k], t)).sum()
                               for r, t in terms if k < len(r["nulls"])) / Sk[i0] * np.sqrt(f))
        g_null.append(float(gk.max()))
        t_null.append(float(gk.max() - gk[i0]))
    if len(a_null) >= 5:
        sig_emp = float(np.sqrt(np.mean(np.square(a_null))))
        infl = max(1.0, sig_emp / sig_formal)
        calib = f"{len(a_null)} null realisations"
    else:
        infl, calib = 3.0, "no nulls: errors inflated x3"
    gain = gain / infl ** 2
    g_null = [x / infl ** 2 for x in g_null]
    t_null = [x / infl ** 2 for x in t_null]
    j = np.unravel_index(np.argmax(gain), gain.shape)
    dchi = gain[j] - gain
    one = dchi < 2.30
    return dict(grid=g, dchi2=dchi, best_east=float(E[j]), best_north=float(N[j]),
                best_offset_arcsec=float(np.hypot(E[j], N[j])),
                radius_1sigma_arcsec=float(np.sqrt(one.sum() * step_arcsec ** 2 / np.pi)),
                dchi2_at_target=float(dchi[i0]),
                gain_max=float(gain[j]),
                detection_sigma=float(np.sqrt(max(gain[j], 0.0))),
                depth_at_target_ppm=float(A[i0] * 1e6),
                depth_at_target_err_ppm=float(sig_formal * infl * 1e6),
                depth_best_ppm=float(A[j] * 1e6),
                null_max_gain=float(max(g_null)) if g_null else float("nan"),
                null_max_dchi2_at_target=float(max(t_null)) if t_null else float("nan"),
                n_null=len(g_null),
                noise_inflation=float(infl), calibration=calib, n_sectors=len(terms))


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
    summary, loc = verdict(imgs, neighbours, min_detection_sigma)
    summary["sectors_tried"] = [int(s) for s in sectors]
    return summary, imgs, loc


def verdict(imgs: list[dict], neighbours=None, min_detection_sigma=4.0) -> tuple[dict, dict | None]:
    """Joint localisation of a list of difference images -> (summary with status/note, map)."""
    summary = dict(n_images=len(imgs), n_transits=int(sum(r["n_transits"] for r in imgs)))
    loc = joint_localisation(imgs) if imgs else None
    if loc is None:
        summary.update(status="n/a", note="no usable difference images")
        return summary, None
    summary.update({k: v for k, v in loc.items() if k not in ("grid", "dchi2")})
    # thresholds: the formal 3-sigma values, raised to whatever the control images of this
    # very star reach by chance (largest "detection" / largest off-target preference)
    nmax = lambda v: v if np.isfinite(v) else 0.0   # noqa: E731
    off_thr = max(DCHI2_3SIGMA_2D, nmax(loc["null_max_dchi2_at_target"]))
    det_thr = max(min_detection_sigma ** 2, nmax(loc["null_max_gain"]))
    summary.update(offset_threshold_dchi2=float(off_thr), detection_threshold_gain=float(det_thr),
                   n_events_used=int(sum(r["n_transits"] for r in imgs)))
    not_excluded = []
    for nb in neighbours or []:
        dc = dchi2_at(loc, nb["d_east_arcsec"], nb["d_north_arcsec"])
        if dc < off_thr:
            not_excluded.append(dict(tic=nb["tic"], sep_arcsec=nb["sep_arcsec"], tmag=nb["tmag"],
                                     dchi2=round(dc, 1)))
    summary["neighbours_not_excluded"] = not_excluded
    if loc["gain_max"] < det_thr:
        summary["neighbours_not_excluded"] = []      # no localisation -> nothing is excluded or not
        summary["n_neighbours_tested"] = len(neighbours or [])
        summary.update(status="n/a", note=(
            f"signal too weak at pixel level with {loc['n_sectors']} sectors / "
            f"{summary['n_events_used']} dump-free events combined "
            f"(difference-image detection {loc['detection_sigma']:.1f} sigma, needs "
            f"{np.sqrt(det_thr):.1f}; depth at target "
            f"{loc['depth_at_target_ppm']:.0f}+-{loc['depth_at_target_err_ppm']:.0f} ppm); no localisation"))
        return summary, loc
    on_target = loc["dchi2_at_target"] < off_thr
    # leave-one-sector-out: an off-target verdict must not hinge on one sector
    jack = []
    if len(imgs) >= 3:
        for k in range(len(imgs)):
            lk_ = joint_localisation(imgs[:k] + imgs[k + 1:])
            if lk_ is not None:
                jack.append(dict(dropped=imgs[k]["sector"], offset=lk_["best_offset_arcsec"],
                                 east=lk_["best_east"], north=lk_["best_north"],
                                 dchi2_at_target=lk_["dchi2_at_target"]))
    summary["jackknife"] = jack
    if jack:
        e_, n_ = np.array([j["east"] for j in jack]), np.array([j["north"] for j in jack])
        nj = len(jack)
        summary["jackknife_err_arcsec"] = float(np.sqrt((nj - 1) / nj * (np.sum((e_ - e_.mean()) ** 2)
                                                                        + np.sum((n_ - n_.mean()) ** 2))))
        robust_off = all(j["dchi2_at_target"] >= off_thr for j in jack)
        if not on_target and not robust_off:
            on_target = True
            summary["offset_not_robust"] = True
    note = (f"difference images ({loc['n_sectors']} sectors, {summary['n_transits']} dump-free transits, "
            f"{loc['detection_sigma']:.1f} sigma): best source position {loc['best_offset_arcsec']:.0f} arcsec "
            f"from target (1-sigma radius ~{loc['radius_1sigma_arcsec']:.0f} arcsec); "
            f"target position dchi2={loc['dchi2_at_target']:.1f} (off-target threshold {off_thr:.1f}); depth at target "
            f"{loc['depth_at_target_ppm']:.0f}+-{loc['depth_at_target_err_ppm']:.0f} ppm "
            f"(correlated-noise inflation x{loc['noise_inflation']:.1f})")
    if jack:
        note += f"; leave-one-sector-out scatter of the position {summary['jackknife_err_arcsec']:.0f} arcsec"
    if summary.get("offset_not_robust"):
        note += " (formal offset from the target is not robust: it disappears when one sector is left out)"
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
    return summary, loc
