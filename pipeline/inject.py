"""Synthetic transit injection."""
from __future__ import annotations

import numpy as np


def a_over_rs(period_d: float, rho_solar: float) -> float:
    """Scaled semi-major axis for a circular orbit around a star of mean
    density rho (solar units)."""
    return 4.2066 * rho_solar ** (1 / 3) * period_d ** (2 / 3)


def duration_d(period_d, rho_solar, rp_rs=0.0, b=0.0):
    a = a_over_rs(period_d, rho_solar)
    x = np.sqrt(max((1 + rp_rs) ** 2 - b ** 2, 0.0)) / a
    return period_d / np.pi * np.arcsin(min(x, 1.0))


def transit_model(time, period, t0, depth, star: dict, b=0.3):
    """Limb-darkened transit (batman). depth = (Rp/Rs)^2."""
    import batman

    rho = star.get("rho_tic") or (star["M"] / star["R"] ** 3)
    a = a_over_rs(period, rho)
    p = batman.TransitParams()
    p.t0, p.per, p.rp, p.a = t0, period, float(np.sqrt(depth)), a
    p.inc = float(np.degrees(np.arccos(min(b / a, 1.0))))
    p.ecc, p.w = 0.0, 90.0
    p.u, p.limb_dark = list(star["u"]), "quadratic"
    return batman.TransitModel(p, time).light_curve(p)


def single_transit_model(time, t0, depth, dur_d, star: dict, b=0.3):
    """One transit of the requested total duration: choose a long period so
    that only one event falls in the data, and a/Rs to give the duration."""
    import batman

    period = 10000.0
    rp = float(np.sqrt(depth))
    x = np.sin(np.pi * dur_d / period)
    a = np.sqrt((1 + rp) ** 2 - b ** 2) / x
    p = batman.TransitParams()
    p.t0, p.per, p.rp, p.a = t0, period, rp, a
    p.inc = float(np.degrees(np.arccos(b / a)))
    p.ecc, p.w = 0.0, 90.0
    p.u, p.limb_dark = list(star["u"]), "quadratic"
    return batman.TransitModel(p, time).light_curve(p)
