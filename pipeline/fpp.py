"""TRICERATOPS false-positive probability wrapper."""
from __future__ import annotations

import contextlib
import io
import os
import time
import warnings

import numpy as np

from . import config as cfg, lcio, vet


def aperture_pixels(tic: int, sector: int):
    """Absolute (column, row) CCD coordinates of the SPOC photometric aperture."""
    import lightkurve as lk

    path = lcio.download_tpf(tic, sector)
    if path is None:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tpf = lk.read(path)
    yy, xx = np.where(np.asarray(tpf.pipeline_mask, bool))
    return np.column_stack([xx + tpf.column, yy + tpf.row])


def folded_for_triceratops(v: dict, period, t0, dur, n_bins=120, half_width_dur=4.0):
    """Phase-folded, binned light curve around transit: (days from mid-transit,
    flux, scalar flux error)."""
    hw = min(half_width_dur * dur, 0.25 * period)
    x = (v["t"] - t0 + 0.5 * period) % period - 0.5 * period
    j = np.abs(x) < hw
    x, y = x[j], v["f"][j]
    n_bins = int(np.clip(len(x) // 8, 20, n_bins))        # sparse (FFI) folds get fewer, fuller bins
    edges = np.linspace(-hw, hw, n_bins + 1)
    k = np.clip(np.digitize(x, edges) - 1, 0, n_bins - 1)
    cnt = np.bincount(k, minlength=n_bins)
    ok = cnt >= min(5, max(2, len(x) // n_bins // 2))
    yb = np.bincount(k, y, minlength=n_bins)[ok] / cnt[ok]
    xb = 0.5 * (edges[1:] + edges[:-1])[ok]
    # empirical scatter of the binned out-of-transit points
    oot = np.abs(xb) > 0.75 * dur
    sig = float(np.std(yb[oot])) if oot.sum() > 5 else float(np.std(yb))
    return xb, yb, sig


def run(tic: int, sectors: list[int], v: dict, period, t0, dur, depth, n_runs=3, N=100000,
        verbose=False) -> dict:
    """Run TRICERATOPS n_runs times and return mean/std FPP and NFPP plus the
    scenario table of the last run.

    sectors: the (few) sectors whose apertures/cutouts are used.
    N: number of Monte-Carlo draws per scenario (1e6 is the package default;
       1e5 keeps the run to a few minutes and is repeated n_runs times to show
       the scatter).
    """
    import triceratops.triceratops as tr

    work = cfg.DATA / "triceratops" / str(tic)
    work.mkdir(parents=True, exist_ok=True)
    aps, used = [], []
    for s in sectors:
        ap = aperture_pixels(tic, s)
        if ap is not None and len(ap):
            aps.append(ap)
            used.append(int(s))
    if not used:
        return dict(status="n/a", note="no apertures available for TRICERATOPS")
    xb, yb, sig = folded_for_triceratops(v, period, t0, dur)
    cwd = os.getcwd()
    os.chdir(work)                         # triceratops writes <TIC>_TRILEGAL.csv to the cwd
    buf = io.StringIO()
    try:
        tfile = work / f"{tic}_TRILEGAL.csv"
        with warnings.catch_warnings(), contextlib.redirect_stdout(buf if not verbose else os.sys.stdout):
            warnings.simplefilter("ignore")
            target = None
            for attempt in range(3):          # MAST/TESScut requests fail transiently
                try:
                    target = tr.target(ID=int(tic), sectors=np.array(used),
                                       trilegal_fname=str(tfile) if tfile.exists() else None)
                    break
                except Exception as e:  # noqa: BLE001
                    last = e
                    time.sleep(20 * (attempt + 1))
            if target is None:
                raise last
            target.calc_depths(tdepth=float(depth), all_ap_pixels=aps)
            # Background-star scenarios need a TRILEGAL population file. If the
            # TRILEGAL service could not be reached and no file was supplied,
            # those scenarios must be dropped explicitly (the package otherwise
            # crashes), and the FPP is then OPTIMISTIC.
            have_trilegal = (target.trilegal_fname is not None) or (target.trilegal_url is not None)
            drop = [] if have_trilegal else ["DTP", "DEB", "BTP", "BEB"]
            fpps, nfpps = [], []
            for _ in range(n_runs):
                target.calc_probs(time=xb, flux_0=yb, flux_err_0=sig, P_orb=float(period),
                                  N=N, parallel=True, verbose=0, drop_scenario=drop)
                fpps.append(float(target.FPP))
                nfpps.append(float(target.NFPP))
        probs = target.probs[["ID", "scenario", "prob"]].copy()
        probs = probs.sort_values("prob", ascending=False).head(8)
        stars = target.stars
        nearby = stars[(stars["tdepth"] > 0)] if "tdepth" in stars else stars.iloc[:0]
        fpp, nfpp = float(np.mean(fpps)), float(np.mean(nfpps))
        # Giacalone et al. 2021 thresholds
        if fpp < 0.015 and nfpp < 1e-3:
            verdict = "statistically validated planet range (FPP<0.015, NFPP<1e-3)"
        elif fpp < 0.5 and nfpp < 1e-3:
            verdict = "likely planet range (FPP<0.5, NFPP<1e-3)"
        elif nfpp > 0.1:
            verdict = "likely nearby false positive (NFPP>0.1)"
        else:
            verdict = "inconclusive"
        return dict(status="done", fpp=fpp, fpp_std=float(np.std(fpps)), nfpp=nfpp,
                    nfpp_std=float(np.std(nfpps)), fpp_runs=fpps, nfpp_runs=nfpps,
                    sectors=used, n_draws=N, verdict=verdict,
                    background_scenarios_included=bool(have_trilegal),
                    dropped_scenarios=drop,
                    n_stars_considered=int(len(stars)), n_stars_with_depth=int(len(nearby)),
                    top_scenarios=[dict(id=str(r.ID), scenario=str(r.scenario), prob=float(r.prob))
                                   for r in probs.itertuples()],
                    note=(f"FPP={fpp:.3g}+-{np.std(fpps):.2g}, NFPP={nfpp:.3g} -> {verdict}"
                          + ("" if have_trilegal else " [TRILEGAL unreachable: background-star scenarios "
                             "(DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]")))
    except Exception as e:  # noqa: BLE001
        return dict(status="error", note=f"TRICERATOPS failed: {e!r}"[:400], log=buf.getvalue()[-1500:])
    finally:
        os.chdir(cwd)
