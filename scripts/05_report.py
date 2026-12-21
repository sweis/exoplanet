#!/usr/bin/env python
"""Phase 3c: assemble REPORT.md from the search products, the vetting records
and the hand-written verdicts in results/verdicts.json.

results/verdicts.json maps "<TIC>/<label>" to a short verdict written after
looking at the plots; signals without an entry get the automatic disposition.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg  # noqa: E402

TESTS_P = ["known_alias", "depth_snr", "odd_even", "secondary", "shape", "sectors", "systematics", "centroid_moments",
           "crossmatch", "inverted_control", "difference_image", "triceratops"]
TESTS_S = ["periodic_overlap", "known_alias", "systematics", "coverage", "sap", "background", "centroid_moments",
           "common_mode", "sector_noise", "duration", "difference_image"]
MARK = {"pass": "pass", "fail": "**FAIL**", "warn": "warn", "n/a": "-", None: "-", "done": "done"}


def f(x, fmt=".1f", dash="-"):
    try:
        return format(float(x), fmt) if x is not None and np.isfinite(float(x)) else dash
    except (TypeError, ValueError):
        return dash


def load_records(tics, labels=None):
    """candidate.json records of the given targets; labels (a set of (tic, label))
    drops directories left over from signals that an updated search no longer lists."""
    recs = []
    for tic in tics:
        for cj in sorted((cfg.RESULTS / str(tic)).glob("*/candidate.json")):
            if labels is None or (int(tic), cj.parent.name) in labels:
                recs.append(json.loads(cj.read_text()))
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", default=str(cfg.ROOT / "targets.csv"))
    ap.add_argument("-o", default=None)
    a = ap.parse_args()
    tag = cfg.list_tag(a.targets)               # '' for targets.csv, '_ffi' for targets_ffi.csv, ...
    a.o = a.o or str(cfg.ROOT / f"REPORT{tag.upper()}.md")
    T = pd.read_csv(a.targets).set_index("tic")
    vpath = cfg.RESULTS / "verdicts.json"
    verdicts = json.loads(vpath.read_text()) if vpath.exists() else {}
    head = cfg.RESULTS / f"report_head{tag}.md"
    md = [head.read_text().rstrip() + "\n"] if head.exists() else ["# TESS residual planet search: report\n"]

    # ---------------- outcome counts (from results/signals.csv)
    sig_csv = cfg.RESULTS / f"signals{tag}.csv"
    if sig_csv.exists():
        s = pd.read_csv(sig_csv)
        s = s[s.tic.isin(T.index)]
        md.append("## Outcome counts\n")
        md.append(f"{len(s)} signals on {s.tic.nunique()} targets ({(s.kind == 'periodic').sum()} periodic TLS peaks with "
                  f"SDE > 9, {(s.kind == 'single').sum()} single dips with S/N >= 7).\n")
        md.append("| kind | outcome | signals |")
        md.append("|---|---|---|")
        for (k, d), n in s.groupby(["kind", "disposition"]).size().items():
            md.append(f"| {k} | {d} | {n} |")
        md.append("")
        fails = {}
        for r_ in s.reasons.dropna():
            if "SDE>9" in r_ or "more than" in r_:
                continue
            for t_ in str(r_).split(";"):
                if t_.startswith("below candidate threshold"):      # vetted on request (04_vet.py --also), not a test
                    continue
                fails[t_] = fails.get(t_, 0) + 1
        if fails:
            md.append("Tests that failed or warned, counted over all vetted signals (a signal can appear under several): "
                      + ", ".join(f"{k} {v}" for k, v in sorted(fails.items(), key=lambda kv: -kv[1])) + ".\n")

    # ---------------- per-target search summary
    md.append("## Search summary per target\n")
    md.append("| TIC | known | P_known (d) | sectors | span (d) | search-cadence scatter (ppm) | TLS peaks SDE>9 | "
              "above threshold | single dips S/N>=7 | brightenings S/N>=7 |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    searched = []
    ffi_list = False
    for tic in T.index:
        sp = cfg.PRODUCTS / str(tic) / "search.json"
        if not sp.exists():
            md.append(f"| {tic} | TOI-{T.loc[tic].toi:g} | {T.loc[tic].period_d:.3f} | not searched | | | | | | |")
            continue
        o = json.loads(sp.read_text())
        searched.append(tic)
        det = [s for s in o["signals"] if s.get("detected")]
        nsec = str(o["n_sectors"])
        if o.get("lc_source") == "TESS-SPOC":      # sectors by cadence: 30 / 10 / 3.3 min
            cm = list(o.get("cadence_min_by_sector", {}).values())
            nsec += f" ({sum(c > 20 for c in cm)}/{sum(5 < c <= 20 for c in cm)}/{sum(c <= 5 for c in cm)})"
            ffi_list = True
        md.append(f"| {tic} | TOI-{o['toi']:g} | {o['known']['period']:.4f} | {nsec} | {o['span_d']:.0f} | "
                  f"{o['sigma_10min_ppm']:.0f} | {len(det)} | {sum(bool(s.get('above_threshold')) for s in det)} | "
                  f"{sum(e['sign'] < 0 and e['snr'] >= 7 for e in o['singles'])} | "
                  f"{sum(e['sign'] > 0 and e['snr'] >= 7 for e in o['singles'])} |")
    md.append("")
    if ffi_list:
        md.append("Sectors: total (30-min / 10-min / 200-s full-frame sectors).\n")
    listed = None
    if (cfg.RESULTS / f"signals{tag}.csv").exists():
        _s = pd.read_csv(cfg.RESULTS / f"signals{tag}.csv")
        listed = set(zip(_s.tic.astype(int), _s.label))
    recs = load_records(searched, listed)
    per = [r for r in recs if r["kind"] == "periodic"]
    sing = [r for r in recs if r["kind"] == "single"]

    # ---------------- periodic signals
    md.append("## Periodic signals above threshold: vetting table\n")
    md.append("`pass` / `warn` / **FAIL** per test; `-` = not applicable or not run (pixel files and TRICERATOPS "
              "are only used for signals that fail none of the light-curve tests).\n")
    md.append("| TIC | signal | P (d) | depth (ppm) | Rp (Re) | N tr | SDE | S/N | " + " | ".join(
        t.replace("_", " ") for t in TESTS_P) + " | FPP | outcome |")
    md.append("|" + "---|" * (10 + len(TESTS_P)))
    for r in sorted(per, key=lambda r: (r["tic"], r["period"])):
        t = r["tests"]
        tri = t.get("triceratops", {})
        md.append(f"| {r['tic']} | [{r['label']}](results/{r['tic']}/{r['label']}/) | {r['period']:.4f} | "
                  f"{f(r['depth_ppm'], '.0f')}+-{f(r['depth_err_ppm'], '.0f')} | {f(r['rp_rearth'])} | "
                  f"{r['n_transits']} | {f(r['sde'])} | {f(r['snr_tls'])} | "
                  + " | ".join(MARK.get(t.get(k, {}).get("status"), str(t.get(k, {}).get("status"))) for k in TESTS_P)
                  + f" | {f(tri.get('fpp'), '.3f')} | {r['disposition']}"
                  + (" (S/N below the cut; vetted on request)" if (r.get("snr_tls") or 99) < cfg.SNR_MIN else "") + " |")
    if not per:
        md.append("| (none) |" + " |" * (9 + len(TESTS_P)))
    md.append("")

    # ---------------- single events
    md.append("## Single dips (S/N >= 7): vetting table\n")
    md.append("| TIC | event | sector | t_mid (BTJD) | dur (h) | depth (ppm) | S/N | " + " | ".join(
        t.replace("_", " ") for t in TESTS_S) + " | outcome |")
    md.append("|" + "---|" * (8 + len(TESTS_S)))
    for r in sorted(sing, key=lambda r: (r["tic"], r["t0"])):
        t = r["tests"]
        md.append(f"| {r['tic']} | [{r['label']}](results/{r['tic']}/{r['label']}/) | {r.get('sector', '')} | "
                  f"{r['t0']:.3f} | {f(r['duration_h'])} | {f(r['depth_ppm'], '.0f')} | {f(r.get('snr'))} | "
                  + " | ".join(MARK.get(t.get(k, {}).get("status"), str(t.get(k, {}).get("status"))) for k in TESTS_S)
                  + f" | {r['disposition']} |")
    if not sing:
        md.append("| (none) |" + " |" * (7 + len(TESTS_S)))
    md.append("")

    # ---------------- listed-only signals
    sig_csv = cfg.RESULTS / f"signals{tag}.csv"
    if sig_csv.exists():
        s = pd.read_csv(sig_csv)
        low = s[s.disposition.isin(["below candidate threshold", "not vetted", "vetting crashed"])]
        if len(low):
            md.append("## Signals listed but not vetted\n")
            md.append("| TIC | signal | P (d) | depth (ppm) | SDE | S/N | transits | why |")
            md.append("|---|---|---|---|---|---|---|---|")
            for _, r in low.iterrows():
                md.append(f"| {r.tic} | {r.label} | {f(r.get('period_d'), '.4f')} | {f(r.get('depth_ppm'), '.0f')} | "
                          f"{f(r.get('sde'))} | {f(r.get('snr'))} | {f(r.get('n_transits'), '.0f')} | "
                          f"{r.disposition}: {r.reasons} |")
            md.append("")

    # ---------------- details
    tpath = cfg.RESULTS / f"spoc_tce_crossmatch{tag}.json"
    tce = json.loads(tpath.read_text()) if tpath.exists() else {}
    md.append("## Signal by signal\n")
    for r in sorted(recs, key=lambda r: (r["tic"], r["kind"], r.get("period") or 0, r["t0"])):
        key = f"{r['tic']}/{r['label']}"
        md.append(f"### TIC {r['tic']} - {r['label']}\n")
        if r["kind"] == "periodic":
            md.append(f"P = {r['period']:.5f} d, T0 = {r['t0']:.4f} BTJD, duration {r['duration_h']:.1f} h, depth "
                      f"{f(r['depth_ppm'], '.0f')} +- {f(r['depth_err_ppm'], '.0f')} ppm, {r['n_transits']} transits, "
                      f"SDE {f(r['sde'])}, TLS S/N {f(r['snr_tls'])}; host of TOI-{r['toi_known']:g}.\n")
        else:
            md.append(f"Single dip at {r['t0']:.3f} BTJD (sector {r.get('sector', '?')}), duration "
                      f"{f(r['duration_h'])} h, depth {f(r['depth_ppm'], '.0f')} ppm, S/N {f(r.get('snr'))}; host of "
                      f"TOI-{r['toi_known']:g}.\n")
        md.append(f"**Verdict:** {verdicts.get(key, 'Automatic outcome: ' + r['disposition'] + '.')}\n")
        m = tce.get(key)
        if m and m.get("checked"):
            if m["matches"]:
                md.append("SPOC's own multi-sector search flagged this period as a threshold-crossing event: " + "; ".join(
                    f"{t['run']} TCE {t['tce']} (P={t['period']:.3f} d, MES {t['mes']:.1f}, {t['n_transits']} transits)"
                    for t in m["matches"]) + ".\n")
            else:
                md.append(f"SPOC's own multi-sector searches ({m['n_runs']} runs, {m['n_tces']} threshold-crossing events) "
                          "did not flag this period.\n")
            ffi = m.get("ffi_dv_runs")
            if ffi is not None:
                md.append("TESS-SPOC full-frame Data Validation products at MAST for this star: "
                          + (", ".join(ffi) + " (a full-frame pipeline search flagged something on this star; "
                             "its events were not parsed).\n" if ffi else
                             "none (the full-frame pipeline search of sectors 56-69 did not include this star or "
                             "found nothing on it).\n"))
        for k, v in r["tests"].items():
            md.append(f"- `{k}`: {MARK.get(v.get('status'), v.get('status'))} - {v.get('note', '')}")
        md.append(f"\nPlots and parameters: `results/{r['tic']}/{r['label']}/`\n")
        if (cfg.RESULTS / str(r["tic"]) / "followup").exists() and r["disposition"].startswith("survives"):
            md.append(f"Manual follow-up checks: `results/{r['tic']}/followup/`\n")
    tail = cfg.RESULTS / f"report_tail{tag}.md"
    if tail.exists():
        md.append(tail.read_text().rstrip() + "\n")
    Path(a.o).write_text("\n".join(md) + "\n")
    print(f"wrote {a.o}: {len(per)} periodic, {len(sing)} single records")


if __name__ == "__main__":
    main()
