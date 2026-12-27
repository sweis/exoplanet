"""Figures: light curve and vetting summary of one candidate, folded transits of all candidates."""
from __future__ import annotations

import numpy as np

from . import config as cfg, style, transit_fit, vetting_tests as vt

plt = style.apply()


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _bin(t, f, width_d):
    if len(t) == 0:
        return t, f
    k = np.floor((t - t[0]) / width_d).astype(np.int64)
    _, start, cnt = np.unique(k, return_index=True, return_counts=True)
    return np.add.reduceat(t, start) / cnt, np.add.reduceat(f, start) / cnt


def _transit_times(period, t0, tmin, tmax):
    if not (np.isfinite(period) and period > 0):
        return np.array([t0])
    return t0 + np.arange(np.ceil((tmin - t0) / period), np.floor((tmax - t0) / period) + 1) * period


class SectorAxis:
    """Time axis with the gaps between sectors removed."""

    def __init__(self, time, sector, pad=2.0):
        self.sectors = [int(s) for s in np.unique(sector)]
        self.start, self.end, self.offset, x = {}, {}, {}, 0.0
        for s in self.sectors:
            t = time[sector == s]
            self.start[s], self.end[s], self.offset[s] = t[0], t[-1], x - t[0]
            x += t[-1] - t[0] + pad
        self.length = x

    def position(self, times):
        out = np.full(len(times), np.nan)
        for s in self.sectors:
            j = (times >= self.start[s] - 0.01) & (times <= self.end[s] + 0.01)
            out[j] = times[j] + self.offset[s]
        return out[np.isfinite(out)]

    def decorate(self, ax, labels):
        step = max(1, len(self.sectors) // 22)
        for i, s in enumerate(self.sectors):
            a = self.start[s] + self.offset[s]
            ax.axvline(a - 1.0, color=style.GRID, lw=0.5, zorder=0)
            if labels and i % step == 0:
                ax.text(a, 1.01, f"S{s}", transform=ax.get_xaxis_transform(), fontsize=6.5, color=style.TEXT2,
                        va="bottom")
        ax.set_xlim(-2, self.length)
        ax.grid(False)


# --------------------------------------------------------------------------
# light curve
# --------------------------------------------------------------------------
def light_curve(path, name, lc, v, cand, known, window):
    """Normalised, detrended and masked light curve in 30-min bins."""
    t, sec = lc["time"], lc["sector"]
    axis = SectorAxis(t, sec)
    every = np.ones(len(t), bool)
    panels = [("normalised", lc["flux"], every, v["trend"], f"PDCSAP flux and {window:g} d biweight trend (orange)"),
              ("detrended", v["flat_all"], every, None, "Detrended"),
              ("known TOI masked", v["flat_all"], v["keep"], None, "Detrended, transits of the known TOI removed")]
    fig, axes = plt.subplots(3, 1, figsize=(12, 7.2), sharex=True, gridspec_kw=dict(hspace=0.28))
    for k, (ax, (_, y, sel, trend, label)) in enumerate(zip(axes, panels)):
        for s in axis.sectors:
            j = (sec == s) & sel & np.isfinite(y)
            if j.sum() < 10:
                continue
            tb, fb = _bin(t[j], y[j], 30 / 1440)
            ax.plot(tb + axis.offset[s], (fb - 1) * 1e3, ".", ms=1.5, color=style.BLUE, rasterized=True)
            if trend is not None:
                jj = (sec == s) & np.isfinite(trend)
                tb, fb = _bin(t[jj], trend[jj], 30 / 1440)
                fb = np.where(np.diff(tb, prepend=tb[0]) > 0.2, np.nan, fb)          # break the line at gaps
                ax.plot(tb + axis.offset[s], (fb - 1) * 1e3, "-", lw=0.7, color=style.ORANGE)
        ok = sel & np.isfinite(y)
        a, b = np.nanpercentile((y[ok] - 1) * 1e3, [0.1, 99.9])
        ax.set_ylim(a - 0.3 * (b - a), b + 0.2 * (b - a))
        for times, col, lab, y0 in ((_transit_times(known["period"], known["t0"], t[0], t[-1]), style.AQUA,
                                     "known TOI", 0.0),
                                    (_transit_times(cand["period"], cand["t0"], t[0], t[-1]), style.ORANGE,
                                     "candidate", 0.06)):
            x = axis.position(times)
            ax.vlines(x, y0, y0 + 0.05, transform=ax.get_xaxis_transform(), color=col, lw=1.0, label=f"transits: {lab}")
        axis.decorate(ax, labels=k == 0)
        ax.set_ylabel("relative flux (ppt)")
        ax.set_title(label, fontsize=9, pad=12 if k == 0 else 4)
    axes[0].legend(loc="lower right", ncol=2, fontsize=7.5, bbox_to_anchor=(1.0, 1.06))
    axes[-1].set_xlabel("time (d, gaps between sectors removed)")
    fig.suptitle(name, x=0.125, ha="left", fontsize=11, y=0.97)
    fig.savefig(path)
    plt.close(fig)


# --------------------------------------------------------------------------
# panels of the vetting summary
# --------------------------------------------------------------------------
def _folded(ax, v, P, t0, dur, sel=None, model=None, color=style.BLUE, offset=0.0, points=True, label=None, nbin=None):
    vv = v if sel is None else {k: v[k][sel] for k in ("t", "f", "sigma")}
    prof = vt.folded_profile(vv, P, t0, dur, half_width=3.0, nbins=nbin)
    if points:
        step = max(1, len(prof["x"]) // 12000)
        ax.plot(prof["x"][::step] * 24, (prof["y"][::step] - 1) * 1e6 + offset, ".", ms=1.3, color=style.POINTS,
                rasterized=True, zorder=1)
    ax.errorbar(prof["xb"] * 24, (prof["yb"] - 1) * 1e6 + offset, prof["eb"] * 1e6, fmt="o", ms=3.2, color=color,
                elinewidth=0.8, zorder=3, label=label)
    if model is not None:
        ax.plot(model[0] * 24, (model[1] - 1) * 1e6 + offset, "-", color=style.ORANGE, lw=1.5, zorder=4)
    ax.set_xlim(-3 * dur * 24, 3 * dur * 24)
    ax.set_xlabel("time from mid-transit (h)")
    return prof


def panel_folded(ax, v, P, t0, dur, fit, depth_ppm, points=True):
    x = np.linspace(-3 * dur, 3 * dur, 600)
    prof = _folded(ax, v, P, t0, dur, model=(x, transit_fit.best_model(fit, x, transit_fit.BIN_MIN / 1440.0)), nbin=36,
                   points=points)
    lim = 2.2 * depth_ppm + 3 * float(np.nanmedian(prof["eb"])) * 1e6
    ax.set_ylim(-lim, 0.8 * lim)
    ax.set_ylabel("relative flux (ppm)")
    ax.set_title("Folded transit and fitted model")


def panel_odd_even(ax, v, P, t0, dur, test, depth_ppm):
    n = np.round((v["t"] - t0) / P).astype(int)
    top = 0.0
    for parity, key, col in ((1, "odd", style.BLUE), (0, "even", style.AQUA)):
        sel = np.abs(n % 2) == parity
        if sel.sum() < 20:
            continue
        vv = {k: v[k][sel] for k in ("t", "f", "sigma")}
        prof = vt.folded_profile(vv, P, t0, dur, half_width=3.0, nbins=24)
        hi, lo = [float(q) * 1e6 for q in (np.max(prof["yb"] - 1 + prof["eb"]), np.min(prof["yb"] - 1 - prof["eb"]))]
        offset = top - 0.35 * depth_ppm - hi            # leaves room for the label above the points
        _folded(ax, v, P, t0, dur, sel=sel, color=col, offset=offset, points=False, nbin=24)
        d, e = test.get(f"depth_{key}_ppm"), test.get(f"depth_{key}_err_ppm")
        ax.text(0.02, top - 0.05 * depth_ppm, f"{key}: {d:.0f} ± {e:.0f} ppm" if d is not None and e is not None else key,
                transform=ax.get_yaxis_transform(), fontsize=8, color=style.TEXT, va="top")
        if d is not None:
            ax.plot([-0.5 * dur * 24, 0.5 * dur * 24], [offset - d] * 2, "-", color=style.ORANGE, lw=1.4, zorder=5)
        top = offset + lo - 0.1 * depth_ppm
    ax.set_ylim(top, 0.1 * depth_ppm)
    ax.set_ylabel("relative flux (ppm, offset)")
    ax.set_title("Odd and even transits")


def panel_orbit(ax, v, P, t0, dur):
    ph = ((v["t"] - t0) / P + 0.25) % 1.0 - 0.25
    nb = int(np.clip(P / (dur / 2), 40, 300))
    edges = np.linspace(-0.25, 0.75, nb + 1)
    k = np.clip(np.digitize(ph, edges) - 1, 0, nb - 1)
    cnt = np.bincount(k, minlength=nb)
    ok = cnt > 5
    y = np.bincount(k, v["f"], minlength=nb)[ok] / cnt[ok]
    e = np.bincount(k, v["sigma"], minlength=nb)[ok] / cnt[ok] / np.sqrt(cnt[ok])
    ax.errorbar(0.5 * (edges[1:] + edges[:-1])[ok], (y - 1) * 1e6, e * 1e6, fmt="o", ms=2.3, color=style.BLUE,
                elinewidth=0.6)
    ax.axvline(0.5, color=style.ORANGE, lw=0.9, ls="--")
    ax.text(0.505, 0.97, "phase 0.5", transform=ax.get_xaxis_transform(), fontsize=7.5, color=style.TEXT2, va="top")
    ax.set_xlabel("orbital phase")
    ax.set_ylabel("relative flux (ppm)")
    ax.set_title("Full orbit")


def panel_periodogram(ax, path, P, known_period):
    with np.load(path) as z:
        periods, power = z["periods"], z["power"]
    o = np.argsort(periods)
    p, s = periods[o], power[o]
    edges = np.logspace(np.log10(p[0]), np.log10(p[-1]), 3001)
    k = np.clip(np.digitize(p, edges) - 1, 0, 2999)
    top = np.full(3000, -np.inf)
    np.maximum.at(top, k, s)
    ok = np.isfinite(top)
    ax.plot(np.sqrt(edges[1:] * edges[:-1])[ok], top[ok], "-", lw=0.7, color=style.BLUE)
    m = float(np.nanmax(top[ok]))
    for period, col, ls, label in ((P, style.ORANGE, "-", "candidate"), (known_period, style.AQUA, "--", "known TOI")):
        ax.axvline(period, color=col, lw=1.1, ls=ls, zorder=0)
        right = period > min(P, known_period)
        ax.text(period * (1.08 if right else 0.93), 1.18 * m, label, fontsize=7.5, ha="left" if right else "right", va="top",
                color=style.TEXT2)
    ax.axhline(cfg.SDE_MIN, color=style.TEXT2, lw=0.7, ls=":")
    ax.set_xscale("log")
    ax.set_ylim(min(0, float(np.nanmin(top[ok]))), 1.2 * m)
    ax.set_xlabel("period (d)")
    ax.set_ylabel("TLS SDE")
    ax.set_title("Periodogram (dotted: SDE = 9)")


def panel_aliases(ax, path, P, depth_ppm):
    """Depth at a predicted transit time that decides about each period alias."""
    import pandas as pd

    a = pd.read_csv(path)
    out, free = a[a["status"] == "excluded"], a[a["status"] == "allowed"]
    ax.errorbar(out["period_d"], out["depth_ppm"], out["err_ppm"], fmt="o", ms=3, color=style.BLUE, elinewidth=0.7,
                label="excluded: no transit at a predicted time")
    ax.plot(free["period_d"], np.full(len(free), 1.62 * depth_ppm), "v", ms=5, color=style.NA, label="no further data")
    hit = a[a["status"] == "further transit"]
    ax.errorbar(hit["period_d"], hit["depth_ppm"], hit["err_ppm"], fmt="o", ms=5, color=style.ORANGE, elinewidth=1.0,
                label=f"further transit: {P:.2f} d")
    ax.axhline(0, color=style.TEXT2, lw=0.8)
    ax.axhline(depth_ppm, color=style.TEXT2, lw=0.8, ls="--")
    ax.set_xscale("log")
    ax.set_ylim(-0.6 * depth_ppm, 2.6 * depth_ppm)
    ax.legend(loc="upper left", fontsize=7)
    ax.set_xlabel("period (d)")
    ax.set_ylabel("depth at predicted transit (ppm)")
    ax.set_title("Period aliases (dashed: observed depth)")


def panel_transits(ax, v, ev, dur, fit):
    """Individual transits, offset vertically."""
    if not len(ev["tc"]):
        ax.set_visible(False)
        return
    order = np.argsort(-ev["depth"] / ev["err"])[:6]
    order = order[np.argsort(ev["tc"][order])]
    step = 1.9 * float(np.median(ev["depth"][order])) * 1e6
    x = np.linspace(-2.5 * dur, 2.5 * dur, 500)
    model = (transit_fit.best_model(fit, x, transit_fit.BIN_MIN / 1440.0) - 1) * 1e6
    for k, i in enumerate(order):
        j = np.abs(v["t"] - ev["tc"][i]) < 2.5 * dur
        tb, fb = _bin(v["t"][j], v["f"][j], max(dur / 8, 10 / 1440))
        ax.plot((v["t"][j] - ev["tc"][i]) * 24, (v["f"][j] - 1) * 1e6 - k * step, ".", ms=1.3, color=style.POINTS,
                rasterized=True)
        ax.plot((tb - ev["tc"][i]) * 24, (fb - 1) * 1e6 - k * step, "o", ms=3, color=style.BLUE)
        ax.plot(x * 24, model - k * step, "-", color=style.ORANGE, lw=1.2)
        ax.text(1.01, -k * step, f"S{ev['sector'][i]}", transform=ax.get_yaxis_transform(), fontsize=7.5, va="center",
                color=style.TEXT)
    ax.set_ylim(-(len(order) - 0.1) * step, 0.7 * step)
    ax.set_xlim(-2.5 * dur * 24, 2.5 * dur * 24)
    ax.set_xlabel("time from mid-transit (h)")
    ax.set_ylabel("relative flux (ppm, offset)")
    ax.set_title("Individual transits")


def panel_sectors(ax, test, depth_ppm):
    rows = test.get("per_sector") or []
    if not rows:
        ax.set_visible(False)
        return
    x = np.arange(len(rows))
    ax.errorbar(x, [r["depth_ppm"] for r in rows], [r["err_ppm"] for r in rows], fmt="o", ms=3.8, color=style.BLUE,
                elinewidth=0.9)
    ax.axhline(0, color=style.TEXT2, lw=0.8)
    ax.axhline(depth_ppm, color=style.ORANGE, lw=1.1, ls="--")
    step = max(1, int(np.ceil(len(rows) / 14)))
    ax.set_xticks(x[::step], [str(r["sector"]) for r in rows][::step])
    ax.set_xlim(-0.7, len(rows) - 0.3)
    ax.grid(axis="x", visible=False)
    ax.set_xlabel("sector")
    ax.set_ylabel("depth (ppm)")
    ax.set_title("Depth per sector (dashed: mean)")


def panel_reductions(ax, rows, depth_ppm):
    if not rows:
        ax.set_visible(False)
        return
    y = -np.arange(len(rows))
    ax.errorbar([r["depth_ppm"] for r in rows], y, xerr=[r["err_ppm"] for r in rows], fmt="o", ms=3.8, color=style.BLUE,
                elinewidth=0.9)
    ax.axvline(0, color=style.TEXT2, lw=0.8)
    ax.axvline(depth_ppm, color=style.ORANGE, lw=1.1, ls="--")
    names = [r["data"].replace("TESS-SPOC ", "").replace("SPOC ", "").replace("FFI cutouts", "cutouts") for r in rows]
    ax.set_yticks(y, [f"{n} ({r['n_transits']})" for n, r in zip(names, rows)], fontsize=7)
    ax.set_ylim(y[-1] - 0.6, 0.6)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("depth (ppm)")
    ax.set_title("Depth in subsets and other data (transits)")


def panels_pixels(axes, path, neighbours, test):
    """Out-of-transit image, difference image and localisation map; test: result of the difference-image test."""
    if path is None or not path.exists():
        for ax in axes:
            ax.set_visible(False)
        return
    with np.load(path) as z:
        d = {k: z[k] for k in z.files}
    for ax, img, cmap, lab, ttl in (
            (axes[0], np.log10(np.clip(d["oot"], 1, None)), style.SEQ, "log flux (e-/s)",
             f"Out-of-transit image, sector {int(d['sector'])}"),
            (axes[1], d["snr"], style.DIV, "difference / noise", f"Difference image, sector {int(d['sector'])}")):
        ax.grid(False)
        m = np.nanmax(np.abs(img)) if cmap is style.DIV else None
        im = ax.imshow(img, origin="lower", cmap=cmap, vmin=-m if m else None, vmax=m)
        ap = d["aperture"].astype(bool)
        for (yy, xx) in zip(*np.where(ap)):          # outline of the photometric aperture
            for dy, dx, seg in ((0, -1, ((-.5, -.5), (-.5, .5))), (0, 1, ((.5, .5), (-.5, .5))),
                                (-1, 0, ((-.5, .5), (-.5, -.5))), (1, 0, ((-.5, .5), (.5, .5)))):
                q, r = yy + dy, xx + dx
                if not (0 <= q < ap.shape[0] and 0 <= r < ap.shape[1] and ap[q, r]):
                    ax.plot(xx + np.array(seg[0]), yy + np.array(seg[1]), "-", color=style.TEXT, lw=0.9)
        ax.plot(*d["target_px"], "+", ms=11, mew=1.6, color=style.ORANGE)
        ax.set_xlim(-0.5, img.shape[1] - 0.5)
        ax.set_ylim(-0.5, img.shape[0] - 0.5)
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.03, label=lab)
        ax.set_xlabel("pixel column")
        ax.set_ylabel("pixel row")
        ax.set_title(ttl)
    ax = axes[2]
    if "grid" not in d:
        ax.set_visible(False)
        return
    ax.grid(False)
    g = d["grid"]
    im = ax.imshow(np.clip(d["dchi2"], 0, 40), origin="lower", cmap=style.SEQ.reversed(), extent=[g[0], g[-1], g[0], g[-1]])
    ax.plot(0, 0, "+", ms=12, mew=1.8, color=style.ORANGE, label="target")
    if test["status"] == "n/a":
        ax.set_title(f"Source position: not detected ({test['detection_sigma']:.1f}σ)")
    else:
        ax.contour(g, g, d["dchi2"], levels=[2.30, 11.83], colors=[style.TEXT] * 2, linewidths=[1.2, 0.8], linestyles=["-", "--"])
        ax.plot(*d["best"], "x", ms=7, mew=1.6, color=style.TEXT, label="best position")
        ax.set_title("Source position (contours: 1σ, 3σ)")
    nb = [n for n in neighbours if n["sep_arcsec"] > 0]
    if nb:
        ax.scatter([n["d_east_arcsec"] for n in nb], [n["d_north_arcsec"] for n in nb], s=13, facecolor="none",
                   edgecolor=style.BAD, lw=0.9, label="possible contaminants")
    ax.set_xlim(g[-1], g[0])             # east to the left
    ax.set_ylim(g[0], g[-1])
    ax.set_xlabel("offset east (arcsec)")
    ax.set_ylabel("offset north (arcsec)")
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.03, label="Δχ²")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, fontsize=7, handletextpad=0.3, columnspacing=1.2)


def vetting_summary(path, name, v, rec, cand, fit, reductions, periodogram=None, aliases=None, pixels=None):
    """3 x 3 panel summary of one candidate.

    rec: vetting report (vetting.vet_periodic); cand: fitted period, t0 and duration_d;
    fit: best and half_range as saved by scripts/05_fit.py; reductions: independent.depths();
    aliases: period_aliases.csv of scripts/duotransit_period.py, shown if there is no periodogram.
    """
    P, t0, dur = cand["period"], cand["t0"], cand["duration_d"]
    tests, depth = rec["tests"], rec["depth_ppm"]
    ev = vt.transit_events(v, P, t0, dur)
    fig, ax = plt.subplots(3, 3, figsize=(14, 11.5), gridspec_kw=dict(hspace=0.42, wspace=0.42))
    panel_folded(ax[0][0], v, P, t0, dur, fit, depth)
    few = len(ev["tc"]) <= 6
    if few:
        panel_transits(ax[0][1], v, ev, dur, fit)
    else:
        panel_odd_even(ax[0][1], v, P, t0, dur, tests["odd_even"], depth)
    panel_orbit(ax[0][2], v, P, t0, dur)
    if periodogram is not None:
        panel_periodogram(ax[1][0], periodogram, P, rec["known"]["period"])
    elif aliases is not None:
        panel_aliases(ax[1][0], aliases, P, depth)
    else:
        ax[1][0].set_visible(False)
    panel_sectors(ax[1][1], tests["sector_consistency"], depth)
    panel_reductions(ax[1][2], reductions, depth)
    box = ax[1][2].get_position()                       # room for the long tick labels
    ax[1][2].set_position([box.x0 + 0.02, box.y0, box.width - 0.02, box.height])
    panels_pixels(ax[2], pixels, rec["neighbours"].get("neighbours", []), rec["tests"]["difference_image"])
    fig.suptitle(name, x=0.125, ha="left", fontsize=12, y=0.93)
    fig.savefig(path)
    plt.close(fig)


def folded_transits(path, items):
    """Folded and binned transits of all candidates with the fitted models.

    items: dictionaries with name, v, cand (period, t0, duration_d), fit and depth_ppm.
    """
    rows = int(np.ceil(len(items) / 3))
    fig, axes = plt.subplots(rows, 3, figsize=(12, 3.0 * rows), squeeze=False, gridspec_kw=dict(hspace=0.5, wspace=0.32))
    for ax, d in zip(axes.flat, items):
        c = d["cand"]
        panel_folded(ax, d["v"], c["period"], c["t0"], c["duration_d"], d["fit"], d["depth_ppm"], points=False)
        ax.set_title(d["name"])
    for ax in axes.flat[len(items):]:
        ax.set_visible(False)
    fig.savefig(path)
    plt.close(fig)
