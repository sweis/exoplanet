#!/usr/bin/env python
"""Phase 2 validation.

  known    : blind recovery of the known planet with NO mask applied
  periodic : injection-recovery of periodic transits on a depth x period grid
  single   : injection-recovery of single transits (matched-filter search)

All results are appended to results/validation/*.jsonl and the script is
resumable: finished cases are skipped.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, detrend as dt, inject, lcio, search  # noqa: E402

OUT = cfg.RESULTS / "validation"
OUT.mkdir(parents=True, exist_ok=True)

VAL_TARGETS = [198356533, 260708537, 391904697]   # bright F star, M dwarf, faint K star
KNOWN_EXTRA = [349095149]                         # TOI-1221 b: long-period known planet
PERIODS = [1.7, 7.3, 31.1, 97.3, 211.7]
DEPTHS_PPM = [40, 100, 250, 600]
SINGLE_DEPTHS_PPM = [300, 600, 1200, 2500]
SINGLE_DURS_H = [2, 5, 10]
N_SINGLE = 12
SKIP_BELOW_SNR = 3.0     # periodic cells with expected S/N below this are not searched


def targets():
    return pd.read_csv(cfg.ROOT / "targets.csv").set_index("tic")


def known_of(row):
    return [dict(period=row.period_d, t0=row.epoch_btjd, duration_d=row.duration_h / 24)]


def load_done(path, keys):
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            d = json.loads(line)
            done.add(tuple(d[k] for k in keys))
    return done


def append(path, rec):
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")


def strip(sig):
    return {k: v for k, v in sig.items()
            if k not in ("transit_times", "per_transit_count", "transit_depths_ppm")}


def phase_offset_d(t0_a, t0_b, period):
    return ((t0_a - t0_b) / period + 0.5) % 1 * period - 0.5 * period


def run_known(tics):
    path = OUT / "known_recovery.jsonl"
    done = load_done(path, ("tic",))
    T = targets()
    for tic in tics:
        if (tic,) in done:
            continue
        row = T.loc[tic]
        lc = lcio.load_stitched(tic)
        star = search.stellar(tic)
        print(f"[known] TIC {tic} TOI {row.toi}: catalog P={row.period_d:.5f}", flush=True)
        p = dt.prepare(lc, None)          # no mask at all
        sigs, _ = search.iterative_search(p["tb"], p["fb"], p["eb"], star, max_iter=1)
        s = sigs[0]          # global periodogram maximum
        ratio = s["period"] / row.period_d
        rec = dict(tic=int(tic), toi=float(row.toi), cat_period=float(row.period_d),
                   cat_t0=float(row.epoch_btjd), cat_duration_h=float(row.duration_h),
                   cat_depth_ppm=float(row.depth_ppm), **strip(s),
                   period_ratio=ratio,
                   t0_offset_d=float(phase_offset_d(s["t0"], row.epoch_btjd, row.period_d)),
                   recovered=bool(abs(ratio - 1) < 0.001 and s["above_threshold"]))
        append(path, rec)


def classify(sig, P, t0, dur):
    """exact / alias / none for a recovered signal vs the injected ephemeris."""
    if not sig["period"]:
        return "none"
    r = sig["period"] / P
    if abs(r - 1) < 0.01:
        off = abs(phase_offset_d(sig["t0"], t0, P))
        return "exact" if off < max(dur, 0.05) else "none"
    for a in (0.5, 2.0, 1 / 3, 3.0):
        # an alias must also share the injected epoch (every injected transit, or every
        # 2nd/3rd one, coincides with a recovered one); a period ratio alone can be a
        # coincidence with an unrelated peak
        if abs(r / a - 1) < 0.01:
            off = abs(phase_offset_d(sig["t0"], t0, min(sig["period"], P)))
            return "alias" if off < max(dur, 0.05) else "none"
    return "none"


def run_periodic(tics, periods, depths):
    path = OUT / "injection_periodic.jsonl"
    done = load_done(path, ("tic", "period_inj", "depth_inj_ppm"))
    T = targets()
    for tic in tics:
        row = T.loc[tic]
        lc = lcio.load_stitched(tic)
        star = search.stellar(tic)
        known = known_of(row)
        base = dt.prepare(lc, known)
        sig10 = dt.robust_sigma(base["fb"])
        for P in periods:
            # phase is deterministic per (target, period) and shared by all depths
            rng = np.random.default_rng([int(tic) % (2 ** 32), int(round(P * 1000))])
            t0 = lc["time"][0] + rng.uniform(0, P)
            for depth in depths:
                if (tic, P, depth) in done:
                    continue
                tstart = time.time()
                model = inject.transit_model(lc["time"], P, t0, depth * 1e-6, star)
                p = dt.prepare(lc, known, flux=lc["flux"] * model)
                # expected white-noise SNR from the points that survive to the search
                dur = inject.duration_d(P, star.get("rho_tic") or 1.0, np.sqrt(depth * 1e-6), 0.3)
                intr = dt.transit_mask(p["tb"], P, t0, dur)
                n_in = int(intr.sum())
                tt = np.round((p["tb"][intr] - t0) / P)
                n_tr = int(len(np.unique(tt)))
                snr_exp = depth * 1e-6 * np.sqrt(n_in) / sig10 if n_in else 0.0
                # how much of the injected depth survives detrending?
                kept = dt.transit_mask(p["t"], P, t0, 0.5 * dur) & p["keep"]
                depth_surv = (1 - np.nanmedian(p["flat"][kept])) * 1e6 if kept.sum() else np.nan

                if snr_exp < SKIP_BELOW_SNR:
                    # hopeless cell: do not spend a TLS run on it, count it as missed
                    append(path, dict(
                        tic=int(tic), period_inj=P, depth_inj_ppm=depth, t0_inj=float(t0),
                        dur_inj_h=float(dur * 24), n_transits_inj=n_tr, n_in_transit=n_in,
                        snr_expected=float(snr_exp), depth_surviving_ppm=float(depth_surv),
                        sigma_10min_ppm=float(sig10 * 1e6), status="not_run", iteration=None,
                        recovered=False, rec_period=None, rec_sde=None, rec_snr=None,
                        rec_depth_ppm=None, rec_dur_h=None, rec_n_good_transits=None,
                        first_period=None, first_sde=None, runtime_s=0.0))
                    print(f"[inj] TIC {tic} P={P:6.1f} depth={depth:4d} ppm  expSNR={snr_exp:5.1f} "
                          f"-> not run (expected S/N < {SKIP_BELOW_SNR}), counted as missed", flush=True)
                    continue
                tb, fb, eb = p["tb"], p["fb"], p["eb"]
                removed = np.zeros(len(tb), bool)
                p_split = search.split_period(tb)
                status, it_found, found, first = "none", None, None, None
                for it in (1, 2):
                    k = ~removed
                    sigs, _, _ = search.search_once(tb[k], fb[k], eb[k], star, p_split, it, verbose=False)
                    if first is None:
                        first = sigs[0]
                    for s in sigs:
                        c = classify(s, P, t0, dur)
                        if c != "none" and (found is None or c == "exact"):
                            status, it_found, found = c, it, s
                    if status == "exact":
                        break
                    det = [s for s in sigs if s["detected"]]
                    if not det:
                        break     # pipeline would stop here
                    for s in det:
                        removed |= search.mask_signal(tb, s)
                best = found or first
                recovered = bool(status == "exact" and found["above_threshold"])
                rec = dict(tic=int(tic), period_inj=P, depth_inj_ppm=depth, t0_inj=float(t0),
                           dur_inj_h=float(dur * 24), n_transits_inj=n_tr, n_in_transit=n_in,
                           snr_expected=float(snr_exp), depth_surviving_ppm=float(depth_surv),
                           sigma_10min_ppm=float(sig10 * 1e6),
                           status=status, iteration=it_found, recovered=recovered,
                           rec_period=best["period"], rec_sde=best["sde"], rec_snr=best["snr"],
                           rec_depth_ppm=best["depth_ppm"], rec_dur_h=best["duration_d"] * 24,
                           rec_n_good_transits=best["n_good_transits"], rec_regime=best.get("regime"),
                           first_period=first["period"], first_sde=first["sde"],
                           runtime_s=round(time.time() - tstart, 1))
                append(path, rec)
                print(f"[inj] TIC {tic} P={P:6.1f} depth={depth:4d} ppm  expSNR={snr_exp:5.1f} "
                      f"Ntr={n_tr:3d} -> {status:5s} recovered={recovered}  "
                      f"(P={best['period']:.4f} SDE={best['sde']:.1f} SNR={best['snr']:.1f}) "
                      f"[{rec['runtime_s']:.0f}s]", flush=True)


def run_single(tics):
    path = OUT / "injection_single.jsonl"
    done = load_done(path, ("tic", "depth_inj_ppm", "dur_inj_h", "k"))
    T = targets()
    for tic in tics:
        row = T.loc[tic]
        lc = lcio.load_stitched(tic)
        star = search.stellar(tic)
        known = known_of(row)
        rng = np.random.default_rng((tic + 7) % (2 ** 32))
        base = dt.prepare(lc, known)
        ev0 = search.single_event_search(base["tb"], base["fb"], base["sb"])
        n_base = sum(1 for e in ev0 if e["sign"] < 0 and e["snr"] >= 7)
        print(f"[single] TIC {tic}: baseline has {n_base} dips with SNR>=7 "
              f"(and {sum(1 for e in ev0 if e['sign'] > 0 and e['snr'] >= 7)} brightenings)", flush=True)
        for depth in SINGLE_DEPTHS_PPM:
            for dur_h in SINGLE_DURS_H:
                for k in range(N_SINGLE):
                    # draw a random epoch that has data (any location, including near gaps)
                    t0 = float(rng.choice(base["tb"]))
                    if (tic, depth, dur_h, k) in done:
                        continue
                    sec = int(base["sb"][np.argmin(np.abs(base["tb"] - t0))])
                    j = lc["sector"] == sec
                    model = inject.single_transit_model(lc["time"][j], t0, depth * 1e-6, dur_h / 24, star)
                    sub = {kk: lc[kk][j] for kk in ("time", "flux", "sector")}
                    p = dt.prepare(sub, known, flux=sub["flux"] * model)
                    ev = search.single_event_search(p["tb"], p["fb"], p["sb"])
                    hit = [e for e in ev if e["sign"] < 0 and abs(e["t_mid"] - t0) < max(0.5 * dur_h / 24, 0.1)]
                    best = hit[0] if hit else None
                    tt, ss = base["tb"][base["sb"] == sec], None
                    edge = float(min(t0 - tt[0], tt[-1] - t0))
                    gaps = tt[np.where(np.diff(tt) > 0.5)[0]]
                    gaps2 = tt[np.where(np.diff(tt) > 0.5)[0] + 1]
                    for g in np.concatenate([gaps, gaps2]):
                        edge = min(edge, abs(t0 - g))
                    rec = dict(tic=int(tic), depth_inj_ppm=depth, dur_inj_h=dur_h, k=k, t0_inj=t0,
                               sector=sec, dist_to_gap_d=edge,
                               found=bool(best is not None),
                               snr=best["snr"] if best else None,
                               rec_depth_ppm=best["depth_ppm"] if best else None,
                               rec_dur_h=best["duration_h"] if best else None,
                               recovered=bool(best is not None and best["snr"] >= 7.0))
                    append(path, rec)
        print(f"[single] TIC {tic} done", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["known", "periodic", "single", "all"])
    ap.add_argument("--tics", type=int, nargs="*")
    ap.add_argument("--periods", type=float, nargs="*", default=PERIODS)
    ap.add_argument("--depths", type=int, nargs="*", default=DEPTHS_PPM)
    a = ap.parse_args()
    tics = a.tics or VAL_TARGETS
    if a.mode in ("known", "all"):
        run_known(a.tics or (VAL_TARGETS + KNOWN_EXTRA))
    if a.mode in ("single", "all"):
        run_single(tics)
    if a.mode in ("periodic", "all"):
        run_periodic(tics, a.periods, a.depths)
