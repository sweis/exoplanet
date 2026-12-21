# Amateur Exoplanet Search

This repo used Claude to conduct an amateur exoplanet search.

## Findings so far (21 December 2026)

The search looked at 125 stars that are already known to have one planet or
planet candidate, using public data from NASA's TESS space telescope, and
asked whether a second planet shows up as an extra, regular dimming of the
star.

**No new planet has been confirmed.** The search flagged 365 dips. Almost
all are noise, the star's own variability or instrument artefacts. Nine
signals are left. For someone who knows the field, the one-page
[`SUMMARY.md`](SUMMARY.md) has them in standard terms (period, epoch,
depth, duration, false-positive probability).

**Four signals that look like possible new planets and are in no public
list that was checked.** All are seen by TESS only.

- **TIC 269130683 (TOI-7263): something about the size of Jupiter crossing
  the star every 81.46 days.** This is the clearest signal. It was first
  seen as two dips almost three years apart with an unknown period. Looking
  at TESS images from later years that have no ready-made brightness
  record showed a third dip exactly when an 81.46-day period predicted one,
  the tail end of a fourth, and nothing at the times other periods
  predicted. So the period is settled. What the object is, is not: the
  statistical tool gives it about even odds of being a planet or a small
  companion star grazing the larger one. A few spectra of the star would
  tell. The star's known candidate planet orbits every 49.2 days, so this
  may be a pair of giant planets.

  ![TIC 269130683 transits](results/269130683/duo_t1728.14_t2787.16/period.png)

- TIC 459189798 (TOI-5777): dims every 2.92 days. About 1.8 times the size
  of Earth if it is a planet. The dip is deeper in the latest data than
  before, which a planet should not do.
- TIC 141524447 (TOI-7526): dims every 9.16 days. About 2.3 times Earth.
  Faint signal.
- TIC 229155120 (TOI-7874): dims every 7.73 days. About 3.1 times Earth.
  The faintest of the four.

**Three real signals that others had already seen, but that are not on the
official candidate lists.**

- TIC 198206613 (TOI-1741): dims every 198 days, about 1.6 times Earth. The
  TESS team's software flagged it but it was never listed as a candidate.
- TIC 468350765 (TOI-7155) every 9.13 days and TIC 172463434 (TOI-7570)
  every 5.20 days, both a little over twice the size of Earth. Both are in
  a catalogue published by another survey (RAVEN). Finding them
  independently is a useful check that the method works, not a discovery.

**Two weaker signals that could not be settled.**

- TIC 395745531 (TOI-7844): a dip every 25.7 days that is probably real,
  but may come from a fainter star next to the target.
- TIC 260004324 (TOI-704): a very shallow dip every 2.47 days that fades in
  the later data. Too weak to call.

**By-products:** four known planet candidates (TOI-5122.01, TOI-3128.01,
TOI-7733.01, TOI-7050.01) show signs of being double stars or stellar
variability rather than planets.

**The latest batch of 25 stars added nothing to this list.** Two signals
passed the automatic tests and both failed the checks by hand: one is no
stronger than the noise at neighbouring periods, the other appears in only
one of three ways of measuring the same images. The strongest peaks came
from two stars that pulsate every one to two hours.

How far to trust this: most signals like these turn out not to be planets.
None of them has been confirmed or statistically validated, and the
false-positive estimates in the reports are optimistic because one of the
tools they need was unreachable. Telling a planet from a faint neighbouring
star takes other telescopes. No expert has checked this work. Nothing has
been submitted to any catalogue; the usual one (ExoFOP) accepts only
candidates published in a peer-reviewed paper.

Details: [`SUMMARY.md`](SUMMARY.md) (one page for reviewers), then
[`REPORT.md`](REPORT.md), [`REPORT_FFI.md`](REPORT_FFI.md),
[`REPORT_FFI2.md`](REPORT_FFI2.md), [`REPORT_FFI3.md`](REPORT_FFI3.md),
[`REPORT_FFI4.md`](REPORT_FFI4.md).

## About the code

Search public TESS light curves of stars with exactly one known planet or TOI
for (a) additional periodic transit signals after masking the known planet and
(b) single transit-like dips, then vet every signal. Two kinds of light curve
are supported: SPOC 2-min and TESS-SPOC full-frame-image (FFI) light curves.

**No script here submits or uploads anything** to ExoFOP or any other service.
All output is local files.
The findings are in [`REPORT.md`](REPORT.md) (25 heavily observed stars, 2-min
data), [`REPORT_FFI.md`](REPORT_FFI.md) (25 less-searched stars, FFI data),
[`REPORT_FFI2.md`](REPORT_FFI2.md) (25 more FFI stars; it also lists what ExoFOP
requires for a CTOI submission) and [`REPORT_FFI3.md`](REPORT_FFI3.md) (25 FFI
stars with no 2-min data; no new candidate, two signals already in the RAVEN
catalogue) and [`REPORT_FFI4.md`](REPORT_FFI4.md) (25 FFI stars with one 2-min
sector; no candidate).

## Layout

```
requirements.txt        pinned environment (Python 3.11)
targets.csv             target list (Phase 1 output): 2-min data
targets_ffi.csv         second target list: little 2-min data, FFI light curves
targets_ffi2.csv        third target list: the rest of that pool plus 9 stars with no 2-min data
targets_ffi3.csv        fourth target list: 25 more stars with no 2-min data, 3 to 5 FFI sectors
targets_ffi4.csv        fifth target list: 25 stars with one 2-min sector, 3 to 9 FFI sectors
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
  01b_build_targets_ffi.py   hosts with little 2-min data but FFI light curves (targets_ffi.csv);
                             --exclude <lists> --min-200s 0 -o targets_ffi2.csv builds a further batch
  02_validate.py        Phase 2: known-planet recovery + injection-recovery
  02b_validation_report.py   -> results/validation/VALIDATION.md
  02c_vetting_selftest.py    synthetic planet / EB signals through the vetting tests
  02d_pixel_selftest.py      pixel-level injections through the difference-image test
  02e_validate_ffi.py        FFI mode: same-star test, known-planet recovery, injections
                             -> results/validation/VALIDATION_FFI.md
  03_run_search.py      Phase 3a: search every target
  03b_refresh_singles.py     redo the single-dip search of finished targets (no TLS rerun)
  04_vet.py             Phase 3b: vet every signal (--also TIC/label vets a peak below the S/N cut)
  04b_spoc_tces.py      were the survivors already flagged by SPOC's own multi-sector search?
  04c_retry_fpp.py      redo only the TRICERATOPS step where MAST requests failed, then rerun 04_vet.py
  04d_raven_crossmatch.py    are the signals in the RAVEN catalogue (Lafarga et al. 2026)? Needs its
                             tables in data/catalogs/raven/ (https://zenodo.org/records/19661443)
  05_report.py          Phase 3c: build the report (uses results/report_head*.md, results/verdicts.json)
  06_followup_198206613.py   manual follow-up checks of the 198.31 d signal (2-min list)
  07_followup_ffi.py         manual follow-up of a full-frame signal: other reductions (SAP, QLP,
                             2-min), detrending windows, early-sectors-predict-late-sectors test,
                             QLP sectors the search never used (--qlp-extra)
  08_followup_duo.py         manual follow-up of two single dips on one star: are they one transit
                             shape, and which periods (spacing / N) do the data still allow?
  10_cutout_lc.py            light curve from full-frame image cutouts (MAST TESScut) for sectors
                             that have no pipeline light curve; --compare tests a dip against
                             TESS-SPOC, QLP and the cutout photometry
  11_duo_period.py           period of a two-dip candidate: every open period against the cutout
                             light curves, joint fit and ephemeris once one is confirmed
  11b_vet_manual_period.py   standard vetting tests and TRICERATOPS on a period found that way
  09_extra_checks.py         hand checks used in the third and fourth FFI batches: depth at another
                             catalogue's ephemeris, per-event depths against the spacecraft orbit,
                             ephemeris from TESS-SPOC plus unsearched QLP sectors, stellar
                             variability, fast pulsations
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
| `lc_source` (optional) | `SPOC` (2-min light curves, the default) or `TESS-SPOC` (FFI light curves) |

Output files are named after the target list: `targets.csv` writes
`results/signals.csv` and `REPORT.md`; `targets_ffi.csv` writes
`results/signals_ffi.csv` and `REPORT_FFI.md`; any other `targets_<name>.csv`
writes `results/signals_<name>.csv` and `REPORT_<NAME>.md` (and reads
`results/report_head_<name>.md` if it exists).

Either build one from the catalogs:

```bash
python scripts/01_build_targets.py -n 25 -o my_targets.csv
```

(`--refresh` re-downloads the catalogs; the selection cuts live in
`pipeline/config.py`), or write the CSV by hand. `targets_ffi.csv` and
`targets_ffi2.csv` were built before a sector-count fix (a multi-sector Data
Validation product was counted as a 200-s sector) and are kept as searched;
rerunning `01b_build_targets_ffi.py` now selects a slightly different set. Then:

```bash
python -W ignore scripts/03_run_search.py --targets my_targets.csv
```

```bash
python -W ignore scripts/04_vet.py --targets my_targets.csv
```

```bash
python -W ignore scripts/04b_spoc_tces.py --targets my_targets.csv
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
(longest for M dwarfs), and a target gets up to three passes (up to six in
FFI mode), so allow ~10-25 minutes per target for the search.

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

```bash
python -W ignore scripts/02e_validate_ffi.py all
```

## What the pipeline does

1. **Light curves**: all PDCSAP sectors of the target's source (SPOC 2-min,
   or TESS-SPOC FFI light curves, which are 30 min in sectors 1-26, 10 min in
   27-55 and 200 s from 56 on), default quality mask, per-sector
   normalisation, stitched. The native cadence of every sector is carried
   through binning, search and vetting.
2. **Detrending**: wotan biweight, window 1.5 d (3 x the longest duration
   searched, 12 h), applied per continuous segment; 0.25 d cut at real gaps;
   the known planet's transits (1.5 x duration) are masked and interpolated
   over; upward-only 4-sigma clipping; 10-min bins for the search (30-min and
   10-min FFI points pass through as their own bins). FFI light curves get
   wider gap handling: gaps > 0.2 d split the data, 0.5 d is cut next to
   each, segments under 1.5 d are dropped (PDC ramps next to scattered-light
   gaps otherwise leave fake dips of 1000-2600 ppm).
3. **Periodic search**: TLS from 0.5 d to half the baseline. In each pass the
   best peak is taken separately below and above the period at which a signal
   has ~8 transits in the data (`search.split_period`), because few-transit
   chance alignments at long periods otherwise out-rank real many-transit
   signals. Every peak with SDE > 9 is masked and the search repeated, up to
   three passes. In FFI mode a long-period peak with one or two events does
   not use up a pass: only its individually significant events are masked
   (at most three such extra passes).
4. **Single events**: box matched filter, durations 1-12 h, noise from the
   scatter of the filter output in the same sector. It runs on everything
   except the transits of periodic detections with three or more events, so
   one- and two-event "periodic" peaks are vetted as single dips.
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
- FFI mode reads TESS-SPOC light curves only (not QLP). It loses about 13 % more of the data
  to gap handling than the 2-min mode, smears transits shorter
  than about an hour in 30-min sectors, and is weak for long-period signals
  with three events near S/N 7-10 (see `results/validation/VALIDATION_FFI.md`:
  the 198.31 d signal of TIC 198206613 is below threshold in FFI data).
- In the 2-min run a one-event long-period peak still uses up one of the
  three search passes (13 of 74 long-period slots, all three on TIC 30037565).
  The FFI rule above could be switched on for 2-min data
  (`extra_passes` in `runner.process_target`); the 2-min results were not
  rerun with it.
