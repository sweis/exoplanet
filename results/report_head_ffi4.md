# TESS residual planet search, full-frame targets, fourth batch: report

Search of 25 more single-TOI host stars, each with one sector of SPOC 2-min
data and 3 to 9 sectors of TESS-SPOC full-frame-image (FFI) light curves
(median 5, baselines 2.2 to 6.0 years, Tmag 9.0 to 11.8). Known planet
masked, residuals searched for periodic signals and single dips. ExoFOP
tables of 2026-12-17 (re-checked 2026-12-21), light curves downloaded
2026-12-21. Nothing was submitted, uploaded or sent anywhere.

Earlier lists: [`REPORT.md`](REPORT.md) (25 heavily observed stars, 2-min
data), [`REPORT_FFI.md`](REPORT_FFI.md), [`REPORT_FFI2.md`](REPORT_FFI2.md)
(it also lists what ExoFOP requires for a CTOI submission) and
[`REPORT_FFI3.md`](REPORT_FFI3.md). One-page overview of everything:
[`SUMMARY.md`](SUMMARY.md).

## Bottom line

**No candidate in this batch.** 38 peaks and dips were flagged on 14 of the
25 stars. Two passed the automated tests, and both fell to the manual
checks. The strongest peaks of the batch are stellar pulsations.

| signal | what it is | my call |
|---|---|---|
| TIC 380671216 (TOI-5495 host), P = 5.576 d, 321 +- 55 ppm, 2.0 R_Earth | Passes the automated tests with warnings; QLP and 2-min data show a dip of the same size. | **Probably noise.** Neighbouring trial periods reach the same significance (7.5 sigma at most against 7.1), and an ephemeris fitted to the first four sectors predicts only a 2.7 sigma dip in the fifth. |
| TIC 6785559 (TOI-5085 host), single dip at BTJD 2527.508, 985 +- 137 ppm, 3 h | Clean in the TESS-SPOC light curve; passes every automated test. | **Artefact.** Not in the QLP light curve (194 +- 176 ppm) nor in my own cutout photometry (408 +- 178 ppm). 16 h after the start of the sector, at the end of a scattered-light ramp. |
| TIC 298297931 (TOI-4492), P = 0.873 d, SDE 30 | The formally strongest signal of the batch. | **Pulsation**: three modes at 25.3, 27.5 and 28.7 cycles/day, 0.1-0.2 % each. The TLS periods are 22, 24 and 25 cycles of them. |
| TIC 361218772 (TOI-6283 host), P = 1.498 d and 1.427 d, SDE 15-23 | Two strong peaks, 0.7 h wide. | **Pulsation** of the 7100 K host at 14.02 cycles/day; the periods are 21 and 20 cycles. |
| TIC 50592053 (TOI-7050), P = 1.418 d, 704 ppm | A broad dip at the period and epoch of the known candidate. | The star varies at half the TOI period with minima at the transits. Not a new signal; see the note on the TOI below. |

What this batch is worth:

- **A null result on 25 stars**, with the limits below. RAVEN (Lafarga et
  al. 2026) has a row for 13 of them and no detection other than the known
  TOIs, so the two searches agree.
- **A note on a known TOI.** TOI-7050.01 (TIC 50592053, 1.418 d, V-shaped
  per ExoFOP): outside the transits the star varies at exactly half the TOI
  period, 290 to 350 ppm semi-amplitude, minimum at transit phase in all
  four sectors. That is the signature of a tidally distorted star and takes
  a companion of very roughly 25 Jupiter masses or more, so the TOI is
  probably a grazing eclipsing binary or a brown-dwarf/low-mass-star
  companion. Order-of-magnitude estimate only; no secondary eclipse is seen
  (97 +- 41 ppm).
- **Two pulsators flagged as such.** For TOI-4492 ExoFOP already notes
  "underlying variability"; the modes are measured here. The TOI-6283 host
  has no entry in VSX (nearest catalogued variable 125 arcsec away); at
  7100 K it is the natural source, but the pulsation was not localised in
  the pixels.
- **Two checks that the pipeline lacked**, both now in the scripts: a
  fast-variability periodogram (`scripts/09_extra_checks.py pulsation`), and
  a comparison of a single dip against QLP and cutout photometry
  (`scripts/10_cutout_lc.py --compare`). The second one removed a dip that
  every automated test had passed.

## What was searched

Targets (`targets_ffi4.csv`, built by `scripts/01b_build_targets_ffi.py
--exclude targets_ffi.csv targets_ffi2.csv targets_ffi3.csv targets.csv
--min-200s 0 -o targets_ffi4.csv`). 114 single-TOI hosts with Tmag < 12, at
most 2 sectors of 2-min data and at least 3 TESS-SPOC FFI sectors were left
after the first three full-frame lists. All have 1 or 2 sectors of 2-min
data; the 25 taken here are the ones with exactly one 2-min sector and the
most FFI sectors (one with 9, one with 8, five with 6, eight with 5, nine
with 4, one with 3). 21 hold a planet candidate, 4 a confirmed planet. 89
stars remain in the pool.

Unlike the third batch, each of these stars has been through SPOC's own
transit search once, in its 2-min sector. The FFI sectors have not, apart
from RAVEN (sectors 1-55, periods 0.5 to 16 d).

For two stars the search could not confirm the catalogue ephemeris of the
known signal, and the catalogue values were used for the mask. A box at the
catalogue ephemeris shows both signals are there
(`scripts/09_extra_checks.py ephemeris`): TOI-5603.01 (TIC 224293782, 0.574
d; period below the range of the refinement step) 792 +- 48 ppm in all six
sectors; TOI-7052.01 (TIC 22038430, 2.886 d) 313 +- 68 ppm, 4.6 sigma.

## Pipeline and validation

Unchanged from the first full-frame list: see
[`REPORT_FFI.md`](REPORT_FFI.md) and
[`results/validation/VALIDATION_FFI.md`](results/validation/VALIDATION_FFI.md).
Manual follow-up as in the earlier batches (`scripts/07_followup_ffi.py`:
other reductions, detrending windows, control periods, early sectors
predict late sectors), plus the two checks named above.

## Limitations

- TRICERATOPS FPPs are lower bounds (no TRILEGAL background scenarios).
- Four to six sectors for most stars: anything beyond about 20 d has too
  few transits to pass the three-transit rule, and no single dip survived.
- Around the two pulsators the search is blind to shallow transits: the
  pulsations (0.1-0.2 %) are not removed by the detrending and dominate the
  periodogram. A search after fitting out the pulsation modes was not done.
- The rejection of the single dip on TIC 6785559 rests on two other
  reductions of the same images (QLP, and simple aperture photometry on a
  cutout). If both were wrong and TESS-SPOC right, a real 3 h, 0.1 % event
  would have been dropped; the position of the dip right after a
  scattered-light ramp makes that unlikely.
- The companion-mass estimate for TOI-7050.01 uses the standard
  ellipsoidal-variation scaling with TIC stellar parameters (the TIC mass
  of 2.35 M_Sun for 1.75 R_Sun looks inconsistent) and assumes that all of
  the 0.71 d variation is tidal and undiluted.
- The literature check is limited to ExoFOP (TOI, CTOI), SPOC TCEs and
  TESS-SPOC full-frame Data Validation products at MAST, the NASA
  Exoplanet Archive, the RAVEN catalogue, and VSX / TESS-EB / Gaia DR3 EB
  for variables.
- Three stars have a short TESS-SPOC light curve labelled sector 1751
  (see `REPORT_FFI2.md`); it is treated as a sector.
