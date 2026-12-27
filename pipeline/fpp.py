"""False-positive probabilities with TRICERATOPS (Giacalone et al. 2021)."""
from __future__ import annotations

import contextlib
import io
import os
import time
import warnings
from types import SimpleNamespace
from unittest import mock

import numpy as np

from . import config as cfg, cutouts, lightcurves

CUTOUT_SIZE = 22            # pixels, used by TRICERATOPS for its default search radius of 10 pixels


def aperture_pixels(tic: int, sector: int):
    """(column, row) of the pixels of the photometric aperture."""
    import lightkurve as lk

    path = lightcurves.download_tpf(tic, sector)
    if path is None:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tpf = lk.read(path)
    yy, xx = np.where(np.asarray(tpf.pipeline_mask, bool))
    return np.column_stack([xx + tpf.column, yy + tpf.row])


def folded_for_triceratops(v: dict, period, t0, dur, n_bins=120, half_width_dur=4.0):
    """Folded and binned light curve: (days from mid-transit, flux, flux error)."""
    hw = min(half_width_dur * dur, 0.25 * period)
    x = (v["t"] - t0 + 0.5 * period) % period - 0.5 * period
    j = np.abs(x) < hw
    x, y = x[j], v["f"][j]
    n_bins = int(np.clip(len(x) // 8, 20, n_bins))
    edges = np.linspace(-hw, hw, n_bins + 1)
    k = np.clip(np.digitize(x, edges) - 1, 0, n_bins - 1)
    cnt = np.bincount(k, minlength=n_bins)
    ok = cnt >= min(5, max(2, len(x) // n_bins // 2))
    yb = np.bincount(k, y, minlength=n_bins)[ok] / cnt[ok]
    xb = 0.5 * (edges[1:] + edges[:-1])[ok]
    # error: scatter of the binned out-of-transit points
    oot = np.abs(xb) > 0.75 * dur
    sig = float(np.std(yb[oot])) if oot.sum() > 5 else float(np.std(yb))
    return xb, yb, sig


def trilegal(tic: int, ra: float, dec: float, timeout_s=480):
    """TRILEGAL star counts at the target position (cached), used for the background-star
    scenarios. TRICERATOPS stops waiting for the server after about 50 s; crowded fields
    take longer. Returns the file name, or None if the server gives no result."""
    import pandas as pd
    import requests
    from triceratops.funcs import query_TRILEGAL

    path = cfg.DATA / "triceratops" / str(tic) / f"{tic}_TRILEGAL.csv"
    if path.exists():
        return str(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        url = query_TRILEGAL(float(ra), float(dec), verbose=0)
        start, text = time.time(), ""
        while time.time() - start < timeout_s:
            time.sleep(12)
            text = requests.get(url, timeout=60).text
            if "TRILEGAL normally terminated" in text:
                pd.read_csv(io.StringIO(text), sep=r"\s+").to_csv(path)
                return str(path)
    except Exception as e:  # noqa: BLE001
        print(f"      TRILEGAL query failed: {e!r}"[:200])
    return None


class _LocalCutouts:
    """Replaces lightkurve.search_tesscut inside TRICERATOPS with files that are already on disk.

    lightkurve looks up every sector with a MAST portal query that can take minutes, and
    TRICERATOPS silently skips a sector if the download fails.
    """

    def __init__(self, files):
        self.files = files

    def search_tesscut(self, target, sector):
        from astropy.io import fits

        hdu = fits.open(self.files[int(sector)])
        return SimpleNamespace(download_all=lambda cutout_size: [SimpleNamespace(hdu=hdu)])


def run(tic: int, ra: float, dec: float, sectors: list[int], v: dict, period, t0, dur, depth,
        n_runs=5, N=1_000_000) -> dict:
    """Mean FPP and nearby FPP of n_runs TRICERATOPS runs.

    sectors: sectors whose apertures define which nearby stars are considered.
    N: Monte Carlo draws per scenario. The scatter between the runs is reported.
    """
    import triceratops.triceratops as tr

    work = cfg.DATA / "triceratops" / str(tic)
    work.mkdir(parents=True, exist_ok=True)
    apertures = {int(s): ap for s in sectors if (ap := aperture_pixels(tic, s)) is not None and len(ap)}
    files = {s: cutouts.download(tic, ra, dec, s, size=CUTOUT_SIZE) for s in apertures}
    apertures = {s: ap for s, ap in apertures.items() if files[s] is not None}
    if not apertures:
        return dict(status="error", note="no apertures or full-frame-image cutouts available")
    stars_file = trilegal(tic, ra, dec)
    drop = [] if stars_file else ["DTP", "DEB", "BTP", "BEB"]      # scenarios that need star counts
    xb, yb, sig = folded_for_triceratops(v, period, t0, dur)
    cwd, buf = os.getcwd(), io.StringIO()
    os.chdir(work)                         # TRICERATOPS writes files to the working directory
    try:
        with (warnings.catch_warnings(), contextlib.redirect_stdout(buf),
              mock.patch.object(tr, "lightkurve", _LocalCutouts(files))):
            warnings.simplefilter("ignore")
            for attempt in range(3):                # the constructor queries the TIC
                try:
                    target = tr.target(ID=int(tic), sectors=np.array(list(apertures)), trilegal_fname=stars_file)
                    break
                except Exception:  # noqa: BLE001
                    if attempt == 2:
                        raise
                    time.sleep(20 * (attempt + 1))
            if len(target.TESS_images) != len(apertures):
                raise RuntimeError("TRICERATOPS could not read all cutouts")
            target.calc_depths(tdepth=float(depth), all_ap_pixels=list(apertures.values()))
            fpps, nfpps = [], []
            for _ in range(n_runs):
                target.calc_probs(time=xb, flux_0=yb, flux_err_0=sig, P_orb=float(period),
                                  N=N, parallel=True, verbose=0, drop_scenario=drop)
                fpps.append(float(target.FPP))
                nfpps.append(float(target.NFPP))
        probs = target.probs[["ID", "scenario", "prob"]].sort_values("prob", ascending=False).head(8)
        fpp, nfpp = float(np.mean(fpps)), float(np.mean(nfpps))
        note = f"FPP={fpp:.3g}+-{np.std(fpps):.2g}, NFPP={nfpp:.2g}+-{np.std(nfpps):.1g}"
        if drop:
            note += " (without the background-star scenarios DTP, DEB, BTP and BEB: lower limits)"
        return dict(status="done", note=note, fpp=fpp, fpp_std=float(np.std(fpps)), nfpp=nfpp,
                    nfpp_std=float(np.std(nfpps)), n_runs=n_runs, n_draws=N, sectors=list(apertures), dropped_scenarios=drop,
                    top_scenarios=[dict(id=str(r.ID), scenario=str(r.scenario), prob=float(r.prob))
                                   for r in probs.itertuples()])
    except Exception as e:  # noqa: BLE001
        return dict(status="error", note=f"TRICERATOPS failed: {e!r}"[:400])
    finally:
        os.chdir(cwd)
