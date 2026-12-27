"""Tests of a signal with other reductions of the TESS data and with held-out data.

depths()               transit depth in SAP flux, with other detrending windows, in the light
                       curves of other pipelines, and in sectors that were not searched
half_period()          depth half a period from the transits
predict_last_season()  ephemeris from all but the last observing season, tested on that season
other_periods()        largest S/N reached at other periods, an empirical false-alarm level

The depth errors are the photometric errors multiplied by the red-noise factor of each
sector and, if larger than one, by the scatter between transits.
"""
from __future__ import annotations

import time

import numpy as np

from . import config as cfg, cutouts, detrend as dt, lightcurves, vetting_tests as vt
from .transit_fit import red_noise_factor
from .utils import read_json, write_json

SEASON_GAP_D = 200.0


def observed_sectors(tic: int, ra: float, dec: float) -> list[int]:
    """Sectors in which the star was observed in the full-frame images (cached)."""
    path = cfg.CATALOGS / "tesscut_sectors" / f"{tic}.json"
    if not path.exists():
        from astropy.coordinates import SkyCoord
        from astroquery.mast import Tesscut

        tab = Tesscut.get_sectors(coordinates=SkyCoord(ra, dec, unit="deg"))
        time.sleep(cfg.MAST_SLEEP_S)
        write_json(path, sorted(int(s) for s in tab["sector"]))
    return read_json(path)


def mean_depth(lc, masks, cand, others=(), window=dt.WINDOW_D, sectors=None, edge_cut=None) -> dict | None:
    """Weighted mean depth of the transits of `cand` in light curve lc.

    masks: known transits; others: other signals of the star (vetting.other_signals).
    """
    if lc is None:
        return None
    if sectors is not None:
        j = np.isin(lc["sector"], sectors)
        lc = dict({k: lc[k][j] for k in ("time", "flux", "sector")}, sectors=lc["sectors"],
                  sector_cadence_d=lc["sector_cadence_d"])
        if not j.any():
            return None
    v = vt.prepare(lc, masks, cand, *others, window=window, edge_cut=edge_cut)
    if len(v["t"]) < 100:
        return None
    P, t0, dur = cand["period"], cand["t0"], cand["duration_d"]
    ev = vt.transit_events(v, P, t0, dur)
    if not len(ev["depth"]):
        return None
    beta = {s: red_noise_factor(v, s, P if np.isfinite(P) else 1e6, t0, dur) for s in np.unique(ev["sector"])}
    err = ev["err"] * np.array([beta[s] if np.isfinite(beta[s]) else 1.5 for s in ev["sector"]])
    d, e, _ = vt.wmean(ev["depth"], err)
    return dict(sectors=[int(s) for s in np.unique(ev["sector"])], n_transits=int(len(ev["depth"])),
                depth_ppm=float(d * 1e6), err_ppm=float(e * 1e6), snr=float(d / e))


def split_last_season(lc) -> tuple[list[int], list[int]] | None:
    """Sectors before and after the last gap longer than SEASON_GAP_D."""
    gaps = np.where(np.diff(lc["time"]) > SEASON_GAP_D)[0]
    if not len(gaps):
        return None
    early = lc["time"] <= lc["time"][gaps[-1]]
    return tuple([int(s) for s in np.unique(lc["sector"][j])] for j in (early, ~early))


def _depth_later(lc, masks, cand, others, period_err, sectors=None, edge_cut=None) -> dict | None:
    """Depth in sectors that were not used to determine the ephemeris.

    The period may differ from cand["period"] by up to twice its error, in steps that
    move the most distant transit by an eighth of the duration; the period with the
    largest S/N is used, and its difference in units of the error is returned.
    """
    if lc is None:
        return None
    t = lc["time"] if sectors is None else lc["time"][np.isin(lc["sector"], sectors)]
    if not len(t):
        return None
    n = np.max(np.abs(t - cand["t0"])) / cand["period"]
    k = int(np.ceil(2 * period_err * n / (0.125 * cand["duration_d"])))
    rows = [(j, mean_depth(lc, masks, dict(cand, period=cand["period"] + 2 * period_err * j / max(k, 1)), others,
                           sectors=sectors, edge_cut=edge_cut)) for j in range(-k, k + 1)]
    rows = [(j, r) for j, r in rows if r is not None]
    if not rows:
        return None
    j, r = max(rows, key=lambda x: x[1]["snr"])
    return dict(r, period_shift_sigma=2 * j / max(k, 1))


def depths(tic: int, out: dict, cand: dict, others=(), period_err=0.0, edge_cut=None) -> list[dict]:
    """Depth of the signal in every available reduction, one row each.

    cand: period, t0 (near the middle of the data) and duration_d; period_err: error of the
    period; others: other signals of the star, which are masked (vetting.other_signals);
    edge_cut: days removed at the ends of every segment in the sectors that were not searched.

    Sectors without a light curve from any pipeline are extracted from full-frame-image
    cutouts (cutouts.py) if a transit is predicted in them.
    """
    star, masks = out["star"], out["masks"]
    lc = lightcurves.load_stitched(tic, verbose=False)
    source = lightcurves.lc_source(tic)
    searched = [int(s) for s in lc["sectors"]]
    rows = []

    def add(data, r):
        if r is not None:
            rows.append(dict(data=data, **r))

    add(f"{source} PDCSAP (searched)", mean_depth(lc, masks, cand, others))
    add(f"{source} SAP", mean_depth(dict(lc, flux=lc["sap"]), masks, cand, others))
    for w in (0.75, 3.0):
        add(f"{source} PDCSAP, {w:g} d window", mean_depth(lc, masks, cand, others, window=w))
    seasons = split_last_season(lc)
    if seasons:
        for part in seasons:
            label = f"S{part[0]}-S{part[-1]}" if len(part) > 1 else f"S{part[0]}"
            add(f"{source} PDCSAP, {label}", mean_depth(lc, masks, cand, others, sectors=part))
    other = "TESS-SPOC" if source == "SPOC" else "SPOC"
    covered = set(searched)
    if len(lightcurves.sector_table(tic, other)):
        covered |= {int(s) for s in lightcurves.sector_table(tic, other)["sector"]}
        try:
            add(f"{other} PDCSAP" + (" (2-min)" if other == "SPOC" else " (FFI)"),
                mean_depth(lightcurves.load_stitched(tic, verbose=False, source=other), masks, cand, others))
        except Exception as e:  # noqa: BLE001
            print(f"  {other} light curve: {e!r}"[:200])
    observed = observed_sectors(tic, star["ra"], star["dec"])
    qlp = lightcurves.load_qlp(tic, sorted(set(searched) | set(observed)))
    if qlp is not None:
        got = [int(s) for s in qlp["sectors"]]
        covered |= set(got)
        add("QLP, searched sectors", mean_depth(qlp, masks, cand, others, sectors=[s for s in got if s in searched]))
        add("QLP, other sectors", _depth_later(qlp, masks, cand, others, period_err, [s for s in got if s not in searched], edge_cut))
    rest = [s for s in observed if s not in covered]
    if rest:
        add("FFI cutouts, other sectors",
            _depth_later(cutouts.load(tic, rest, star["ra"], star["dec"]), masks, cand, others, period_err, edge_cut=edge_cut))
    return rows


def half_period(tic: int, out: dict, cand: dict, others=()) -> list[dict]:
    """Depth half a period from the transits in the pipeline and QLP light curves: a secondary
    eclipse, or the intermediate transits if the true period is half as long."""
    shifted = dict(cand, t0=cand["t0"] + 0.5 * cand["period"])
    lc = lightcurves.load_stitched(tic, verbose=False)
    observed = observed_sectors(tic, out["star"]["ra"], out["star"]["dec"])
    qlp = lightcurves.load_qlp(tic, sorted({int(s) for s in lc["sectors"]} | set(observed)))
    rows = [dict(data=name, at=at, **r) for name, x in ((f"{lightcurves.lc_source(tic)} PDCSAP", lc), ("QLP", qlp))
            for at, c in (("transits", cand), ("half a period later", shifted))
            if (r := mean_depth(x, out["masks"], c, others)) is not None]
    return rows


def combine(rows: list[dict]) -> dict | None:
    """Weighted mean of several rows of depths()."""
    if not rows:
        return None
    d, e = np.array([r["depth_ppm"] for r in rows]), np.array([r["err_ppm"] for r in rows])
    w = e ** -2.0
    mean, err = float(np.sum(w * d) / w.sum()), float(w.sum() ** -0.5)
    return dict(sectors=sorted({s for r in rows for s in r["sectors"]}), n_transits=sum(r["n_transits"] for r in rows),
                depth_ppm=mean, err_ppm=err, snr=mean / err)


# --------------------------------------------------------------------------
# prediction of held-out data
# --------------------------------------------------------------------------
def _box_scan(t, f, w, period, t0, dur, shifts):
    """S/N of a box of width dur at each shift (days) from the ephemeris."""
    x = (t - t0 + 0.5 * period) % period - 0.5 * period
    o = np.argsort(x)
    x, wf, w = x[o], (w * (1.0 - f))[o], w[o]
    cw, cf = np.concatenate([[0.0], np.cumsum(w)]), np.concatenate([[0.0], np.cumsum(wf)])
    lo, hi = np.searchsorted(x, shifts - 0.5 * dur), np.searchsorted(x, shifts + 0.5 * dur)
    sw = cw[hi] - cw[lo]
    return np.where(sw > 0, (cf[hi] - cf[lo]) / np.sqrt(np.maximum(sw, 1e-30)), 0.0)


def predict_last_season(v: dict, period, t0, dur) -> dict | None:
    """Fit P and T0 to all but the last observing season and test the prediction there.

    v: detrended light curve (vetting.signal_lightcurve). Seasons are separated by gaps
    longer than SEASON_GAP_D. The search covers shifts of up to five durations in T0 and
    a drift of up to 15 durations over the earlier data. Returns None if the star was
    observed in one season only, or if either part has too few transits.
    """
    t = v["t"]
    gaps = np.where(np.diff(t) > SEASON_GAP_D)[0]
    if not len(gaps):
        return None
    early = t <= t[gaps[-1]]
    part = {k: {q: v[q][m] for q in ("t", "f", "sector", "sigma", "cad")} for k, m in (("early", early), ("late", ~early))}
    ev = {k: vt.transit_events(p, period, t0, dur) for k, p in part.items()}
    if len(ev["early"]["tc"]) < 2 or not len(ev["late"]["tc"]):
        return None
    e = part["early"]
    w = 1.0 / e["sigma"] ** 2
    # reference epoch in the middle of the earlier transits
    t_ref = t0 + np.round((np.mean(ev["early"]["tc"]) - t0) / period) * period
    span = max(np.ptp(ev["early"]["tc"]), period)
    dps = np.arange(-60, 61) * 0.25 * dur * period / span
    shifts = np.arange(-5, 5.001, 0.1) * dur
    snr = np.array([_box_scan(e["t"], e["f"], w, period + dp, t_ref, dur, shifts) for dp in dps])
    i, j = np.unravel_index(np.argmax(snr), snr.shape)
    p_early, t_early = period + dps[i], t_ref + shifts[j]
    ok = snr ** 2 > snr[i, j] ** 2 - 1.0
    ip, jp = np.where(ok)
    n_late = np.round((np.mean(ev["late"]["tc"]) - t_early) / p_early)
    # range of the predicted times allowed by the earlier data
    pred = (t_ref + shifts[jp]) + n_late * (period + dps[ip])
    best = t_early + n_late * p_early
    unc = max(0.5 * np.ptp(pred), 0.05 * dur)
    la = part["late"]
    beta = {s: red_noise_factor(la, s, period, t0, dur) for s in np.unique(la["sector"])}
    pe = vt.transit_events(la, p_early, t_early, dur)
    res = dict(early_sectors=[int(s) for s in np.unique(ev["early"]["sector"])], n_early=int(len(ev["early"]["tc"])),
               late_sectors=[int(s) for s in np.unique(ev["late"]["sector"])], period_early=float(p_early),
               snr_early=float(snr[i, j]), prediction_err_h=float(unc * 24))
    if len(pe["tc"]):
        d, s, _ = vt.wmean(pe["depth"], pe["err"] * np.array([beta[x] if np.isfinite(beta[x]) else 1.5 for x in pe["sector"]]))
        res.update(n_late=int(len(pe["tc"])), depth_ppm=float(d * 1e6), err_ppm=float(s * 1e6), snr=float(d / s))
    z = _box_scan(la["t"], la["f"], 1.0 / la["sigma"] ** 2, p_early, best, dur, shifts)
    res.update(best_shift_h=float(shifts[np.argmax(z)] * 24))
    return res


# --------------------------------------------------------------------------
# empirical false-alarm level
# --------------------------------------------------------------------------
def other_periods(v: dict, period, t0, dur, n=400, width=0.15) -> dict:
    """Largest S/N of a box of the same duration, at any epoch, for n trial periods within
    +-width of the period (excluding 1 % around it), compared with the signal itself.

    Time-correlated noise is included through the red-noise factor of each sector.
    """
    beta = {int(q): red_noise_factor(v, q, period, t0, dur) for q in np.unique(v["sector"])}
    b = np.array([beta[int(q)] if np.isfinite(beta[int(q)]) else 1.5 for q in v["sector"]])
    w = 1.0 / (v["sigma"] * b) ** 2
    own = float(_box_scan(v["t"], v["f"], w, period, t0, dur, np.linspace(-0.5, 0.5, 11) * dur).max())
    trial = period * np.linspace(1 - width, 1 + width, n)
    trial = trial[np.abs(trial / period - 1) > 0.01]
    best = np.array([_box_scan(v["t"], v["f"], w, p, t0, dur, np.arange(-0.5 * p + dur, 0.5 * p - dur, 0.25 * dur)).max()
                     for p in trial])
    return dict(n_periods=int(len(trial)), snr=own, max_snr_other=float(best.max()),
                p99_snr_other=float(np.percentile(best, 99)), n_other_above=int(np.sum(best >= own)))
