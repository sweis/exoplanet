"""Detrending, masking, clipping and binning."""
from __future__ import annotations

import numpy as np
from wotan import flatten

MAD = 1.4826

# Longest transit duration searched is 12 h -> biweight window 3 x 12 h = 1.5 d
WINDOW_D = 1.5
EDGE_CUT_D = 0.25      # drop this much data next to every gap > BREAK_D
BREAK_D = 0.5
# Full-frame (TESS-SPOC) light curves: PDCSAP is NaN wherever scattered light is
# flagged, and the PDC fit ramps by ~0.5 % over the ~0.5 d next to those gaps.
# A 1.5 d biweight cannot follow that, so the ramp is left behind as a fake dip
# (checked on TIC 198206613: three dips of 1200-2600 ppm that are absent from the
# 2-min light curve of the same star). Hence for those light curves: shorter
# gaps count as breaks, more is cut next to each, and short islands are dropped.
FFI_BREAK_D = 0.2
FFI_EDGE_CUT_D = 0.5
FFI_MIN_SEGMENT_D = 1.5
FFI_CADENCE_D = 2.5 / 1440.0   # native cadence above this = full-frame light curve
CLIP_SIGMA = 4.0
BIN_MIN = 10.0         # search cadence (minutes)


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
    """(break_d, edge_cut, min_segment_d) for one sector's time array: the 2-min
    values, or the wider full-frame ones when the native cadence is > 2.5 min."""
    if len(time) > 2 and np.median(np.diff(time)) > FFI_CADENCE_D:
        return FFI_BREAK_D, FFI_EDGE_CUT_D, FFI_MIN_SEGMENT_D
    return BREAK_D, EDGE_CUT_D, 2 * EDGE_CUT_D + 0.2


def detrend(time, flux, sector, mask=None, window=WINDOW_D, edge_cut=None):
    """Biweight detrend, one continuous data segment at a time.

    Segments are delimited by REAL gaps (> BREAK_D, or > FFI_BREAK_D for
    full-frame light curves; see gap_params) in the full time array.
    wotan's own gap splitting is disabled on purpose: it would see a masked
    transit wider than BREAK_D as a gap and its edge cut would then throw away
    the data either side of every such transit.

    mask: boolean array, True = cadence excluded from the trend estimate (known
    or candidate transits). The trend is interpolated linearly across masked
    cadences, so the transits themselves are preserved in the flattened flux.

    Returns (flat, trend); cadences within edge_cut of a real gap are NaN.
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
            # minimum segment: 60 points at 2-min cadence (2 h), 30 points at FFI cadences
            need = 60 if len(t) < 2 or np.median(np.diff(t)) < 0.004 else 30
            if use.sum() < need or (t[-1] - t[0]) < min_seg:
                continue
            _, tr = flatten(t[use], f[use], method="biweight", window_length=window,
                            edge_cutoff=0.0, break_tolerance=0.0, return_trend=True, cval=5.0)
            ok = np.isfinite(tr)
            if ok.sum() < need // 2:
                continue
            full = np.interp(t, t[use][ok], tr[ok], left=np.nan, right=np.nan)
            # edge cut at the real segment boundaries
            full[(t < t[0] + ec) | (t > t[-1] - ec)] = np.nan
            # a masked stretch longer than the biweight window cannot be bridged reliably
            tu = t[use][ok]
            idx = np.clip(np.searchsorted(tu, t), 1, len(tu) - 1)
            full[(tu[idx] - tu[idx - 1]) > 2.0 * window] = np.nan
            trend[i] = full
            flat[i] = f / full
    return flat, trend


def clip_upward(time, flat, sector, sigma=CLIP_SIGMA):
    """Boolean keep-mask: drops NaNs and points more than `sigma` robust-sigma
    ABOVE the sector median. Downward points are never clipped."""
    keep = np.isfinite(flat)
    for s in np.unique(sector):
        i = (sector == s) & keep
        if i.sum() < 20:
            continue
        sig = robust_sigma(flat[i])
        keep &= ~((sector == s) & (flat > np.nanmedian(flat[i]) + sigma * sig))
    return keep


def sector_cadence(lc: dict) -> dict:
    """{sector: native cadence in days}; 2 min for light curves stitched before
    cadence was recorded (all of those are 2-min data)."""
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
    """Fixed-width time bins. Returns (t, f, e, sector) with the error taken
    from the sector's robust point-to-point scatter / sqrt(n).

    cadence_min: native cadence in minutes, a number or a {sector: minutes}
    dict for mixed-cadence (FFI) light curves. A bin needs at least min_frac
    of the points it can hold; where the native cadence is as long as the bin
    (10- and 30-min FFI sectors) every point passes through as its own bin.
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
    """Effective cadence (days) of each binned point: the bin width, or the
    native cadence where that is longer."""
    cad = sector_cadence(lc)
    out = np.full(len(sb), bin_min / 1440.0)
    for s, c in cad.items():
        out[sb == s] = max(bin_min / 1440.0, c)
    return out


def prepare(lc: dict, known: list[dict] | None = None, mask_known=True,
            pad=1.5, window=WINDOW_D, bin_min=BIN_MIN, flux=None):
    """Full pre-search chain: detrend -> clip upward -> mask known -> bin.

    known: list of dicts with period, t0 (BTJD), duration_d.
    Returns dict with 2-min arrays (t, f, sector, in_known) and binned arrays
    (tb, fb, eb, sb).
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
