"""Per-target search driver: download -> detrend -> mask known -> TLS x3 -> singles."""
from __future__ import annotations

import json
import time as _time

import numpy as np

from . import config as cfg, detrend as dt, lcio, search


def refine_known(lc: dict, known: dict, star: dict, verbose=True) -> dict:
    """Re-fit the known planet's ephemeris on our own data.

    Catalog ephemerides can drift by hours over a 5-7 yr baseline; a stale
    mask leaves transit wings in the residuals, which then show up as a
    'new' signal at the known period. A narrow TLS (+-0.3 % in period) on the
    unmasked, detrended light curve gives a self-consistent P, T0, duration.
    The refined values are only adopted if the narrow search is significant
    and agrees in phase with the catalog at the catalog epoch.
    """
    out = dict(known, refined=False)
    P = known["period"]
    wide = [dict(period=P, t0=known["t0"], duration_d=known["duration_d"])]
    # detrend with a generous (3x) mask so the trend does not eat the transit
    t, sec = lc["time"], lc["sector"]
    m = dt.transit_mask(t, P, known["t0"], known["duration_d"], 3.0)
    flat, _ = dt.detrend(t, lc["flux"], sec, mask=m)
    keep = dt.clip_upward(t, flat, sec)
    cad_min = {s_: c * 1440.0 for s_, c in dt.sector_cadence(lc).items()}
    tb, fb, eb, sb = dt.bin_lc(t[keep], flat[keep], sec[keep], cadence_min=cad_min)
    cb = dt.binned_cadence(sb, lc)
    try:
        res = search.run_tls(tb, fb, eb, star, period_min=P * 0.997, period_max=P * 1.003)
        s = search.summarize(res)
    except Exception as e:  # noqa: BLE001
        out["refine_note"] = f"narrow TLS failed: {e!r}"
        return out
    out["refine_sde"], out["refine_snr"] = s["sde"], s["snr"]
    if not s["period"]:
        return out
    # phase agreement at the mid-time of the data
    tmid = 0.5 * (t[0] + t[-1])
    n_cat = np.round((tmid - known["t0"]) / P)
    n_new = np.round((tmid - s["t0"]) / s["period"])
    dt_mid = (s["t0"] + n_new * s["period"]) - (known["t0"] + n_cat * P)
    out["refine_offset_mid_h"] = float(dt_mid * 24)
    ok = (s["snr"] is not None and s["snr"] > 7 and abs(dt_mid) < 2.0 * max(known["duration_d"], 0.05)
          and search.n_good_transits(s, t=tb, cb=cb) >= 2)
    if ok:
        out.update(period=s["period"], t0=s["t0"],
                   duration_d=max(known["duration_d"], s["duration_d"]),
                   depth_ppm_fit=s["depth_ppm"], refined=True,
                   catalog=dict(period=P, t0=known["t0"], duration_d=known["duration_d"]))
        # ephemeris drift of the catalog over the data span
        d0 = ((known["t0"] - s["t0"]) / s["period"] + 0.5) % 1 - 0.5
        out["catalog_drift_start_h"] = float(
            24 * ((((t[0] - known["t0"]) % P) - ((t[0] - s["t0"]) % s["period"]) + P / 2) % P - P / 2))
        out["catalog_drift_end_h"] = float(
            24 * ((((t[-1] - known["t0"]) % P) - ((t[-1] - s["t0"]) % s["period"]) + P / 2) % P - P / 2))
    if verbose:
        print(f"    known planet: catalog P={P:.6f} -> narrow TLS P={s['period']:.6f} "
              f"SNR={s['snr']:.1f} mid-span offset {dt_mid * 24:+.2f} h  adopted={ok}", flush=True)
    return out


def known_masks(known_ref: dict) -> list[dict]:
    """Ephemerides to mask: the refined one and, if different, the catalog one."""
    ks = [dict(period=known_ref["period"], t0=known_ref["t0"], duration_d=known_ref["duration_d"])]
    if known_ref.get("refined"):
        c = known_ref["catalog"]
        ks.append(dict(period=c["period"], t0=c["t0"],
                       duration_d=max(c["duration_d"], known_ref["duration_d"])))
    return ks


def single_search_mask(tb, signals):
    """Binned cadences the single-event search may use: everything except the
    transits of periodic detections with >= MIN_TRANSITS events on data. One-
    and two-event periodic peaks are NOT masked: they cannot be periodic
    candidates, so their dips must be found and vetted as single events."""
    k = np.ones(len(tb), bool)
    for s in signals:
        if s.get("detected") and s["n_good_transits"] >= cfg.MIN_TRANSITS:
            k &= ~search.mask_signal(tb, s)
    return k


def process_target(tic: int, row, force=False, verbose=True) -> dict:
    """Run the full search for one target; cached in data/products/<tic>/search.json."""
    pdir = cfg.PRODUCTS / str(tic)
    pdir.mkdir(parents=True, exist_ok=True)
    out_path = pdir / "search.json"
    if out_path.exists() and not force:
        return json.loads(out_path.read_text())
    t_start = _time.time()
    source = str(getattr(row, "lc_source", "") or "")
    if source in lcio.SOURCES:              # target lists may name the light-curve source per star
        lcio.set_source(tic, source)
    lc = lcio.load_stitched(tic, verbose=verbose)
    star = search.stellar(tic)
    known = dict(period=float(row.period_d), t0=float(row.epoch_btjd),
                 duration_d=float(row.duration_h) / 24.0, depth_ppm=float(row.depth_ppm),
                 toi=float(row.toi))
    kref = refine_known(lc, known, star, verbose)
    masks = known_masks(kref)
    p = dt.prepare(lc, masks, pad=cfg.KNOWN_MASK_PAD)
    signals, removed = search.iterative_search(
        p["tb"], p["fb"], p["eb"], star, save_prefix=str(pdir / "periodogram"), verbose=verbose, cb=p["cb"],
        extra_passes=cfg.FFI_EXTRA_PASSES if lcio.lc_source(tic) == "TESS-SPOC" else 0)
    for s in signals:
        s["known_alias"] = search.known_alias(s["period"], kref["period"])
    k = single_search_mask(p["tb"], signals)
    singles = search.single_event_search(p["tb"][k], p["fb"][k], p["sb"][k], cb=p["cb"][k])
    # flattened, known-masked, binned light curve: reused by plots and by the
    # common-mode check of single events on other targets
    np.savez_compressed(pdir / "flat_binned.npz", tb=p["tb"], fb=p["fb"].astype(np.float32),
                        sb=p["sb"], removed=removed, cb=p["cb"].astype(np.float32))
    out = dict(
        tic=int(tic), toi=float(row.toi), star=star, known=kref, masks=masks,
        lc_source=lcio.lc_source(tic),
        cadence_min_by_sector={int(s_): round(c * 1440.0, 2) for s_, c in dt.sector_cadence(lc).items()},
        n_sectors=int(len(lc["sectors"])), sectors=[int(x) for x in lc["sectors"]],
        span_d=float(lc["time"][-1] - lc["time"][0]),
        n_cadences=int(len(lc["time"])), n_binned=int(len(p["tb"])),
        frac_masked_known=float(p["in_known"].mean()),
        sigma_2min_ppm=float(dt.robust_sigma(p["flat"][p["keep"]]) * 1e6),
        sigma_10min_ppm=float(dt.robust_sigma(p["fb"]) * 1e6),
        signals=signals, singles=singles,
        runtime_s=round(_time.time() - t_start, 1),
    )
    out_path.write_text(json.dumps(out, indent=1))
    return out
