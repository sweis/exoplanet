#!/usr/bin/env python
"""Cross-match the signals of a target list against the RAVEN catalogue
(Lafarga et al. 2026; search of TESS-SPOC full-frame light curves, sectors
1-55, periods 0.5-16 d).

RAVEN tables (downloaded by hand from https://zenodo.org/records/19661443
into data/catalogs/raven/):
  nsfp09_table.csv  every detection that passed RAVEN's cut against
                    non-astrophysical false positives (probability > 0.9);
                    includes detections that were never vetted further
  vet_table.csv     vetted candidates
  val_table.csv     statistically validated planets

For each periodic signal of the list the script looks for a RAVEN row on the
same star whose period matches (also at x2, x1/2, x3, x1/3). It also lists
RAVEN detections on the target stars that are neither the known planet nor
in the signal table (signals this search did not find); rows at an integer
multiple or fraction (up to 10) of the known planet's period count as the
known planet.

  python scripts/04d_raven_crossmatch.py --targets targets_ffi3.csv
  python scripts/04d_raven_crossmatch.py --all      # every targets*.csv with a signal table

Writes results/raven_crossmatch<tag>.json.
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg  # noqa: E402

RAVEN = cfg.DATA / "catalogs" / "raven" if hasattr(cfg, "DATA") else cfg.ROOT / "data" / "catalogs" / "raven"
HARMONICS = (1, 2, 0.5, 3, 1 / 3)
TOL = 0.01


def load():
    ns = pd.read_csv(RAVEN / "nsfp09_table.csv", low_memory=False)
    key = lambda d: set(zip(d.ticid.astype("int64"), d.candidate.astype(int)))  # noqa: E731
    vet, val = key(pd.read_csv(RAVEN / "vet_table.csv", low_memory=False)), key(pd.read_csv(RAVEN / "val_table.csv", low_memory=False))
    ns["status"] = [("validated" if k in val else "vetted" if k in vet else "detection only")
                    for k in zip(ns.ticid.astype("int64"), ns.candidate.astype(int))]
    return ns


KNOWN_HARMONICS = tuple(float(n) for n in range(1, 11)) + tuple(1 / n for n in range(2, 11))


def near(p, q, harmonics=HARMONICS):
    return next((h for h in harmonics if abs(p / (q * h) - 1) < TOL), None)


def run(targets, ns):
    tag = cfg.list_tag(targets)
    sig = cfg.RESULTS / f"signals{tag}.csv"
    if not sig.exists():
        return
    T, S = pd.read_csv(targets), pd.read_csv(sig)
    S = S[S.kind == "periodic"]
    res = dict(targets=Path(targets).name, n_targets=len(T), n_targets_with_raven_row=int(T.tic.isin(ns.ticid).sum()),
               signals_in_raven=[], raven_not_in_signals=[])
    for _, q in ns[ns.ticid.isin(T.tic)].iterrows():
        row = dict(tic=int(q.ticid), raven_candidate=int(q.candidate), raven_period=float(q.bls_per), raven_t0_btjd=float(q.bls_t0),
                   raven_depth_ppm=float(q.bls_depth), raven_duration_h=float(q.bls_tdur), raven_prob_nsfp=float(q.prob_NSFP_mean),
                   raven_status=q.status)
        mine = [(r.label, r.period_d, r.snr, r.disposition, near(r.period_d, q.bls_per))
                for r in S[S.tic == q.ticid].itertuples() if near(r.period_d, q.bls_per)]
        # RAVEN also lists integer fractions of a known planet's period (1/4, 1/5, 1/9 occur)
        known = near(q.bls_per, float(T[T.tic == q.ticid].period_d.iloc[0]), KNOWN_HARMONICS)
        if mine:
            for lab, p, snr, disp, h in mine:
                res["signals_in_raven"].append(dict(row, label=lab, period=float(p), snr=float(snr), disposition=disp, period_ratio=h,
                                                    is_known_planet=bool(known)))
        elif not known:
            res["raven_not_in_signals"].append(row)
    print(f"{Path(targets).name}: {res['n_targets_with_raven_row']} of {len(T)} stars have a RAVEN detection")
    for r in res["signals_in_raven"]:
        print(f"  TIC {r['tic']} {r['label']} (S/N {r['snr']:.1f}, {r['disposition']}): RAVEN candidate {r['raven_candidate']}, "
              f"P = {r['raven_period']:.5f} d (x{r['period_ratio']:.3g}), {r['raven_depth_ppm']:.0f} ppm, {r['raven_status']}"
              + (" [harmonic of the known planet]" if r["is_known_planet"] else ""))
    for r in res["raven_not_in_signals"]:
        print(f"  not in my signal table: TIC {r['tic']} RAVEN candidate {r['raven_candidate']}, P = {r['raven_period']:.4f} d, "
              f"{r['raven_depth_ppm']:.0f} ppm, {r['raven_status']}")
    (cfg.RESULTS / f"raven_crossmatch{tag}.json").write_text(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", default=str(cfg.ROOT / "targets.csv"))
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if not (RAVEN / "nsfp09_table.csv").exists():
        sys.exit(f"RAVEN tables not found in {RAVEN}: download them from https://zenodo.org/records/19661443")
    ns = load()
    for t in (sorted(cfg.ROOT.glob("targets*.csv")) if a.all else [a.targets]):
        run(str(t), ns)


if __name__ == "__main__":
    main()
