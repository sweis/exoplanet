"""Detrending, periodic search and single-transit search on simulated light curves."""
import numpy as np
import pytest
from conftest import simulate

from pipeline import detrend, injection, search


def test_detrending_preserves_the_transit_depth(star, known):
    depth, P, t0 = 2e-3, 6.7, 2001.9
    lc = simulate(lambda t: injection.transit_model(t, P, t0, depth, star), noise=1e-4)
    dur = float(injection.duration_d(P, star["rho_tic"], np.sqrt(depth), 0.3))
    flat, _ = detrend.detrend(lc["time"], lc["flux"], lc["sector"])         # transits not masked
    inside = detrend.transit_mask(lc["time"], P, t0, 0.5 * dur) & ~detrend.transit_mask(
        lc["time"], known["period"], known["t0"], 2 * known["duration_d"]) & np.isfinite(flat)
    model = injection.transit_model(lc["time"], P, t0, depth, star)
    assert np.mean(1 - flat[inside]) == pytest.approx(np.mean(1 - model[inside]), rel=0.05)


def test_known_transits_are_masked(known):
    lc = simulate()
    p = detrend.prepare(lc, [known])
    assert not np.any(detrend.transit_mask(p["tb"], known["period"], known["t0"], known["duration_d"]))
    assert detrend.robust_sigma(p["fb"]) == pytest.approx(4e-4, rel=0.1)
    assert p["fb"].min() > 1 - 3e-3                                         # nothing left of the 3000 ppm transits


def test_search_recovers_an_injected_planet(star, known):
    P, t0, depth = 7.31, 2002.4, 8e-4
    lc = simulate(lambda t: injection.transit_model(t, P, t0, depth, star))
    p = detrend.prepare(lc, [known])
    signals, _ = search.iterative_search(p["tb"], p["fb"], p["eb"], star, max_iter=1, verbose=False, cb=p["cb"])
    best = max(signals, key=lambda s: s["sde"])
    assert best["above_threshold"]
    assert best["period"] == pytest.approx(P, rel=1e-3)
    assert abs((best["t0"] - t0 + P / 2) % P - P / 2) < 0.05
    assert best["depth_ppm"] == pytest.approx(800, rel=0.25)


def test_search_finds_nothing_in_noise(star, known):
    p = detrend.prepare(simulate(seed=4), [known])
    signals, _ = search.iterative_search(p["tb"], p["fb"], p["eb"], star, max_iter=1, verbose=False, cb=p["cb"])
    assert not any(s["above_threshold"] for s in signals)


def test_single_transit_search(star, known):
    t0 = 2045.2
    lc = simulate(lambda t: injection.single_transit_model(t, t0, 2.5e-3, 6 / 24, star))
    p = detrend.prepare(lc, [known])
    events = [e for e in search.single_event_search(p["tb"], p["fb"], p["sb"], cb=p["cb"]) if e["sign"] < 0]
    assert events[0]["snr"] > 7
    assert events[0]["t_mid"] == pytest.approx(t0, abs=0.05)
    assert events[0]["sector"] == 2


@pytest.mark.parametrize("period, alias", [(11.3, "1:1"), (22.6, "2:1"), (5.65, "1:2"), (16.95, "3:2"), (7.31, None)])
def test_aliases_of_the_known_period(known, period, alias):
    assert search.known_alias(period, known["period"]) == alias
