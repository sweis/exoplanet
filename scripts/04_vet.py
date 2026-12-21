#!/usr/bin/env python
"""Phase 3b: vet every signal found by scripts/03_run_search.py.

Periodic signals above threshold (TLS SDE > 9, S/N > 7, >= 3 transits) and
single dips with matched-filter S/N >= 7 get the full set of tests and a
directory results/<TIC>/<label>/ with plots and candidate.json. Periodic
peaks with SDE > 9 that miss the S/N or transit-count cut are listed but not
vetted. Writes results/signals.csv and results/vetting_summary.json.

  python scripts/04_vet.py                 # all targets with a finished search
  python scripts/04_vet.py --tics 123 456  # some targets
  python scripts/04_vet.py --no-deep       # light-curve tests only (no pixel files, no TRICERATOPS)
  python scripts/04_vet.py --targets targets_ffi3.csv --tics 172463434 --also 172463434/periodic_it1_short_P5.195d
      # also vet a periodic peak below the S/N cut (e.g. one that another survey lists); it stays
      # marked as below threshold, and later runs keep it because its candidate.json exists
"""
import argparse
import json
import sys
import time
import traceback
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import config as cfg, lcio, vetting  # noqa: E402

SINGLE_SNR_MIN = 7.0
MAX_SINGLES_PER_TARGET = 10         # deepest-S/N dips vetted per target; the rest are listed only


def flat(rec, kind, extra=None):
    """One row of the summary table from a candidate record."""
    t = rec["tests"]
    row = dict(tic=rec["tic"], toi_known=rec.get("toi_known"), label=rec["label"], kind=kind,
               period_d=rec.get("period"), t0_btjd=rec.get("t0"), duration_h=rec.get("duration_h"),
               depth_ppm=rec.get("depth_ppm"), depth_err_ppm=rec.get("depth_err_ppm"),
               rp_rearth=rec.get("rp_rearth"), sde=rec.get("sde"), snr=rec.get("snr_tls", rec.get("snr")),
               n_transits=rec.get("n_transits"), disposition=rec["disposition"],
               reasons=";".join(rec.get("disposition_reasons", [])))
    for k, v in t.items():
        row[f"test_{k}"] = v.get("status")
    if "triceratops" in t and t["triceratops"].get("fpp") is not None:
        row["fpp"], row["nfpp"] = t["triceratops"]["fpp"], t["triceratops"].get("nfpp")
    row.update(extra or {})
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", default=str(cfg.ROOT / "targets.csv"))
    ap.add_argument("--tics", type=int, nargs="*")
    ap.add_argument("--no-deep", action="store_true")
    ap.add_argument("--force", action="store_true", help="redo candidates that already have a candidate.json")
    ap.add_argument("--also", nargs="*", default=[], metavar="TIC/LABEL",
                    help="periodic peaks below the candidate threshold to vet anyway")
    a = ap.parse_args()
    T = pd.read_csv(a.targets).set_index("tic")
    tag = cfg.list_tag(a.targets)                 # each target list has its own signal table
    sig_csv = cfg.RESULTS / f"signals{tag}.csv"
    rows = []
    for i, tic in enumerate(a.tics or list(T.index), 1):
        sp = cfg.PRODUCTS / str(tic) / "search.json"
        if not sp.exists():
            print(f"[{i}] TIC {tic}: no search.json (run scripts/03_run_search.py first)", flush=True)
            continue
        out = json.loads(sp.read_text())
        row = T.loc[tic]
        lc = None
        todo = []
        for s in out["signals"]:
            if not s.get("detected"):
                continue
            label = f"periodic_it{s['iteration']}_{s.get('regime', 'all')}_P{s['period']:.3f}d"
            requested = (f"{tic}/{label}" in a.also
                         or (cfg.RESULTS / str(tic) / label / "candidate.json").exists())
            if s.get("above_threshold") or requested:
                todo.append(("periodic", s, label))
            else:
                rows.append(dict(tic=int(tic), toi_known=out["toi"], label=label, kind="periodic", period_d=s["period"],
                                 t0_btjd=s["t0"], duration_h=s["duration_d"] * 24, depth_ppm=s["depth_ppm"],
                                 sde=s["sde"], snr=s["snr"], n_transits=s["n_good_transits"],
                                 disposition="below candidate threshold",
                                 reasons=f"SDE>9 but S/N={s['snr']:.1f}, {s['n_good_transits']} transits with data"))
        dips = sorted([e for e in out["singles"] if e["sign"] < 0 and e["snr"] >= SINGLE_SNR_MIN],
                      key=lambda e: -e["snr"])
        for e in dips[:MAX_SINGLES_PER_TARGET]:
            todo.append(("single", e, f"single_s{int(e['sector']):03d}_t{e['t_mid']:.2f}"))
        for e in dips[MAX_SINGLES_PER_TARGET:]:
            rows.append(dict(tic=int(tic), toi_known=out["toi"], label=f"single_s{int(e['sector']):03d}_t{e['t_mid']:.2f}",
                             kind="single", t0_btjd=e["t_mid"], duration_h=e["duration_h"],
                             depth_ppm=e.get("depth_ppm"), snr=e["snr"], n_transits=1,
                             disposition="not vetted", reasons=f"more than {MAX_SINGLES_PER_TARGET} dips on this target"))
        print(f"[{i}] TIC {tic} (TOI {out['toi']}): {sum(k == 'periodic' for k, _, _ in todo)} periodic, "
              f"{sum(k == 'single' for k, _, _ in todo)} single to vet", flush=True)
        for kind, s, label in todo:
            cj = cfg.RESULTS / str(tic) / label / "candidate.json"
            t0 = time.time()
            try:
                if cj.exists() and not a.force:
                    rec = json.loads(cj.read_text())
                else:
                    if lc is None:
                        lc = lcio.load_stitched(int(tic), verbose=False)
                    f = vetting.vet_periodic if kind == "periodic" else vetting.vet_single
                    rec = f(int(tic), row, out, s, label, lc=lc, deep=not a.no_deep)
                extra = None
                if kind == "periodic" and not s.get("above_threshold"):
                    # vetted on request: keep the fact that the search itself would not have called it a candidate
                    extra = dict(reasons=";".join([f"below candidate threshold (S/N={s['snr']:.1f}), vetted on request"]
                                                  + rec.get("disposition_reasons", [])))
                rows.append(flat(rec, kind, extra))
                print(f"    {label}: {rec['disposition']} {rec.get('disposition_reasons', [])} "
                      f"[{time.time() - t0:.0f}s]", flush=True)
            except Exception:  # noqa: BLE001
                print(f"    {label}: VETTING FAILED\n{traceback.format_exc()}", flush=True)
                rows.append(dict(tic=int(tic), toi_known=out["toi"], label=label, kind=kind,
                                 disposition="vetting crashed", reasons=traceback.format_exc(limit=1)[-200:]))
    df = pd.DataFrame(rows)
    cfg.RESULTS.mkdir(exist_ok=True)
    if a.tics and sig_csv.exists():      # partial run: merge into the existing table
        old = pd.read_csv(sig_csv)
        df = pd.concat([old[~old.tic.isin(a.tics)], df], ignore_index=True)
    df.to_csv(sig_csv, index=False)
    (cfg.RESULTS / f"vetting_summary{tag}.json").write_text(df.to_json(orient="records", indent=1))
    if len(df):
        print(df.groupby(["kind", "disposition"]).size().to_string())


if __name__ == "__main__":
    main()
