#!/usr/bin/env python
"""Find the period of a two-dip ("duo-transit") candidate with data the search
did not use: light curves cut from the full-frame images (scripts/10_cutout_lc.py)
for sectors without a pipeline light curve.

  A  For every period spacing/N that scripts/08_followup_duo.py left open, the
     depth of a box at each predicted transit time in every sector and every
     reduction (TESS-SPOC, QLP, cutout). The error of a box depth is the
     scatter of the same box placed all over that sector (red noise included).
     A period is excluded when a covered predicted time shows less than half
     the depth, more than 4 sigma below it; a "further event" is a covered
     predicted time with at least half the depth at more than 4 sigma.
  B  If --period is given (or exactly one open period has a further event):
     box depth at every transit time of that period in all reductions, a
     joint limb-darkened fit of all fully covered events at that period, a
     linear ephemeris from the individual mid-times, and the circular-orbit
     fit with the catalogue stellar density.
  C  Checks on each further event found in cutout data: aperture size,
     sky level, and whether it is the deepest dip of its sector.

  python -W ignore scripts/11_duo_period.py --tic 269130683 --cutout 74 75 81 82

Needs results/<TIC>/duo_*/followup.json (scripts/08_followup_duo.py) and the
cutout light curves (scripts/10_cutout_lc.py). Writes
results/<TIC>/duo_*/period.json and period.png.
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, lcio, style  # noqa: E402


def _imp(name, fn):
    s = importlib.util.spec_from_file_location(name, Path(__file__).with_name(fn))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


duo, cut = _imp("duo", "08_followup_duo.py"), _imp("cut", "10_cutout_lc.py")
fu = duo.fu
MIN_COVER, SIGMA = 0.6, 4.0


def reductions(tic, cutout_sectors):
    spoc = lcio.load_stitched(tic, verbose=False)
    secs = sorted({int(s) for s in spoc["sector"]})
    sets = {"TESS-SPOC": dict(time=spoc["time"], flux=spoc["flux"], sector=spoc["sector"])}
    q = fu.load_qlp(tic, secs + list(cutout_sectors))
    if q is not None:
        sets["QLP"] = dict(time=q["time"], flux=q["flux"], sector=q["sector"])
    c = cut.load(tic, secs + list(cutout_sectors))
    if c is not None:
        sets["cutout"] = dict(time=c["time"], flux=c["flux"], sector=c["sector"])
    return sets, secs


def flat_sets(sets, hide):
    out = {}
    for name, lc in sets.items():
        t, f, s = cut.flat(lc, hide, half=0.4)
        noise = {int(x): cut.box_noise(t[s == x], f[s == x], DUR, hide)[0] for x in np.unique(s)}
        out[name] = dict(t=t, f=f, s=s, noise=noise)
    return out


def depth_at(d, tc):
    """Box depth, its empirical error and the covered fraction of the window at tc; None if not observed."""
    j = np.abs(d["t"] - tc) < 3.5 * DUR
    if j.sum() < 10:
        return None
    t, f = d["t"][j], d["f"][j]
    sec = int(np.median(d["s"][j]))
    cad = np.median(np.diff(d["t"][d["s"] == sec]))
    cover = min((np.abs(t - tc) < 0.5 * DUR).sum() * cad / DUR, 1.0)
    r = cut.box(t, f, tc, DUR)
    if r is None or cover < 0.2:
        return None
    return dict(sector=sec, time=float(tc), depth_ppm=float(r[0]), err_ppm=float(d["noise"][sec]), cover=float(cover))


def main():
    global DUR
    ap = argparse.ArgumentParser()
    ap.add_argument("--tic", type=int, required=True)
    ap.add_argument("--cutout", type=int, nargs="*", default=[], help="sectors to add from full-frame cutouts")
    ap.add_argument("--period", type=float, help="adopt this period for part B")
    a = ap.parse_args()
    tic = a.tic
    rdir = sorted((cfg.RESULTS / str(tic)).glob("duo_*"))[0]
    prev = json.loads((rdir / "followup.json").read_text())
    out = json.loads((cfg.PRODUCTS / str(tic) / "search.json").read_text())
    star, masks = out["star"], out["masks"]
    u, rho_tic = star["u"], float(star["rho_tic"])
    e1, e2 = prev["events"]
    spacing, joint = e2 - e1, prev["tess_spoc"]["joint"]
    DUR, D = joint["t14_h"] / 24.0, joint["depth_ppm"]
    sets, spoc_secs = reductions(tic, a.cutout)
    known = [k["t0"] + i * k["period"] for k in masks for i in range(-2, int(4000 / k["period"]))]
    open_n = [x["n"] for x in prev["aliases"] if x["allowed"]]
    tmin, tmax = min(s["time"].min() for s in sets.values()), max(s["time"].max() for s in sets.values())

    def epochs(P):
        k = np.arange(np.floor((tmin - e1) / P) - 1, np.ceil((tmax - e1) / P) + 2)
        return e1 + k * P

    hide = sorted({round(float(t), 3) for n in open_n for t in epochs(spacing / n)}) + known
    F = flat_sets(sets, hide)
    res = dict(tic=tic, events_before=[e1, e2], spacing_d=spacing, box_duration_h=DUR * 24, depth_joint_ppm=D,
               cutout_sectors=a.cutout, box_noise_ppm={k: v["noise"] for k, v in F.items()}, aliases=[])
    print(f"TIC {tic}: events at BTJD {e1:.4f} and {e2:.4f}; {len(open_n)} periods open before; box {DUR * 24:.2f} h")
    print("  box noise per sector (ppm): " + "; ".join(
        f"{k}: " + ", ".join(f"s{s} {n:.0f}" for s, n in v["noise"].items()) for k, v in F.items()))

    # ---- A: every open period at every predicted time
    box_frac = None       # a box averages over ingress and egress: expected box depth as a fraction of the model depth
    refs = [depth_at(F["TESS-SPOC"], e) for e in (e1, e2)]
    box_frac = float(np.mean([r["depth_ppm"] for r in refs]) / D)
    res["box_depth_over_model_depth"] = box_frac
    for n in open_n:
        P = spacing / n
        tests, excl, more = [], None, []
        for tc in epochs(P):
            if min(abs(tc - e1), abs(tc - e2)) < 0.5:
                continue
            for name, d in F.items():
                r = depth_at(d, tc)
                if r is None or r["cover"] < MIN_COVER:
                    continue
                r["source"] = name
                tests.append(r)
                expect = box_frac * D
                if r["depth_ppm"] < 0.5 * expect and (expect - r["depth_ppm"]) / r["err_ppm"] > SIGMA:
                    excl = excl or r
                if r["depth_ppm"] > 0.5 * expect and r["depth_ppm"] / r["err_ppm"] > SIGMA:
                    more.append(r)
        res["aliases"].append(dict(n=n, period=P, excluded_by=excl, further_events=more, n_tested=len(tests)))
        print(f"  A  N = {n:2d}  P = {P:8.3f} d: " + (
            f"EXCLUDED, {excl['source']} sector {excl['sector']} at BTJD {excl['time']:.3f}: {excl['depth_ppm']:.0f} +- {excl['err_ppm']:.0f} ppm"
            if excl else ("further event: " + "; ".join(
                f"{m['source']} s{m['sector']} BTJD {m['time']:.3f}: {m['depth_ppm']:.0f} +- {m['err_ppm']:.0f} ppm" for m in more)
                if more else "no predicted time covered by the new data: still open")))
    hits = [x for x in res["aliases"] if x["further_events"] and not x["excluded_by"]]
    still = [x for x in res["aliases"] if not x["excluded_by"]]
    fmt = lambda xs: ", ".join("%.2f" % x["period"] for x in xs)  # noqa: E731
    print(f"  A  open after the new data: {fmt(still)} d; with a further event: {fmt(hits) or 'none'}")
    P = a.period or (hits[0]["period"] if len(hits) == 1 else None)
    if P is None:
        (rdir / "period.json").write_text(json.dumps(res, indent=1))
        return

    # ---- B: the adopted period
    n0 = int(round(spacing / P))
    print(f"  B  adopted period {P:.4f} d (N = {n0})")
    table = []
    for tc in epochs(P):
        k = int(round((tc - e1) / P))
        row = dict(epoch=k, time=float(tc), by={})
        for name, d in F.items():
            r = depth_at(d, tc)
            if r:
                row["by"][name] = r
        if row["by"]:
            table.append(row)
            print(f"     epoch {k:3d}  BTJD {tc:.3f}: " + "; ".join(
                f"{nm} {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm ({r['depth_ppm'] / r['err_ppm']:.1f} sigma, {100 * r['cover']:.0f} % covered)"
                for nm, r in row["by"].items()))
    res["adopted"] = dict(period_guess=P, n=n0, epochs=table)
    # joint fit of the fully covered events: TESS-SPOC where it exists, else the cutout
    use = []
    for row in table:
        for name in ("TESS-SPOC", "cutout"):
            r = row["by"].get(name)
            if r and r["cover"] > 0.9 and r["depth_ppm"] / r["err_ppm"] > SIGMA:
                use.append((row["epoch"], row["time"], name))
                break
    W, tcs = [], []
    for k, tc, name in use:
        v = duo.flatten(dict(sets[name], sectors=None), masks, [x[1] for x in use])
        w = duo.windows(v, [tc])[0]
        w["source"], w["epoch"] = name, k
        W.append(w)
        tcs.append(tc)
    fit = duo.fit_events(W, tcs, u, P, shared=True)[0]
    # mid-time errors: scan each mid-time with the shape fixed; delta chi2 = infl^2, where infl is the
    # ratio of the empirical box noise to the white-noise expectation (the errors used in chi2 are white)
    terr = []
    for i, w in enumerate(W):
        white = w["sig"] * 1e6 * np.sqrt(1.25 / max((np.abs(w["t"] - fit["tc"][i]) < 0.5 * DUR).sum(), 1))
        infl = max(F[w["source"]]["noise"][w["sector"]] / white, 1.0)
        off = np.linspace(-0.08, 0.08, 321)
        c2 = np.array([np.sum(((w["f"] - duo.model(w["t"], fit["tc"][i] + o, P, fit["rp"], fit["b"], fit["rho"], u, w["exp"])) / w["sig"]) ** 2)
                       for o in off])
        ok = off[c2 < c2.min() + infl ** 2]
        terr.append(float(0.5 * (ok.max() - ok.min())))
        w["infl"] = float(infl)
    ks = np.array([x[0] for x in use], float)
    tt, te = np.array(fit["tc"]), np.array(terr)
    A = np.c_[np.ones(len(ks)), ks - ks.mean()]
    cov = np.linalg.inv(A.T @ (A / te[:, None] ** 2))
    c = cov @ (A.T @ (tt / te ** 2))
    Pfit, Perr = float(c[1]), float(np.sqrt(cov[1, 1]))
    kref = int(ks[-1])
    T0, T0err = float(c[0] + c[1] * (kref - ks.mean())), float(np.sqrt(cov[0, 0] + cov[1, 1] * (kref - ks.mean()) ** 2))
    resid_h = (tt - (c[0] + c[1] * (ks - ks.mean()))) * 24
    circ = duo.fit_events(W, tcs, u, Pfit, rho=rho_tic)[0]
    rs, ms, teff = float(star["R"]), float(star.get("M") or 1.0), float(star.get("teff") or star.get("Teff") or np.nan)
    a_au = (Pfit / 365.25) ** (2 / 3) * ms ** (1 / 3)
    insol = rs ** 2 * (teff / 5772.0) ** 4 / a_au ** 2 if np.isfinite(teff) else None
    res["adopted"].update(
        events_fitted=[dict(epoch=int(k), source=nm, sector=w["sector"], tc=float(t), tc_err=float(e), resid_h=float(r),
                            exposure_min=w["exp"] * 1440, red_noise_factor=w["infl"])
                       for (k, _, nm), w, t, e, r in zip(use, W, tt, te, resid_h)],
        period=Pfit, period_err=Perr, t0=T0, t0_err=T0err, t0_epoch=kref,
        fit=dict(rp_rs=fit["rp"], b=fit["b"], rho_fit=fit["rho"], depth_ppm=fit["depth_ppm"], t14_h=fit["t14_h"],
                 chi2=fit["chi2"], n=fit["n"]),
        circular_tic_density=dict(rho_tic=rho_tic, b=circ["b"], rp_rs=circ["rp"], t14_h=circ["t14_h"],
                                  dchi2=circ["chi2"] - fit["chi2"]),
        rp_rearth=fit["rp"] * rs * 109.2, rp_rjup=fit["rp"] * rs * 9.73, a_au=a_au, insolation_earth=insol,
        period_ratio_to_known=[Pfit / k["period"] for k in masks])
    print(f"     joint fit of {len(W)} events ({', '.join(f'epoch {k} {nm}' for k, _, nm in use)}): depth {fit['depth_ppm']:.0f} ppm, "
          f"Rp/Rs = {fit['rp']:.4f}, duration {fit['t14_h']:.2f} h, b = {fit['b']:.2f}, density {fit['rho']:.2f} rho_sun "
          f"(TIC {rho_tic:.2f}); chi2 {fit['chi2']:.0f}/{fit['n']}")
    print(f"     mid-times (BTJD): " + ", ".join(f"{t:.4f} +- {e:.4f}" for t, e in zip(tt, te))
          + f"; residuals from a linear ephemeris: {', '.join(f'{r:+.2f}' for r in resid_h)} h")
    print(f"     P = {Pfit:.4f} +- {Perr:.4f} d, T0 = BTJD {T0:.4f} +- {T0err:.4f} (epoch {kref}); "
          f"Rp = {fit['rp'] * rs * 109.2:.1f} R_Earth for R_star = {rs:.2f}; a = {a_au:.3f} au"
          + (f", insolation {insol:.0f} x Earth" if insol else ""))
    print(f"     circular orbit with the TIC density: b = {circ['b']:.2f}, Rp/Rs = {circ['rp']:.3f}, "
          f"dchi2 = {circ['chi2'] - fit['chi2']:+.1f}; period ratio to the known signal: "
          + ", ".join(f"{Pfit / k['period']:.4f}" for k in masks))

    # ---- C: checks on events seen only in cutout data
    res["cutout_checks"] = []
    for k, tc, name in use:
        if name != "cutout":
            continue
        sec = W[[x[0] for x in use].index(k)]["sector"]
        chk = dict(epoch=k, sector=sec, apertures={})
        for apx in cut.APERTURES:
            lc = cut.load(tic, [sec], apx)
            t, f, s = cut.flat(lc, hide, half=0.4)
            r, (nz, _) = cut.box(t, f, tc, DUR), cut.box_noise(t, f, DUR, hide)
            chk["apertures"][f"{apx}x{apx}"] = dict(depth_ppm=float(r[0]), err_ppm=nz)
        o = np.load(cut.cut_dir(tic) / f"lc_s{sec:04d}.npz")
        j, jo = np.abs(o["time"] - tc) < 0.5 * DUR, (np.abs(o["time"] - tc) > DUR) & (np.abs(o["time"] - tc) < 3 * DUR)
        chk["sky_over_star_in"], chk["sky_over_star_out"] = float(o["skyfrac3"][j].mean()), float(o["skyfrac3"][jo].mean())
        d = F["cutout"]
        js = d["s"] == sec
        grid = np.arange(d["t"][js].min() + 0.3, d["t"][js].max() - 0.3, 0.02)
        dep = np.array([(cut.box(d["t"][js], d["f"][js], x, DUR) or (np.nan,))[0] for x in grid])
        far = (np.abs(grid - tc) > 1.0) & np.array([min(abs(x - y) for y in known) > 1.0 for x in grid])
        chk["deepest_other_box_ppm"] = float(np.nanmax(dep[far]))
        chk["deepest_other_box_time"] = float(grid[far][np.nanargmax(dep[far])])
        res["cutout_checks"].append(chk)
        print(f"  C  epoch {k} (sector {sec}, cutout only): " + ", ".join(
            f"{nm} {v['depth_ppm']:.0f} +- {v['err_ppm']:.0f} ppm" for nm, v in chk["apertures"].items())
            + f"; sky/star in the window {100 * chk['sky_over_star_in']:.1f} %, around it {100 * chk['sky_over_star_out']:.1f} %; "
            f"deepest other box in the sector (known transits excluded) {chk['deepest_other_box_ppm']:.0f} ppm")
    (rdir / "period.json").write_text(json.dumps(res, indent=1))

    # ---- figure: every covered transit time of the adopted period, and the times that excluded the other periods
    plt = style.apply()
    panels = [("transit", row) for row in table]
    seen = set()
    for x in res["aliases"]:
        e = x["excluded_by"]
        if e and round(e["time"], 2) not in seen and len(seen) < 2:
            seen.add(round(e["time"], 2))
            panels.append(("null", dict(time=e["time"], by={e["source"]: e},
                                        periods=[y["period"] for y in res["aliases"]
                                                 if y["excluded_by"] and abs(y["excluded_by"]["time"] - e["time"]) < 0.01])))
    ncol = 3
    nrow = int(np.ceil(len(panels) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(10.5, 3.1 * nrow), sharey=True, squeeze=False)
    colors = {"TESS-SPOC": style.BLUE, "QLP": style.ORANGE, "cutout": style.TEXT2}
    for ax, (kind, row) in zip(axes.ravel(), panels):
        tc = row["time"]
        for name in ("QLP", "cutout", "TESS-SPOC"):
            if name not in row["by"]:
                continue
            d = F[name]
            j = np.abs(d["t"] - tc) < 0.55
            x, y = (d["t"][j] - tc) * 24, 1e6 * (d["f"][j] - 1)
            nb = max(int(round(0.5 / 24 / np.median(np.diff(d["t"][j])))), 1)      # 30-min bins
            m = len(x) // nb * nb
            ax.plot(x[:m].reshape(-1, nb).mean(1), y[:m].reshape(-1, nb).mean(1), "o", ms=3.2, color=colors[name],
                    label={"cutout": "full-frame cutout (this work)"}.get(name, name), zorder=3 if name == "TESS-SPOC" else 2)
        xm = np.linspace(-0.55, 0.55, 500)
        ax.plot(xm * 24, 1e6 * (duo.model(tc + xm, tc, Pfit, fit["rp"], fit["b"], fit["rho"], u, 0.5 / 24) - 1),
                color=style.TEXT, lw=1.2, ls="-" if kind == "transit" else ":", zorder=1)
        sec = next(iter(row["by"].values()))["sector"]
        if kind == "transit":
            ax.set_title(f"Epoch {row['epoch']}, sector {sec}, BTJD {tc:.2f}")
        else:
            ax.set_title(f"No transit: sector {sec}, BTJD {tc:.2f}\n(predicted for {', '.join(f'{p:.0f}' for p in row['periods'])} d)",
                         fontsize=8.5)
        ax.set_xlim(-12, 12)
        ax.set_ylim(-6000, 3500)
    for ax in axes.ravel()[len(panels):]:
        ax.set_visible(False)
    for ax in axes[-1]:
        ax.set_xlabel("hours from predicted mid-transit")
    for ax in axes[:, 0]:
        ax.set_ylabel("relative flux (ppm)")
    h, lab = [], []
    for ax in axes.ravel():
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in lab:
                h.append(hh); lab.append(ll)
    fig.legend(h, lab, loc="upper right", ncol=3, frameon=False, fontsize=8.5)
    fig.suptitle(f"TIC {tic}: P = {Pfit:.3f} d  (30-min bins; line: joint transit model)", x=0.06, ha="left", y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    fig.savefig(rdir / "period.png")
    print("wrote", rdir / "period.json", "and period.png")


if __name__ == "__main__":
    main()
