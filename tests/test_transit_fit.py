"""Transit model and parameter estimation."""
import numpy as np
import pytest
from conftest import simulate

from pipeline import injection, transit_fit, vetting_tests as vt

P, T0, RP, B = 9.4, 2004.4, 0.045, 0.35


def test_durations_match_the_analytic_formula():
    a = injection.a_over_rs(P, 1.0)
    inc = np.arccos(B / a)
    t14 = P / np.pi * np.arcsin(np.sqrt((1 + RP) ** 2 - B ** 2) / (a * np.sin(inc))) * 24      # Winn (2010), eq. 14
    t23 = P / np.pi * np.arcsin(np.sqrt((1 - RP) ** 2 - B ** 2) / (a * np.sin(inc))) * 24
    assert transit_fit.durations_h(P, RP, B, 1.0) == pytest.approx((t14, t23), rel=1e-6)
    assert transit_fit.durations_h(P, 0.1, 0.95, 1.0)[1] == 0                                   # grazing: no flat bottom


def test_scaled_semi_major_axis_of_the_earth():
    assert injection.a_over_rs(365.25, 1.0) == pytest.approx(215.0, rel=0.005)


def test_exposure_averaging():
    x, args = np.array([0.0, 0.1, 0.3]), (P, RP, B, 1.0, 0.4, 0.2)
    short, long = (transit_fit.light_curve(x, *args, np.full(3, e), 0.6) for e in (1e-4, 30 / 1440))
    assert 1 - short[0] == pytest.approx(RP ** 2 * 1.13, rel=0.06)              # limb darkening deepens the centre
    assert short[2] == pytest.approx(1, abs=1e-9) and long[2] == pytest.approx(1, abs=1e-9)
    assert short[1] < 1 and short[0] < long[0] < 1


def test_fit_recovers_the_injected_parameters(star, known):
    lc = simulate(lambda t: vt._batman_model((t - T0 + P / 2) % P - P / 2, P, RP, B, 1.0, star["u"]), sectors=6, noise=2e-4)
    dur = float(injection.duration_d(P, 1.0, RP, B))
    v = vt.prepare(lc, [known], dict(period=P, t0=T0, duration_d=dur))
    d = transit_fit.transit_data(v, P, T0, dur)
    s = dict(R=1.0, e_R=0.05, M=1.0, e_M=0.05, rho=1.0, e_rho=0.2, teff=5772.0, e_teff=100.0, u=star["u"])
    res = transit_fit.fit(d, P, T0 + 0.01, dur, s, n_steps=1500, n_burn=1000)
    par = transit_fit.derived(res, d, s)

    def pull(name, true):
        m, up, down = par[name]
        return abs(m - true) / max(up, down)
    assert pull("period_d", P) < 3 and pull("rp_rs", RP) < 3 and pull("t14_h", dur * 24) < 3
    assert par["rp_rearth"][0] == pytest.approx(RP * 109.08, rel=0.08)
    assert par["a_au"][0] == pytest.approx((P / 365.25) ** (2 / 3), rel=0.02)
    assert par["insol_earth"][0] == pytest.approx(par["a_au"][0] ** -2, rel=0.05)
