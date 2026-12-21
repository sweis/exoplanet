#!/usr/bin/env python
"""Validation of the full-frame-image (TESS-SPOC) light-curve mode.

Three checks, each appended to results/validation/ffi_*.jsonl (resumable):

  consistency  a star that has both 2-min and FFI light curves (TIC 198206613)
               is searched from the FFI data alone: the known planet (blind)
               and the 198.31 d signal found in the 2-min data should come back
  known        blind recovery (no mask) of the known TOI of FFI-list targets
  inject       injection-recovery on FFI-list targets; injected transits are
               integrated over each point's exposure (30 min / 10 min / 200 s)

`report` writes results/validation/VALIDATION_FFI.md.
"""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, detrend as dt, inject, lcio, runner, search  # noqa: E402

_spec = importlib.util.spec_from_file_location("validate2min", Path(__file__).with_name("02_validate.py"))
v2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v2)

OUT = cfg.RESULTS / "validation"
SRC = "TESS-SPOC"
CONSISTENCY_TIC = 198206613
KNOWN_TICS = [348899056, 235057120, 420191136, 67181830]
INJECT = {235057120: dict(periods=[1.7, 31.1, 97.3], depths=[400, 1000, 2500]),      # 20 sectors, all three cadences
          420191136: dict(periods=[1.7, 7.3, 31.1], depths=[150, 400, 1000, 2500])}  # 7 sectors, Tmag 9.0


def ffi_targets():
    return pd.read_csv(cfg.ROOT / "targets_ffi.csv").set_index("tic")


def exposure_integrated_model(lc, P, t0, depth, star, n_sub=7):
    """Transit model averaged over each point's exposure."""
    t, cad = lc["time"], dt.point_cadence(lc)
    m = np.zeros(len(t))
    for o in (np.arange(n_sub) + 0.5) / n_sub - 0.5:
        m += inject.transit_model(t + o * cad, P, t0, depth, star)
    return m / n_sub


def cadence_summary(lc):
    c = np.round(lc["sector_cadence_d"] * 1440).astype(int)
    return {int(k): int((c == k).sum()) for k in np.unique(c)}


def pick_known(sigs, p_cat):
    """The pipeline reports the best peak of each period regime. Return the one at the
    catalogue period if there is one (else the global maximum) and a note on the other."""
    hit = [s for s in sigs if s.get("period") and abs(s["period"] / p_cat - 1) < 0.001]
    s = hit[0] if hit else sigs[0]
    rest = [dict(period=o["period"], sde=o["sde"], snr=o["snr"], depth_ppm=o["depth_ppm"], n=o["n_good_transits"],
                 regime=o.get("regime"), t0=o["t0"], duration_h=o["duration_d"] * 24)
            for o in sigs if o is not s and o.get("period")]
    return s, (rest[0] if rest else None)


def run_consistency():
    path = OUT / "ffi_consistency.jsonl"
    if path.exists():
        return
    tic = CONSISTENCY_TIC
    row = pd.read_csv(cfg.ROOT / "targets.csv").set_index("tic").loc[tic]
    ref = json.loads((cfg.PRODUCTS / str(tic) / "search.json").read_text())
    lc = lcio.load_stitched(tic, source=SRC)
    star = search.stellar(tic)
    print(f"[consistency] TIC {tic}: FFI light curve, sectors by cadence (min) {cadence_summary(lc)}", flush=True)
    # (a) blind: no mask
    p = dt.prepare(lc, None)
    sigs, _ = search.iterative_search(p["tb"], p["fb"], p["eb"], star, max_iter=1, cb=p["cb"])
    s, other = pick_known(sigs, row.period_d)
    rec = dict(test="blind_known", tic=tic, cat_period=float(row.period_d), **v2.strip(s),
               recovered=bool(abs(s["period"] / row.period_d - 1) < 0.001 and s["above_threshold"]),
               other_regime_peak=other, sigma_search_ppm=float(dt.robust_sigma(p["fb"]) * 1e6))
    v2.append(path, rec)
    # (b) masked search, as the pipeline does it
    known = dict(period=float(row.period_d), t0=float(row.epoch_btjd), duration_d=float(row.duration_h) / 24,
                 depth_ppm=float(row.depth_ppm), toi=float(row.toi))
    kref = runner.refine_known(lc, known, star)
    p = dt.prepare(lc, runner.known_masks(kref), pad=cfg.KNOWN_MASK_PAD)
    sigs, _ = search.iterative_search(p["tb"], p["fb"], p["eb"], star, cb=p["cb"],
                                      extra_passes=cfg.FFI_EXTRA_PASSES)
    for s in sigs:
        match = [r for r in ref["signals"] if r.get("period") and abs(s["period"] / r["period"] - 1) < 0.005]
        v2.append(path, dict(test="masked_search", tic=tic, **v2.strip(s),
                             matches_2min_signal=bool(match),
                             sde_2min=match[0]["sde"] if match else None, snr_2min=match[0]["snr"] if match else None,
                             depth_2min_ppm=match[0]["depth_ppm"] if match else None))
    v2.append(path, dict(test="reference_2min", tic=tic,
                         signals=[dict(period=r["period"], sde=r["sde"], snr=r["snr"], depth_ppm=r["depth_ppm"],
                                       n=r["n_good_transits"], above=r["above_threshold"]) for r in ref["signals"]]))


def run_known(tics):
    path = OUT / "ffi_known_recovery.jsonl"
    done = v2.load_done(path, ("tic",))
    T = ffi_targets()
    for tic in tics:
        if (tic,) in done:
            continue
        row = T.loc[tic]
        lc = lcio.load_stitched(tic, source=SRC)
        star = search.stellar(tic)
        print(f"[known] TIC {tic} TOI {row.toi}: catalog P={row.period_d:.5f}, cadences {cadence_summary(lc)}", flush=True)
        p = dt.prepare(lc, None)
        sigs, _ = search.iterative_search(p["tb"], p["fb"], p["eb"], star, max_iter=1, cb=p["cb"])
        s, other = pick_known(sigs, row.period_d)
        ratio = s["period"] / row.period_d
        v2.append(path, dict(tic=int(tic), toi=float(row.toi), tmag=float(row.tmag), cat_period=float(row.period_d),
                             cat_duration_h=float(row.duration_h), cat_depth_ppm=float(row.depth_ppm),
                             n_sectors=int(len(lc["sectors"])), cadences=cadence_summary(lc), **v2.strip(s),
                             other_regime_peak=other,
                             period_ratio=ratio,
                             t0_offset_d=float(v2.phase_offset_d(s["t0"], row.epoch_btjd, row.period_d)),
                             recovered=bool(abs(ratio - 1) < 0.001 and s["above_threshold"])))


def run_inject(tics):
    path = OUT / "ffi_injection_periodic.jsonl"
    done = v2.load_done(path, ("tic", "period_inj", "depth_inj_ppm"))
    T = ffi_targets()
    for tic in tics:
        row = T.loc[tic]
        lc = lcio.load_stitched(tic, source=SRC)
        star = search.stellar(tic)
        known = v2.known_of(row)
        for P in INJECT[tic]["periods"]:
            rng = np.random.default_rng([int(tic) % (2 ** 32), int(round(P * 1000))])
            t0 = lc["time"][0] + rng.uniform(0, P)
            for depth in INJECT[tic]["depths"]:
                if (tic, P, depth) in done:
                    continue
                tstart = time.time()
                model = exposure_integrated_model(lc, P, t0, depth * 1e-6, star)
                p = dt.prepare(lc, known, flux=lc["flux"] * model)
                dur = inject.duration_d(P, star.get("rho_tic") or 1.0, np.sqrt(depth * 1e-6), 0.3)
                intr = dt.transit_mask(p["tb"], P, t0, dur)
                n_tr = int(len(np.unique(np.round((p["tb"][intr] - t0) / P))))
                snr_exp = float(depth * 1e-6 * np.sqrt(np.sum(1.0 / p["eb"][intr] ** 2))) if intr.any() else 0.0
                tb, fb, eb, cb = p["tb"], p["fb"], p["eb"], p["cb"]
                state = dict(status="none", it=None, found=None, first=None)

                def on_pass(sigs, P=P, t0=t0, dur=dur, state=state):
                    if state["first"] is None:
                        state["first"] = sigs[0]
                    for s in sigs:
                        c = v2.classify(s, P, t0, dur)
                        if c != "none" and (state["found"] is None or c == "exact"):
                            state.update(status=c, it=s["iteration"], found=s)
                    return state["status"] == "exact"

                # two counted passes, with the pipeline's handling of few-event peaks
                search.iterative_search(tb, fb, eb, star, max_iter=2, verbose=False, cb=cb,
                                        extra_passes=cfg.FFI_EXTRA_PASSES, on_pass=on_pass)
                status, it_found, found, first = state["status"], state["it"], state["found"], state["first"]
                best = found or first
                recovered = bool(status == "exact" and found["above_threshold"])
                v2.append(path, dict(
                    tic=int(tic), period_inj=P, depth_inj_ppm=depth, t0_inj=float(t0), dur_inj_h=float(dur * 24),
                    n_transits_inj=n_tr, snr_expected=snr_exp, status=status, iteration=it_found, recovered=recovered,
                    rec_period=best["period"], rec_sde=best["sde"], rec_snr=best["snr"],
                    rec_depth_ppm=best["depth_ppm"], rec_dur_h=best["duration_d"] * 24,
                    rec_n_good_transits=best["n_good_transits"], runtime_s=round(time.time() - tstart, 1)))
                print(f"[inj] TIC {tic} P={P:6.1f} depth={depth:4d} ppm expSNR={snr_exp:5.1f} Ntr={n_tr:3d} -> "
                      f"{status:5s} recovered={recovered} (P={best['period']:.4f} SDE={best['sde']:.1f} "
                      f"SNR={best['snr']:.1f}) [{time.time() - tstart:.0f}s]", flush=True)


def _rows(name):
    p = OUT / name
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def report():
    md = ["# Validation of the full-frame-image (TESS-SPOC) mode\n",
          "FFI light curves mix cadences: 30 min (sectors 1-26), 10 min (27-55), 200 s (56 on). The search runs on "
          "10-min bins where the data are finer and on the native points where they are not, each point weighted by "
          "its own error.\n"]
    c = _rows("ffi_consistency.jsonl")
    if c:
        md.append("## Same star, FFI data instead of 2-min data (TIC 198206613)\n")
        b = [r for r in c if r["test"] == "blind_known"][0]
        md.append(f"- Blind search (no mask): strongest peak P = {b['period']:.5f} d (catalogue {b['cat_period']:.5f}), "
                  f"SDE {b['sde']:.1f}, S/N {b['snr']:.1f}, depth {b['depth_ppm']:.0f} ppm -> "
                  f"{'recovered' if b['recovered'] else 'NOT recovered'}.")
        md.append("- Search with the known planet masked:\n")
        md.append("| P (d) | regime | pass | SDE | S/N | depth (ppm) | transits | above threshold | same signal in 2-min search (SDE, S/N, depth) |")
        md.append("|---|---|---|---|---|---|---|---|---|")
        for r in c:
            if r["test"] != "masked_search" or not r.get("period"):
                continue
            ref = (f"yes ({r['sde_2min']:.1f}, {r['snr_2min']:.1f}, {r['depth_2min_ppm']:.0f})"
                   if r["matches_2min_signal"] else "no")
            md.append(f"| {r['period']:.4f} | {r['regime']} | {r['iteration']} | {r['sde']:.1f} | {r['snr']:.1f} | "
                      f"{r['depth_ppm']:.0f} | {r['n_good_transits']} | {'yes' if r['above_threshold'] else 'no'} | {ref} |")
        md.append("")
        notes = OUT / "ffi_notes.md"          # hand-checked interpretation of this test
        if notes.exists():
            md.append(notes.read_text())
    k = _rows("ffi_known_recovery.jsonl")
    if k:
        md.append("## Blind recovery of the known TOIs of FFI-list targets (no mask)\n")
        md.append("| TIC | TOI | Tmag | sectors (30 / 10 / 3.3 min) | catalogue P (d) | TLS P (d) | SDE | S/N | depth cat / TLS (ppm) | duration cat / TLS (h) | recovered |")
        md.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for r in k:
            cd = r["cadences"]
            md.append(f"| {r['tic']} | {r['toi']:g} | {r['tmag']:.1f} | {cd.get('30', 0)} / {cd.get('10', 0)} / "
                      f"{cd.get('3', 0)} | {r['cat_period']:.5f} | {r['period']:.5f} | {r['sde']:.1f} | {r['snr']:.1f} | "
                      f"{r['cat_depth_ppm']:.0f} / {r['depth_ppm']:.0f} | {r['cat_duration_h']:.2f} / "
                      f"{r['duration_d'] * 24:.2f} | {'yes' if r['recovered'] else '**no**'} |")
        md.append(f"\n{sum(r['recovered'] for r in k)} of {len(k)} recovered.\n")
    j = _rows("ffi_injection_periodic.jsonl")
    if j:
        md.append("## Injection-recovery (transits integrated over each exposure)\n")
        md.append("| TIC | P (d) | depth (ppm) | transits | expected S/N | result | rec. P (d) | SDE | S/N | rec. depth (ppm) |")
        md.append("|---|---|---|---|---|---|---|---|---|---|")
        for r in j:
            res = "recovered" if r["recovered"] else ("found, below threshold" if r["status"] == "exact" else
                                                      ("alias" if r["status"] == "alias" else "missed"))
            md.append(f"| {r['tic']} | {r['period_inj']} | {r['depth_inj_ppm']} | {r['n_transits_inj']} | "
                      f"{r['snr_expected']:.1f} | {res} | {r['rec_period']:.4f} | {r['rec_sde']:.1f} | "
                      f"{r['rec_snr']:.1f} | {r['rec_depth_ppm']:.0f} |")
        d = pd.DataFrame(j)
        md.append("\n| expected S/N | recovered above threshold |")
        md.append("|---|---|")
        for lo, hi in ((12, 1e9), (7, 12), (0, 7)):
            q = d[(d.snr_expected >= lo) & (d.snr_expected < hi)]
            md.append(f"| {'>= 12' if hi > 1e8 else f'{lo} to {hi}'} | {int(q.recovered.sum())} / {len(q)} |")
        md.append("")
    (OUT / "VALIDATION_FFI.md").write_text("\n".join(md) + "\n")
    print("wrote", OUT / "VALIDATION_FFI.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["consistency", "known", "inject", "all", "report"])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.mode in ("consistency", "all"):
        run_consistency()
    if a.mode in ("known", "all"):
        run_known(KNOWN_TICS)
    if a.mode in ("inject", "all"):
        run_inject(list(INJECT))
    report()
