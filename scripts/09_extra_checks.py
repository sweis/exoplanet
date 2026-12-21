#!/usr/bin/env python
"""Extra hand checks used in the third and fourth full-frame batches. Each writes a JSON
file under results/<TIC>/ so that the numbers quoted in the report can be
regenerated.

  ephemeris  box depth at an ephemeris taken from somewhere else (another
             survey's catalogue), per sector, with the known planet masked
             and unmasked. Tests whether a signal listed elsewhere is in
             these light curves, independently of what the search picked.
  events     depth of every single event of a vetted periodic signal, with
             the time to the nearest edge of its data segment and the epoch
             number modulo 3. For a period close to 1/3 of a sector
             (2/3 of a spacecraft orbit), a systematic tied to the orbit
             would put the signal into one of the three epoch classes or
             next to the segment edges.
  refine     period and epoch of a vetted periodic signal from the TESS-SPOC
             light curves plus QLP sectors the search never saw (box
             signal-to-noise on a grid; the transit window is masked widely
             in the detrending so the result does not depend on the starting
             ephemeris).
  rotation   out-of-transit variability of the star: Lomb-Scargle peaks per
             sector and the phase of the modulation in the known planet's
             period. Tests whether a broad, V-shaped residual "dip" near the
             known period is the minimum of a rotational modulation.

  pulsation  fast variability of the star or a blended neighbour: the
             strongest Lomb-Scargle peaks above 3 cycles/day in each sector
             at its own cadence. A coherent pulsation makes TLS report a
             strong "transit" signal at a multiple of the pulsation period.

  python -W ignore scripts/09_extra_checks.py ephemeris --tic 172463434 --period 5.19523 --t0 2223.66743 --duration-h 1.8 --name raven_c4
  python -W ignore scripts/09_extra_checks.py events --tic 468350765 --label periodic_it1_short_P9.130d --qlp-extra 58 59 73 85
  python -W ignore scripts/09_extra_checks.py refine --tic 468350765 --label periodic_it1_short_P9.130d --qlp-extra 58 59 73 85 --duration-h 2.5
  python -W ignore scripts/09_extra_checks.py rotation --tic 296882354 --label periodic_it1_short_P1.188d
  python -W ignore scripts/09_extra_checks.py pulsation --tic 298297931
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, detrend as dt, lcio  # noqa: E402

_spec = importlib.util.spec_from_file_location("followup_ffi", Path(__file__).with_name("07_followup_ffi.py"))
fu = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fu)


def wmean(d, e):
    w = 1.0 / np.asarray(e) ** 2
    return float(np.sum(np.asarray(d) * w) / np.sum(w)), float(1.0 / np.sqrt(np.sum(w)))


def search_out(tic):
    return json.loads((cfg.PRODUCTS / str(tic) / "search.json").read_text())


def ephemeris(a):
    tic, P, t0, dur = a.tic, a.period, a.t0, a.duration_h / 24.0
    out = search_out(tic)
    lc = lcio.load_stitched(tic, verbose=False)
    cand = dict(period=P, t0=t0, duration_d=dur)
    res = dict(tic=tic, period=P, t0=t0, duration_h=a.duration_h, source=a.name)
    for name, masks in (("known_masked", out["masks"]), ("known_not_masked", [])):
        t, f, sec = fu.flat_of(lc, masks, cand)
        r = fu.box_depth(t, f, P, t0, dur)
        if r is None:                       # the ephemeris is the masked one: nothing left in the window
            print(f"  {name}: no data left in the transit window")
            continue
        r["per_sector"] = {int(s): fu.box_depth(t[sec == s], f[sec == s], P, t0, dur) for s in np.unique(sec)}
        res[name] = r
        print(f"  {name}: {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm ({r['snr']:.1f} sigma, {r['n_events']} events); "
              + ", ".join(f"s{s} {v['depth_ppm']:.0f}+-{v['err_ppm']:.0f}" for s, v in r["per_sector"].items() if v))
    # how the same box does at nearby periods (noise level of this measurement)
    t, f, sec = fu.flat_of(lc, out["masks"], cand)
    if "known_masked" not in res:
        t, f, sec = fu.flat_of(lc, [], cand)
    ctl = [fu.box_depth(t, f, P * (1 + x), t0, dur) for x in np.r_[np.linspace(-0.2, -0.02, 40), np.linspace(0.02, 0.2, 40)]]
    snr = np.array([c["snr"] for c in ctl if c])
    res["control_periods"] = dict(n=int(len(snr)), max_snr=float(snr.max()), rms_snr=float(np.std(snr)))
    print(f"  control periods (+-2 to 20 %): largest {snr.max():.1f} sigma, rms {np.std(snr):.2f}")
    # the known planet itself, for scale
    for k in out["masks"]:
        t, f, sec = fu.flat_of(lc, [], dict(period=k["period"], t0=k["t0"], duration_d=k["duration_d"]))
        r = fu.box_depth(t, f, k["period"], k["t0"], k["duration_d"])
        res.setdefault("known", []).append(dict(period=k["period"], **r))
        print(f"  known signal P={k['period']:.4f} d: {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm")
    dest = cfg.RESULTS / str(tic) / f"ephemeris_check_{a.name}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(res, indent=1))
    print("  ->", dest.relative_to(cfg.ROOT))


def per_event(T, F, S, P, t0, dur):
    n = np.round((T - t0) / P)
    ev = []
    for k in np.unique(n):
        j = n == k
        ph = T[j] - t0 - k * P
        inn, o = np.abs(ph) < 0.5 * dur, (np.abs(ph) > dur) & (np.abs(ph) < 3 * dur)
        if inn.sum() < 3 or o.sum() < 8:
            continue
        s = int(S[j][0])
        ts = T[S == s]
        gaps = np.where(np.diff(ts) > 0.5)[0]
        starts, ends = np.r_[ts[0], ts[gaps + 1]], np.r_[ts[gaps], ts[-1]]
        te = t0 + k * P
        i = int(np.clip(np.searchsorted(starts, te) - 1, 0, len(starts) - 1))
        ev.append(dict(epoch=int(k), sector=s, time=float(te), epoch_mod3=int(k) % 3,
                       d_to_edge=float(min(abs(te - starts[i]), abs(ends[i] - te))),
                       depth_ppm=float((np.mean(F[j][o]) - np.mean(F[j][inn])) * 1e6),
                       err_ppm=float(np.std(F[j][o]) / np.sqrt(inn.sum()) * 1e6)))
    return ev


def events(a):
    tic = a.tic
    rdir = cfg.RESULTS / str(tic) / a.label
    rec = json.loads((rdir / "candidate.json").read_text())
    out = search_out(tic)
    P, t0, dur = rec["period"], rec["t0"], rec["duration_h"] / 24.0
    cand = dict(period=P, t0=t0, duration_d=dur)
    sets = {"tess_spoc": fu.flat_of(lcio.load_stitched(tic, verbose=False), out["masks"], cand)}
    if a.qlp_extra:
        q = fu.load_qlp(tic, a.qlp_extra)
        if q is not None:
            sets["qlp_unsearched"] = fu.flat_of(q, out["masks"], cand)
    res = dict(tic=tic, label=a.label, period=P, period_over_orbit=P / 13.7)
    for name, (T, F, S) in sets.items():
        ev = [e for e in per_event(T, F, S, P, t0, dur) if e["err_ppm"] < 3 * np.median([x["err_ppm"] for x in per_event(T, F, S, P, t0, dur)])]
        d, e = np.array([x["depth_ppm"] for x in ev]), np.array([x["err_ppm"] for x in ev])
        m3, edge = np.array([x["epoch_mod3"] for x in ev]), np.array([x["d_to_edge"] for x in ev])
        r = dict(events=ev, all=wmean(d, e), n_deeper_than_1sigma=int((d > e).sum()),
                 chi2=float(np.sum(((d - wmean(d, e)[0]) / e) ** 2)), dof=len(ev) - 1, by_epoch_mod3={}, by_edge={})
        print(f"  {name}: {len(ev)} events, weighted mean {r['all'][0]:.0f} +- {r['all'][1]:.0f} ppm, "
              f"{r['n_deeper_than_1sigma']} deeper than 1 sigma, chi2 {r['chi2']:.1f} for {r['dof']} dof")
        for k in range(3):
            if (m3 == k).any():
                r["by_epoch_mod3"][k] = dict(n=int((m3 == k).sum()), depth=wmean(d[m3 == k], e[m3 == k]))
                print(f"     epoch mod 3 = {k}: {r['by_epoch_mod3'][k]['depth'][0]:.0f} +- {r['by_epoch_mod3'][k]['depth'][1]:.0f} ppm ({(m3 == k).sum()} events)")
        for nm, j in (("within 2 d of a segment edge", edge < 2), ("more than 2 d from an edge", edge >= 2)):
            if j.any():
                r["by_edge"][nm] = dict(n=int(j.sum()), depth=wmean(d[j], e[j]))
                print(f"     {nm}: {r['by_edge'][nm]['depth'][0]:.0f} +- {r['by_edge'][nm]['depth'][1]:.0f} ppm ({j.sum()} events)")
        res[name] = r
    (rdir / "events_check.json").write_text(json.dumps(res, indent=1))
    print("  ->", (rdir / "events_check.json").relative_to(cfg.ROOT))


def refine(a):
    tic = a.tic
    rdir = cfg.RESULTS / str(tic) / a.label
    rec = json.loads((rdir / "candidate.json").read_text())
    out = search_out(tic)
    P0, t00 = rec["period"], rec["t0"]
    dur = (a.duration_h or rec["duration_h"]) / 24.0
    wide = dict(period=P0, t0=t00, duration_d=max(6.0 / 24, 2 * dur))
    sets = [fu.flat_of(lcio.load_stitched(tic, verbose=False), out["masks"], wide)]
    q = fu.load_qlp(tic, a.qlp_extra) if a.qlp_extra else None
    if q is not None:
        sets.append(fu.flat_of(q, out["masks"], wide))
    T = np.concatenate([x[0] for x in sets])
    F = np.concatenate([x[1] for x in sets])
    E = np.concatenate([np.concatenate([np.full((x[2] == s).sum(), np.std(x[1][x[2] == s])) for s in np.unique(x[2])])
                        for x in sets])   # flat_of returns time-ordered points, sectors in order
    tref = t00 + np.round((np.median(T) - t00) / P0) * P0          # mid-data epoch: decorrelates P and T0
    span = T.max() - T.min()
    dP = 0.5 * dur * P0 / span                                     # period change that moves the ends by half a duration
    near = np.abs((T - t00 + 0.5 * P0) % P0 - 0.5 * P0) < 7 * dur   # only points the trial boxes can reach
    T, F, E = T[near], F[near], E[near]
    Ps, d0s = np.arange(P0 - 3 * dP, P0 + 3 * dP, dP / 10), np.arange(-dur, dur, dur / 20)

    def fit(T, F, E):
        best = (-np.inf,)
        for P in Ps:
            for d0 in d0s:
                ph = (T - tref - d0 + 0.5 * P) % P - 0.5 * P
                inn, o = np.abs(ph) < 0.5 * dur, (np.abs(ph) > dur) & (np.abs(ph) < 3 * dur)
                if inn.sum() < 5:
                    continue
                w = 1.0 / E[inn] ** 2
                d, e = np.mean(F[o]) - np.sum(F[inn] * w) / np.sum(w), 1.0 / np.sqrt(np.sum(w))
                if d / e > best[0]:
                    best = (d / e, P, tref + d0, d * 1e6, e * 1e6)
        return best

    b = fit(T, F, E)
    # errors: refit with the transit events resampled with replacement
    ev = np.round((T - t00) / P0).astype(int)
    ids = np.unique(ev)
    rng = np.random.default_rng(1)
    boot = []
    for _ in range(a.n_boot):
        pick = rng.choice(ids, len(ids))
        j = np.concatenate([np.where(ev == k)[0] for k in pick])
        boot.append(fit(T[j], F[j], E[j])[1:3])
    boot = np.array(boot)
    res = dict(tic=tic, label=a.label, duration_h=dur * 24, qlp_sectors=(q or {}).get("sectors", []), n_events=int(len(ids)),
               period=float(b[1]), period_err=float(np.std(boot[:, 0])), t0=float(b[2]), t0_err=float(np.std(boot[:, 1])),
               depth_ppm=float(b[3]), depth_err_ppm=float(b[4]), snr=float(b[0]), n_boot=a.n_boot, parts={})
    print(f"  P = {res['period']:.5f} +- {res['period_err']:.5f} d, T0 = BTJD {res['t0']:.4f} +- {res['t0_err']:.4f}, "
          f"box depth {res['depth_ppm']:.0f} +- {res['depth_err_ppm']:.0f} ppm ({res['snr']:.1f} sigma, {len(ids)} events; "
          f"errors from {a.n_boot} resamplings of the events)")
    for name, x in zip(("tess_spoc", "qlp_unsearched"), sets):
        r = fu.box_depth(x[0], x[1], res["period"], res["t0"], dur)
        res["parts"][name] = r
        print(f"     {name}: {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm ({r['snr']:.1f} sigma, {r['n_events']} events)")
    (rdir / "ephemeris_refined.json").write_text(json.dumps(res, indent=1))
    print("  ->", (rdir / "ephemeris_refined.json").relative_to(cfg.ROOT))


def rotation(a):
    from astropy.timeseries import LombScargle
    from wotan import flatten
    tic = a.tic
    out = search_out(tic)
    k = out["masks"][0]
    P, t0, dur = k["period"], k["t0"], k["duration_d"]
    lc = lcio.load_stitched(tic, verbose=False)
    t, sec, f = lc["time"], lc["sector"], lc["flux"]
    res = dict(tic=tic, known_period=P, sectors={})
    # is there a secondary eclipse of the known signal? (both phases masked in the detrending)
    m = dt.transit_mask(t, P, t0, dur, 2.0) | dt.transit_mask(t, P, t0 + 0.5 * P, dur, 2.0)
    flat, _ = dt.detrend(t, f, sec, mask=m)
    keep = dt.clip_upward(t, flat, sec) & np.isfinite(flat)
    res["known_primary"] = fu.box_depth(t[keep], flat[keep], P, t0, dur)
    res["known_phase_0.5"] = fu.box_depth(t[keep], flat[keep], P, t0 + 0.5 * P, dur)
    print(f"  known signal: primary {res['known_primary']['depth_ppm']:.0f} +- {res['known_primary']['err_ppm']:.0f} ppm, "
          f"phase 0.5 {res['known_phase_0.5']['depth_ppm']:.0f} +- {res['known_phase_0.5']['err_ppm']:.0f} ppm")
    cand = None
    if a.label:
        c = json.loads((cfg.RESULTS / str(tic) / a.label / "candidate.json").read_text())
        cand = (c["period"], c["t0"])
        res["residual_signal"] = dict(period=c["period"], t0=c["t0"], period_over_known=c["period"] / P)
    tm = dt.transit_mask(t, P, t0, dur, 1.5)
    fr = np.linspace(1 / 10, 1 / 0.2, 20000)
    for s in np.unique(sec):
        j = (sec == s) & ~tm & np.isfinite(f)
        x = t[j]
        y = flatten(x, f[j] / np.nanmedian(f[j]), method="biweight", window_length=5.0) - 1
        ok = np.isfinite(y)
        x, y = x[ok], y[ok]
        pw = LombScargle(x, y).power(fr)
        pk = []
        for i in np.argsort(pw)[::-1]:
            if all(abs(1 / fr[i] / p - 1) > 0.03 for p, _ in pk):
                pk.append((float(1 / fr[i]), float(pw[i])))
            if len(pk) == 3:
                break
        ph = 2 * np.pi * (x - t0) / P
        A = np.c_[np.sin(ph), np.cos(ph), np.sin(2 * ph), np.cos(2 * ph), np.ones(len(x))]
        c = np.linalg.lstsq(A, y, rcond=None)[0]
        g = np.linspace(0, 1, 400)
        mod = c[0] * np.sin(2 * np.pi * g) + c[1] * np.cos(2 * np.pi * g) + c[2] * np.sin(4 * np.pi * g) + c[3] * np.cos(4 * np.pi * g)
        r = dict(ls_peaks=pk, semi_amp_1st_ppm=float(np.hypot(c[0], c[1]) * 1e6), semi_amp_2nd_ppm=float(np.hypot(c[2], c[3]) * 1e6),
                 phase_of_minimum=float(g[np.argmin(mod)]), rms_ppm=float(np.std(y) * 1e6))
        if cand:
            n = np.arange(np.ceil((x.min() - cand[1]) / cand[0]), np.floor((x.max() - cand[1]) / cand[0]) + 1)
            pp = ((cand[1] + n * cand[0] - t0) / P) % 1
            r["residual_dips_at_known_phase"] = [float(pp[0]), float(pp[-1])]
        res["sectors"][int(s)] = r
        print(f"  sector {s}: strongest periodicity {pk[0][0]:.3f} d (known period {P:.3f} d), semi-amplitude {r['semi_amp_1st_ppm']:.0f} ppm, "
              f"minimum at known-period phase {r['phase_of_minimum']:.2f}"
              + (f"; residual dips at phase {pp[0]:.2f} to {pp[-1]:.2f}" if cand else ""))
    dest = (cfg.RESULTS / str(tic) / a.label / "rotation_check.json") if a.label else cfg.RESULTS / str(tic) / "rotation_check.json"
    dest.write_text(json.dumps(res, indent=1))
    print("  ->", dest.relative_to(cfg.ROOT))


def pulsation(a):
    """Fast variability: Lomb-Scargle of each sector at its own cadence, from
    3 cycles/day to the Nyquist frequency, after a 0.5 d biweight."""
    from astropy.timeseries import LombScargle
    from wotan import flatten
    tic = a.tic
    lc = lcio.load_stitched(tic, verbose=False)
    t, sec, f = lc["time"], lc["sector"], lc["flux"]
    res = dict(tic=tic, sectors={})
    for s in np.unique(sec):
        j = (sec == s) & np.isfinite(f)
        x = t[j]
        cad = float(np.median(np.diff(x)))
        y = flatten(x, f[j] / np.nanmedian(f[j]), method="biweight", window_length=0.5) - 1
        ok = np.isfinite(y) & (np.abs(y) < 5 * np.nanstd(y))
        x, y = x[ok], y[ok]
        fr = np.linspace(3.0, 0.5 / cad, 40000)
        ls = LombScargle(x, y)
        pw = ls.power(fr)
        pk = []
        for i in np.argsort(pw)[::-1]:
            if all(abs(fr[i] - q["freq_per_day"]) > 0.3 for q in pk):
                th = ls.model_parameters(fr[i])
                pk.append(dict(freq_per_day=float(fr[i]), period_min=float(1440 / fr[i]), power=float(pw[i]),
                               semi_amp_ppm=float(1e6 * np.hypot(th[1], th[2])),
                               fap=float(ls.false_alarm_probability(pw[i]))))
            if len(pk) == 3:
                break
        res["sectors"][int(s)] = dict(cadence_s=cad * 86400, rms_ppm=float(1e6 * np.std(y)), peaks=pk)
        print(f"  sector {s} ({cad * 86400:.0f} s, rms {1e6 * np.std(y):.0f} ppm): " + "; ".join(
            f"{q['freq_per_day']:.3f}/d ({q['period_min']:.1f} min), {q['semi_amp_ppm']:.0f} ppm, FAP {q['fap']:.0e}" for q in pk))
    dest = cfg.RESULTS / str(tic) / "pulsation_check.json"
    dest.write_text(json.dumps(res, indent=1))
    print("  ->", dest.relative_to(cfg.ROOT))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("ephemeris")
    e.add_argument("--tic", type=int, required=True)
    e.add_argument("--period", type=float, required=True)
    e.add_argument("--t0", type=float, required=True, help="BTJD")
    e.add_argument("--duration-h", type=float, required=True)
    e.add_argument("--name", default="external")
    v = sub.add_parser("events")
    v.add_argument("--tic", type=int, required=True)
    v.add_argument("--label", required=True)
    v.add_argument("--qlp-extra", type=int, nargs="*", default=[])
    f = sub.add_parser("refine")
    f.add_argument("--tic", type=int, required=True)
    f.add_argument("--label", required=True)
    f.add_argument("--qlp-extra", type=int, nargs="*", default=[])
    f.add_argument("--duration-h", type=float, help="box width (default: the search's duration)")
    f.add_argument("--n-boot", type=int, default=200)
    r = sub.add_parser("rotation")
    r.add_argument("--tic", type=int, required=True)
    r.add_argument("--label")
    p = sub.add_parser("pulsation")
    p.add_argument("--tic", type=int, required=True)
    a = ap.parse_args()
    dict(ephemeris=ephemeris, events=events, refine=refine, rotation=rotation, pulsation=pulsation)[a.cmd](a)


if __name__ == "__main__":
    main()
