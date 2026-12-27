"""Light-curve vetting tests on a simulated planet and on simulated false positives."""
import numpy as np
import pytest
from conftest import simulate

from pipeline import injection, vetting, vetting_tests as vt

P, T0, DEPTH = 5.317, 2001.7, 2e-3


def vet(signal, star, known, dur):
    lc = simulate(signal, sectors=6)
    v = vt.prepare(lc, [known], dict(period=P, t0=T0, duration_d=dur))
    ev = vt.transit_events(v, P, T0, dur)
    depth = vt.wmean(ev["depth"], ev["err"])[0]
    return ev, dict(transit_snr=vt.test_transit_snr(ev, 0.0), odd_even=vt.test_odd_even(ev),
                    secondary=vt.test_secondary(v, P, T0, dur, depth), shape=vt.test_shape(v, P, T0, dur, depth, star),
                    sector_consistency=vt.test_sector_consistency(ev), systematics=vt.test_systematics(ev, lc, v, P, dur))


def eclipse(t, t0, star, period=P, rp=0.3, b=1.1):
    """Grazing eclipse, normalised to a depth of one."""
    x = (t - t0 + 0.5 * period) % period - 0.5 * period
    m = 1 - vt._batman_model(x, period, rp, b, star["rho_tic"], star["u"])
    return m / m.max()


def test_planet_passes(star, known):
    dur = float(injection.duration_d(P, star["rho_tic"], np.sqrt(DEPTH), 0.3))
    ev, tests = vet(lambda t: injection.transit_model(t, P, T0, DEPTH, star), star, known, dur)
    assert {k: t["status"] for k, t in tests.items()} == dict.fromkeys(tests, "pass")
    assert vetting.disposition(tests) == "PC"
    assert vt.wmean(ev["depth"], ev["err"])[0] == pytest.approx(DEPTH, rel=0.15)


def test_eclipsing_binary_at_twice_the_period(star, known):
    dur = float(injection.duration_d(P, star["rho_tic"], np.sqrt(DEPTH), 0.3))

    def signal(t):
        return (injection.transit_model(t, 2 * P, T0, DEPTH, star) + injection.transit_model(t, 2 * P, T0 + P, 0.6 * DEPTH, star) - 1)
    _, tests = vet(signal, star, known, dur)
    assert tests["odd_even"]["status"] == "fail"
    assert vetting.flags(tests) == ["SS"] and vetting.disposition(tests) == "FP"


def test_grazing_eclipsing_binary_with_secondary(star, known):
    dur = float(injection.duration_d(P, star["rho_tic"], 0.3, 1.1))
    _, tests = vet(lambda t: 1 - 4e-3 * eclipse(t, T0, star) - 1.5e-3 * eclipse(t, T0 + 0.5 * P, star), star, known, dur)
    assert tests["secondary"]["status"] == "fail"
    assert tests["shape"]["status"] == "fail"
    assert vetting.disposition(tests) == "FP"


def test_transit_too_long_for_the_star(star, known):
    dense = 1 / 27                                      # transits three times longer than for the assumed star
    dur = float(injection.duration_d(P, dense, np.sqrt(DEPTH), 0.3))
    _, tests = vet(lambda t: vt._batman_model((t - T0 + 0.5 * P) % P - 0.5 * P, P, np.sqrt(DEPTH), 0.3, dense, star["u"]),
                   star, known, dur)
    assert tests["shape"]["status"] == "warn"


def test_signal_in_one_sector_only(star, known):
    dur = float(injection.duration_d(P, star["rho_tic"], np.sqrt(DEPTH), 0.3))
    _, tests = vet(lambda t: np.where((t > 2054) & (t < 2081.5), injection.transit_model(t, P, T0, 2 * DEPTH, star), 1.0),
                   star, known, dur)
    assert tests["sector_consistency"]["status"] == "fail"
    assert "NT" in vetting.flags(tests)


def test_known_planet_is_recognised(known):
    dur = known["duration_d"]
    half = vetting.test_period_alias(known["period"] / 2, known["t0"], dur, known)
    other = vetting.test_period_alias(known["period"] * 1.41, known["t0"], dur, known)
    assert half["status"] == "fail" and other["status"] == "pass"
    assert vetting.disposition(dict(period_alias=half)) == "TOI"
