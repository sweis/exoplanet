# TESS residual planet search, full-frame targets, third batch: report

Search of 25 more single-TOI host stars with no 2-min data at all and 3 to 5
sectors of TESS-SPOC full-frame-image (FFI) light curves each (median 4,
baselines 244 d to 5.1 years, Tmag 8.9 to 12.0). Known planet masked,
residuals searched for periodic signals and single dips. ExoFOP tables of
2026-12-17 (re-checked 2026-12-21), light curves downloaded 2026-12-21.
Nothing was submitted, uploaded or sent anywhere.

Earlier lists: [`REPORT.md`](REPORT.md) (25 heavily observed stars, 2-min
data), [`REPORT_FFI.md`](REPORT_FFI.md) (first 25 full-frame stars) and
[`REPORT_FFI2.md`](REPORT_FFI2.md) (second 25; it also lists what ExoFOP
requires for a CTOI submission).

## Bottom line

**No new candidate in this batch. Two signals are real, and both are already
in the RAVEN catalogue (Lafarga et al. 2026), one of them only as an unvetted
detection. Everything else is noise, stellar variability or a gap-edge
artefact.**

| signal | what it is | my call |
|---|---|---|
| **TIC 468350765** (TOI-7155 host), **P = 9.1300 d**, about 1000 ppm, 2.4 R_Earth | A second periodic transit outside the validated 3.895 d planet TOI-7155 b. Survives the automated tests with warnings. Confirmed at 7.4 sigma in four QLP sectors that no search had used. | **Real, probably a planet, not new.** RAVEN lists it as a detection (candidate 2 of this star, P = 9.13021 d, 951 ppm) but never vetted or validated it. Not on ExoFOP. |
| **TIC 172463434** (TOI-7570 host), **P = 5.1952 d**, 620 ppm, 2.7 R_Earth | A second periodic transit inside the 11.81 d candidate TOI-7570.01. My search had it at S/N 6.96, under its cut of 7; it was vetted only after the RAVEN cross-match and then passed every light-curve and pixel test. | **Real, already published** as a RAVEN vetted candidate (P = 5.19523 d). Not validated (my FPP is 0.14), not on ExoFOP. |
| TIC 296882354 (TOI-7733 host), P = 1.188 d, 544 ppm | A broad V-shaped dip at almost the period of the known 1.184 d candidate. | Not a transit: a 300-400 ppm brightness modulation of the star at about 1.18 d. Hints that TOI-7733.01 itself may be an eclipsing binary. |
| TIC 23326828 (TOI-7752 host), P = 1.254 d, 206 ppm | Formally 10 sigma, but the inverted light curve gives an equally strong fake signal. | Not credible. |

What this batch is worth:

- **A check of the pipeline against an independent survey.** RAVEN searched
  the same kind of light curves (sectors 1-55, periods 0.5 to 16 d). On the
  25 stars here it has exactly two detections that are not the known TOI,
  and this search found both, at the same periods. None of the candidates
  of the earlier reports is in any RAVEN table
  (`scripts/04d_raven_crossmatch.py --all`, run over all four lists).
- **One miss by a hair.** The 5.195 d signal fell 0.04 short of the S/N cut
  and would not have been vetted without the cross-match. It is real by
  every test I have. The cut of 7 costs signals like this one; lowering it
  would also let in more of the noise peaks that fill the "below threshold"
  table.
- **New evidence for the 9.13 d signal.** RAVEN only lists it. Here it gets
  an out-of-sample confirmation (QLP sectors 58, 59, 73, 85: 993 +- 134
  ppm), a source position (on the target within 8 arcsec), a false-positive
  probability (FPP 0.026, NFPP 0.004, lower bounds) and an ephemeris from 20
  full transits over five years: P = 9.12999 +- 0.00013 d, T0 = BTJD 2917.182
  +- 0.009. That is useful to someone following up TOI-7155, but it does not
  make the signal mine to report: the detection is RAVEN's.

Neither signal can be uploaded as a CTOI by us. ExoFOP takes only candidates
published in the refereed literature, with the paper's URL (see
[`REPORT_FFI2.md`](REPORT_FFI2.md)). Both are in a published catalogue, so the
RAVEN authors could upload them; the 9.13 d signal is not a vetted candidate
in their paper.

Limits that apply to both:

1. TRICERATOPS FPPs are lower bounds (the TRILEGAL service for
   background-star scenarios was unreachable). Neither signal meets the
   levels the tool uses for validation (FPP < 0.015 and NFPP < 0.001).
2. TESS is the only data. Nothing here separates the target from a star
   closer than about 10 arcsec; TIC 468350765 has a Tmag 18.3 star at
   3.4 arcsec.
3. Three to five sectors per star. Anything beyond about 20 d has too few
   transits to pass, and no single dip survived.

## What was searched

Targets (`targets_ffi3.csv`, built by `scripts/01b_build_targets_ffi.py
--exclude targets_ffi.csv targets_ffi2.csv targets.csv --min-200s 0 -o
targets_ffi3.csv`). After the first two full-frame lists, 139 single-TOI
hosts with Tmag < 12, at most 2 sectors of 2-min data and at least 3
TESS-SPOC FFI sectors were left. None of them has three 200-s sectors, so
all 25 here are "tier 2", ranked by fewest 2-min sectors, then most FFI
sectors: all have no 2-min data, 11 have 3 sectors, 10 have 4 and 4 have 5.
24 hold a planet candidate (most found in 2024-2026 by the QLP faint-star
search), one a confirmed planet. This batch uses up the stars with no 2-min
data. The 114 left in the pool all have 1 or 2 sectors of 2-min data, which
SPOC's own transit search has covered, and 3 to 11 FFI sectors (most 3 to 6).

For TIC 405421485 (TOI-7827.01) the search could not confirm the catalogue
ephemeris (best nearby fit 102 h off), so the catalogue values were used
for the mask.

## Pipeline and validation

Unchanged from the first full-frame list: see
[`REPORT_FFI.md`](REPORT_FFI.md) and
[`results/validation/VALIDATION_FFI.md`](results/validation/VALIDATION_FFI.md).
New in this batch:

- `scripts/04d_raven_crossmatch.py`: cross-match of every periodic signal
  with the RAVEN tables by star and period, and a list of RAVEN detections
  on the target stars that this search did not find (none, once integer
  fractions of the known planets' periods are set aside).
- `scripts/04_vet.py --also TIC/label`: vet a periodic peak below the S/N
  cut. Used once, for the 5.195 d signal; it appears in the vetting table
  below although it is under the threshold, and its row says so.
- `scripts/09_extra_checks.py`: depth at an ephemeris taken from another
  catalogue; depth of every single event against its position in the
  spacecraft orbit; ephemeris from TESS-SPOC plus unsearched QLP sectors;
  out-of-transit variability of the star.

## Limitations

- TRICERATOPS FPPs are lower bounds (no TRILEGAL background scenarios).
- The RAVEN cross-match needs the RAVEN tables in `data/catalogs/raven/`
  (from https://zenodo.org/records/19661443; not downloaded by the
  scripts). RAVEN covers sectors 1-55 and periods of 0.5 to 16 d only, so
  it says nothing about longer periods or single dips.
- The out-of-sample test of the 9.13 d signal uses QLP light curves
  flattened with the same 1.5 d filter; those four sectors were not checked
  in a second reduction. QLP sector 87 for the 5.195 d signal is too noisy
  to decide either way.
- The split test on the 9.13 d signal failed for lack of period precision
  in the early sectors, not because the signal was absent; it is reported
  as not passed.
- The remark that TOI-7733.01 may be an eclipsing binary rests on a
  brightness modulation near its period only. No secondary eclipse and no
  odd/even difference are seen.
- The literature check is limited to ExoFOP (TOI, CTOI), SPOC TCEs and
  TESS-SPOC full-frame Data Validation products at MAST (none for either
  star), the NASA Exoplanet Archive, the RAVEN catalogue and a web search
  that returned nothing beyond TOI-7155 b itself.
- Sector counts in `targets_ffi3.csv` are correct (the list was built after
  the fix described in `REPORT_FFI2.md`).
