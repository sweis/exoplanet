#!/usr/bin/env python
"""Manual follow-up of two single dips on one star that may be two transits of
the same body (a "duo-transit": the period is unknown, only period = spacing / N).

  A  both dips in the TESS-SPOC full-frame light curve at native cadence:
     separate limb-darkened fits (depth, duration) and a joint fit with one
     shared shape; are the two events the same transit?
  B  the same two dips in the QLP light curves (other aperture, background and
     detrending), plus any further QLP sectors given with --qlp-extra
  C  period aliases spacing / N: an alias is excluded when the data cover one
     of its predicted transit times and show no dip there
  D  for every alias left, a circular-orbit fit with the TIC stellar density:
     which periods give the observed duration without a grazing geometry?

  python -W ignore scripts/08_followup_duo.py --tic 269130683 --t1 1728.138 --t2 2787.159 \\
      --qlp-extra 74 75 81 82

Writes results/<TIC>/duo_t<t1>_t<t2>/followup.json and followup.png.
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, detrend as dt, inject, lcio, style  # noqa: E402

_spec = importlib.util.spec_from_file_location("followup_ffi", Path(__file__).with_name("07_followup_ffi.py"))
fu = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fu)

HALF_WINDOW_D = 0.6          # data used around each event
EVENT_MASK_D = 0.35          # half-width hidden from the detrending around each event
MIN_COVER = 0.6              # fraction of an in-transit window that must be observed to test an alias
EXCLUDE_SIGMA = 4.0


def flatten(lc, masks, events):
    """Detrend with the known planet and both events hidden from the trend."""
    t, sec = lc["time"], lc["sector"]
    m = np.zeros(len(t), bool)
    for k in masks:
        m |= dt.transit_mask(t, k["period"], k["t0"], k["duration_d"], cfg.KNOWN_MASK_PAD)
    known = m.copy()
    for e in events:
        m |= np.abs(t - e) < EVENT_MASK_D
    flat, _ = dt.detrend(t, lc["flux"], sec, mask=m)
    keep = dt.clip_upward(t, flat, sec) & np.isfinite(flat)
    cad = np.zeros(len(t))
    for s in np.unique(sec):
        j = sec == s
        cad[j] = np.median(np.diff(t[j]))
    return dict(t=t[keep], f=flat[keep], sec=sec[keep], cad=cad[keep], known=known[keep])


def model(t, tc, period, rp, b, rho, u, exp_d):
    import batman

    a = inject.a_over_rs(period, rho)
    p = batman.TransitParams()
    p.t0, p.per, p.rp, p.a = tc, period, rp, a
    p.inc = float(np.degrees(np.arccos(np.clip(b / a, 0, 1))))
    p.ecc, p.w, p.u, p.limb_dark = 0.0, 90.0, list(u), "quadratic"
    return batman.TransitModel(p, t, supersample_factor=7, exp_time=exp_d).light_curve(p)


def t14_hours(period, rp, b, rho):
    a = inject.a_over_rs(period, rho)
    x = np.sqrt(max((1 + rp) ** 2 - b ** 2, 0.0)) / np.sqrt(max(a ** 2 - b ** 2, 1e-9))
    return float(24 * period / np.pi * np.arcsin(min(x, 1.0)))


def windows(v, events):
    out = []
    for e in events:
        j = (np.abs(v["t"] - e) < HALF_WINDOW_D) & ~v["known"]
        t, f = v["t"][j], v["f"][j]
        oot = np.abs(t - e) > 0.25
        sig = float(np.std(f[oot])) if oot.sum() > 10 else float(np.std(f))
        out.append(dict(t=t, f=f, sig=sig, exp=float(np.median(v["cad"][j])) if j.any() else 0.0,
                        sector=int(np.median(v["sec"][j])) if j.any() else -1))
    return out


def fit_events(W, events, u, period, rho=None, shared=True):
    """Fit the events with a circular-orbit model at the given period.
    rho=None: stellar density free (i.e. the duration is free). shared: one
    shape (rp, b, rho) for all events, else one per event. Returns a list of
    fits (one entry when shared)."""
    def run(ws, tcs):
        n = len(ws)

        def unpack(th):
            rp, b = abs(th[0]), abs(th[1])
            r = rho if rho is not None else 10 ** th[2]
            return rp, b, r, th[-n:]

        def resid(th):
            rp, b, r, tc = unpack(th)
            if b > 1 + rp:
                return np.full(sum(len(w["t"]) for w in ws), 1e3)
            return np.concatenate([(w["f"] - model(w["t"], c, period, rp, b, r, u, w["exp"])) / w["sig"]
                                   for w, c in zip(ws, tcs0 + np.asarray(tc))])

        tcs0 = np.asarray(tcs, float)
        best = None
        for b0 in (0.2, 0.6, 0.9, 1.0):
            for rp0 in (0.06, 0.1):
                x0 = [rp0, b0] + ([np.log10(0.4)] if rho is None else []) + [0.0] * n
                try:
                    s = least_squares(resid, x0, x_scale=[0.01, 0.1] + ([0.3] if rho is None else []) + [0.01] * n)
                except Exception:  # noqa: BLE001
                    continue
                if best is None or s.cost < best.cost:
                    best = s
        rp, b, r, tc = unpack(best.x)
        chi2 = float(2 * best.cost)
        return dict(rp=float(rp), b=float(b), rho=float(r), tc=[float(x) for x in tcs0 + tc], chi2=chi2,
                    n=int(sum(len(w["t"]) for w in ws)), depth_ppm=float(1e6 * rp ** 2),
                    t14_h=t14_hours(period, rp, b, r))

    if shared:
        return [run(W, events)]
    return [run([w], [e]) for w, e in zip(W, events)]


def box(v, tc, dur):
    """Depth of a box at tc against the flanks; coverage of the in-transit window."""
    t, f = v["t"], v["f"]
    inn = np.abs(t - tc) < 0.5 * dur
    out = (np.abs(t - tc) > 1.0 * dur) & (np.abs(t - tc) < 3.0 * dur)
    cad = np.median(v["cad"][inn]) if inn.any() else np.nan
    cover = inn.sum() * cad / dur if inn.any() else 0.0
    if inn.sum() < 2 or out.sum() < 8:
        return dict(cover=float(cover), depth_ppm=None, err_ppm=None)
    d = np.mean(f[out]) - np.mean(f[inn])
    e = np.std(f[out]) / np.sqrt(inn.sum())
    return dict(cover=float(min(cover, 1.0)), depth_ppm=float(1e6 * d), err_ppm=float(1e6 * e))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tic", type=int, required=True)
    ap.add_argument("--t1", type=float, required=True)
    ap.add_argument("--t2", type=float, required=True)
    ap.add_argument("--qlp-extra", type=int, nargs="*", default=[], help="further sectors to try in QLP")
    ap.add_argument("--n-max", type=int, default=400)
    a = ap.parse_args()
    tic, events = a.tic, [a.t1, a.t2]
    out = json.loads((cfg.PRODUCTS / str(tic) / "search.json").read_text())
    star, masks = out["star"], out["masks"]
    u, rho_tic = star["u"], float(star["rho_tic"])
    rdir = cfg.RESULTS / str(tic) / f"duo_t{a.t1:.2f}_t{a.t2:.2f}"
    rdir.mkdir(parents=True, exist_ok=True)
    res = dict(tic=tic, events_guess=events, rho_tic=rho_tic)

    # A: TESS-SPOC full-frame light curve
    lc = lcio.load_stitched(tic, verbose=False)
    v = flatten(lc, masks, events)
    W = windows(v, events)
    sep = fit_events(W, events, u, 100.0, shared=False)
    joint = fit_events(W, events, u, 100.0, shared=True)[0]
    events = joint["tc"]
    spacing = events[1] - events[0]
    dchi2 = joint["chi2"] - sum(s["chi2"] for s in sep)
    res["tess_spoc"] = dict(separate=sep, joint=joint, dchi2_joint_vs_separate=dchi2, extra_params=3,
                            sectors=[w["sector"] for w in W], exposure_min=[w["exp"] * 1440 for w in W],
                            scatter_ppm=[w["sig"] * 1e6 for w in W])
    print(f"TIC {tic}: events at BTJD {events[0]:.4f} and {events[1]:.4f}, spacing {spacing:.4f} d")
    for w, s in zip(W, sep):
        print(f"  A  sector {w['sector']} ({w['exp'] * 1440:.0f}-min exposures, scatter {w['sig'] * 1e6:.0f} ppm): "
              f"depth {s['depth_ppm']:.0f} ppm, duration {s['t14_h']:.2f} h, b = {s['b']:.2f}, chi2 {s['chi2']:.1f}/{s['n']}")
    print(f"  A  joint fit, one shape: depth {joint['depth_ppm']:.0f} ppm (Rp/Rs = {joint['rp']:.4f}), duration "
          f"{joint['t14_h']:.2f} h, b = {joint['b']:.2f}; chi2 {joint['chi2']:.1f}/{joint['n']}; "
          f"worse than two separate shapes by dchi2 = {dchi2:.1f} for 3 fewer parameters")
    dur = joint["t14_h"] / 24.0

    # B: QLP
    q = fu.load_qlp(tic, sorted({int(s) for s in lc["sectors"]} | set(a.qlp_extra)))
    vq = None
    if q is not None:
        vq = flatten(q, masks, events)
        Wq = windows(vq, events)
        res["qlp"] = dict(sectors=q["sectors"], events=[])
        for w, e in zip(Wq, events):
            r = box(dict(t=w["t"], f=w["f"], cad=np.full(len(w["t"]), w["exp"])), e, dur)
            res["qlp"]["events"].append(r)
            if r["depth_ppm"] is not None:
                print(f"  B  QLP at BTJD {e:.3f}: {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm "
                      f"(window {100 * r['cover']:.0f} % covered)")
        print(f"  B  QLP sectors available: {q['sectors']}")
    else:
        print("  B  no QLP light curves found")

    # C: aliases. Data sets: TESS-SPOC everywhere, QLP only for sectors TESS-SPOC lacks.
    sets = [("TESS-SPOC", v)]
    if vq is not None:
        j = ~np.isin(vq["sec"], np.unique(v["sec"]))
        if j.any():
            sets.append(("QLP", {k: vq[k][j] for k in vq}))
    depth = joint["depth_ppm"]
    aliases = []
    for n in range(1, a.n_max + 1):
        P = spacing / n
        why, tested = None, 0
        for name, d in sets:
            k0 = int(np.floor((d["t"].min() - events[0]) / P)) - 1
            k1 = int(np.ceil((d["t"].max() - events[0]) / P)) + 1
            for k in range(k0, k1 + 1):
                tc = events[0] + k * P
                if min(abs(tc - e) for e in events) < 0.5:
                    continue
                r = box(d, tc, dur)
                if r["cover"] < MIN_COVER or r["depth_ppm"] is None:
                    continue
                tested += 1
                if r["depth_ppm"] < 0.5 * depth and (depth - r["depth_ppm"]) / r["err_ppm"] > EXCLUDE_SIGMA:
                    why = dict(source=name, time=float(tc), depth_ppm=r["depth_ppm"], err_ppm=r["err_ppm"])
                    break
            if why:
                break
        aliases.append(dict(n=n, period=float(P), allowed=why is None, excluded_by=why, n_other_epochs_tested=tested))
    allowed = [x for x in aliases if x["allowed"]]
    print(f"  C  {len(allowed)} of {len(aliases)} aliases spacing/N (N <= {a.n_max}) are not excluded by the data: "
          + ", ".join(f"{x['period']:.2f}" for x in allowed[:40]) + (" ..." if len(allowed) > 40 else "") + " d")

    # D: circular orbit + TIC density for each allowed alias
    free = joint["chi2"]
    for x in allowed:
        fx = fit_events(W, events, u, x["period"], rho=rho_tic)[0]
        x.update(circ_tic_chi2=fx["chi2"], circ_tic_dchi2=fx["chi2"] - free, circ_tic_b=fx["b"], circ_tic_rp=fx["rp"],
                 circ_tic_t14_h=fx["t14_h"],
                 central_t14_h=t14_hours(x["period"], joint["rp"], 0.0, rho_tic))
        print(f"  D  N = {x['n']:3d}  P = {x['period']:8.3f} d: circular orbit with the TIC density needs b = {fx['b']:.2f}, "
              f"Rp/Rs = {fx['rp']:.3f} (dchi2 = {fx['chi2'] - free:+.1f} against the free-duration fit; "
              f"a central transit would last {x['central_t14_h']:.1f} h)")
    res["aliases"] = aliases
    res["spacing_d"] = spacing
    res["events"] = events
    (rdir / "followup.json").write_text(json.dumps(res, indent=1))

    # figure
    plt = style.apply()
    fig = plt.figure(figsize=(9.5, 6.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], hspace=0.42, wspace=0.12)
    axes = [fig.add_subplot(gs[0, 0])]
    axes.append(fig.add_subplot(gs[0, 1], sharey=axes[0]))
    for i, (ax, w, e) in enumerate(zip(axes, W, events)):
        x = (w["t"] - e) * 24
        ax.plot(x, 1e6 * (w["f"] - 1), ".", ms=4, color=style.BLUE, label="TESS-SPOC full-frame")
        if vq is not None:
            jq = np.abs(vq["t"] - e) < HALF_WINDOW_D
            ax.plot((vq["t"][jq] - e) * 24, 1e6 * (vq["f"][jq] - 1), ".", ms=4, color=style.ORANGE, label="QLP")
        xm = np.linspace(-HALF_WINDOW_D, HALF_WINDOW_D, 600)
        ax.plot(xm * 24, 1e6 * (model(e + xm, e, 100.0, joint["rp"], joint["b"], joint["rho"], u, w["exp"]) - 1),
                color=style.TEXT, lw=1.4, label="joint fit, one shape")
        ax.set_xlim(-10, 10)
        ax.set_xlabel("hours from mid-event")
        ax.set_title(f"Sector {w['sector']}, BTJD {e:.3f} ({w['exp'] * 1440:.0f}-min exposures)")
        if i == 0:
            ax.set_ylabel("relative flux (ppm)")
            ax.legend(loc="lower left")
        else:
            plt.setp(ax.get_yticklabels(), visible=False)
    ax = fig.add_subplot(gs[1, :])
    ex = [x for x in aliases if not x["allowed"] and x["period"] > 5]
    ax.plot([x["period"] for x in ex], [0] * len(ex), "|", ms=9, color=style.NA, label="excluded: data show no dip at a predicted time")
    ax.plot([x["period"] for x in allowed], [max(x["circ_tic_dchi2"], 0.3) for x in allowed], "o", ms=5,
            color=style.BLUE, label="not excluded")
    ax.set_xscale("log")
    ax.set_yscale("symlog", linthresh=1)
    ax.set_ylim(-0.6, 300)
    ax.set_yticks([0, 1, 10, 100])
    ax.set_yticklabels(["0", "1", "10", "100"])
    for x in allowed:
        ax.annotate(f"{x['period']:.0f}", (x["period"], max(x["circ_tic_dchi2"], 0.3)), xytext=(0, 6),
                    textcoords="offset points", ha="center", fontsize=7, color=style.TEXT2)
    ax.set_xlabel("period = spacing / N (days)")
    ax.set_ylabel("misfit of a circular orbit\nwith the TIC stellar density (dchi2)")
    ax.set_title(f"Period aliases of the {spacing:.2f}-d spacing")
    ax.legend(loc="upper left", ncol=1)
    fig.suptitle(f"TIC {tic}: two dips of {joint['depth_ppm']:.0f} ppm, {joint['t14_h']:.1f} h", x=0.125, ha="left", y=0.97)
    fig.savefig(rdir / "followup.png")
    print("wrote", rdir / "followup.json")


if __name__ == "__main__":
    main()
