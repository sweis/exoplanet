"""Simulated TESS light curves for the tests; no network access is needed."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import injection  # noqa: E402

STAR = dict(R=1.0, M=1.0, rho_tic=1.0, u=[0.40, 0.20], tmag=10.0, ra=0.0, dec=0.0)
KNOWN = dict(period=11.3, t0=2003.1, duration_d=0.18)       # known planet of every simulated star


def simulate(signal=None, sectors=5, cadence_min=10.0, noise=4e-4, seed=1):
    """Light curve of `sectors` consecutive sectors with a data gap in the middle of each,
    slow stellar variability, white noise and the transits of the known planet.

    signal: function of time that returns the relative flux of an additional signal.
    """
    rng = np.random.default_rng(seed)
    t, s = [], []
    for k in range(sectors):
        x = 2000.0 + 27.4 * k + np.arange(0, 26.0, cadence_min / 1440)
        x = x[(x < x[0] + 12.5) | (x > x[0] + 13.8)]
        t.append(x)
        s.append(np.full(len(x), k + 1))
    t, s = np.concatenate(t), np.concatenate(s)
    f = 1 + 2e-3 * np.sin(2 * np.pi * t / 9.7) + rng.normal(0, noise, len(t))
    f *= injection.transit_model(t, KNOWN["period"], KNOWN["t0"], 3e-3, STAR)
    if signal is not None:
        f *= signal(t)
    n = np.arange(1, sectors + 1)
    return dict(time=t, flux=f, sap=f.copy(), sector=s, sectors=n, sector_cadence_d=np.full(sectors, cadence_min / 1440),
                dump_times=2000.0 + np.arange(1.5, 27.4 * sectors, 3.1), cx=np.zeros(len(t)) + rng.normal(0, 1e-3, len(t)),
                cy=rng.normal(0, 1e-3, len(t)), bkg=np.zeros(len(t)))


@pytest.fixture(scope="session")
def star():
    return dict(STAR)


@pytest.fixture(scope="session")
def known():
    return dict(KNOWN)
