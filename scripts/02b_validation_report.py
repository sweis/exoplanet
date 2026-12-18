#!/usr/bin/env python
"""Summarise Phase 2 validation: plots + results/validation/VALIDATION.md."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, style  # noqa: E402

plt = style.apply()
OUT = cfg.RESULTS / "validation"
T = pd.read_csv(cfg.ROOT / "targets.csv").set_index("tic")


def label(tic):
    r = T.loc[tic]
    return f"TIC {tic} (TOI-{int(r.toi)}, Tmag {r.tmag:.1f})"


def periodic(md):
    path = OUT / "injection_periodic.jsonl"
    if not path.exists():
        return
    d = pd.read_json(path, lines=True)
    tics = list(dict.fromkeys(d.tic))
    fig, axes = plt.subplots(1, len(tics), figsize=(4.6 * len(tics), 3.9), squeeze=False)
    for ax, tic in zip(axes[0], tics):
        g = d[d.tic == tic]
        P = sorted(g.period_inj.unique())
        D = sorted(g.depth_inj_ppm.unique())
        ax.set_xlim(-0.5, len(P) - 0.5)
        ax.set_ylim(-0.5, len(D) - 0.5)
        for _, r in g.iterrows():
            i, j = P.index(r.period_inj), D.index(r.depth_inj_ppm)
            if r.recovered:
                col, word = style.GOOD, "recovered"
            elif r.status == "exact":
                col, word = style.WARN, "below\nthreshold"
            elif r.status == "alias":
                col, word = style.WARN, "alias"
            else:
                col, word = style.BAD, "missed"
            ax.add_patch(plt.Rectangle((i - 0.47, j - 0.47), 0.94, 0.94, color=col, alpha=0.22, lw=0))
            ax.text(i, j + 0.2, word, ha="center", va="center", fontsize=7.5, color=style.TEXT, weight="bold")
            ax.text(i, j - 0.2, f"exp S/N {r.snr_expected:.0f}\nSDE {r.rec_sde:.0f}" if r.status != "none"
                    else f"exp S/N {r.snr_expected:.0f}", ha="center", va="center", fontsize=6.5,
                    color=style.TEXT2)
        ax.set_xticks(range(len(P)), [f"{p:g}" for p in P])
        ax.set_yticks(range(len(D)), [f"{x:g}" for x in D])
        ax.set_xlabel("injected period (d)")
        ax.set_ylabel("injected depth (ppm)")
        ax.set_title(label(tic), fontsize=8.5)
        ax.grid(False)
    fig.suptitle("Periodic injection-recovery (full pipeline: detrend, mask known planet, TLS)", x=0.01,
                 ha="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "injection_periodic_grid.png")
    plt.close(fig)

    # recovery vs expected S/N
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    bins = [0, 5, 7, 9, 12, 16, 25, 50, 1e4]
    d["bin"] = pd.cut(d.snr_expected, bins)
    g = d.groupby("bin", observed=True).recovered.agg(["mean", "size"])
    xs = np.arange(len(g))
    ax.bar(xs, g["mean"], width=0.62, color=style.BLUE)
    for x, (m, n) in zip(xs, g.values):
        ax.text(x, m + 0.03, f"{int(round(m * n))}/{int(n)}", ha="center", fontsize=8, color=style.TEXT)
    ax.set_xticks(xs, [f"{int(b.left)}-{int(b.right)}" if b.right < 1e3 else f">{int(b.left)}" for b in g.index])
    ax.set_ylim(0, 1.15)
    ax.set_xlabel("expected white-noise S/N of the injected signal")
    ax.set_ylabel("fraction recovered")
    ax.set_title("Recovery vs expected S/N (all three targets)")
    ax.grid(axis="x")
    fig.savefig(OUT / "injection_periodic_vs_snr.png")
    plt.close(fig)

    md.append("## Periodic injection-recovery\n")
    md.append("Transits (batman, b = 0.3, circular, TIC stellar density, TESS limb darkening) were injected "
              "into the stitched PDCSAP flux *before* detrending and the full pipeline was run with the known "
              "planet masked. *Recovered* = TLS period within 1 % of the injected period, epoch within one "
              "duration, SDE > 9, S/N > 7 and >= 3 transits, found in the first or second TLS iteration.\n")
    md.append("![grid](injection_periodic_grid.png)\n")
    md.append("![vs snr](injection_periodic_vs_snr.png)\n")
    for tic in tics:
        g = d[d.tic == tic]
        md.append(f"\n**{label(tic)}** - 10-min scatter {g.sigma_10min_ppm.iloc[0]:.0f} ppm\n")
        md.append("| P (d) | depth (ppm) | transits | expected S/N | result | rec. P (d) | SDE | S/N | rec. depth (ppm) | depth surviving detrend (ppm) |")
        md.append("|---|---|---|---|---|---|---|---|---|---|")
        for _, r in g.sort_values(["period_inj", "depth_inj_ppm"]).iterrows():
            res = "recovered" if r.recovered else ("found, below threshold" if r.status == "exact"
                                                   else ("alias" if r.status == "alias" else "missed"))
            md.append(f"| {r.period_inj:g} | {r.depth_inj_ppm:g} | {r.n_transits_inj} | {r.snr_expected:.1f} | "
                      f"{res} | {r.rec_period:.4f} | {r.rec_sde:.1f} | {r.rec_snr:.1f} | {r.rec_depth_ppm:.0f} | "
                      f"{r.depth_surviving_ppm:.0f} |")
    tot = d.recovered.mean()
    hi = d[d.snr_expected >= 12]
    mid = d[(d.snr_expected >= 7) & (d.snr_expected < 12)]
    lo = d[d.snr_expected < 7]
    md.append(f"\n**Summary:** {int(d.recovered.sum())}/{len(d)} injections recovered ({tot * 100:.0f} %). "
              f"Expected S/N >= 12: {int(hi.recovered.sum())}/{len(hi)}; 7-12: {int(mid.recovered.sum())}/{len(mid)}; "
              f"< 7: {int(lo.recovered.sum())}/{len(lo)}.\n")
    return d


def known(md):
    path = OUT / "known_recovery.jsonl"
    if not path.exists():
        return
    k = pd.read_json(path, lines=True)
    md.append("## Blind recovery of the known planets (no mask)\n")
    md.append("| target | catalog P (d) | TLS P (d) | dP/P | T0 offset (min) | SDE | S/N | depth cat / TLS (ppm) | "
              "duration cat / TLS (h) | transits | recovered |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for _, r in k.iterrows():
        md.append(f"| {label(r.tic)} | {r.cat_period:.6f} | {r.period:.6f} | {r.period / r.cat_period - 1:+.1e} | "
                  f"{r.t0_offset_d * 1440:+.0f} | {r.sde:.0f} | {r.snr:.1f} | {r.cat_depth_ppm:.0f} / {r.depth_ppm:.0f} | "
                  f"{r.cat_duration_h:.2f} / {r.duration_d * 24:.2f} | {r.n_good_transits} | "
                  f"{'yes' if r.recovered else 'NO'} |")
    md.append("")


def single(md):
    path = OUT / "injection_single.jsonl"
    if not path.exists():
        return
    d = pd.read_json(path, lines=True)
    tics = list(dict.fromkeys(d.tic))
    fig, axes = plt.subplots(1, len(tics), figsize=(3.9 * len(tics), 3.3), squeeze=False, sharey=True)
    for ax, tic in zip(axes[0], tics):
        g = d[d.tic == tic].groupby(["depth_inj_ppm", "dur_inj_h"]).recovered.mean().unstack()
        im = ax.imshow(g.values, origin="lower", cmap=style.SEQ, vmin=0, vmax=1, aspect="auto")
        for (i, j), val in np.ndenumerate(g.values):
            ax.text(j, i, f"{val * 100:.0f}%", ha="center", va="center", fontsize=8,
                    color="white" if val > 0.55 else style.TEXT)
        ax.set_xticks(range(g.shape[1]), [f"{c:g}" for c in g.columns])
        ax.set_yticks(range(g.shape[0]), [f"{c:g}" for c in g.index])
        ax.set_xlabel("injected duration (h)")
        ax.set_title(label(tic), fontsize=8.5)
        ax.grid(False)
    axes[0][0].set_ylabel("injected depth (ppm)")
    fig.suptitle("Single-transit injection-recovery (matched filter, S/N >= 7): fraction recovered", x=0.01,
                 ha="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "injection_single_grid.png")
    plt.close(fig)
    md.append("## Single-transit injection-recovery\n")
    md.append(f"{len(d) // (len(tics) * d.depth_inj_ppm.nunique() * d.dur_inj_h.nunique())} single transits per "
              "cell were injected at random epochs (anywhere with data, including next to gaps) and searched "
              "with the box matched filter (durations 1-12 h). *Recovered* = a dip with S/N >= 7 within half a "
              "duration of the injected mid-time.\n")
    md.append("![single](injection_single_grid.png)\n")
    near = d[d.dist_to_gap_d < 0.75]
    far = d[d.dist_to_gap_d >= 0.75]
    deep = d.depth_inj_ppm == d.depth_inj_ppm.max()
    md.append(f"Events injected within 0.75 d of a data gap are recovered less often "
              f"({near[deep.reindex(near.index)].recovered.mean() * 100:.0f} % vs "
              f"{far[deep.reindex(far.index)].recovered.mean() * 100:.0f} % at the deepest injected depth), "
              "because 0.25 d next to each gap is cut and the biweight is poorly constrained at edges.\n")


if __name__ == "__main__":
    md = ["# Phase 2 validation\n"]
    known(md)
    periodic(md)
    single(md)
    (OUT / "VALIDATION.md").write_text("\n".join(md) + "\n")
    print("\n".join(md)[:6000])
