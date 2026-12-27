"""Transit-model fit and derived planet parameters.

Model: limb-darkened transit (batman, quadratic law) on a circular orbit,
averaged over the exposure time of each data point.

Free parameters: T0 (at the epoch nearest the middle of the data), P,
ln(Rp/Rs), b, ln(rho_star), u1, u2.

Priors: log-normal rho_star from the TIC mass and radius; Gaussian u1 and u2
(sigma 0.1) about the TESS-band values used in the search; uniform in the
other parameters, with 0 <= b < 1 + Rp/Rs.

Noise: the robust point-to-point scatter of each sector, multiplied by a
red-noise factor beta (Pont et al. 2006; Winn et al. 2008), the ratio of the
observed scatter of transit-length box depths across the sector to the
white-noise expectation.
"""
from __future__ import annotations

import numpy as np

from . import catalogs, detrend as dt, injection, vetting_tests as vt

BIN_MIN = 10.0            # data with a shorter cadence are averaged to this
HALF_WIDTH = 3.0          # data used on each side of mid-transit, in transit durations
LD_SIGMA = 0.1
R_SUN_EARTH, R_SUN_AU, TEFF_SUN = 109.076, 0.00465047, 5772.0
PARAMS = ("t0", "period", "ln_rp_rs", "b", "ln_rho", "u1", "u2")


def star_parameters(tic: int, u) -> dict:
    """Stellar parameters and uncertainties from the TIC, with limb-darkening coefficients u."""
    s = catalogs.tic_params(tic)
    return dict(R=s["rad"], e_R=s["e_rad"], M=s["mass"], e_M=s["e_mass"], rho=s["rho"], e_rho=s["e_rho"],
                teff=s["Teff"], e_teff=s["e_Teff"], logg=s["logg"], tmag=s["Tmag"], distance_pc=s["d"],
                ra=s["ra"], dec=s["dec"], u=list(u))


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------
def red_noise_factor(v: dict, sector: int, period, t0, dur) -> float:
    """Red-noise factor of one sector: scatter of out-of-transit box depths over the
    white-noise expectation, at least 1."""
    j = v["sector"] == sector
    t, f, s = v["t"][j], v["f"][j], float(np.median(v["sigma"][j]))
    z = []
    for tc in np.arange(t[0] + 0.5 * dur, t[-1] - 0.5 * dur, 0.5 * dur):
        if abs((tc - t0 + 0.5 * period) % period - 0.5 * period) < 2.0 * dur:
            continue
        x = np.abs(t - tc)
        inn, out = x < 0.5 * dur, (x > dur) & (x < 3.0 * dur)
        cad = v["cad"][j][np.argmin(x)]
        if inn.sum() * cad < 0.7 * dur or out.sum() * cad < dur or inn.sum() < 2:
            continue
        z.append((f[out].mean() - f[inn].mean()) / (s * np.sqrt(1 / inn.sum() + 1 / out.sum())))
    return max(1.0, float(dt.robust_sigma(np.array(z)))) if len(z) >= 10 else np.nan


def transit_data(v: dict, period, t0, dur, epochs=None) -> dict:
    """Data around every usable transit, each normalised to its own
    out-of-transit mean and binned to at least BIN_MIN.

    v: flattened light curve of vt.prepare. epochs: transit numbers to
    use (default: those that pass the coverage cuts of vt.transit_events)."""
    if epochs is None:
        epochs = vt.transit_events(v, period, t0, dur)["n"]
    hw = min(HALF_WIDTH * dur, 0.45 * period)
    beta = {int(s): red_noise_factor(v, s, period, t0, dur) for s in np.unique(v["sector"])}
    fallback = np.nanmedian(list(beta.values())) if np.isfinite(list(beta.values())).any() else 1.5
    cols = {k: [] for k in ("t", "y", "e", "exp", "n", "sector")}
    for n in epochs:
        tc = t0 + n * period
        j = np.abs(v["t"] - tc) < hw
        t, f, sig, cad = v["t"][j], v["f"][j], v["sigma"][j], v["cad"][j]
        out = np.abs(t - tc) > 0.75 * dur
        f = f / np.average(f[out], weights=1 / sig[out] ** 2)
        width = BIN_MIN / 1440.0
        k = np.floor((t - t[0]) / width).astype(int)
        k = np.where(cad >= 0.75 * width, np.arange(len(t)) + k.max() + 1, k)     # do not bin long-cadence data
        for q in np.unique(k):
            i = k == q
            sec = int(v["sector"][j][i][0])
            b = beta[sec] if np.isfinite(beta[sec]) else fallback
            cols["t"].append(t[i].mean())
            cols["y"].append(f[i].mean())
            cols["e"].append(sig[i].mean() / np.sqrt(i.sum()) * b)
            cols["exp"].append(max(width if i.sum() > 1 else 0.0, cad[i][0]))
            cols["n"].append(n)
            cols["sector"].append(sec)
    d = {k: np.array(x) for k, x in cols.items()}
    d["beta"] = {s: (b if np.isfinite(b) else float(fallback)) for s, b in beta.items() if s in set(d["sector"])}
    return d


# --------------------------------------------------------------------------
# model
# --------------------------------------------------------------------------
def light_curve(x, period, rp_rs, b, rho, u1, u2, exp, half_range):
    """Model flux at times x (days from mid-transit), averaged over exposures of length exp."""
    import batman

    a = injection.a_over_rs(period, rho)
    p = batman.TransitParams()
    p.t0, p.per, p.rp, p.a = 0.0, period, rp_rs, a
    p.inc = float(np.degrees(np.arccos(min(b / a, 1.0))))
    p.ecc, p.w, p.u, p.limb_dark = 0.0, 90.0, [u1, u2], "quadratic"
    g = np.linspace(-half_range, half_range, 801)
    m = batman.TransitModel(p, g).light_curve(p)
    c = np.concatenate([[0.0], np.cumsum(0.5 * (m[1:] + m[:-1]) * np.diff(g))])     # integral of the model
    return (np.interp(x + 0.5 * exp, g, c) - np.interp(x - 0.5 * exp, g, c)) / exp


def durations_h(period, rp_rs, b, rho):
    """(T14, T23) in hours for a circular orbit; T23 = 0 for a grazing transit."""
    a = injection.a_over_rs(period, rho)
    sin_i = np.sqrt(1 - np.minimum(b / a, 1.0) ** 2)

    def t(k):
        return period / np.pi * np.arcsin(np.clip(np.sqrt(np.clip(k ** 2 - b ** 2, 0, None)) / (a * sin_i), 0, 1)) * 24

    return t(1 + rp_rs), np.where(b < 1 - rp_rs, t(1 - rp_rs), 0.0)


def _log_prob(th, d, prior, half_range):
    t0, period, lrp, b, lrho, u1, u2 = th
    rp = np.exp(lrp)
    if not (0 <= b < 1 + rp and 1e-3 < rp < 0.5 and u1 >= 0 and u1 + u2 <= 1 and u1 + 2 * u2 >= 0 and period > 0):
        return -np.inf
    lp = -0.5 * (((lrho - prior["ln_rho"][0]) / prior["ln_rho"][1]) ** 2 + ((u1 - prior["u"][0]) / LD_SIGMA) ** 2
                 + ((u2 - prior["u"][1]) / LD_SIGMA) ** 2)
    x = d["t"] - t0 - (d["n"] - prior["n_ref"]) * period
    if np.max(np.abs(x)) > half_range - np.max(d["exp"]):
        return -np.inf
    m = light_curve(x, period, rp, b, np.exp(lrho), u1, u2, d["exp"], half_range)
    return lp - 0.5 * np.sum(((d["y"] - m) / d["e"]) ** 2)


# --------------------------------------------------------------------------
# fit
# --------------------------------------------------------------------------
def fit(d: dict, period, t0, dur, star: dict, n_walkers=40, n_steps=6000, n_burn=2000, seed=1) -> dict:
    """Sample the posterior. star: R, e_R, M, e_M, rho, e_rho, teff, e_teff
    (solar units, K) and u (two limb-darkening coefficients)."""
    import emcee
    from scipy.optimize import minimize

    rng = np.random.default_rng(seed)
    n_ref = int(np.round(np.average(d["n"])))
    prior = dict(ln_rho=(np.log(star["rho"]), star["e_rho"] / star["rho"]), u=star["u"], n_ref=n_ref)
    half_range = 1.35 * np.max(np.abs(d["t"] - t0 - d["n"] * period)) + 2 * np.max(d["exp"])
    inn = np.abs(d["t"] - t0 - d["n"] * period) < 0.4 * dur
    depth = max(1.0 - np.average(d["y"][inn], weights=d["e"][inn] ** -2), 1e-5)
    span = max(np.ptp(d["n"]), 1)
    scale = np.array([0.02 * dur, 0.02 * dur / span, 0.03, 0.1, 0.05, 0.03, 0.03])

    def start(b):
        return np.array([t0 + n_ref * period, period, 0.5 * np.log(depth), b, prior["ln_rho"][0], *star["u"]])

    def cost(q, x0):
        v = _log_prob(x0 + q * scale, d, prior, half_range)
        return -v if np.isfinite(v) else 1e12

    x_best, c_best = None, np.inf
    for b0 in (0.1, 0.5, 0.8):
        x0 = start(b0)
        r = minimize(cost, np.zeros(7), args=(x0,), method="Nelder-Mead",
                     options=dict(maxiter=4000, xatol=1e-3, fatol=1e-3))
        if r.fun < c_best:
            x_best, c_best = x0 + r.x * scale, r.fun
    p0 = []
    while len(p0) < n_walkers:
        q = x_best + scale * rng.normal(size=7)
        q[3] = abs(q[3])
        if np.isfinite(_log_prob(q, d, prior, half_range)):
            p0.append(q)
    np.random.seed(seed)
    sampler = emcee.EnsembleSampler(n_walkers, 7, _log_prob, args=(d, prior, half_range),
                                    moves=[(emcee.moves.DEMove(), 0.8), (emcee.moves.DESnookerMove(), 0.2)])
    sampler.run_mcmc(np.array(p0), n_burn + n_steps, progress=False)
    tau = sampler.get_autocorr_time(discard=n_burn, tol=0)
    chain = sampler.get_chain(discard=n_burn, flat=True)
    lp = sampler.get_log_prob(discard=n_burn, flat=True)
    return dict(chain=chain, log_prob=lp, n_ref=n_ref, half_range=half_range, prior=prior,
                acceptance=float(np.mean(sampler.acceptance_fraction)), tau=[float(x) for x in tau],
                n_eff=float(len(chain) / np.max(tau)))


def derived(res: dict, d: dict, star: dict, seed=2) -> dict:
    """Posterior summaries {name: (median, +error, -error)} of the fitted and derived parameters."""
    rng = np.random.default_rng(seed)
    c = res["chain"]
    n = len(c)
    t0, period, rp, b, rho = c[:, 0], c[:, 1], np.exp(c[:, 2]), c[:, 3], np.exp(c[:, 4])

    def draw(x, e):
        return np.clip(rng.normal(x, e, n), 0.2 * x, None)

    R, M, teff = draw(star["R"], star["e_R"]), draw(star["M"], star["e_M"]), draw(star["teff"], star["e_teff"])
    a_rs = injection.a_over_rs(period, rho)
    a_au = (period / 365.25) ** (2 / 3) * M ** (1 / 3)
    t14, t23 = durations_h(period, rp, b, rho)
    sub = rng.choice(n, min(n, 3000), replace=False)
    depth = np.array([1 - light_curve(np.zeros(1), period[i], rp[i], b[i], rho[i], c[i, 5], c[i, 6],
                                      np.array([1e-4]), res["half_range"])[0] for i in sub])
    out = dict(
        t0_btjd=t0, period_d=period, rp_rs=rp, b=b, a_rs=a_rs, inc_deg=np.degrees(np.arccos(np.clip(b / a_rs, 0, 1))),
        t14_h=t14, t23_h=t23, depth_ppm=depth * 1e6, rho_star_solar=rho, u1=c[:, 5], u2=c[:, 6],
        rp_rearth=rp * R * R_SUN_EARTH, a_au=a_au,
        insol_earth=(R / a_au) ** 2 * (teff / TEFF_SUN) ** 4,
        teq_k=teff * np.sqrt(R * R_SUN_AU / (2 * a_au)))
    q = {k: np.percentile(x, [50, 84.13, 15.87]) for k, x in out.items()}
    return {k: (float(m), float(hi - m), float(m - lo)) for k, (m, hi, lo) in q.items()}


def best_model(fit: dict, x, exp):
    """Maximum-posterior model at times x (days from mid-transit). fit: best (parameters) and half_range."""
    t0, period, lrp, b, lrho, u1, u2 = fit["best"]
    x = np.asarray(x, float)
    return light_curve(x, period, np.exp(lrp), b, np.exp(lrho), u1, u2, np.broadcast_to(exp, x.shape),
                       max(float(fit["half_range"]), np.max(np.abs(x)) + np.max(exp)))
