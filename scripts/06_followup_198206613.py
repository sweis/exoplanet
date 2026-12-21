#!/usr/bin/env python
"""Follow-up checks of the 198.31 d signal on TIC 198206613 (TOI-1741 host).

These are the manual checks behind the verdict in REPORT.md.  They exist as a
script so they can be re-run; nothing here is part of the generic pipeline.

  A. coverage and depth at every predicted epoch of the ephemeris
  B. what SPOC's own multi-sector transit search (DV) found on this star
  C. the Tmag 9.9 red giant TIC 198206610, 93 arcsec to the south-west, towards
     which SPOC's difference-image centroid points: its own light curve at the
     event times, and how much of its variability leaks into the target
  D. per-pixel regression of the complete events (giant's light as a nuisance
     term) and localisation of the dimming; the known planet as a control
  E. how often this light curve produces an equally deep 8-h dip on its own
  F. whether the other stars of this project dim at the same times

Outputs: results/198206613/followup/{followup.json, neighbour_giant.png, depth_map.png}
Downloads (cached): data/dv/198206613/*.xml, data/neighbours/198206610/*.fits
"""
import glob
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from wotan import flatten

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import config as cfg, detrend as dt, style  # noqa: E402

TIC, GIANT = 198206613, 198206610
RA_T, DEC_T = 247.044715652217, 63.4985505483656      # TIC 198206613
RA_N, DEC_N = 247.006950720204, 63.4790480547536      # TIC 198206610
EVENT_SECTORS = (20, 49, 57, 78, 86)
OUT = cfg.RESULTS / str(TIC) / "followup"
DV_DIR = cfg.DATA / "dv" / str(TIC)
NB_DIR = cfg.DATA / "neighbours" / str(GIANT)
NEIGHBOURS = [("TIC 198206614 (7 arcsec, Tmag 17.1)", -2.5, 6.8), ("TIC 1201240371 (14 arcsec, Tmag 18.4)", 10.6, 8.8),
              ("TIC 198206615 (22 arcsec, Tmag 16.3)", 18.0, 12.2), ("TIC 198206612 (42 arcsec, Tmag 16.0)", 14.5, -39.9),
              ("TIC 198206610, the giant (93 arcsec, Tmag 9.9)", -60.7, -70.2)]


def download():
    """SPOC multi-sector DV reports (xml) for the target, HLSP light curves of the giant. Sequential, cached."""
    from astroquery.mast import Observations
    DV_DIR.mkdir(parents=True, exist_ok=True)
    NB_DIR.mkdir(parents=True, exist_ok=True)
    if not glob.glob(str(DV_DIR / "*dvr.xml")):
        tab = Observations.query_criteria(target_name=str(TIC), obs_collection="TESS", provenance_name="SPOC",
                                          dataproduct_type="timeseries")
        keep = [i for i, o in enumerate(tab["obs_id"]) if re.search(r"-s\d{4}-s\d{4}-", o)]
        prods = Observations.get_product_list(tab[keep])
        for p in prods:
            if p["productFilename"].endswith("dvr.xml"):
                Observations.download_file(p["dataURI"], local_path=str(DV_DIR / p["productFilename"]))
                time.sleep(2)
    if not glob.glob(str(NB_DIR / "*.fits")):
        tab = Observations.query_criteria(target_name=str(GIANT), obs_collection="HLSP", dataproduct_type="timeseries",
                                          provenance_name=["QLP", "TESS-SPOC"])
        keep = [i for i, r in enumerate(tab) if int(r["sequence_number"]) in EVENT_SECTORS]
        for p in Observations.get_product_list(tab[keep]):
            fn = p["productFilename"]
            if fn.endswith("_llc.fits") or fn.endswith("_lc.fits"):
                Observations.download_file(p["dataURI"], local_path=str(NB_DIR / fn))
                time.sleep(2)


# ---------------------------------------------------------------- A
def epochs(tb, fb, sb, P, t0, dur):
    rows = []
    for n in range(int(np.floor((tb.min() - t0) / P)), int(np.ceil((tb.max() - t0) / P)) + 1):
        tc = t0 + n * P
        intr = np.abs(tb - tc) < dur / 2
        oot = (np.abs(tb - tc) > dur) & (np.abs(tb - tc) < 1.5)
        if intr.sum() == 0:
            continue
        d = np.nanmedian(fb[oot]) - np.nanmean(fb[intr])
        e = np.nanstd(fb[oot]) / np.sqrt(intr.sum())
        rows.append(dict(n=n, t_mid=float(tc), sector=int(np.median(sb[intr])), coverage=float(intr.sum() / (dur * 144)),
                         depth_ppm=float(d * 1e6), err_ppm=float(e * 1e6)))
    return rows


# ---------------------------------------------------------------- B
def spoc_tces():
    rows = []
    for f in sorted(glob.glob(str(DV_DIR / "*dvr.xml"))):
        root = ET.parse(f).getroot()
        ns = root.tag.split("}")[0] + "}"
        span = re.search(r"-(s\d{4}-s\d{4})-", f).group(1)
        for pr in root.iter(ns + "planetResults"):
            fit, pc = pr.find(ns + "allTransitsFit"), pr.find(ns + "planetCandidate")
            par = {m.attrib["name"]: (float(m.attrib["value"]), float(m.attrib.get("uncertainty", "nan")))
                   for m in fit.iter(ns + "modelParameter")} if fit is not None else {}
            row = dict(run=span, tce=int(pr.attrib["planetNumber"]), period_d=par.get("orbitalPeriodDays", (None,))[0],
                       depth_ppm=par.get("transitDepthPpm", (None,))[0], duration_h=par.get("transitDurationHours", (None,))[0],
                       mes=float(pc.attrib["maxMultipleEventSigma"]) if pc is not None else None,
                       observed_transits=int(pc.attrib["observedTransitCount"]) if pc is not None else None)
            offs = [(float(e.attrib["value"]), float(e.attrib["uncertainty"])) for e in pr.iter(ns + "meanSkyOffset")]
            ra = [(float(e.attrib["value"]), float(e.attrib["uncertainty"])) for e in pr.iter(ns + "meanRaOffset")]
            de = [(float(e.attrib["value"]), float(e.attrib["uncertainty"])) for e in pr.iter(ns + "meanDecOffset")]
            if offs:
                row.update(dv_centroid_offset_arcsec=offs[0], dv_ra_offset_arcsec=ra[0], dv_dec_offset_arcsec=de[0])
            rows.append(row)
    return rows


# ---------------------------------------------------------------- C
def giant_lightcurves():
    out = {}
    for f in sorted(glob.glob(str(NB_DIR / "*.fits"))):
        h = fits.open(f)
        d, sec = h[1].data, int(h[0].header["SECTOR"])
        src = "QLP" if "qlp" in f else "TESS-SPOC"
        if src == "QLP" and (sec, "TESS-SPOC") in out:
            continue
        fl = d["SAP_FLUX"] if src == "QLP" else d["PDCSAP_FLUX"]
        ok = np.isfinite(d["TIME"]) & np.isfinite(fl) & (d["QUALITY"] == 0)
        t, y = d["TIME"][ok], fl[ok] / np.nanmedian(fl[ok])
        flat = flatten(t, y, method="biweight", window_length=1.5, edge_cutoff=0.0, break_tolerance=0.5)
        out[(sec, src)] = (t, y, flat)
    # prefer TESS-SPOC (200 s) where both exist
    for sec in {k[0] for k in out}:
        if (sec, "TESS-SPOC") in out and (sec, "QLP") in out:
            del out[(sec, "QLP")]
    return out


def giant_checks(G, tb, fb, sb, P, t0, dur, ev_n):
    rows = []
    rng = np.random.default_rng(1)
    for (sec, src), (tg, yg, fg) in sorted(G.items()):
        tc = t0 + ev_n[sec] * P
        j = sb == sec
        tt, ft = tb[j], fb[j]
        g = np.interp(tt, tg, fg, left=np.nan, right=np.nan)
        near = np.array([np.min(np.abs(tg - x)) for x in tt]) < 0.015
        k = near & np.isfinite(g) & np.isfinite(ft) & (np.abs(tt - tc) > dur)
        x, y = g[k] - 1, ft[k] - 1
        b = np.sum(x * y) / np.sum(x * x)
        blocks = np.floor(tt[k] - tt[k].min()).astype(int)
        ub = np.unique(blocks)
        bs = []
        for _ in range(300):                       # 1-day block bootstrap
            idx = np.concatenate([np.where(blocks == q)[0] for q in rng.choice(ub, len(ub))])
            bs.append(np.sum(x[idx] * y[idx]) / np.sum(x[idx] ** 2))
        inn = np.abs(tg - tc) < dur / 2
        oot = (np.abs(tg - tc) > dur) & (np.abs(tg - tc) < 3 * dur)
        if inn.sum() > 3 and oot.sum() > 6:
            c = np.polyfit(tg[oot] - tc, yg[oot], 2)
            gd = -np.mean(yg[inn] - np.polyval(c, tg[inn] - tc))
        else:
            gd = np.nan
        nb = max(int(inn.sum()), 1)
        box = [np.mean(fg[i:i + nb] - 1) for i in range(0, len(fg) - nb, nb)]
        rows.append(dict(sector=sec, source=src, leak_coefficient=float(b), leak_err=float(np.std(bs)),
                         giant_rms_ppm=float(x.std() * 1e6), giant_dimming_at_event_ppm=None if np.isnan(gd) else float(gd * 1e6),
                         giant_8h_box_scatter_ppm=float(np.nanstd(box) * 1e6),
                         leak_into_event_ppm=None if np.isnan(gd) else float(b * gd * 1e6)))
    return rows


def plot_giant(G, P, t0, dur, ev_n, path):
    plt = style.apply()
    secs = sorted({k[0] for k in G})
    fig, axes = plt.subplots(1, len(secs), figsize=(2.9 * len(secs), 2.7), sharey=True)
    for ax, sec in zip(np.atleast_1d(axes), secs):
        (src,) = [k[1] for k in G if k[0] == sec]
        t, y, _ = G[(sec, src)]
        tc = t0 + ev_n[sec] * P
        w = np.abs(t - tc) < 3
        ax.axvspan(-dur / 2 * 24, dur / 2 * 24, color="#ececec", zorder=0)
        ax.plot((t[w] - tc) * 24, (y[w] / np.nanmedian(y[w]) - 1) * 1e6, ".", ms=2.5, color=style.BLUE)
        ax.set_title(f"S{sec} ({src})")
        ax.set_xlabel("hours from predicted mid-transit")
        ax.set_xlim(-72, 72)
    np.atleast_1d(axes)[0].set_ylabel("giant TIC 198206610, ppm")
    fig.suptitle("Red giant 93 arcsec SW of the target at the five event times (grey = transit window on the target). "
                 "It oscillates by ~2000 ppm but shows no coherent dimming.", x=0.01, ha="left", fontsize=9)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


# ---------------------------------------------------------------- D
def sky2pix(w, de, dn):
    return w.all_world2pix(RA_T + de / 3600 / np.cos(np.radians(DEC_T)), DEC_T + dn / 3600, 0)


def event_maps(P, t0, dur, win, avoid=None, use_giant=True):
    """Per-pixel depth (e-/s, positive = dimming) of each complete event:
    pixel(t) = quadratic baseline + g * giant(t) + d * box(t) within +-win days."""
    maps = []
    for f in sorted(glob.glob(str(cfg.DATA / "tpf" / str(TIC) / "*_tp.fits"))):
        h = fits.open(f)
        sec, d, w = h[0].header["SECTOR"], h[1].data, WCS(h[2].header)
        apm = (h[2].data & 2) > 0
        good = np.isfinite(d["TIME"]) & (d["QUALITY"] == 0) & np.isfinite(d["FLUX"]).all(axis=(1, 2))
        T, F = d["TIME"][good], d["FLUX"][good]
        if avoid is not None:
            Pa, ta, da = avoid
            k = np.abs((T - ta + 0.5 * Pa) % Pa - 0.5 * Pa) > da
            T, F = T[k], F[k]
        ny, nx = F.shape[1:]
        yy, xx = np.mgrid[:ny, :nx]
        xn, yn = w.all_world2pix(RA_N, DEC_N, 0)
        mN = np.hypot(xx - xn, yy - yn) < 1.6
        for n in range(int(np.floor((T.min() - t0) / P)), int(np.ceil((T.max() - t0) / P)) + 1):
            tc = t0 + n * P
            k = np.abs(T - tc) < win
            tau = T[k] - tc
            box = (np.abs(tau) < dur / 2).astype(float)
            if (box.sum() < 0.8 * dur * 720 or (np.abs(tau) > dur).sum() < 2 * dur * 720
                    or tau.min() > -dur or tau.max() < dur):
                continue
            cols = [np.ones_like(tau), tau, tau ** 2]
            if use_giant and mN.sum() >= 2:
                N = F[k][:, mN].sum(axis=1)
                cols.append((N - np.polyval(np.polyfit(tau, N, 2), tau)) / np.median(N))
            A = np.vstack(cols + [box]).T
            Y = F[k].reshape(int(k.sum()), -1)
            coef, *_ = np.linalg.lstsq(A, Y, rcond=None)
            cov = np.linalg.inv(A.T @ A)
            res = Y - A @ coef
            S = F[k][:, apm].sum(axis=1)
            c, *_ = np.linalg.lstsq(A, S, rcond=None)
            maps.append(dict(sec=int(sec), tc=float(tc), w=w, apm=apm, mean=np.median(F[k], axis=0),
                             dmap=-coef[-1].reshape(ny, nx), emap=(np.sqrt(cov[-1, -1]) * res.std(axis=0)).reshape(ny, nx),
                             depth=float(-c[-1] / np.median(S)),
                             derr=float(np.sqrt(cov[-1, -1]) * (S - A @ c).std() / np.median(S))))
    return maps


def chi2_source(maps, de, dn, s):
    """chi2 of the depth maps for a point source at sky offset (de, dn) arcsec; amplitude free per event."""
    c = 0.0
    for e in maps:
        x, y = sky2pix(e["w"], de, dn)
        ny, nx = e["dmap"].shape
        yy, xx = np.mgrid[:ny, :nx]
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * s ** 2))
        w = 1 / e["emap"] ** 2
        a = (w * g * e["dmap"]).sum() / (w * g * g).sum()
        c += (w * (e["dmap"] - a * g) ** 2).sum()
    return float(c)


def localise(maps, s, half=45.0, step=3.0):
    """Grid search within +-half arcsec (the part of the 11x11 stamp with full pixel support)."""
    grid = np.arange(-half, half + 0.1, step)
    C = np.array([[chi2_source(maps, de, dn, s) for de in grid] for dn in grid])
    npix = sum(e["dmap"].size for e in maps)
    null = float(sum(((e["dmap"] / e["emap"]) ** 2).sum() for e in maps))
    c0 = chi2_source(maps, 0, 0, s)
    sc = max(1.0, C.min() / (npix - len(maps) - 2))
    i, j = np.unravel_index(np.argmin(C), C.shape)
    ins = (C - C.min()) / sc < 6.18                  # 95 % for two parameters
    return dict(prf_sigma_px=s, n_events=len(maps), detection_sigma_at_target=float(np.sqrt(max(null - c0, 0) / sc)),
                best_east_arcsec=float(grid[j]), best_north_arcsec=float(grid[i]),
                dchi2_target_minus_best=float((c0 - C.min()) / sc), noise_scale=float(sc),
                region95_east=[float(grid[np.where(ins.any(axis=0))[0]].min()), float(grid[np.where(ins.any(axis=0))[0]].max())],
                region95_north=[float(grid[np.where(ins.any(axis=1))[0]].min()), float(grid[np.where(ins.any(axis=1))[0]].max())],
                ), C, grid, c0, sc


def plot_depth_map(maps, path):
    plt = style.apply()
    fig, axes = plt.subplots(1, len(maps), figsize=(3.0 * len(maps), 3.6))
    vmax = max(np.nanmax(np.abs(e["dmap"] / e["emap"])) for e in maps)
    for ax, e in zip(np.atleast_1d(axes), maps):
        im = ax.imshow(e["dmap"] / e["emap"], origin="lower", cmap=style.DIV, vmin=-vmax, vmax=vmax)
        xt, yt = sky2pix(e["w"], 0, 0)
        xn, yn = e["w"].all_world2pix(RA_N, DEC_N, 0)
        ax.plot(xt, yt, "+", color=style.TEXT, ms=12, mew=1.5)
        ax.plot(xn, yn, "x", color=style.TEXT, ms=8, mew=1.5)
        ax.contour(e["apm"].astype(float), levels=[0.5], colors=[style.TEXT2], linewidths=0.8)
        ax.set_title(f"S{e['sec']}: {e['depth'] * 1e6:.0f}+-{e['derr'] * 1e6:.0f} ppm")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
    fig.colorbar(im, ax=np.atleast_1d(axes).tolist(), shrink=0.8, label="dimming / error (red = dimmer)")
    fig.suptitle("Per-pixel dimming during each complete event.  + target, x red giant TIC 198206610, "
                 "outline = SPOC aperture", x=0.01, ha="left", fontsize=9)
    fig.savefig(path)
    plt.close(fig)


# ---------------------------------------------------------------- E
def box_false_alarm(tb, fb, sb, masks, dur):
    n10 = int(round(dur * 144))
    m = np.zeros(len(tb), bool)
    for (P, t0, d) in masks:
        m |= dt.transit_mask(tb, P, t0, d, 2.0)
    vals = []
    for s in np.unique(sb):
        j = (sb == s) & ~m
        t_, f_ = tb[j], fb[j] - 1
        grid_n = int(round((t_.max() - t_.min()) * 144)) + 1
        y = np.full(grid_n, np.nan)
        y[np.round((t_ - t_.min()) * 144).astype(int)] = f_
        c = np.convolve(np.nan_to_num(y), np.ones(n10), "valid")
        n = np.convolve(np.isfinite(y).astype(float), np.ones(n10), "valid")
        mean = np.where(n >= 0.9 * n10, c / np.maximum(n, 1), np.nan)
        v = -mean[::n10] / (dt.robust_sigma(f_) / np.sqrt(n10))
        vals.append(v[np.isfinite(v)])
    v = np.concatenate(vals)
    return dict(n_independent_boxes=int(len(v)), dips_gt_4sigma=int((v > 4).sum()), dips_gt_5sigma=int((v > 5).sum()),
                brightenings_gt_4sigma=int((v < -4).sum()), brightenings_gt_5sigma=int((v < -5).sum()),
                box_rms_in_white_sigma=float(v.std()))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    download()
    search = json.loads((cfg.PRODUCTS / str(TIC) / "search.json").read_text())
    sig = max((s for s in search["signals"] if s.get("period") and abs(s["period"] - 198.31) < 0.5), key=lambda s: s["sde"])
    P, t0, dur = sig["period"], sig["t0"], sig["duration_d"]
    kn = search["known"]
    known = (kn["period"], kn["t0"], kn["duration_d"])
    z = np.load(cfg.PRODUCTS / str(TIC) / "flat_binned.npz")
    tb, fb, sb = z["tb"], z["fb"].astype(float), z["sb"]
    res = dict(tic=TIC, period=P, t0=t0, duration_h=dur * 24)

    res["epochs"] = epochs(tb, fb, sb, P, t0, dur)
    print("A. predicted epochs with data:")
    for r in res["epochs"]:
        print(f"   n={r['n']:2d}  BTJD {r['t_mid']:.2f}  S{r['sector']}  coverage {r['coverage']:.2f}  "
              f"{r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm")
    ev_n = {r["sector"]: r["n"] for r in res["epochs"]}

    res["spoc_tces"] = spoc_tces()
    print("B. SPOC multi-sector TCEs other than the known planet:")
    for r in res["spoc_tces"]:
        if r["tce"] > 1:
            print(f"   {r['run']}: P={r['period_d']:.3f} d, {r['depth_ppm']:.0f} ppm, MES {r['mes']:.1f}, "
                  f"{r['observed_transits']} transits, DV centroid offset {r.get('dv_centroid_offset_arcsec')} arcsec "
                  f"(RA {r.get('dv_ra_offset_arcsec')}, Dec {r.get('dv_dec_offset_arcsec')})")

    G = giant_lightcurves()
    res["giant"] = giant_checks(G, tb, fb, sb, P, t0, dur, ev_n)
    plot_giant(G, P, t0, dur, ev_n, OUT / "neighbour_giant.png")
    print("C. the giant TIC 198206610:")
    for r in res["giant"]:
        print(f"   S{r['sector']} {r['source']}: its own dimming at the event {r['giant_dimming_at_event_ppm']} ppm "
              f"(8-h box scatter {r['giant_8h_box_scatter_ppm']:.0f}); leak coefficient {r['leak_coefficient']:.3f} +- "
              f"{r['leak_err']:.3f} -> {r['leak_into_event_ppm']} ppm of the target's dip")

    mc = event_maps(P, t0, dur, 1.5, avoid=known)
    mk = event_maps(*known, 0.75, avoid=(P, t0, dur))
    res["pixel_events"] = [dict(sector=e["sec"], t_mid=e["tc"], aperture_depth_ppm=e["depth"] * 1e6, err_ppm=e["derr"] * 1e6)
                           for e in mc]
    res["pixel_localisation"] = {}
    print("D. pixel-level regression:")
    for e in mc:
        print(f"   S{e['sec']}: aperture depth {e['depth'] * 1e6:.0f} +- {e['derr'] * 1e6:.0f} ppm (SAP, not dilution-corrected)")
    for s in (0.76, 1.0):
        lc_, C, grid, c0, sc = localise(mc, s)
        lk_, *_ = localise(mk, s)
        lc_["neighbours_dchi2_vs_target"] = {n: (chi2_source(mc, de, dn, s) - c0) / sc for n, de, dn in NEIGHBOURS}
        res["pixel_localisation"][f"sigma_{s}"] = dict(signal=lc_, control_known_planet=lk_)
        print(f"   PRF sigma {s} px: signal detected at the target at {lc_['detection_sigma_at_target']:.1f} sigma; best "
              f"offset east {lc_['best_east_arcsec']:+.0f} north {lc_['best_north_arcsec']:+.0f} arcsec, 95% region east "
              f"{lc_['region95_east']} north {lc_['region95_north']}; dchi2(target-best) {lc_['dchi2_target_minus_best']:.1f}")
        for n, v in lc_["neighbours_dchi2_vs_target"].items():
            print(f"        source at {n}: dchi2 vs target {v:+.1f}")
        print(f"        control (known planet, {lk_['n_events']} events): {lk_['detection_sigma_at_target']:.1f} sigma at "
              f"target, best east {lk_['best_east_arcsec']:+.0f} north {lk_['best_north_arcsec']:+.0f}, dchi2(target-best) "
              f"{lk_['dchi2_target_minus_best']:.1f}")
    plot_depth_map(mc, OUT / "depth_map.png")

    res["box_false_alarm"] = box_false_alarm(tb, fb, sb, [known, (P, t0, dur)], dur)
    print("E.", res["box_false_alarm"])

    # F. do the other stars of this project dim at the same times (shared systematics)?
    from pipeline import vetting
    res["common_mode"] = []
    print("F. other targets of this project at the event times:")
    for r in res["epochs"]:
        cm = vetting.test_common_mode(TIC, r["t_mid"], dur)
        res["common_mode"].append(dict(sector=r["sector"], t_mid=r["t_mid"], status=cm["status"], note=cm["note"],
                                       others=cm.get("others")))
        print(f"   S{r['sector']}: {cm['note']}")
    (OUT / "followup.json").write_text(json.dumps(res, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
