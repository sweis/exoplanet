"""Transit masks, biweight detrending, outlier clipping and binning."""
from __future__ import annotations

import numpy as np
from wotan import flatten

MAD = 1.4826

WINDOW_D = 1.5         # biweight window: three times the longest transit duration searched (12 h)
BREAK_D = 0.5          # gaps longer than this split the light curve into segments
EDGE_CUT_D = 0.25      # removed at both ends of every segment
# TESS-SPOC FFI light curves often ramp by up to ~0.5 % within ~0.5 d of gaps left by
# scattered light, which a 1.5 d biweight does not follow. They get shorter gaps, a wider
# edge cut and a minimum segment length.
FFI_BREAK_D = 0.2
FFI_EDGE_CUT_D = 0.5
FFI_MIN_SEGMENT_D = 1.5
FFI_CADENCE_D = 2.5 / 1440.0   # light curves with a longer native cadence are treated as FFI data
CLIP_SIGMA = 4.0
BIN_MIN = 10.0         # cadence of the searched light curve (minutes)


def transit_mask(time, period, t0, duration_d, pad=1.0):
    """True for cadences inside pad x duration centred on each transit."""
    if not np.isfinite(period) or period <= 0:
        return np.abs(time - t0) < 0.5 * pad * duration_d
    phase = (time - t0 + 0.5 * period) % period - 0.5 * period
    return np.abs(phase) < 0.5 * pad * duration_d


def robust_sigma(x):
    x = x[np.isfinite(x)]
    return MAD * np.median(np.abs(x - np.median(x))) if len(x) else np.nan


def gap_params(time):
    """(gap length, edge cut, minimum segment length) in days for one sector."""
    if len(time) > 2 and np.median(np.diff(time)) > FFI_CADENCE_D:
        return FFI_BREAK_D, FFI_EDGE_CUT_D, FFI_MIN_SEGMENT_D
    return BREAK_D, EDGE_CUT_D, 2 * EDGE_CUT_D + 0.2


def detrend(time, flux, sector, mask=None, window=WINDOW_D, edge_cut=None):
    """Divide out a biweight trend, one continuous data segment at a time.

    mask: True for cadences excluded from the trend estimate (known or candidate
    transits); the trend is interpolated linearly across them.

    Segments are split at gaps in the full time array. wotan's own gap splitting is
    switched off because it would treat a long masked transit as a gap.

    Returns (flat, trend); cadences within edge_cut of a gap are NaN.
    """
    flat = np.full_like(flux, np.nan)
    trend = np.full_like(flux, np.nan)
    if mask is None:
        mask = np.zeros(len(time), bool)
    for s in np.unique(sector):
        isec = np.where(sector == s)[0]
        break_d, ec, min_seg = gap_params(time[isec])
        if edge_cut is not None:
            ec, min_seg = edge_cut, max(min_seg, 2 * edge_cut + 0.2)
        breaks = np.where(np.diff(time[isec]) > break_d)[0] + 1
        for i in np.split(isec, breaks):
            t, f, m = time[i], flux[i], mask[i]
            use = ~m
            # minimum number of points: 60 at 2-min cadence (2 h), 30 at FFI cadences
            need = 60 if len(t) < 2 or np.median(np.diff(t)) < 0.004 else 30
            if use.sum() < need or (t[-1] - t[0]) < min_seg:
                continue
            _, tr = flatten(t[use], f[use], method="biweight", window_length=window,
                            edge_cutoff=0.0, break_tolerance=0.0, return_trend=True, cval=5.0)
            ok = np.isfinite(tr)
            if ok.sum() < need // 2:
                continue
            full = np.interp(t, t[use][ok], tr[ok], left=np.nan, right=np.nan)
            full[(t < t[0] + ec) | (t > t[-1] - ec)] = np.nan
            # do not interpolate across masked stretches longer than two windows
            tu = t[use][ok]
            idx = np.clip(np.searchsorted(tu, t), 1, len(tu) - 1)
            full[(tu[idx] - tu[idx - 1]) > 2.0 * window] = np.nan
            trend[i] = full
            flat[i] = f / full
    return flat, trend


def clip_upward(time, flat, sector, sigma=CLIP_SIGMA):
    """True for cadences to keep: finite and less than `sigma` robust standard
    deviations above the sector median. Low points are never clipped."""
    keep = np.isfinite(flat)
    for s in np.unique(sector):
        i = (sector == s) & keep
        if i.sum() < 20:
            continue
        sig = robust_sigma(flat[i])
        keep &= ~((sector == s) & (flat > np.nanmedian(flat[i]) + sigma * sig))
    return keep


def sector_cadence(lc: dict) -> dict:
    """{sector: native cadence in days} (2 min if not recorded)."""
    if "sector_cadence_d" in lc:
        return {int(s): float(c) for s, c in zip(lc["sectors"], lc["sector_cadence_d"])}
    return {int(s): 2.0 / 1440.0 for s in np.unique(lc["sector"])}


def point_cadence(lc: dict, sector=None) -> np.ndarray:
    """Native cadence (days) of every point of lc (or of the given sector array)."""
    cad = sector_cadence(lc)
    sec = lc["sector"] if sector is None else sector
    out = np.full(len(sec), 2.0 / 1440.0)
    for s, c in cad.items():
        out[sec == s] = c
    return out


def bin_lc(time, flux, sector, bin_min=BIN_MIN, min_frac=0.5, cadence_min=2.0):
    """Fixed-width time bins: (t, f, e, sector), with errors from the robust
    scatter of each sector divided by sqrt(n).

    cadence_min: native cadence in minutes, one number or {sector: minutes}. A bin
    needs min_frac of the points it can hold. Data with a cadence as long as the
    bin (10- and 30-min FFI sectors) are passed through unbinned.
    """
    width = bin_min / 1440.0
    k = np.floor((time - time[0]) / width).astype(np.int64)
    uniq, start, counts = np.unique(k, return_index=True, return_counts=True)
    fsum = np.add.reduceat(flux, start)
    tsum = np.add.reduceat(time, start)
    s0 = sector[start]
    if isinstance(cadence_min, dict):
        nmin = np.ones(len(start), dtype=int)
        for s in np.unique(s0):
            nmin[s0 == s] = max(1, int(np.ceil(min_frac * bin_min / cadence_min.get(int(s), 2.0) - 1e-9)))
    else:
        nmin = max(1, int(np.ceil(min_frac * bin_min / cadence_min)))
    ok = counts >= nmin
    tb, fb, nb = tsum[ok] / counts[ok], fsum[ok] / counts[ok], counts[ok]
    sb = s0[ok]
    eb = np.empty_like(fb)
    for s in np.unique(sb):
        sig = robust_sigma(flux[sector == s])
        j = sb == s
        eb[j] = sig / np.sqrt(nb[j])
    return tb, fb, eb, sb


def binned_cadence(sb, lc: dict, bin_min=BIN_MIN) -> np.ndarray:
    """Cadence (days) of each binned point: the bin width or the native cadence, whichever is longer."""
    cad = sector_cadence(lc)
    out = np.full(len(sb), bin_min / 1440.0)
    for s, c in cad.items():
        out[sb == s] = max(bin_min / 1440.0, c)
    return out


def prepare(lc: dict, known: list[dict] | None = None, mask_known=True,
            pad=1.5, window=WINDOW_D, bin_min=BIN_MIN, flux=None):
    """Detrend, clip, mask the known transits and bin.

    known: list of dicts with period, t0 (BTJD) and duration_d.
    Returns native-cadence arrays (t, flat, trend, keep, in_known, sector) and
    binned arrays (tb, fb, eb, sb, cb = time, flux, error, sector, cadence).
    """
    t, sec = lc["time"], lc["sector"]
    f = lc["flux"] if flux is None else flux
    m = np.zeros(len(t), bool)
    if known and mask_known:
        for k in known:
            m |= transit_mask(t, k["period"], k["t0"], k["duration_d"], pad)
    flat, trend = detrend(t, f, sec, mask=m, window=window)
    keep = clip_upward(t, flat, sec)
    search = keep & ~m
    cad_min = {s: c * 1440.0 for s, c in sector_cadence(lc).items()}
    tb, fb, eb, sb = bin_lc(t[search], flat[search], sec[search], bin_min, cadence_min=cad_min)
    return dict(t=t, flat=flat, trend=trend, keep=keep, in_known=m, sector=sec,
                tb=tb, fb=fb, eb=eb, sb=sb, cb=binned_cadence(sb, lc, bin_min))
