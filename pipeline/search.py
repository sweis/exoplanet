"""Periodic (TLS) and single-event searches."""
from __future__ import annotations

import json
import os
import time as _time
import warnings

import numpy as np

from . import catalogs, config as cfg
from .detrend import robust_sigma, transit_mask

NTHREADS = int(os.environ.get("TLS_THREADS", os.cpu_count() or 1))


# --------------------------------------------------------------------------
# stellar parameters
# --------------------------------------------------------------------------
def stellar(tic: int) -> dict:
    """R, M, quadratic limb darkening (TESS band) for TLS, cached on disk."""
    path = cfg.CATALOGS / "tic" / f"{tic}_tls.json"
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        return json.loads(path.read_text())
    from transitleastsquares import catalog_info

    out = dict(u=[0.4804, 0.1867], R=1.0, M=1.0, source="default")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ab, M, Ml, Mu, R, Rl, Ru = catalog_info(TIC_ID=int(tic))
        _time.sleep(cfg.MAST_SLEEP_S)
        u = [float(ab[0]), float(ab[1])]
        if all(np.isfinite(u)):
            out["u"] = u
        if np.isfinite(R) and R > 0:
            out["R"] = float(R)
        if np.isfinite(M) and M > 0:
            out["M"] = float(M)
        out["source"] = "TIC via TLS catalog_info"
    except Exception as e:  # noqa: BLE001
        out["source"] = f"default ({e!r})"
    tp = catalogs.tic_params(tic)
    out["rho_tic"] = tp.get("rho")          # solar units
    out["teff"] = tp.get("Teff")
    out["logg"] = tp.get("logg")
    out["tmag"] = tp.get("Tmag")
    out["contratio"] = tp.get("contratio")
    out["ra"], out["dec"] = tp.get("ra"), tp.get("dec")
    path.write_text(json.dumps(out, indent=1))
    return out


# --------------------------------------------------------------------------
# TLS
# --------------------------------------------------------------------------
def run_tls(t, f, e, star: dict, period_min=cfg.PERIOD_MIN, period_max=None,
            verbose=False, **kw):
    from transitleastsquares import transitleastsquares

    span = t[-1] - t[0]
    if period_max is None:
        period_max = span / 2.0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = transitleastsquares(t, f, e, verbose=verbose)
        res = model.power(
            period_min=period_min, period_max=period_max,
            R_star=star["R"], M_star=star["M"], u=star["u"],
            # TLS default duration-grid bounds (0.13-3.5 Rsun, 0.1-1 Msun),
            # widened where the star itself lies outside them
            R_star_min=min(0.13, 0.5 * star["R"]), R_star_max=max(3.5, 1.5 * star["R"]),
            M_star_min=min(0.1, 0.5 * star["M"]), M_star_max=max(1.0, 1.2 * star["M"]),
            use_threads=NTHREADS, show_progress_bar=False, verbose=verbose, **kw)
    return res


def _f(x):
    try:
        x = float(x)
        return x if np.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def summarize(res) -> dict:
    """Scalar summary of a TLS result (JSON-serialisable)."""
    tt = np.atleast_1d(res.transit_times).astype(float)
    ptc = np.atleast_1d(res.per_transit_count).astype(float)
    td = np.atleast_1d(res.transit_depths).astype(float)
    return dict(
        period=_f(res.period), period_unc=_f(res.period_uncertainty), t0=_f(res.T0),
        duration_d=_f(res.duration), depth_ppm=_f((1 - res.depth) * 1e6),
        depth_mean_ppm=_f((1 - res.depth_mean[0]) * 1e6),
        depth_mean_err_ppm=_f(res.depth_mean[1] * 1e6),
        sde=_f(res.SDE), sde_raw=_f(res.SDE_raw), snr=_f(res.snr), fap=_f(res.FAP),
        rp_rs=_f(res.rp_rs),
        odd_even_sigma_tls=_f(res.odd_even_mismatch),
        depth_odd_ppm=_f((1 - res.depth_mean_odd[0]) * 1e6),
        depth_even_ppm=_f((1 - res.depth_mean_even[0]) * 1e6),
        transit_count=int(res.transit_count) if _f(res.transit_count) is not None else 0,
        distinct_transit_count=int(res.distinct_transit_count)
        if _f(res.distinct_transit_count) is not None else 0,
        transit_times=[_f(x) for x in tt],
        per_transit_count=[_f(x) for x in ptc],
        transit_depths_ppm=[_f((1 - x) * 1e6) if np.isfinite(x) else None for x in td],
    )


def n_good_transits(sig: dict, min_points_frac=0.5, cadence_d=10 / 1440.0, t=None, cb=None) -> int:
    """Number of transits whose in-transit window is at least half covered.

    t, cb: times and per-point cadence (days) of the searched light curve, for
    mixed-cadence data; the points needed are then counted at the cadence of
    the data nearest each transit.
    """
    if t is None or cb is None:
        need = max(2.0, min_points_frac * sig["duration_d"] / cadence_d)
        return int(sum(1 for n in sig["per_transit_count"] if n is not None and n >= need))
    good = 0
    for tt, n in zip(sig["transit_times"], sig["per_transit_count"]):
        if n is None or tt is None:
            continue
        c = cb[min(np.searchsorted(t, tt), len(t) - 1)]
        good += n >= max(2.0, min_points_frac * sig["duration_d"] / c)
    return int(good)


def passes(sig: dict) -> bool:
    return (sig["sde"] is not None and sig["snr"] is not None
            and sig["sde"] > cfg.SDE_MIN and sig["snr"] > cfg.SNR_MIN
            and sig["n_good_transits"] >= cfg.MIN_TRANSITS)


# period ratios treated as the same signal as the strongest peak: 1/n, n and n/2 up to 12
# (a short-period signal folds onto itself at every integer multiple of its period)
HARMONICS = tuple(sorted({1 / n for n in range(1, 13)} | {n / 2 for n in range(2, 25)} | {2 / 3}))


def split_period(tb, min_transits=8.0, cadence_d=10 / 1440.0, cb=None):
    """Boundary between the 'many-transit' and 'few-transit' period regimes:
    the period at which about `min_transits` transits fall on data.
    cb: per-point cadence (days) for mixed-cadence data."""
    t_cov = float(np.sum(cb)) if cb is not None else len(tb) * cadence_d
    return t_cov / min_transits


def _finish(sig, it, regime, t=None, cb=None):
    sig["iteration"], sig["regime"] = it, regime
    sig["n_good_transits"] = n_good_transits(sig, t=t, cb=cb) if sig["period"] else 0
    sig["above_threshold"] = bool(passes(sig))
    sig["detected"] = bool(sig["sde"] is not None and sig["sde"] > cfg.SDE_MIN)
    return sig


def search_once(t, f, e, star: dict, p_split: float, it=1, save_prefix=None, verbose=True, cb=None):
    """One full TLS run, then the best peak in EACH period regime.

    Why two regimes: with a multi-year, gappy baseline, long trial periods put
    only 2-4 transits on data, and TLS readily aligns unrelated dips into
    peaks of SDE 15-20. Taken as "the" detection, such a peak shadows any
    genuine many-transit signal. So the periodogram is computed once and the
    strongest peak is extracted separately below and above p_split. The peak
    that is not the global maximum gets its T0/duration/depth from a narrow
    TLS re-run around it; its SDE is read from the full periodogram.
    Harmonics of the global maximum are excluded from the other regime.
    """
    t0 = _time.time()
    res = run_tls(t, f, e, star)
    periods, power = np.asarray(res.periods), np.asarray(res.power)
    top = summarize(res)
    top["runtime_s"] = round(_time.time() - t0, 1)
    top["n_periods"], top["n_points"] = int(len(periods)), int(len(t))
    if save_prefix is not None:
        np.savez_compressed(f"{save_prefix}_tls{it}.npz", periods=periods.astype(np.float64),
                            power=power.astype(np.float32))
    out = []
    if not top["period"]:
        return [_finish(top, it, "none", t, cb)], periods, power
    top_regime = "short" if top["period"] < p_split else "long"
    out.append(_finish(top, it, top_regime, t, cb))
    # the other regime
    other = "long" if top_regime == "short" else "short"
    sel = (periods >= p_split) if other == "long" else (periods < p_split)
    for h in HARMONICS:
        sel &= np.abs(periods / (top["period"] * h) - 1) > 0.01
    if sel.sum() > 50 and np.nanmax(power[sel]) > cfg.SDE_MIN:
        k = int(np.where(sel)[0][np.argmax(power[sel])])
        order = np.argsort(periods)
        pos = int(np.where(order == k)[0][0])
        lo = periods[order[max(pos - 12, 0)]]
        hi = periods[order[min(pos + 12, len(order) - 1)]]
        pk = periods[k]
        lo, hi = min(lo, pk * (1 - 2e-4)), max(hi, pk * (1 + 2e-4))
        t1 = _time.time()
        try:
            sub = summarize(run_tls(t, f, e, star, period_min=lo, period_max=hi))
            sub["sde_narrow"] = sub["sde"]
            sub["sde"] = float(power[k])            # significance from the full periodogram
            sub["sde_raw"] = None
            sub["period_full_grid"] = float(pk)
            sub["runtime_s"] = round(_time.time() - t1, 1)
            sub["n_periods"], sub["n_points"] = int(len(periods)), int(len(t))
            out.append(_finish(sub, it, other, t, cb))
        except Exception as ex:  # noqa: BLE001
            if verbose:
                print(f"    narrow TLS around P={pk:.4f} failed: {ex!r}")
    if verbose:
        for sg in out:
            print(f"    TLS iter {it} [{sg['regime']:5s}]: P={sg['period']:.5f} d  SDE={sg['sde']:.1f}  "
                  f"SNR={sg['snr']:.1f}  depth={sg['depth_ppm']:.0f} ppm  "
                  f"dur={sg['duration_d'] * 24:.2f} h  Ntr={sg['n_good_transits']}  "
                  f"[{sg['runtime_s']:.0f}s]", flush=True)
    return out, periods, power


def mask_signal(tb, sig):
    """Cadences within 3 x duration (at least duration + 2 h) of every transit."""
    w = max(3.0 * sig["duration_d"], sig["duration_d"] + 2 / 24)
    return transit_mask(tb, sig["period"], sig["t0"], w, pad=1.0)


def event_snrs(tb, fb, eb, sig):
    """[(mid-time, S/N)] of each event of a periodic signal on the flattened,
    binned series: weighted mean deficit in the transit window over its error."""
    P, t0, d = sig["period"], sig["t0"], sig["duration_d"]
    n = np.round((tb - t0) / P)
    x = np.abs(tb - t0 - n * P) < 0.5 * d
    out = []
    for k in np.unique(n[x]):
        j = x & (n == k)
        w = 1.0 / eb[j] ** 2
        out.append((float(t0 + k * P), float(np.sum(w * (1.0 - fb[j])) / np.sqrt(np.sum(w)))))
    return out


def iterative_search(tb, fb, eb, star: dict, max_iter=cfg.MAX_SIGNALS,
                     save_prefix=None, verbose=True, cb=None, extra_passes=0, on_pass=None):
    """Run search_once, mask every peak with SDE > 9, repeat (up to max_iter
    TLS runs, i.e. up to max_iter signals per period regime).

    extra_passes > 0 (full-frame light curves): a long-regime detection with
    one or two events on data cannot become a periodic candidate, and in
    full-frame data it is usually a one-off artefact, sometimes paired by TLS
    with one real event of a weaker signal. For such a peak only the events
    that are individually significant (S/N >= SINGLE_SNR_MIN, i.e. the ones
    the single-event search reports anyway) are masked, the rest is left in
    for the next pass, and the pass does not count towards max_iter. At most
    extra_passes such passes are run.

    on_pass(found) -> True stops the search (used by injection tests).

    Returns (signals, removed) where removed marks binned cadences masked by
    detections.
    """
    removed = np.zeros(len(tb), bool)
    p_split = split_period(tb, cb=cb)
    signals = []
    it, counted, extra = 0, 0, 0
    while counted < max_iter:
        it += 1
        k = ~removed
        if k.sum() < 1000:
            break
        found, _, _ = search_once(tb[k], fb[k], eb[k], star, p_split, it, save_prefix, verbose,
                                  cb=None if cb is None else cb[k])
        for sg in found:
            sg["p_split"] = float(p_split)
        signals.extend(found)
        if on_pass is not None and on_pass(found):
            break
        det = [sg for sg in found if sg["detected"]]
        if not det:
            break
        free = False
        for sg in det:
            few = sg["regime"] == "long" and sg["n_good_transits"] <= 2
            if few and extra < extra_passes:
                strong = [tc for tc, snr in event_snrs(tb[k], fb[k], eb[k], sg) if snr >= cfg.SINGLE_SNR_MIN]
                if strong:
                    w = max(3.0 * sg["duration_d"], sg["duration_d"] + 2 / 24)
                    for tc in strong:
                        removed |= np.abs(tb - tc) < 0.5 * w
                    sg["extra_pass"], sg["masked_events"] = True, strong
                    free = True
                    if verbose:
                        print(f"        few-event peak: masked only the event(s) at "
                              f"{', '.join(f'{tc:.2f}' for tc in strong)}; pass not counted", flush=True)
                    continue
            removed |= mask_signal(tb, sg)
        if free:
            extra += 1
        else:
            counted += 1
    return signals, removed


def known_alias(period, known_period, tol=0.01, max_int=4):
    """Return 'n:m' if period ~= known_period * n/m for small integers."""
    if not (period and known_period and np.isfinite(period) and np.isfinite(known_period)):
        return None
    r = period / known_period
    for n in range(1, max_int + 1):
        for m in range(1, max_int + 1):
            if abs(r / (n / m) - 1) < tol:
                return f"{n}:{m}"
    return None


# --------------------------------------------------------------------------
# Single-event (box matched filter) search
# --------------------------------------------------------------------------
def _box_stat(t, f, dur_d, cadence_d):
    """Mean flux deficit in a box of width dur_d centred on each cadence, and
    the fraction of the box (and of each flank) that has data."""
    c = np.concatenate([[0.0], np.cumsum(f - 1.0)])
    lo = np.searchsorted(t, t - dur_d / 2, "left")
    hi = np.searchsorted(t, t + dur_d / 2, "right")
    n = hi - lo
    depth = -(c[hi] - c[lo]) / np.maximum(n, 1)
    expect = dur_d / cadence_d
    cov = n / expect
    l0 = np.searchsorted(t, t - 1.5 * dur_d, "left")
    h1 = np.searchsorted(t, t + 1.5 * dur_d, "right")
    cov_l = (lo - l0) / expect
    cov_r = (h1 - hi) / expect
    # flank-referenced depth: robust against residual slow trends
    nl, nr = np.maximum(lo - l0, 1), np.maximum(h1 - hi, 1)
    base = 0.5 * ((c[lo] - c[l0]) / nl + (c[h1] - c[hi]) / nr)
    depth_flank = base + depth
    return depth, depth_flank, cov, cov_l, cov_r


def single_event_search(tb, fb, sb, durations_h=cfg.SINGLE_DURATIONS_H,
                        snr_min=cfg.SINGLE_SNR_MIN, cadence_d=10 / 1440.0, min_cov=0.7, cb=None):
    """Box matched filter over the given durations on the flattened, binned,
    masked light curve.

    For each duration D the statistic is the mean flux deficit in a window of
    width D, divided by the robust (MAD) scatter of that same statistic over
    the sector -- i.e. the noise estimate includes red noise at timescale D.

    Returns a list of events (dicts), strongest first, one per time cluster.
    Both dips (sign=-1) and equally-significant brightenings (sign=+1) are
    returned; the latter are a systematics control.
    """
    cands = []
    for s in np.unique(sb):
        i = np.where(sb == s)[0]
        t, f = tb[i], fb[i]
        if len(t) < 200:
            continue
        cad = float(np.median(cb[i])) if cb is not None else cadence_d    # this sector's cadence
        best = None
        for D in durations_h:
            d = D / 24.0
            if d < 1.99 * cad:            # a box needs at least two points
                continue
            depth, depth_fl, cov, cl, cr = _box_stat(t, f, d, cad)
            ok = cov >= min_cov
            if ok.sum() < 50:
                continue
            sig = robust_sigma(depth[ok])
            if not np.isfinite(sig) or sig <= 0:
                continue
            snr = np.where(ok, depth / sig, 0.0)
            arr = np.vstack([snr, depth, depth_fl, cov, cl, cr, np.full(len(t), D)])
            if best is None:
                best = arr
            else:
                better = np.abs(arr[0]) > np.abs(best[0])
                best[:, better] = arr[:, better]
        if best is None:
            continue
        snr = best[0]
        # peak picking: iteratively take the max |snr|, blank +-max(D, 0.5 d)
        work = np.abs(snr).copy()
        while True:
            j = int(np.argmax(work))
            if work[j] < snr_min:
                break
            D = best[6, j]
            cands.append(dict(
                sector=int(s), t_mid=float(t[j]), duration_h=float(D),
                snr=float(abs(snr[j])), sign=-1 if snr[j] > 0 else 1,
                depth_ppm=float(best[1, j] * 1e6), depth_flank_ppm=float(best[2, j] * 1e6),
                cov_in=float(best[3, j]), cov_left=float(best[4, j]), cov_right=float(best[5, j]),
                t_from_sector_start=float(t[j] - t[0]), t_to_sector_end=float(t[-1] - t[j]),
            ))
            work[np.abs(t - t[j]) < max(1.5 * D / 24.0, 0.5)] = 0.0
    cands.sort(key=lambda c: -c["snr"])
    return cands
