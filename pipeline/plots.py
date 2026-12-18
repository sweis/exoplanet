"""Diagnostic plots for candidates. One PNG per diagnostic."""
from __future__ import annotations

import numpy as np

from . import detrend as dt, style, vet

plt = style.apply()


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
class CompressedTime:
    """Maps BTJD onto an axis with the inter-sector gaps removed."""

    def __init__(self, time, sector, pad=2.0):
        self.secs = [int(s) for s in np.unique(sector)]
        self.t0, self.t1, self.off = {}, {}, {}
        x = 0.0
        for s in self.secs:
            t = time[sector == s]
            self.t0[s], self.t1[s] = t[0], t[-1]
            self.off[s] = x - t[0]
            x += (t[-1] - t[0]) + pad
        self.total = x

    def x(self, time, sector):
        off = np.array([self.off[int(s)] for s in np.unique(sector)])
        lut = dict(zip([int(s) for s in np.unique(sector)], off))
        return time + np.vectorize(lut.get)(sector.astype(int))

    def x_of_times(self, times):
        """x for arbitrary times (NaN if outside every sector)."""
        out = np.full(len(times), np.nan)
        for s in self.secs:
            j = (times >= self.t0[s] - 0.01) & (times <= self.t1[s] + 0.01)
            out[j] = times[j] + self.off[s]
        return out

    def decorate(self, ax, every=None):
        n = len(self.secs)
        every = every or max(1, n // 22)
        for i, s in enumerate(self.secs):
            a = self.t0[s] + self.off[s]
            ax.axvline(a - 1.0, color=style.GRID, lw=0.5, zorder=0)
            if i % every == 0:
                ax.text(a, 1.0, f"S{s}", transform=ax.get_xaxis_transform(), fontsize=6,
                        color=style.TEXT2, va="bottom")
        ax.set_xlim(-2, self.total)
        ax.set_xlabel("observed time (days, inter-sector gaps removed; sector labels on top)")
        ax.grid(False)


def _bin(t, f, width_d):
    if len(t) == 0:
        return t, f
    k = np.floor((t - t[0]) / width_d).astype(np.int64)
    _, start, cnt = np.unique(k, return_index=True, return_counts=True)
    return np.add.reduceat(t, start) / cnt, np.add.reduceat(f, start) / cnt


def _ylim(y, lo=0.5, hi=99.5, pad=0.3):
    a, b = np.nanpercentile(y, [lo, hi])
    return a - pad * (b - a), b + pad * (b - a)


def _ticks(ax, ct, times, color, label, y=0.02, h=0.05):
    x = ct.x_of_times(np.asarray(times, float))
    x = x[np.isfinite(x)]
    if len(x):
        ax.vlines(x, y, y + h, transform=ax.get_xaxis_transform(), color=color, lw=1.0, label=label)


def _transit_times(period, t0, tmin, tmax):
    if not (np.isfinite(period) and period > 0):
        return np.array([t0])
    n = np.arange(np.ceil((tmin - t0) / period), np.floor((tmax - t0) / period) + 1)
    return t0 + n * period


def title(tic, cand, extra=""):
    if cand.get("period"):
        s = (f"TIC {tic}  -  P = {cand['period']:.5f} d, T0 = {cand['t0']:.4f} BTJD, "
             f"duration {cand['duration_d'] * 24:.2f} h")
    else:
        s = f"TIC {tic}  -  single event at {cand['t0']:.4f} BTJD, duration {cand['duration_d'] * 24:.1f} h"
    return s + (f"  -  {extra}" if extra else "")


# --------------------------------------------------------------------------
# light-curve overview: raw / detrended / residual
# --------------------------------------------------------------------------
def lightcurve_panels(outdir, tic, lc, v, cand, masks, known_label="known planet"):
    t, sec = lc["time"], lc["sector"]
    ct = CompressedTime(t, sec)
    tc_c = _transit_times(cand.get("period", np.nan), cand["t0"], t[0], t[-1])
    tc_k = np.concatenate([_transit_times(k["period"], k["t0"], t[0], t[-1]) for k in masks[:1]]) \
        if masks else np.array([])

    def panel(fname, y, sel, ttl, ylabel, trend=None):
        fig, ax = plt.subplots(figsize=(13, 3.0))
        for s in ct.secs:
            j = (sec == s) & sel & np.isfinite(y)
            if j.sum() < 10:
                continue
            tb, fb = _bin(t[j], y[j], 30 / 1440)
            ax.plot(tb + ct.off[s], fb, ".", ms=1.2, color=style.BLUE, rasterized=True)
            if trend is not None:
                jj = (sec == s) & np.isfinite(trend)
                tb2, trb = _bin(t[jj], trend[jj], 30 / 1440)
                ax.plot(tb2 + ct.off[s], trb, "-", lw=0.6, color=style.ORANGE)
        ok = sel & np.isfinite(y)
        ax.set_ylim(*_ylim(y[ok][:: max(1, ok.sum() // 200000)], 0.1, 99.9, 0.25))
        _ticks(ax, ct, tc_k, style.AQUA, known_label, y=0.0)
        _ticks(ax, ct, tc_c, style.ORANGE, "candidate transit times", y=0.06)
        ct.decorate(ax)
        ax.set_ylabel(ylabel)
        ax.set_title(ttl, pad=12)
        ax.legend(loc="upper right", ncol=3, fontsize=7, bbox_to_anchor=(1.0, 1.16))
        fig.savefig(outdir / fname)
        plt.close(fig)

    allsel = np.ones(len(t), bool)
    panel("raw.png", lc["flux"], allsel,
          title(tic, cand, "raw stitched PDCSAP (30-min bins) with biweight trend (orange)"),
          "normalised flux", trend=v["trend"])
    panel("detrended.png", v["flat_all"], allsel,
          title(tic, cand, "detrended, known planet NOT masked (30-min bins)"), "flattened flux")
    panel("residual.png", v["flat_all"], v["keep"],
          title(tic, cand, "residual: detrended, known planet masked, upward outliers clipped (30-min bins)"),
          "flattened flux")


# --------------------------------------------------------------------------
# phase fold, odd/even
# --------------------------------------------------------------------------
def _fold_ax(ax, v, period, t0, dur, sel=None, half_width=3.5, model=None, color=style.BLUE, nbin=None):
    vv = v if sel is None else dict(t=v["t"][sel], f=v["f"][sel], sigma=v["sigma"][sel])
    prof = vet.folded_profile(vv, period, t0, dur, half_width=half_width, nbins=nbin)
    step = max(1, len(prof["x"]) // 15000)
    ax.plot(prof["x"][::step] * 24, (prof["y"][::step] - 1) * 1e6, ".", ms=1.5, color=style.POINTS,
            rasterized=True, zorder=1)
    ax.errorbar(prof["xb"] * 24, (prof["yb"] - 1) * 1e6, prof["eb"] * 1e6, fmt="o", ms=3.5, color=color,
                elinewidth=0.8, zorder=3)
    if model is not None:
        ax.plot(model[0] * 24, (model[1] - 1) * 1e6, "-", color=style.ORANGE, lw=1.6, zorder=4)
    ax.axvspan(-dur * 12, dur * 12, color=style.GRID, alpha=0.5, zorder=0, lw=0)
    lim = 4.5 * np.nanstd((prof["yb"] - 1) * 1e6) + 2 * np.nanmedian(prof["eb"]) * 1e6
    depth = -np.nanmin((prof["yb"] - 1) * 1e6)
    ax.set_ylim(-max(lim, 1.6 * depth), max(lim, 0.9 * depth))
    ax.set_xlim(-prof["hw"] * 24, prof["hw"] * 24)
    ax.set_xlabel("hours from mid-transit")
    return prof


def phase_folded(outdir, tic, v, cand, shape=None, star=None):
    P, t0, dur = cand["period"], cand["t0"], cand["duration_d"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw=dict(width_ratios=[1, 1.25]))
    model = None
    if shape and shape.get("rp_rs_fit") and star:
        x = np.linspace(-3.5 * dur, 3.5 * dur, 400)
        try:
            model = (x, vet._batman_model(x, P, shape["rp_rs_fit"], shape["b_fit"], shape["rho_fit"], star["u"]))
        except Exception:  # noqa: BLE001
            model = None
    _fold_ax(a1, v, P, t0, dur, model=model)
    a1.set_ylabel("flux - 1 (ppm)")
    a1.set_title("Folded on the candidate ephemeris (blue: binned, orange: limb-darkened fit)")
    # full orbit, binned
    ph = ((v["t"] - t0) / P + 0.25) % 1.0 - 0.25
    nb = int(np.clip(P / (dur / 2), 40, 400))
    edges = np.linspace(-0.25, 0.75, nb + 1)
    k = np.clip(np.digitize(ph, edges) - 1, 0, nb - 1)
    cnt = np.bincount(k, minlength=nb)
    ok = cnt > 5
    yb = np.bincount(k, v["f"], minlength=nb)[ok] / cnt[ok]
    eb = np.bincount(k, v["sigma"], minlength=nb)[ok] / cnt[ok] / np.sqrt(cnt[ok])
    a2.errorbar(0.5 * (edges[1:] + edges[:-1])[ok], (yb - 1) * 1e6, eb * 1e6, fmt="o", ms=2.5,
                color=style.BLUE, elinewidth=0.6)
    a2.axvline(0.5, color=style.ORANGE, lw=0.8, ls="--")
    a2.text(0.5, 0.97, " phase 0.5 (secondary?)", transform=a2.get_xaxis_transform(), fontsize=7,
            color=style.TEXT2, va="top")
    a2.set_xlabel("orbital phase")
    a2.set_title("Full orbit, binned")
    fig.suptitle(title(tic, cand), x=0.01, ha="left", fontsize=9.5, y=1.02)
    fig.savefig(outdir / "phase_folded.png")
    plt.close(fig)


def odd_even(outdir, tic, v, cand, res):
    P, t0, dur = cand["period"], cand["t0"], cand["duration_d"]
    n = np.round((v["t"] - t0) / P).astype(int)
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.5), sharey=True)
    for ax, par, name, key in ((axes[0], 1, "odd transits", "depth_odd_ppm"),
                               (axes[1], 0, "even transits", "depth_even_ppm")):
        sel = (n % 2) == par
        if sel.sum() > 20:
            _fold_ax(ax, v, P, t0, dur, sel=sel, nbin=24)
        d = res.get(key)
        if d is not None:
            ax.axhline(-d, color=style.ORANGE, lw=1.0, ls="--")
            e = res.get(key.replace("_ppm", "_err_ppm"))
            ax.set_title(f"{name}: depth {d:.0f}" + (f" +- {e:.0f}" if e else "") + " ppm")
        else:
            ax.set_title(name)
    axes[0].set_ylabel("flux - 1 (ppm)")
    fig.suptitle(title(tic, cand, f"odd/even: {res['status'].upper()} - {res['note']}"), x=0.01, ha="left",
                 fontsize=9, y=1.03)
    fig.savefig(outdir / "odd_even.png")
    plt.close(fig)


# --------------------------------------------------------------------------
# per sector / per transit
# --------------------------------------------------------------------------
def per_sector(outdir, tic, cand, res, depth_ppm):
    rows = res.get("per_sector") or []
    fig, ax = plt.subplots(figsize=(max(6, 0.28 * len(rows) + 3), 3.4))
    if rows:
        x = np.arange(len(rows))
        d = np.array([r["depth_ppm"] for r in rows])
        e = np.array([r["err_ppm"] for r in rows])
        ax.errorbar(x, d, e, fmt="o", ms=4, color=style.BLUE, elinewidth=0.9)
        ax.axhline(0, color=style.TEXT2, lw=0.8)
        ax.axhline(depth_ppm, color=style.ORANGE, lw=1.0, ls="--")
        ax.text(len(rows) - 0.5, depth_ppm, " mean depth", color=style.TEXT2, fontsize=7, va="bottom", ha="right")
        ax.set_xticks(x, [f"S{r['sector']}\n({r['n_transits']})" for r in rows], fontsize=6.5)
        ax.set_xlim(-0.7, len(rows) - 0.3)
    ax.set_ylabel("transit depth in that sector (ppm)")
    ax.set_xlabel("sector (number of transits)")
    ax.grid(axis="x")
    ax.set_title(title(tic, cand, f"per-sector depth: {res['status'].upper()}"), fontsize=9)
    ax.text(0.0, -0.33, res["note"][:230], transform=ax.transAxes, fontsize=7, color=style.TEXT2)
    fig.savefig(outdir / "per_sector.png")
    plt.close(fig)


def transit_gallery(outdir, tic, lc, v, cand, ev, max_panels=24):
    """Individual transit events (the strongest contributors first)."""
    P, t0, dur = cand.get("period", np.nan), cand["t0"], cand["duration_d"]
    if len(ev["tc"]) == 0:
        return
    w = ev["depth"] / ev["err"]
    order = np.argsort(-w)[:max_panels]
    order = order[np.argsort(ev["tc"][order])]
    n = len(order)
    ncol = min(6, n)
    nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(2.6 * ncol, 2.0 * nrow), squeeze=False, sharey=True)
    dumps = vet.dump_events(lc["dump_times"])
    hw = max(3.0 * dur, 0.4)
    for ax in axes.ravel():
        ax.set_visible(False)
    yl = []
    for ax, i in zip(axes.ravel(), order):
        ax.set_visible(True)
        tc = ev["tc"][i]
        j = np.abs(v["t"] - tc) < hw
        x, y = (v["t"][j] - tc) * 24, (v["f"][j] - 1) * 1e6
        ax.plot(x, y, ".", ms=1.5, color=style.POINTS, rasterized=True)
        if j.sum() > 10:
            tb, fb = _bin(v["t"][j], v["f"][j], max(dur / 6, 10 / 1440))
            ax.plot((tb - tc) * 24, (fb - 1) * 1e6, "o-", ms=2.5, lw=0.8, color=style.BLUE)
            yl.append(np.nanpercentile(np.abs((fb - 1) * 1e6), 99))
        ax.axvspan(-dur * 12, dur * 12, color=style.GRID, alpha=0.6, lw=0, zorder=0)
        for d in dumps[np.abs(dumps - tc) < hw]:
            ax.axvline((d - tc) * 24, color=style.BAD, lw=0.9, ls=":")
        ax.set_title(f"{tc:.2f} (S{ev['sector'][i]})  {ev['depth'][i] * 1e6:.0f}+-{ev['err'][i] * 1e6:.0f} ppm",
                     fontsize=7)
        ax.set_xlim(-hw * 24, hw * 24)
        ax.tick_params(labelsize=6)
    if yl:
        m = 1.4 * max(yl)
        axes[0][0].set_ylim(-m, m)
    fig.suptitle(title(tic, cand, f"individual transits (strongest {n} of {len(ev['tc'])}); "
                                  "red dotted = momentum dump; x in hours, y in ppm"),
                 x=0.01, ha="left", fontsize=9, y=1.0 + 0.04 / nrow)
    fig.tight_layout()
    fig.savefig(outdir / "transits.png")
    plt.close(fig)


# --------------------------------------------------------------------------
# periodogram
# --------------------------------------------------------------------------
def periodogram(outdir, tic, cand, periods, power, known_period=None, iteration=1, sde=None):
    fig, ax = plt.subplots(figsize=(11, 3.3))
    # max-pool to a manageable number of points without losing peaks
    order = np.argsort(periods)
    p, s = periods[order], power[order]
    nb = 6000
    if len(p) > nb:
        edges = np.logspace(np.log10(p[0]), np.log10(p[-1]), nb + 1)
        k = np.clip(np.digitize(p, edges) - 1, 0, nb - 1)
        smax = np.full(nb, -np.inf)
        np.maximum.at(smax, k, s)
        ok = np.isfinite(smax)
        p, s = np.sqrt(edges[1:] * edges[:-1])[ok], smax[ok]
    ax.plot(p, s, "-", lw=0.6, color=style.BLUE)
    P = cand["period"]
    top = np.nanmax(s)
    for mult, lab in ((1, "P"), (0.5, "P/2"), (2, "2P"), (1 / 3, "P/3"), (3, "3P")):
        if p[0] < P * mult < p[-1]:
            ax.axvline(P * mult, color=style.ORANGE, lw=0.9 if mult == 1 else 0.5, ls="-" if mult == 1 else ":",
                       zorder=0)
            ax.text(P * mult, top * 1.04, lab, color=style.TEXT2, fontsize=7, ha="center")
    if known_period:
        ax.axvline(known_period, color=style.AQUA, lw=0.9, ls="--", zorder=0)
        ax.text(known_period, top * 1.11, "known planet P", color=style.TEXT2, fontsize=7, ha="center")
    ax.axhline(9, color=style.TEXT2, lw=0.6, ls="--")
    ax.text(p[-1], 9, " SDE = 9", fontsize=7, color=style.TEXT2, va="bottom", ha="right")
    ax.set_xscale("log")
    ax.set_ylim(min(0, np.nanmin(s)), top * 1.2)
    ax.set_xlabel("trial period (d)")
    ax.set_ylabel("TLS SDE")
    ax.set_title(title(tic, cand, f"TLS periodogram, iteration {iteration}"
                                  + (f", peak SDE {sde:.1f}" if sde else "")), fontsize=9)
    fig.savefig(outdir / "periodogram.png")
    plt.close(fig)


# --------------------------------------------------------------------------
# centroid
# --------------------------------------------------------------------------
def centroid(outdir, tic, lc, v, cand, cen_res, pix_summary=None, imgs=None, loc=None, neighbours=None):
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.0), gridspec_kw=dict(width_ratios=[1.25, 1, 1.1]))
    P, t0, dur = cand.get("period", np.nan), cand["t0"], cand["duration_d"]
    # (a) folded centroid moments
    ax = axes[0]
    for name, col, lab in (("cx", style.BLUE, "column"), ("cy", style.ORANGE, "row")):
        c = lc[name]
        sel = v["keep"] & np.isfinite(c)
        y = np.zeros(sel.sum())
        tt, ss = lc["time"][sel], lc["sector"][sel]
        cc = c[sel]
        for s in np.unique(ss):
            j = ss == s
            y[j] = cc[j] - np.nanmedian(cc[j])
        if np.isfinite(P) and P > 0:
            x = (tt - t0 + 0.5 * P) % P - 0.5 * P
        else:
            x = tt - t0
        hw = min(4 * dur, 0.49 * P) if np.isfinite(P) else 4 * dur
        j = np.abs(x) < hw
        if j.sum() < 30:
            continue
        # remove a local linear baseline per fold window is overkill: bin only
        edges = np.linspace(-hw, hw, 25)
        k = np.clip(np.digitize(x[j], edges) - 1, 0, 23)
        cnt = np.bincount(k, minlength=24)
        ok = cnt > 3
        yb = np.bincount(k, y[j], minlength=24)[ok] / cnt[ok]
        sd = np.sqrt(np.maximum(np.bincount(k, y[j] ** 2, minlength=24)[ok] / cnt[ok] - yb ** 2, 0) / cnt[ok])
        yb = yb - np.nanmedian(yb)
        ax.errorbar(0.5 * (edges[1:] + edges[:-1])[ok] * 24, yb * 1e3, sd * 1e3, fmt="o-", ms=3, lw=0.8,
                    color=col, label=lab, elinewidth=0.7)
    ax.axvspan(-dur * 12, dur * 12, color=style.GRID, alpha=0.6, lw=0, zorder=0)
    ax.set_xlabel("hours from mid-transit")
    ax.set_ylabel("flux-weighted centroid (millipixel)")
    ax.legend(loc="upper right")
    ax.set_title(f"SPOC centroid, all sectors: {cen_res['status'].upper()}", fontsize=9)
    # (b) best difference image
    ax = axes[1]
    ax.grid(False)
    if imgs:
        r = max(imgs, key=lambda q: q["aperture_snr"] if np.isfinite(q["aperture_snr"]) else -9)
        m = np.nanmax(np.abs(r["snr_img"]))
        im = ax.imshow(r["snr_img"], origin="lower", cmap=style.DIV, vmin=-m, vmax=m)
        ap = r["aperture"]
        ax.contour(ap.astype(float), levels=[0.5], colors=[style.TEXT], linewidths=0.9)
        ax.plot(*r["target_px"], "+", ms=12, mew=1.6, color=style.TEXT)
        plt.colorbar(im, ax=ax, fraction=0.046, label="(out - in) / noise")
        ax.set_title(f"Difference image, sector {r['sector']} ({r['n_transits']} transit(s))\n"
                     "+ target, outline = SPOC aperture", fontsize=8)
        ax.set_xlabel("pixel column")
        ax.set_ylabel("pixel row")
    else:
        ax.text(0.5, 0.5, "no difference image", ha="center", transform=ax.transAxes, color=style.TEXT2)
    # (c) localisation map
    ax = axes[2]
    ax.grid(False)
    if loc is not None:
        g = loc["grid"]
        im = ax.imshow(np.clip(loc["dchi2"], 0, 40), origin="lower", cmap=style.SEQ.reversed(),
                       extent=[g[0], g[-1], g[0], g[-1]])
        ax.contour(g, g, loc["dchi2"], levels=[2.30, 11.83], colors=[style.TEXT, style.TEXT],
                   linewidths=[1.2, 0.7], linestyles=["-", "--"])
        ax.plot(0, 0, "+", ms=13, mew=1.8, color=style.ORANGE, label="target")
        ax.plot(loc["best_east"], loc["best_north"], "x", ms=8, mew=1.6, color=style.TEXT, label="best fit")
        if neighbours:
            e = [n["d_east_arcsec"] for n in neighbours]
            nn = [n["d_north_arcsec"] for n in neighbours]
            ax.scatter(e, nn, s=14, facecolor="none", edgecolor=style.BAD, lw=0.8,
                       label="stars bright enough to mimic")
        ax.set_xlim(g[-1], g[0])     # east to the left
        ax.set_ylim(g[0], g[-1])
        ax.set_xlabel("offset east (arcsec)")
        ax.set_ylabel("offset north (arcsec)")
        plt.colorbar(im, ax=ax, fraction=0.046, label="delta chi2 (clipped at 40)")
        ax.legend(loc="lower left", fontsize=6.5, frameon=True, framealpha=0.85)
        ax.set_title(f"Source localisation, {loc['n_sectors']} sectors, {loc['detection_sigma']:.1f} sigma\n"
                     "contours: 1 sigma (solid), 3 sigma (dashed)", fontsize=8)
    else:
        ax.text(0.5, 0.5, "no localisation", ha="center", transform=ax.transAxes, color=style.TEXT2)
    note = cen_res["note"] + ("\n" + pix_summary["note"] if pix_summary else "")
    fig.suptitle(title(tic, cand, "centroid / difference-image check"), x=0.01, ha="left", fontsize=9.5, y=1.04)
    fig.text(0.01, -0.06, note[:420], fontsize=7, color=style.TEXT2, wrap=True)
    fig.savefig(outdir / "centroid.png")
    plt.close(fig)


# --------------------------------------------------------------------------
# single events
# --------------------------------------------------------------------------
def single_event(outdir, tic, lc, v, cand, others=None):
    """Zoom on one event: PDCSAP, SAP, flattened, background, centroids, and
    the same time window in other targets (common-mode check)."""
    t0, dur = cand["t0"], cand["duration_d"]
    hw = max(4 * dur, 1.0)
    j = np.abs(lc["time"] - t0) < hw
    x = (lc["time"][j] - t0) * 24
    dumps = vet.dump_events(lc["dump_times"])
    rows = [("PDCSAP", lc["flux"][j], style.BLUE), ("SAP", lc["sap"][j], style.AQUA),
            ("flattened", v["flat_all"][j], style.BLUE), ("background (e-/s)", lc["bkg"][j], style.ORANGE),
            ("centroid col (px)", lc["cx"][j], style.TEXT2), ("centroid row (px)", lc["cy"][j], style.TEXT2)]
    n_o = len(others or [])
    fig, axes = plt.subplots(len(rows) + (1 if n_o else 0), 1, figsize=(9, 1.55 * (len(rows) + (1 if n_o else 0))),
                             sharex=True)
    for ax, (name, y, col) in zip(axes, rows):
        ax.plot(x, y, ".", ms=1.5, color=style.POINTS, rasterized=True)
        ok = np.isfinite(y)
        if ok.sum() > 10:
            tb, fb = _bin(lc["time"][j][ok], y[ok], 20 / 1440)
            ax.plot((tb - t0) * 24, fb, "-", lw=1.0, color=col)
            ax.set_ylim(*_ylim(fb, 0, 100, 0.25))
        ax.axvspan(-dur * 12, dur * 12, color=style.GRID, alpha=0.6, lw=0, zorder=0)
        for d in dumps[np.abs(dumps - t0) < hw]:
            ax.axvline((d - t0) * 24, color=style.BAD, lw=0.9, ls=":")
        ax.set_ylabel(name, fontsize=7.5)
        ax.tick_params(labelsize=7)
    if n_o:
        ax = axes[-1]
        for k, (otic, ot, of) in enumerate(others):
            jj = np.abs(ot - t0) < hw
            if jj.sum() < 10:
                continue
            tb, fb = _bin(ot[jj], of[jj], 30 / 1440)
            sc = dt.robust_sigma(fb)
            ax.plot((tb - t0) * 24, (fb - 1) / (sc if sc > 0 else 1) + 6 * k, "-", lw=0.7, color=style.TEXT2)
        ax.axvspan(-dur * 12, dur * 12, color=style.GRID, alpha=0.6, lw=0, zorder=0)
        ax.set_ylabel("other targets\n(sigma, offset)", fontsize=7.5)
        ax.tick_params(labelsize=7)
    axes[-1].set_xlabel("hours from event mid-time (red dotted = momentum dump)")
    axes[0].set_title(title(tic, cand), fontsize=9)
    fig.savefig(outdir / "event.png")
    plt.close(fig)
