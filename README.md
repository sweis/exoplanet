# TESS residual planet search

Search public TESS 2-min / 20-s SPOC light curves of stars with exactly one
known planet or TOI for (a) additional periodic transit signals after masking
the known planet and (b) single transit-like dips, then vet every signal.

**Nothing here submits or uploads anything.** All output is local files.
The findings are in [`REPORT.md`](REPORT.md).

## Layout

```
requirements.txt        pinned environment (Python 3.11)
targets.csv             target list (Phase 1 output)
pipeline/               library code
  config.py             paths and thresholds (SDE, S/N, mask padding, ...)
  catalogs.py           ExoFOP TOI/CTOI, NASA Exoplanet Archive, MAST queries (cached)
  lcio.py               download + stitch SPOC light curves and pixel files (cached)
  detrend.py            biweight detrending, upward clipping, binning
  search.py             TLS search (two period regimes), single-event matched filter
  inject.py             synthetic transits
  runner.py             per-target search driver
  vet.py                light-curve vetting tests
  pixel.py              difference-image localisation
  crossmatch.py         ExoFOP / VSX / TESS-EB / Gaia EB / TIC neighbours / SPOC TCEs
  selection.py          target-pool cuts shared by the two target-list builders
  fpp.py                TRICERATOPS wrapper
  vetting.py            runs all tests on one signal, writes results/<TIC>/<label>/
  plots.py, style.py    diagnostic plots
scripts/
  01_build_targets.py   Phase 1: build targets.csv
  01b_build_targets_ffi.py   proposal: hosts with little 2-min data but FFI light curves
                             (targets_ffi.csv; NOT searched yet, needs FFI support in lcio.py)
  02_validate.py        Phase 2: known-planet recovery + injection-recovery
  02b_validation_report.py   -> results/validation/VALIDATION.md
  02c_vetting_selftest.py    synthetic planet / EB signals through the vetting tests
  02d_pixel_selftest.py      pixel-level injections through the difference-image test
  03_run_search.py      Phase 3a: search every target
  04_vet.py             Phase 3b: vet every signal
  04b_spoc_tces.py      were the survivors already flagged by SPOC's own multi-sector search?
  05_report.py          Phase 3c: build REPORT.md (uses results/report_head.md, results/verdicts.json)
  06_followup_198206613.py   manual follow-up checks of the one credible signal
data/                   download cache and intermediate products (git-ignored)
results/                validation results, per-candidate plots + JSON, signals.csv
```

## Setup

```bash
uv venv --python 3.11 .venv
```

```bash
source .venv/bin/activate
```

```bash
uv pip install -r requirements.txt
```

(`python -m venv .venv` and `pip install -r requirements.txt` work too.)
`triceratops` pins `pytransit==2.2`, which is why numpy < 2 and scipy < 1.14
are pinned.

## Rerun on a new target list

A target list is a CSV with at least these columns:

| column | meaning |
|---|---|
| `tic` | TIC ID |
| `toi` | TOI number of the known planet (any number if none) |
| `period_d`, `epoch_btjd`, `duration_h`, `depth_ppm` | ephemeris of the known planet to mask (BTJD = BJD - 2457000) |

Either build one from the catalogs:

```bash
python scripts/01_build_targets.py -n 25 -o my_targets.csv
```

(`--refresh` re-downloads the catalogs; the selection cuts live in
`pipeline/config.py`), or write the CSV by hand. Then:

```bash
python -W ignore scripts/03_run_search.py --targets my_targets.csv
```

```bash
python -W ignore scripts/04_vet.py --targets my_targets.csv
```

```bash
python -W ignore scripts/04b_spoc_tces.py
```

```bash
python scripts/05_report.py --targets my_targets.csv
```

`05_report.py` builds the tables from the vetting records. The prose at the
top of the report is `results/report_head.md` and the per-signal verdicts are
`results/verdicts.json` (keys `"<TIC>/<signal label>"`); both are written by
hand after looking at the plots, so replace them for a new target list
(signals without a verdict get the automatic outcome).

Each step is resumable: finished targets / candidates are skipped unless
`--force` is given, and `--tics 123 456` restricts a step to some targets.
All downloads are cached under `data/` (light curves ~2 MB per sector, pixel
files ~45 MB per sector and only for signals that survive the light-curve
tests). Downloads are sequential with a pause between files.

Cost: one TLS pass over a 5-7 year baseline takes 2-7 minutes on 4 cores
(longest for M dwarfs), and a target gets up to three passes, so allow
~10-25 minutes per target for the search.

To re-validate after changing the pipeline:

```bash
python -W ignore scripts/02_validate.py all
```

```bash
python -W ignore scripts/02c_vetting_selftest.py
```

```bash
python -W ignore scripts/02d_pixel_selftest.py
```

```bash
python scripts/02b_validation_report.py
```

## What the pipeline does

1. **Light curves**: all SPOC PDCSAP sectors (120-s, plus 200-s where that is
   all there is... see `lcio.py`), default quality mask, per-sector
   normalisation, stitched.
2. **Detrending**: wotan biweight, window 1.5 d (3 x the longest duration
   searched, 12 h), applied per continuous segment; 0.25 d cut at real gaps;
   the known planet's transits (1.5 x duration) are masked and interpolated
   over; upward-only 4-sigma clipping; 10-min bins for the search.
3. **Periodic search**: TLS from 0.5 d to half the baseline. In each pass the
   best peak is taken separately below and above the period at which a signal
   has ~8 transits in the data (`search.split_period`), because few-transit
   chance alignments at long periods otherwise out-rank real many-transit
   signals. Every peak with SDE > 9 is masked and the search repeated, up to
   three passes.
4. **Single events**: box matched filter, durations 1-12 h, noise from the
   scatter of the filter output in the same sector.
5. **Vetting** (`vetting.py`): known-planet alias (period *and* epoch),
   transit-by-transit depth significance, odd/even depth, secondary at phase
   0.5, transit shape and stellar density vs TIC, per-sector and per-transit
   consistency, momentum dumps / gap edges / spacecraft periods, SPOC
   centroid moments, ExoFOP + variable-star catalogs, the same search on the
   inverted light curve as a false-alarm control, difference-image
   localisation from pixel files, TRICERATOPS. When one signal is vetted,
   cadences of signals found in *earlier* passes are removed; signals found
   in the same or a later pass are removed only outside the signal's own
   transit windows, so a weaker peak that shares an event cannot delete it.

## Known limitations

- **TRICERATOPS runs without background-star scenarios** unless a TRILEGAL
  file is supplied: the TRILEGAL web service was unreachable from the
  environment this was developed in. The FPP it reports is then a *lower
  bound*. To fix: download a TRILEGAL simulation for the target's position
  and save it as `data/triceratops/<TIC>/<TIC>_TRILEGAL.csv`; `fpp.py` uses
  it if present.
- CDS VizieR was down during development; the Harvard mirror is tried first.
- Above the split period the search is only sensitive to signals stronger
  than the strongest chance alignment of noise features on that target.
- The difference-image test cannot localise most signals shallower than a few
  hundred ppm, and does not always separate sources one pixel (21 arcsec)
  apart; see `results/validation/VALIDATION.md`.
- The inverted-light-curve control compares against the single strongest
  brightening peak per period regime, whatever its number of events.
- The difference-image test is confounded by bright variable neighbours
  inside the pixel stamp (see the TIC 198206613 follow-up, where a red giant
  93 arcsec away dominates few-event difference images).
- Only SPOC 2-min / 20-s light curves are read. FFI light curves (TESS-SPOC,
  QLP) are not supported yet.
