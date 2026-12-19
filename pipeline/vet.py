"""Vetting tests for periodic candidates and single events.

Every test returns a dict with at least
    status : "pass" | "fail" | "warn" | "n/a"
    note   : one-line human-readable summary
plus the numbers behind the decision. Thresholds live at the top of the file.
"""
from __future__ import annotations

import warnings

import numpy as np
from scipy.optimize import least_squares

from . import config as cfg, detrend as dt, inject

# ---- thresholds -----------------------------------------------------------
ODD_EVEN_MAX_SIGMA = 3.0
SECONDARY_MAX_SIGMA = 3.0
SHAPE_DCHI2 = 9.0               # delta-chi2 needed to prefer grazing / reject TIC density
SECTOR_DOMINANCE_MAX = 0.5      # max share of sum(S/N^2) from one sector
TRANSIT_DOMINANCE_MAX = 0.5     # ... from one transit (only meaningful for few transits)
SECTOR_CHI2_MAX = 2.5           # reduced chi2 of per-sector depths about their mean
DUMP_WINDOW_D = 0.1             # transit centre within this (+dur/2) of a momentum dump
EDGE_WINDOW_D = 0.5             # transit centre within this of a data-gap edge (after 0.25 d edge cut)
SYSTEMATIC_FRAC_MAX = 0.5       # max S/N^2 share from transits near dumps or edges
CENTROID_MAX_SIGMA = 3.0
TESS_PIX_ARCSEC = 21.0


def _res(status, note, **kw):
    return dict(status=status, note=note, **kw)


# --------------------------------------------------------------------------
# data preparation for a candidate
# --------------------------------------------------------------------------
def vet_lightcurve(lc: dict, masks: list[dict], cand: dict, other: list[dict] | None = None,
                   other_soft: list[dict] | None = None):
    """Native-cadence flattened light curve for vetting one candidate.

    The detrending masks the known planet AND the candidate (so the biweight
    cannot distort the candidate's transit shape); known-planet cadences and
    cadences of other detected signals are then removed.

    `other` are signals that were already masked when this candidate was found
    (earlier search iterations): their cadences are removed everywhere, as in
    the search.  `other_soft` are signals found alongside or after it: their
    cadences are removed only OUTSIDE the candidate's own transit windows,
    because a weaker peak that shares one of the candidate's events must not
    delete that event from the candidate's vetting.
    """
    t, sec = lc["time"], lc["sector"]
    m_known = np.zeros(len(t), bool)
    for k in masks:
        m_known |= dt.transit_mask(t, k["period"], k["t0"], k["duration_d"], cfg.KNOWN_MASK_PAD)
    m_cand = dt.transit_mask(t, cand.get("period", np.nan), cand["t0"], cand["duration_d"], 2.0)
    m_other = np.zeros(len(t), bool)
    for o in other or []:
        m_other |= dt.transit_mask(t, o["period"], o["t0"], o["duration_d"], 2.0)
    m_soft = np.zeros(len(t), bool)
    for o in other_soft or []:
        m_soft |= dt.transit_mask(t, o["period"], o["t0"], o["duration_d"], 2.0)
    m_other |= m_soft & ~m_cand
    flat, trend = dt.detrend(t, lc["flux"], sec, mask=m_known | m_cand | m_other)
    keep = dt.clip_upward(t, flat, sec) & ~m_known & ~m_other
    sig = np.zeros(len(t))
    for s in np.unique(sec):
        j = sec == s
        sig[j] = dt.robust_sigma(flat[j & keep])
    return dict(t=t[keep], f=flat[keep], sector=sec[keep], sigma=sig[keep], cad=dt.point_cadence(lc)[keep],
                keep=keep, flat_all=flat, trend=trend, m_known=m_known, m_cand=m_cand)


def transit_events(v: dict, period, t0, dur, y=None):
    """Per-transit depth (local out-of-transit mean minus in-transit mean).

    Returns dict of arrays over transit epochs that have enough data:
      n, tc, depth, err, n_in, n_out, sector
    """
    t = v["t"]
    y = v["f"] if y is None else y
    if np.isfinite(period) and period > 0:
        n = np.round((t - t0) / period).astype(int)
        x = t - t0 - n * period
        out_hi = min(3.0 * dur, 0.45 * period)
    else:
        n = np.zeros(len(t), int)
        x = t - t0
        out_hi = 3.0 * dur
    inn = np.abs(x) < 0.5 * dur
    out = (np.abs(x) > min(1.0 * dur, 0.6 * out_hi)) & (np.abs(x) < out_hi)
    n0 = n.min()
    k = n - n0
    size = k.max() + 1
    good = np.isfinite(y)
    n_in = np.bincount(k[inn & good], minlength=size)
    n_out = np.bincount(k[out & good], minlength=size)
    s_in = np.bincount(k[inn & good], y[inn & good], minlength=size)
    s_out = np.bincount(k[out & good], y[out & good], minlength=size)
    sig = np.bincount(k[inn & good], v["sigma"][inn & good], minlength=size)
    secs = np.bincount(k[inn & good], v["sector"][inn & good].astype(float), minlength=size)
    # an epoch counts if at least half of the transit window, and as much of the flanks, has data.
    # Coverage is measured in time (points x their cadence) so that 2-min and FFI data are treated alike.
    cad = v["cad"] if "cad" in v else np.full(len(t), 2.0 / 1440.0)
    t_in = np.bincount(k[inn & good], cad[inn & good], minlength=size)
    t_out = np.bincount(k[out & good], cad[out & good], minlength=size)
    ok = (t_in >= 0.5 * dur) & (t_out >= 0.5 * dur) & (n_in >= 2) & (n_out >= 2)
    ok &= (n_in >= 3) | (t_in >= 0.75 * dur)       # two points only where they nearly fill the window
    idx = np.where(ok)[0]
    depth = s_out[idx] / n_out[idx] - s_in[idx] / n_in[idx]
    sigma = sig[idx] / n_in[idx]
    err = sigma * np.sqrt(1.0 / n_in[idx] + 1.0 / n_out[idx])
    nn = idx + n0
    tc = t0 + nn * period if np.isfinite(period) and period > 0 else np.full(len(idx), t0)
    return dict(n=nn, tc=tc, depth=depth, err=err, n_in=n_in[idx], n_out=n_out[idx],
                sector=np.round(secs[idx] / n_in[idx]).astype(int))


def wmean(d, e):
    """Weighted mean and its error, the error inflated by sqrt(chi2_red) when
    the scatter exceeds the formal errors (red noise)."""
    d, e = np.asarray(d, float), np.asarray(e, float)
    if len(d) == 0:
        return np.nan, np.nan, np.nan
    w = 1.0 / e ** 2
    m = np.sum(w * d) / np.sum(w)
    err = 1.0 / np.sqrt(np.sum(w))
    chi2r = np.sum(w * (d - m) ** 2) / (len(d) - 1) if len(d) > 1 else np.nan
    if np.isfinite(chi2r) and chi2r > 1:
        err *= np.sqrt(chi2r)
    return m, err, chi2r


# --------------------------------------------------------------------------
# tests on the light curve
# --------------------------------------------------------------------------
def test_odd_even(ev: dict):
    odd, even = ev["n"] % 2 != 0, ev["n"] % 2 == 0
    if odd.sum() < 2 or even.sum() < 2:
        do = wmean(ev["depth"][odd], ev["err"][odd])
        de = wmean(ev["depth"][even], ev["err"][even])
        return _res("n/a", f"too few transits for odd/even ({odd.sum()} odd, {even.sum()} even)",
                    n_odd=int(odd.sum()), n_even=int(even.sum()),
                    depth_odd_ppm=_ppm(do[0]), depth_even_ppm=_ppm(de[0]))
    do, eo, _ = wmean(ev["depth"][odd], ev["err"][odd])
    de, ee, _ = wmean(ev["depth"][even], ev["err"][even])
    sig = abs(do - de) / np.hypot(eo, ee)
    st = "pass" if sig < ODD_EVEN_MAX_SIGMA else "fail"
    return _res(st, f"odd {do * 1e6:.0f}+-{eo * 1e6:.0f} ppm, even {de * 1e6:.0f}+-{ee * 1e6:.0f} ppm "
                    f"({sig:.1f} sigma)",
                depth_odd_ppm=_ppm(do), depth_odd_err_ppm=_ppm(eo), depth_even_ppm=_ppm(de),
                depth_even_err_ppm=_ppm(ee), sigma=float(sig),
                n_odd=int(odd.sum()), n_even=int(even.sum()))


def _ppm(x):
    return float(x * 1e6) if x is not None and np.isfinite(x) else None


def phase_scan(v: dict, period, t0, dur, nbins_per_dur=2):
    """Depth of a box of width `dur` at every orbital phase (step dur/2)."""
    step = dur / nbins_per_dur
    nph = max(int(period / step), 8)
    ph = ((v["t"] - t0) / period + 0.5) % 1.0 - 0.5          # -0.5..0.5, transit at 0
    b = np.floor((ph + 0.5) * nph).astype(int) % nph
    s = np.bincount(b, v["f"] - 1.0, minlength=nph)
    c = np.bincount(b, minlength=nph).astype(float)
    # box of nbins_per_dur adjacent bins (circular)
    ks = np.ones(nbins_per_dur)
    s2 = np.convolve(np.concatenate([s, s[: nbins_per_dur - 1]]), ks, "valid")
    c2 = np.convolve(np.concatenate([c, c[: nbins_per_dur - 1]]), ks, "valid")
    with np.errstate(invalid="ignore", divide="ignore"):
        depth = -s2 / c2
    centres = ((np.arange(nph) + nbins_per_dur / 2.0) / nph) - 0.5
    centres = (centres + 0.5) % 1.0 - 0.5
    return centres, depth, c2


def test_secondary(v: dict, period, t0, dur, depth_primary):
    ph, depth, cnt = phase_scan(v, period, t0, dur)
    away = np.abs(ph) > max(2.0 * dur / period, 0.05)       # exclude the primary
    good = away & (cnt > 0.3 * np.nanmedian(cnt[cnt > 0]))
    if good.sum() < 10:
        return _res("n/a", "too few phase bins for a secondary search")
    sig = dt.robust_sigma(depth[good])
    j05 = np.argmin(np.abs(np.abs(ph) - 0.5) + (~good) * 9)
    d05 = depth[j05]
    s05 = d05 / sig
    jmax = np.where(good)[0][np.argmax(depth[good])]
    smax = depth[jmax] / sig
    # look-elsewhere: with N independent phase boxes the expected max is ~sqrt(2 ln N)
    n_ind = max(good.sum() / 2.0, 2)
    expect_max = np.sqrt(2 * np.log(n_ind))
    fail05 = s05 > SECONDARY_MAX_SIGMA
    failany = smax > max(expect_max + 2.5, 4.5)
    st = "fail" if (fail05 or failany) else "pass"
    note = (f"phase 0.5: {d05 * 1e6:.0f} ppm ({s05:+.1f} sigma); deepest other dip "
            f"{depth[jmax] * 1e6:.0f} ppm at phase {ph[jmax]:+.2f} ({smax:.1f} sigma, "
            f"expected max from noise ~{expect_max:.1f})")
    return _res(st, note, depth_05_ppm=_ppm(d05), sigma_05=float(s05),
                deepest_other_ppm=_ppm(depth[jmax]), deepest_other_phase=float(ph[jmax]),
                deepest_other_sigma=float(smax), scan_sigma_ppm=_ppm(sig),
                ratio_to_primary=float(d05 / depth_primary) if depth_primary else None)


def refine_ephemeris(v: dict, period, t0, dur, n_grid=61):
    """Local (P, T0) refinement by matched filter with a trapezoid template.

    The TLS period grid is coarse enough that the first and last transits of a
    multi-year baseline can be misaligned by a good fraction of the duration,
    which smears the folded transit into a V shape and biases the shape /
    stellar-density test. The reference epoch is moved to the middle of the
    data so that P and T0 decouple.
    """
    t, f, sg = v["t"], v["f"], v["sigma"]
    n_mid = np.round((0.5 * (t[0] + t[-1]) - t0) / period)
    tm = t0 + n_mid * period
    x0 = (t - tm + 0.5 * period) % period - 0.5 * period
    near = np.abs(x0) < 2.0 * dur
    if near.sum() < 30:
        return period, t0, dict(refined=False, reason="too few points near transit")
    tt, y, w = t[near], 1.0 - f[near], 1.0 / sg[near] ** 2
    cyc = np.round((tt - tm) / period)
    half_span = max(np.max(np.abs(cyc)), 1.0)
    dps = np.linspace(-0.75, 0.75, n_grid) * dur / half_span     # ends move by up to 0.75 dur
    dts = np.linspace(-0.5, 0.5, n_grid) * dur

    def template(x):
        a = np.abs(x) / dur
        return np.clip((0.5 - a) / 0.2, 0.0, 1.0)                # flat for |x| < 0.3 dur, zero beyond 0.5 dur

    best, grid = (-np.inf, 0.0, 0.0), np.zeros((n_grid, n_grid))
    for i, dp in enumerate(dps):
        base = tt - tm - cyc * (period + dp)
        for j, d0 in enumerate(dts):
            m = template(base - d0)
            den = np.sum(w * m * m)
            snr = np.sum(w * m * y) / np.sqrt(den) if den > 0 else -np.inf
            grid[i, j] = snr
            if snr > best[0]:
                best = (snr, dp, d0)
    snr0 = grid[n_grid // 2, n_grid // 2]
    snr1, dp, d0 = best
    edge = (abs(dp) >= abs(dps[0]) * 0.999) or (abs(d0) >= abs(dts[0]) * 0.999)
    info = dict(refined=False, snr_before=float(snr0), snr_after=float(snr1), dP=float(dp), dT0=float(d0),
                end_shift_in_durations=float(abs(dp) * half_span / dur), at_grid_edge=bool(edge))
    if not np.isfinite(snr1) or edge or snr1 < snr0 + 0.3:
        return period, t0, info                   # no meaningful improvement: keep the TLS ephemeris
    p_new = period + dp
    t_new = tm + d0 - n_mid * p_new               # same epoch number as the input t0
    info["refined"] = True
    return float(p_new), float(t_new), info


def folded_profile(v: dict, period, t0, dur, half_width=3.0, nbins=None):
    """Binned phase-folded profile within +-half_width*dur (x in days)."""
    if np.isfinite(period) and period > 0:
        x = (v["t"] - t0 + 0.5 * period) % period - 0.5 * period
        hw = min(half_width * dur, 0.49 * period)
    else:
        x = v["t"] - t0
        hw = half_width * dur
    j = np.abs(x) < hw
    x, y, s = x[j], v["f"][j], v["sigma"][j]
    if nbins is None:
        nbins = int(np.clip(len(x) / 30, 15, 2 * half_width * 12))
    edges = np.linspace(-hw, hw, nbins + 1)
    k = np.clip(np.digitize(x, edges) - 1, 0, nbins - 1)
    cnt = np.bincount(k, minlength=nbins)
    ok = cnt >= 3
    yb = np.bincount(k, y, minlength=nbins)[ok] / cnt[ok]
    eb = (np.bincount(k, s, minlength=nbins)[ok] / cnt[ok]) / np.sqrt(cnt[ok])
    xb = 0.5 * (edges[1:] + edges[:-1])[ok]
    return dict(x=x, y=y, xb=xb, yb=yb, eb=eb, hw=hw)


def _batman_model(x, period, rp, b, rho, u, dt0=0.0, supersample_d=None):
    import batman

    a = inject.a_over_rs(period, rho)
    p = batman.TransitParams()
    p.t0, p.per, p.rp, p.a = dt0, period, rp, a
    p.inc = float(np.degrees(np.arccos(np.clip(b / a, 0, 1))))
    p.ecc, p.w, p.u, p.limb_dark = 0.0, 90.0, list(u), "quadratic"
    if supersample_d:
        m = batman.TransitModel(p, x, supersample_factor=5, exp_time=supersample_d)
    else:
        m = batman.TransitModel(p, x)
    return m.light_curve(p)


RHO_TOLERANCE = 2.0             # TIC density is trusted to this factor (M, R errors + eccentricity)


def test_shape(v: dict, period, t0, dur, depth, star: dict):
    """Transit-shape test via limb-darkened fits to the folded profile.

    * free fit (rp, b, rho*, dt0, baseline)
    * fit restricted to b <= 0.8                      -> is a grazing (V-shaped) fit needed?
    * fit with rho* within a factor 2 of the TIC value -> is the duration plausible for this star?

    The free fit is degenerate between b and rho*, so the density quoted is
    that of the best non-grazing fit, and the density test asks only whether
    a solution compatible with the TIC density exists.
    """
    if not (np.isfinite(period) and period > 0):
        return _res("n/a", "shape/density test needs a period")
    prof = folded_profile(v, period, t0, dur)
    xb, yb, eb = prof["xb"], prof["yb"], prof["eb"]
    if len(xb) < 10:
        return _res("n/a", "too few folded bins for a shape fit")
    binw = np.median(np.diff(xb)) if len(xb) > 1 else None
    if "cad" in v and binw is not None:
        # long FFI exposures smear ingress and egress: integrate the model over the exposure too
        xph = (v["t"] - t0 + 0.5 * period) % period - 0.5 * period
        near = np.abs(xph) < 1.5 * dur
        cad_eff = float(np.median(v["cad"][near])) if near.any() else 0.0
        if cad_eff > 2.5 / 1440.0:
            binw = float(np.hypot(binw, cad_eff))
    u = star["u"]
    rho_tic = star.get("rho_tic")
    rho_tic = float(rho_tic) if rho_tic and np.isfinite(rho_tic) and rho_tic > 0 else None
    rp0 = float(np.sqrt(max(depth, 1e-6)))
    rho0 = rho_tic or 1.0

    def resid(theta):
        rp, b, lrho, dt0, base = theta
        try:
            m = _batman_model(xb, period, abs(rp), b, 10 ** lrho, u, dt0, binw)
        except Exception:  # noqa: BLE001
            return np.full(len(xb), 1e3)
        return (yb - base * m) / eb

    def fit(bmax, lrho_lim=(-3.0, 2.5)):
        best = None
        mid = float(np.clip(np.log10(rho0), lrho_lim[0], lrho_lim[1]))
        for b0 in (0.1, 0.5, min(0.9, bmax)):
            for lr in (mid, lrho_lim[0] + 0.25 * (mid - lrho_lim[0]), lrho_lim[1] - 0.25 * (lrho_lim[1] - mid)):
                x0 = [rp0, min(b0, bmax - 1e-3), lr, 0.0, 1.0]
                lo = [0.2 * rp0, 0.0, lrho_lim[0], -0.5 * dur, 0.99]
                hi = [min(5 * rp0 + 0.05, 1.0), bmax, lrho_lim[1], 0.5 * dur, 1.01]
                x0 = list(np.clip(x0, np.array(lo) + 1e-9, np.array(hi) - 1e-9))
                try:
                    r = least_squares(resid, x0, bounds=(lo, hi), x_scale=[rp0, 0.3, 0.3, 0.1 * dur, 1e-4])
                except Exception:  # noqa: BLE001
                    continue
                c = float(np.sum(r.fun ** 2))
                if best is None or c < best[0]:
                    best = (c, r.x)
        return best

    free = fit(1.5)
    if free is None:
        return _res("n/a", "shape fit did not converge")
    ubox = fit(0.8)
    if ubox is not None and ubox[0] < free[0]:      # the free fit contains the non-grazing one
        free = ubox
    chi_free, th = free
    rp, b = abs(th[0]), th[1]
    ref = ubox[1] if ubox is not None else th            # quote the non-grazing solution
    rho_fit = 10 ** ref[2]
    out = dict(rp_rs_fit=float(abs(ref[0])), b_fit=float(ref[1]), rho_fit=float(rho_fit), rho_tic=rho_tic,
               rp_rs_free=float(rp), b_free=float(b), rho_free=float(10 ** th[2]),
               chi2_free=chi_free, n_bins=int(len(xb)),
               chi2_nongrazing=float(ubox[0]) if ubox else None)
    notes, status = [], "pass"
    grazing = (b > 1 - rp) and ubox is not None and (ubox[0] - chi_free) > SHAPE_DCHI2
    out["grazing_preferred"] = bool(grazing)
    if grazing:
        status = "fail"
        notes.append(f"V-shaped: grazing fit (b={b:.2f}) preferred by dchi2={ubox[0] - chi_free:.1f}")
    else:
        notes.append(f"not V-shaped: a non-grazing fit (b={ref[1]:.2f}, Rp/Rs={abs(ref[0]):.3f}) is as good as "
                     f"any (dchi2={(ubox[0] - chi_free) if ubox else float('nan'):.1f})")
    if rp > 0.25 and abs(ref[0]) > 0.25:
        status = "fail"
        notes.append(f"Rp/Rs={rp:.2f} too large for a planet")
    if rho_tic:
        lim = (np.log10(rho_tic / RHO_TOLERANCE), np.log10(rho_tic * RHO_TOLERANCE))
        comp = fit(1.5, lim)
        for alt in (ubox, free):                     # a solution already found may satisfy the density bounds
            if alt is not None and lim[0] <= alt[1][2] <= lim[1] and (comp is None or alt[0] < comp[0]):
                comp = alt
        tmax = inject.duration_d(period, rho_tic, abs(ref[0]), 0.0)
        out["dur_over_central_circular"] = float(dur / tmax)
        if comp is not None:
            dchi = comp[0] - chi_free
            out.update(chi2_tic_density=float(comp[0]), dchi2_tic_density=float(dchi),
                       rho_tic_compatible=float(10 ** comp[1][2]), b_tic_compatible=float(comp[1][1]))
            if dchi > SHAPE_DCHI2:
                if status == "pass":
                    status = "warn"
                notes.append(f"no fit with stellar density within x{RHO_TOLERANCE:.0f} of TIC ({rho_tic:.2f} rho_sun) "
                             f"is acceptable (dchi2={dchi:.1f}; non-grazing fit wants {rho_fit:.2f}): large "
                             f"eccentricity, or the transit is on a different star")
            else:
                notes.append(f"duration consistent with the TIC stellar density ({rho_tic:.2f} rho_sun; fit with "
                             f"rho={10 ** comp[1][2]:.2f}, b={comp[1][1]:.2f} within dchi2={dchi:.1f} of the best)")
    else:
        notes.append("no TIC density available")
    return _res(status, "; ".join(notes), **out)


def test_sectors(ev: dict):
    """Does each sector show the signal, or is it one sector / one transit?"""
    d, e, sec = ev["depth"], ev["err"], ev["sector"]
    if len(d) == 0:
        return _res("n/a", "no usable transits")
    rows = []
    for s in np.unique(sec):
        j = sec == s
        m, err, _ = wmean(d[j], e[j])
        w = 1 / e[j] ** 2
        err_formal = 1 / np.sqrt(w.sum())
        rows.append(dict(sector=int(s), n_transits=int(j.sum()), depth_ppm=_ppm(m),
                         err_ppm=_ppm(err_formal), snr=float(m / err_formal)))
    dep = np.array([r["depth_ppm"] for r in rows])
    err = np.array([r["err_ppm"] for r in rows])
    w = 1 / err ** 2
    mean = np.sum(w * dep) / w.sum()
    chi2r = float(np.sum(w * (dep - mean) ** 2) / (len(dep) - 1)) if len(dep) > 1 else np.nan
    # share of the detection statistic: contribution of sector i to sum(w*d) (the matched-filter numerator)
    contrib = w * dep
    tot = contrib.sum()
    share = contrib / tot if tot > 0 else np.zeros(len(dep))
    top = int(np.argmax(share))
    # leave-the-top-sector-out significance
    k = np.arange(len(dep)) != top
    snr_all = tot / np.sqrt(w.sum())
    snr_loo = (contrib[k].sum() / np.sqrt(w[k].sum())) if k.sum() else 0.0
    # single-transit dominance
    wt = 1 / e ** 2
    tshare = (wt * d) / np.sum(wt * d) if np.sum(wt * d) > 0 else np.zeros(len(d))
    n_pos = int(np.sum(dep > 0))
    status, notes = "pass", []
    if len(dep) < 2:
        status = "warn"
        notes.append("signal only observable in one sector")
    if share[top] > SECTOR_DOMINANCE_MAX and len(dep) >= 3:
        status = "fail"
        notes.append(f"sector {rows[top]['sector']} carries {share[top] * 100:.0f}% of the signal")
    if len(dep) >= 2 and snr_loo < 0.5 * snr_all * np.sqrt(max(w[k].sum() / w.sum(), 1e-9)):
        status = "fail"
        notes.append(f"S/N drops from {snr_all:.1f} to {snr_loo:.1f} without sector {rows[top]['sector']}")
    if len(d) >= 3 and tshare.max() > TRANSIT_DOMINANCE_MAX:
        status = "fail"
        notes.append(f"one transit (t={ev['tc'][np.argmax(tshare)]:.2f}) carries "
                     f"{tshare.max() * 100:.0f}% of the signal")
    if np.isfinite(chi2r) and chi2r > SECTOR_CHI2_MAX and len(dep) >= 4:
        if status == "pass":
            status = "warn"
        notes.append(f"per-sector depths inconsistent (chi2_red={chi2r:.1f})")
    if not notes:
        notes.append(f"{n_pos}/{len(dep)} sectors show a dip; chi2_red={chi2r:.2f}; "
                     f"max sector share {share[top] * 100:.0f}%; S/N {snr_all:.1f} -> {snr_loo:.1f} "
                     f"without the strongest sector")
    return _res(status, "; ".join(notes), per_sector=rows, chi2_red=chi2r,
                n_sectors=int(len(dep)), n_sectors_positive=n_pos,
                top_sector=rows[top]["sector"], top_sector_share=float(share[top]),
                snr_all=float(snr_all), snr_without_top=float(snr_loo),
                top_transit_share=float(tshare.max()) if len(d) else None)


def gap_edges(time):
    """Times of the last cadence before and first cadence after each gap that
    the detrending treats as a break (> 0.5 d; > 0.2 d in full-frame data)."""
    g = np.where(np.diff(time) > dt.gap_params(time)[0])[0]
    return np.sort(np.concatenate([[time[0]], time[g], time[g + 1], [time[-1]]]))


def dump_events(dump_times, tol=0.05):
    if len(dump_times) == 0:
        return np.array([])
    d = np.sort(dump_times)
    starts = np.concatenate([[True], np.diff(d) > tol])
    grp = np.cumsum(starts) - 1
    return np.array([d[grp == g].mean() for g in range(grp.max() + 1)])


def test_systematics(ev: dict, lc: dict, v: dict, period, dur):
    """Proximity of transits to momentum dumps and data-gap edges, and of the
    period to harmonics of the spacecraft orbit."""
    if len(ev["tc"]) == 0:
        return _res("n/a", "no usable transits")
    dumps = dump_events(lc["dump_times"])
    edges = gap_edges(v["t"])
    tc = ev["tc"]

    def nearest(arr):
        if len(arr) == 0:
            return np.full(len(tc), np.inf)
        i = np.clip(np.searchsorted(arr, tc), 1, len(arr) - 1)
        return np.minimum(np.abs(tc - arr[i - 1]), np.abs(arr[i] - tc))

    d_dump, d_edge = nearest(dumps), nearest(edges)
    near_dump = d_dump < (DUMP_WINDOW_D + 0.5 * dur)
    near_edge = d_edge < (EDGE_WINDOW_D + 0.5 * dur)
    w = np.clip(ev["depth"], 0, None) / ev["err"] ** 2
    tot = w.sum() if w.sum() > 0 else 1.0
    f_dump, f_edge = float(w[near_dump].sum() / tot), float(w[near_edge].sum() / tot)
    f_any = float(w[near_dump | near_edge].sum() / tot)
    # chance expectation: fraction of ALL in-data epochs near dumps/edges, unweighted
    exp_any = float(np.mean(near_dump | near_edge))
    harm = None
    if np.isfinite(period) and period > 0:
        # 365.25 d: a CVZ field is re-observed on a yearly cycle, so scattered
        # light and pointing systematics recur at (sub)multiples of a year
        for base, name, tol in ((13.7, "TESS orbit", 0.01), (27.4, "sector", 0.01), (1.0, "1 day", 0.01),
                                (365.25, "1 year", 0.02)):
            for n in (1, 2, 3, 4):
                for m in (1, 2, 3):
                    if abs(period / (base * m / n) - 1) < tol:
                        harm = f"{m}/{n} x {name} ({base} d)"
    status, notes = "pass", []
    if f_any > SYSTEMATIC_FRAC_MAX and len(tc) >= 3:
        status = "fail"
        notes.append(f"{f_any * 100:.0f}% of the signal comes from transits next to momentum dumps "
                     f"({f_dump * 100:.0f}%) or gap edges ({f_edge * 100:.0f}%)")
    elif len(tc) < 3 and (near_dump | near_edge).any():
        status = "fail"
        notes.append("event lies next to a momentum dump or gap edge")
    else:
        notes.append(f"{f_dump * 100:.0f}% of signal near dumps, {f_edge * 100:.0f}% near gap edges "
                     f"(unweighted share of epochs near either: {exp_any * 100:.0f}%)")
    if harm:
        if status == "pass":
            status = "warn"
        notes.append(f"period is close to {harm}")
    return _res(status, "; ".join(notes), frac_signal_near_dump=f_dump, frac_signal_near_edge=f_edge,
                frac_signal_near_either=f_any, frac_epochs_near_either=exp_any,
                min_dist_dump_d=float(d_dump.min()), min_dist_edge_d=float(d_edge.min()),
                harmonic=harm, n_transits=int(len(tc)))


# --------------------------------------------------------------------------
# centroid test from the light-curve file moments
# --------------------------------------------------------------------------
def test_centroid_moments(lc: dict, v: dict, cand: dict, depth):
    """In-transit shift of the SPOC flux-weighted centroid (all sectors).

    For a blend, shift ~ -(depth) x (offset of the true source from the
    photocentre), so offset_px ~ shift / depth.
    """
    period, t0, dur = cand.get("period", np.nan), cand["t0"], cand["duration_d"]
    t, sec = lc["time"], lc["sector"]
    res = {}
    mask = v["m_known"] | v["m_cand"]
    for name in ("cx", "cy"):
        c = lc[name]
        good = np.isfinite(c)
        flat = np.full(len(t), np.nan)
        for s in np.unique(sec):
            i = np.where((sec == s) & good)[0]
            if len(i) < 200:
                continue
            f, _ = dt.detrend(t[i], c[i] - np.nanmedian(c[i]) + 1.0, sec[i], mask=mask[i])
            flat[i] = f - 1.0                       # pixels (offset about 0)
        keep = v["keep"] & np.isfinite(flat)
        sig = np.zeros(len(t))
        for s in np.unique(sec):
            j = (sec == s) & keep
            if j.sum() > 20:
                sig[sec == s] = dt.robust_sigma(flat[j])
        keep &= sig > 0
        vv = dict(t=t[keep], f=flat[keep], sector=sec[keep], sigma=sig[keep], cad=dt.point_cadence(lc)[keep])
        ev = transit_events(vv, period, t0, dur)
        # transit_events returns out - in; we want in - out
        m, e, chi2r = wmean(-ev["depth"], ev["err"])
        res[name] = (m, e, chi2r, len(ev["depth"]))
    (dx, ex, _, n1), (dy, ey, _, _) = res["cx"], res["cy"]
    if not (np.isfinite(dx) and np.isfinite(dy)) or n1 == 0:
        return _res("n/a", "centroid time series unusable")
    sx, sy = dx / ex, dy / ey
    shift = np.hypot(dx, dy)
    sig = np.sqrt(sx ** 2 + sy ** 2)
    # implied source offset and its uncertainty (pixels)
    off = shift / depth if depth else np.nan
    off_err = np.hypot(ex, ey) / depth if depth else np.nan
    status = "pass" if sig < CENTROID_MAX_SIGMA else "fail"
    constraining = off_err * TESS_PIX_ARCSEC < 42.0     # can it see a source 2 px away at 1 sigma?
    note = (f"in-transit centroid shift dx={dx * 1e3:+.3f}+-{ex * 1e3:.3f}, dy={dy * 1e3:+.3f}+-{ey * 1e3:.3f} mpx "
            f"({sig:.1f} sigma); implied source offset {off * TESS_PIX_ARCSEC:.0f}+-{off_err * TESS_PIX_ARCSEC:.0f} arcsec")
    if status == "pass" and not constraining:
        status = "n/a"
        note += " -- consistent with no shift but not constraining (cannot exclude a source 2 px away)"
    return _res(status, note, dx_mpx=float(dx * 1e3), dx_err_mpx=float(ex * 1e3), dy_mpx=float(dy * 1e3),
                dy_err_mpx=float(ey * 1e3), sigma=float(sig),
                implied_offset_arcsec=float(off * TESS_PIX_ARCSEC),
                implied_offset_err_arcsec=float(off_err * TESS_PIX_ARCSEC), n_transits=int(n1))
