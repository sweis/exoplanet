#!/usr/bin/env python
"""Manual follow-up of a periodic signal found in full-frame (TESS-SPOC) data.

Checks that try to break the signal with a different handling of the same
photons (TESS has no second telescope: every reduction below uses the same
exposures, so agreement shows the signal is not made by one pipeline's
aperture, background or systematics correction; it cannot rule out a real
dimming on a neighbouring star):

  A  depth by cadence class (30 min / 10 min / 200 s sectors)
  B  depth in SAP flux (no PDC systematics correction)
  C  depth for other detrending windows
  D  depth in the SPOC 2-min light curves, where the star has any
  E  depth in the QLP light curves (MIT quick-look pipeline: other aperture,
     background and detrending)
  F  the same box at shifted periods (how often does noise give this depth?)
  G  TIC neighbours and the eclipse depth each would need
  H  (--split N) fit the ephemeris on sectors <= N only and test the later sectors at the predicted times

  python -W ignore scripts/07_followup_ffi.py --tic 459189798 --label periodic_it1_short_P2.922d
  python -W ignore scripts/07_followup_ffi.py --tic 229155120 --label periodic_it1_short_P7.735d --qlp-extra 96

Writes results/<TIC>/<label>/followup.json and followup.png.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from astropy.io import fits  # noqa: E402

from pipeline import config as cfg, crossmatch, detrend as dt, lcio, runner  # noqa: E402

QLP = ("https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:HLSP/qlp/s{sector:04d}/{a}/{b}/{c}/{d}/"
       "hlsp_qlp_tess_ffi_s{sector:04d}-{t16}_tess_v01_llc.fits")


def box_depth(t, f, P, t0, dur, sector=None):
    """Mean deficit in the transit window against the flanks (1-3 durations),
    error from the scatter of the flanks; also the per-event-scatter error."""
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P
    inn = np.abs(ph) < 0.5 * dur
    out = (np.abs(ph) > 1.0 * dur) & (np.abs(ph) < 3.0 * dur)
    ok = np.isfinite(f)
    inn &= ok
    out &= ok
    if inn.sum() < 5 or out.sum() < 10:
        return None
    d = np.mean(f[out]) - np.mean(f[inn])
    e = np.std(f[out]) / np.sqrt(inn.sum())
    return dict(depth_ppm=float(d * 1e6), err_ppm=float(e * 1e6), n_in=int(inn.sum()),
                snr=float(d / e), n_events=int(len(np.unique(np.round((t[inn] - t0) / P)))))


def flat_of(lc, masks, cand, flux_key="flux", window=dt.WINDOW_D):
    t, sec = lc["time"], lc["sector"]
    m = np.zeros(len(t), bool)
    for k in masks:
        m |= dt.transit_mask(t, k["period"], k["t0"], k["duration_d"], cfg.KNOWN_MASK_PAD)
    mc = dt.transit_mask(t, cand["period"], cand["t0"], cand["duration_d"], 2.0)
    flat, _ = dt.detrend(t, lc[flux_key], sec, mask=m | mc, window=window)
    keep = dt.clip_upward(t, flat, sec) & ~m
    return t[keep], flat[keep], sec[keep]


def load_qlp(tic, sectors):
    """QLP SAP flux of the given sectors as an lc-like dict (quality 0 only)."""
    t16 = f"{int(tic):016d}"
    T, F, S, got = [], [], [], []
    for s in sectors:
        url = QLP.format(sector=int(s), a=t16[0:4], b=t16[4:8], c=t16[8:12], d=t16[12:16], t16=t16)
        dest = cfg.LC_CACHE / str(tic) / "qlp" / url.rsplit("/", 1)[-1]
        if not lcio._download(url, dest):
            continue
        d = fits.getdata(dest, 1)
        names = [n.upper() for n in d.names]
        col = "SAP_FLUX" if "SAP_FLUX" in names else None
        if col is None:
            continue
        q = d["QUALITY"] == 0
        f = np.asarray(d[col], float)
        t = np.asarray(d["TIME"], float)
        ok = q & np.isfinite(t) & np.isfinite(f) & (f > 0)
        if ok.sum() < 100:
            continue
        T.append(t[ok]); F.append(f[ok] / np.nanmedian(f[ok])); S.append(np.full(ok.sum(), int(s), np.int16))
        got.append(int(s))
    if not T:
        return None
    o = np.argsort(np.concatenate(T))
    return dict(time=np.concatenate(T)[o], flux=np.concatenate(F)[o], sector=np.concatenate(S)[o], sectors=got)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tic", type=int, required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--split", type=int, help="only run test H: fit on sectors <= this one, predict the later ones")
    ap.add_argument("--qlp-extra", type=int, nargs="*", default=[],
                    help="sectors without a TESS-SPOC light curve to try in QLP (data the search never saw)")
    a = ap.parse_args()
    tic = a.tic
    if a.split:
        split_prediction(tic, a.label, a.split)
        return
    rdir = cfg.RESULTS / str(tic) / a.label
    rec = json.loads((rdir / "candidate.json").read_text())
    out = json.loads((cfg.PRODUCTS / str(tic) / "search.json").read_text())
    P, t0, dur = rec["period"], rec["t0"], rec["duration_h"] / 24.0
    cand = dict(period=P, t0=t0, duration_d=dur)
    masks = out["masks"]
    lc = lcio.load_stitched(tic, verbose=False)
    res = dict(tic=tic, label=a.label, period=P, t0=t0, duration_h=dur * 24)
    print(f"TIC {tic} {a.label}: P={P:.5f} d, T0={t0:.4f}, duration {dur * 24:.2f} h")

    # A: by cadence class
    t, f, sec = flat_of(lc, masks, cand)
    cad = dt.sector_cadence(lc)
    res["all"] = box_depth(t, f, P, t0, dur)
    print(f"  all sectors: {res['all']['depth_ppm']:.0f} +- {res['all']['err_ppm']:.0f} ppm "
          f"({res['all']['snr']:.1f} sigma, {res['all']['n_events']} events)")
    res["by_cadence"] = {}
    for name, lo, hi in (("30 min", 20, 99), ("10 min", 5, 20), ("200 s", 0, 5)):
        ss = [s for s, c in cad.items() if lo < c * 1440 <= hi]
        j = np.isin(sec, ss)
        r = box_depth(t[j], f[j], P, t0, dur) if j.any() else None
        res["by_cadence"][name] = dict(sectors=ss, **(r or {}))
        if r:
            print(f"  A  {name:6s} sectors {ss}: {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm ({r['n_events']} events)")
    # the transit is smeared in 30-min data: expected dilution of the box depth
    # B: SAP
    ts, fs, _ = flat_of(lc, masks, cand, flux_key="sap")
    res["sap"] = box_depth(ts, fs, P, t0, dur)
    print(f"  B  SAP flux: {res['sap']['depth_ppm']:.0f} +- {res['sap']['err_ppm']:.0f} ppm")
    # C: detrending windows
    res["windows"] = {}
    for w in (0.5, 0.75, 1.0, 1.5, 3.0):
        tw, fw, _ = flat_of(lc, masks, cand, window=w)
        r = box_depth(tw, fw, P, t0, dur)
        res["windows"][str(w)] = r
        print(f"  C  biweight window {w:4.2f} d: {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm")
    # D: SPOC 2-min light curves, if the star has any
    res["spoc_2min"] = None
    try:
        tab = lcio.sector_table(tic, "SPOC")
        if len(tab):
            l2 = lcio.load_stitched(tic, verbose=False, source="SPOC")
            t2, f2, s2 = flat_of(l2, masks, cand)
            r = box_depth(t2, f2, P, t0, dur)
            j = np.isin(sec, np.unique(s2))
            same = box_depth(t[j], f[j], P, t0, dur)
            res["spoc_2min"] = dict(sectors=[int(x) for x in np.unique(s2)], two_min=r, ffi_same_sectors=same)
            print(f"  D  SPOC 2-min, sectors {res['spoc_2min']['sectors']}: "
                  + (f"{r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm ({r['n_events']} events)" if r else "too few points")
                  + (f"; FFI light curve, same sectors: {same['depth_ppm']:.0f} +- {same['err_ppm']:.0f} ppm" if same else ""))
        else:
            print("  D  no SPOC 2-min light curves for this star")
    except Exception as e:  # noqa: BLE001
        print("  D  2-min check failed:", repr(e)[:200])
    # E: QLP
    searched = [int(s) for s in lc["sectors"]]
    q = load_qlp(tic, sorted(set(searched) | set(a.qlp_extra)))
    res["qlp"] = None
    if q is not None:
        tq, fq, sq = flat_of(q, masks, cand)
        j = np.isin(sq, searched)
        r = box_depth(tq[j], fq[j], P, t0, dur)
        res["qlp"] = dict(sectors=[x for x in q["sectors"] if x in searched], **(r or {}))
        if r:
            print(f"  E  QLP SAP flux, {len(res['qlp']['sectors'])} sectors: {r['depth_ppm']:.0f} +- {r['err_ppm']:.0f} ppm "
                  f"({r['snr']:.1f} sigma, {r['n_events']} events)")
        extra = [x for x in q["sectors"] if x not in searched]
        if extra:                       # sectors the search never used: an out-of-sample test
            rx = box_depth(tq[~j], fq[~j], P, t0, dur)
            res["qlp_unsearched"] = dict(sectors=extra, **(rx or {}))
            if rx:
                print(f"  E  QLP, sectors not used in the search {extra}: {rx['depth_ppm']:.0f} +- {rx['err_ppm']:.0f} ppm "
                      f"({rx['snr']:.1f} sigma, {rx['n_events']} events)")
    else:
        print("  E  no QLP light curves found")
    # F: same box at other periods (same duration, best of 40 phases each)
    rng = np.random.default_rng(1)
    trial = P * (1 + rng.uniform(-0.15, 0.15, 400))
    trial = trial[np.abs(trial / P - 1) > 0.01]
    best = []
    for Pt in trial:
        b = -np.inf
        for ph in np.linspace(0, 1, 40, endpoint=False):
            r = box_depth(t, f, Pt, t0 + ph * Pt, dur)
            if r:
                b = max(b, r["snr"])
        best.append(b)
    best = np.array(best)
    res["control_periods"] = dict(n=int(len(best)), max_snr=float(best.max()), p99_snr=float(np.percentile(best, 99)),
                                  median_snr=float(np.median(best)), signal_snr=res["all"]["snr"])
    print(f"  F  {len(best)} other periods within +-15 %, best of 40 phases each: median {np.median(best):.1f}, "
          f"99th pct {np.percentile(best, 99):.1f}, max {best.max():.1f} sigma; the signal: {res['all']['snr']:.1f} sigma")
    # G: neighbours
    star = out["star"]
    try:
        nb = crossmatch.tic_neighbours(tic, star["ra"], star["dec"])
        depth = rec["depth_ppm"] * 1e-6
        rows = []
        for _, r_ in nb.iterrows():
            if int(r_["ID"]) == tic or not np.isfinite(r_["Tmag"]):
                continue
            ratio = 10 ** (-0.4 * (r_["Tmag"] - star["tmag"]))
            need = depth / ratio          # if all of the neighbour's light were in the aperture
            if need <= 1.0:
                rows.append(dict(tic=int(r_["ID"]), sep_arcsec=float(r_["dstArcSec"]), tmag=float(r_["Tmag"]),
                                 eclipse_needed=float(need)))
        rows.sort(key=lambda x: x["sep_arcsec"])
        res["neighbours_able"] = rows
        print(f"  G  {len(rows)} TIC neighbours within 210 arcsec are bright enough to cause the signal "
              f"if all their light were in the aperture; within 42 arcsec (2 px):")
        for r_ in rows:
            if r_["sep_arcsec"] < 42:
                print(f"       TIC {r_['tic']}  {r_['sep_arcsec']:.1f} arcsec  Tmag {r_['tmag']:.2f}  "
                      f"needs eclipses of at least {100 * r_['eclipse_needed']:.1f} %")
    except Exception as e:  # noqa: BLE001
        print("  G  neighbour list failed:", repr(e)[:200])
    fj = rdir / "followup.json"
    if fj.exists():
        prev = json.loads(fj.read_text())
        if "split_prediction" in prev:
            res["split_prediction"] = prev["split_prediction"]
    fj.write_text(json.dumps(res, indent=1))
    print("wrote", fj)



def split_prediction(tic, label, split_sector):
    """H: fit period and epoch on the sectors up to split_sector only, then ask
    whether the later sectors dim at the predicted times. A chance alignment of
    noise in the early data does not keep its phase years later."""
    rdir = cfg.RESULTS / str(tic) / label
    rec = json.loads((rdir / "candidate.json").read_text())
    out = json.loads((cfg.PRODUCTS / str(tic) / "search.json").read_text())
    P0, t00, dur = rec["period"], rec["t0"], rec["duration_h"] / 24.0
    lc = lcio.load_stitched(tic, verbose=False)
    t, f, sec = flat_of(lc, out["masks"], dict(period=P0, t0=t00, duration_d=dur))
    early, late = sec <= split_sector, sec > split_sector
    span = t[early].max() - t[early].min()
    dP = 0.25 * dur * P0 / span                      # period step: quarter of a duration over the early span
    best = None
    for P in P0 + dP * np.arange(-60, 61):
        for ph in np.arange(-0.5, 0.5, 0.25 * dur / P0):
            r = box_depth(t[early], f[early], P, t00 + ph * P0, dur)
            if r and (best is None or r["snr"] > best[0]["snr"]):
                best = (r, P, t00 + ph * P0)
    r_e, P_e, t0_e = best
    # move the epoch to the middle of the early data, then predict forward
    n_mid = np.round((np.median(t[early]) - t0_e) / P_e)
    t0_mid = t0_e + n_mid * P_e
    sig_P = dP                                        # period uncertainty ~ one grid step
    n_late = (np.median(t[late]) - t0_mid) / P_e
    pred_unc = np.hypot(0.25 * dur, n_late * sig_P)
    at_pred = box_depth(t[late], f[late], P_e, t0_mid, dur)
    scan = []
    for ph in np.arange(-0.5, 0.5, 0.2 * dur / P_e):
        r = box_depth(t[late], f[late], P_e, t0_mid + ph * P_e, dur)
        if r:
            scan.append((ph * P_e, r["snr"], r["depth_ppm"]))
    scan = np.array(scan)
    k = int(np.argmax(scan[:, 1]))
    rank = float(np.mean(scan[:, 1] >= at_pred["snr"]))
    res = dict(split_after_sector=int(split_sector), early=dict(period=float(P_e), t0=float(t0_mid), **r_e),
               prediction_uncertainty_h=float(pred_unc * 24), late_at_prediction=at_pred,
               late_best_offset_h=float(scan[k, 0] * 24), late_best_snr=float(scan[k, 1]),
               late_best_depth_ppm=float(scan[k, 2]), frac_phases_as_deep_as_prediction=rank,
               full_fit_period=P0)
    print(f"  H  sectors <= {split_sector} only: P = {P_e:.5f} d (all data: {P0:.5f}), {r_e['depth_ppm']:.0f} +- "
          f"{r_e['err_ppm']:.0f} ppm ({r_e['snr']:.1f} sigma, {r_e['n_events']} events)")
    print(f"     later sectors at the predicted times (uncertainty ~{pred_unc * 24:.1f} h): {at_pred['depth_ppm']:.0f} +- "
          f"{at_pred['err_ppm']:.0f} ppm ({at_pred['snr']:.1f} sigma, {at_pred['n_events']} events)")
    print(f"     strongest dip in the later sectors over all phases: {scan[k, 2]:.0f} ppm ({scan[k, 1]:.1f} sigma) at "
          f"{scan[k, 0] * 24:+.1f} h from the prediction; {100 * rank:.1f} % of phases are as deep as the predicted one")
    fj = rdir / "followup.json"
    d = json.loads(fj.read_text()) if fj.exists() else {}
    d["split_prediction"] = res
    fj.write_text(json.dumps(d, indent=1))


if __name__ == "__main__":
    main()
