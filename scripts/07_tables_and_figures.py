#!/usr/bin/env python
"""Final tables and figures.

    python scripts/07_tables_and_figures.py
    python scripts/07_tables_and_figures.py --no-figures

Writes (columns are described in results/README.md)
    results/tce_table.csv           every threshold-crossing event with the result of each test
    results/candidates.csv          parameters of the candidates, with ExoFOP parameter names and units
    results/candidates.png          folded transits of the candidates
    results/<TIC>/parameters.json   fitted and derived parameters with asymmetric uncertainties
    results/<TIC>/vetting.json      test results, detections by other pipelines, independent data
    results/<TIC>/lightcurve.png, vetting.png
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, crossmatch as xm, cutouts, lightcurves, plots, vetting  # noqa: E402
from pipeline.detrend import WINDOW_D  # noqa: E402
from pipeline.utils import read_json, write_json  # noqa: E402

TESTS = ("period_alias", "transit_snr", "odd_even", "secondary", "shape", "sector_consistency", "systematics", "centroid",
         "ephemeris_match", "inversion", "difference_image", "triceratops",                 # periodic signals
         "coverage", "sap", "background", "coincident_events", "sector_noise", "duration", "periodic_overlap")   # single transits
UNITS = dict(t0_btjd="BJD_TDB - 2457000", period_d="d", t14_h="h", t23_h="h", depth_ppm="ppm", inc_deg="deg", rho_star_solar="solar",
             rp_rearth="Earth radii", a_au="au", insol_earth="Earth", teq_k="K")
# ExoFOP parameter: (name in the fit, decimals)
EXOFOP = dict(period=("period_d", 6), epoch=("t0_btjd", 5), depth=("depth_ppm", 0), duration=("t14_h", 2), inc=("inc_deg", 2),
              imp=("b", 2), r_planet=("rp_rs", 4), ar_star=("a_rs", 1), radius=("rp_rearth", 2), temp=("teq_k", 0),
              insol=("insol_earth", 2), sma=("a_au", 4))


def tce_table(targets) -> pd.DataFrame:
    manual = {(int(r.tic), r.tce): r for r in vetting.dispositions().itertuples()}
    rows, unreviewed = [], []
    for tic in targets["tic"]:
        tces = [(str(t["tce"]), t) for t in vetting.list_tces(int(tic), read_json(cfg.PRODUCTS / str(tic) / "search.json"))]
        tces += [(tce, {}) for (x, tce) in manual if x == tic and "+" in tce]
        for tce, t in tces:
            path = vetting.report_path(tic, vetting.tce_name(tce))
            if not path.exists():
                e = t["signal"]
                rows.append(dict(tic=tic, tce=tce, kind=t["kind"], t0_btjd=round(e["t_mid"], 4), duration_h=e["duration_h"],
                                 depth_ppm=round(e["depth_ppm"]), snr=round(e["snr"], 1), n_transits=1,
                                 comment=f"not vetted: more than {cfg.MAX_SINGLES} single events in this star"))
                continue
            r = read_json(path)
            fpp = r["tests"].get("triceratops", {})
            failed = [k for k, v in r["tests"].items() if v["status"] == "fail"]
            m = manual.get((int(tic), tce))
            if m is None and r["disposition"] == "PC":
                unreviewed.append(f"TIC {tic} TCE {tce}")
            comment = m.comment if m is not None and isinstance(m.comment, str) else "failed: " + ", ".join(failed) if failed else ""
            rows.append(dict(
                tic=tic, tce=tce, kind=r["kind"], period_d=_round(r["period"], 5), t0_btjd=round(r["t0"], 4),
                duration_h=round(r["duration_h"], 2), depth_ppm=_round(r["depth_ppm"], 0), depth_unc_ppm=_round(r["depth_err_ppm"], 0),
                n_transits=r["n_transits"], sde=_round(r["sde"], 1), snr=_round(r["snr"], 1),
                disposition=m.disposition if m is not None else r["disposition"], flags=" ".join(r["flags"]), comment=comment,
                fpp=_sig(fpp.get("fpp")), nfpp=_sig(fpp.get("nfpp")), **{k: v["status"] for k, v in r["tests"].items()}))
    if unreviewed:
        print("passed all automated tests, but not listed in dispositions.csv: " + "; ".join(unreviewed))
    cols = ["tic", "toi", "sample", "tce", "kind", "period_d", "t0_btjd", "duration_h", "depth_ppm", "depth_unc_ppm", "n_transits", "sde",
            "snr", "disposition", "flags", "fpp", "nfpp", *TESTS, "comment"]
    if not rows:
        return pd.DataFrame(columns=cols)
    t = pd.DataFrame(rows).merge(targets.reindex(columns=["tic", "toi", "sample"]), on="tic")
    return t.reindex(columns=cols).sort_values(["tic", "tce"], kind="stable")


def _round(x, n):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


def _sig(x, n=2):
    return None if x is None else float(f"{x:.{n}g}")


def external_detections(tic, period) -> dict:
    """Detections of the same signal by SPOC, TESS-SPOC and RAVEN."""
    spoc, raven = xm.match_spoc(tic, period), xm.match_raven(tic, period)
    text = []
    best = max(spoc.get("matches", []), key=lambda m: m["mes"] or 0, default=None)
    if best:
        text.append(f"{best['pipeline']} {best['sectors']} TCE {best['tce']} (MES {best['mes']:.1f})")
    text += [f"RAVEN candidate {m['candidate']} ({m['status']})" for m in raven.get("matches", [])]
    return dict(spoc=spoc, raven=raven, summary="; ".join(text))


def candidate(rec, figures) -> tuple[dict, dict | None]:
    """Write the files of one candidate. Returns its row of candidates.csv and the input of plots.folded_transits."""
    tic, res = rec["tic"], cfg.RESULTS / str(rec["tic"])
    fit = read_json(cfg.PRODUCTS / str(tic) / f"fit_{rec['id']}.json")
    ind = read_json(cfg.PRODUCTS / str(tic) / f"independent_{rec['id']}.json")
    out = read_json(cfg.PRODUCTS / str(tic) / "search.json")
    ext = external_detections(tic, rec["period"])
    write_json(res / "parameters.json", dict(
        tic=tic, toi_of_known_planet=rec["toi"], disposition=rec["disposition"],
        parameters={k: dict(v, unit=UNITS.get(k, "")) for k, v in fit["parameters"].items()},
        star=fit["star"], sectors=fit["sectors"], cutout_sectors=fit["cutout_sectors"], n_transits=fit["n_transits"],
        red_noise_factor=fit["red_noise_factor"]))
    write_json(res / "vetting.json", dict(
        tic=tic, disposition=rec["disposition"], comment=rec["comment"] if isinstance(rec["comment"], str) else "",
        period_d=rec["period"], t0_btjd=rec["t0"], duration_h=rec["duration_h"], sde=rec["sde"], snr=rec["snr"],
        flags=rec["flags"], tests=rec["tests"], transits=rec["transits"], detections_by_other_pipelines=ext, independent_data=ind))
    p, fpp = fit["parameters"], rec["tests"]["triceratops"]
    row = dict(tic=tic, toi_of_known_planet=f"{rec['toi']:.2f}", disp=rec["disposition"])
    for name, (key, n) in EXOFOP.items():
        unc = "_err" if name in ("r_planet", "ar_star") else "_unc"
        row[name] = round(p[key]["value"] + (2457000 if name == "epoch" else 0), n)
        row[name + unc] = round(0.5 * (p[key]["err_plus"] + p[key]["err_minus"]), n)
    star = fit["star"]
    searched, other = ind["depths"][0], ind["not_searched"] or {}
    row.update(
        st_tmag=star["tmag"], st_teff=star["teff"], st_rad=round(star["R"], 2), st_mass=round(star["M"], 2), n_transits=fit["n_transits"],
        sectors=" ".join(map(str, fit["sectors"])), sde=_round(rec["sde"], 1), snr_tls=_round(rec["snr"], 1), snr=round(searched["snr"], 1),
        fpp=_sig(fpp["fpp"]), fpp_unc=_sig(fpp["fpp_std"], 1), nfpp=_sig(fpp["nfpp"]), nfpp_unc=_sig(fpp["nfpp_std"], 1),
        depth_new_data=_round(other.get("depth_ppm"), 0), depth_new_data_unc=_round(other.get("err_ppm"), 0),
        sectors_new_data=" ".join(map(str, other.get("sectors", []))), other_detections=ext["summary"],
        notes=rec["comment"] if isinstance(rec["comment"], str) else "")
    folded = None
    if figures:
        lc = lightcurves.load_stitched(tic, verbose=False)
        if fit["cutout_sectors"]:
            lc = cutouts.append(lc, cutouts.load(tic, fit["cutout_sectors"], star["ra"], star["dec"]))
        cand = dict(period=p["period_d"]["value"], t0=p["t0_btjd"]["value"], duration_d=p["t14_h"]["value"] / 24)
        v = vetting.signal_lightcurve(lc, out, rec, cand)
        name = f"TIC {tic}, P = {cand['period']:.4f} d (host of TOI-{rec['toi']:.2f})"
        with np.load(cfg.PRODUCTS / str(tic) / f"fit_{rec['id']}.npz") as z:
            model = dict(best=z["best"], half_range=float(z["half_range"]))
        grid = cfg.PRODUCTS / str(tic) / f"periodogram_tls{rec['iteration']}.npz"
        plots.light_curve(res / "lightcurve.png", name, lc, v, cand, rec["known"], WINDOW_D)
        aliases = res / "period_aliases.csv"
        plots.vetting_summary(res / "vetting.png", name, v, rec, cand, model, ind["depths"], grid if grid.exists() else None,
                              aliases if aliases.exists() else None, vetting.report_path(tic, rec["id"]).with_suffix(".npz"))
        folded = dict(name=f"TIC {tic}, P = {cand['period']:.2f} d", v={k: v[k] for k in ("t", "f", "sigma")}, cand=cand, fit=model,
                      depth_ppm=rec["depth_ppm"])
    return row, folded


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--targets", type=Path, default=cfg.TARGETS)
    ap.add_argument("--no-figures", action="store_true")
    a = ap.parse_args()
    t = tce_table(pd.read_csv(a.targets))
    t.to_csv(cfg.RESULTS / "tce_table.csv", index=False)
    print(f"{len(t)} TCEs:", t.groupby(["kind", "disposition"], dropna=False).size().to_dict())
    results = [candidate(r, not a.no_figures) for r in vetting.candidates()]
    if not results:
        sys.exit("no candidates: add signals to dispositions.csv as PC or APC and run 05_fit.py and 06_independent_data.py")
    rows = pd.DataFrame([row for row, _ in results])
    rows.to_csv(cfg.RESULTS / "candidates.csv", index=False)
    if not a.no_figures:
        plots.folded_transits(cfg.RESULTS / "candidates.png", [folded for _, folded in results])
    print(rows[["tic", "disp", "period", "epoch", "depth", "duration", "radius", "fpp", "nfpp"]].to_string(index=False))
