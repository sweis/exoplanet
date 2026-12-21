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

## Outcome counts

38 signals on 14 targets (30 periodic TLS peaks with SDE > 9, 8 single dips with S/N >= 7).

| kind | outcome | signals |
|---|---|---|
| periodic | below candidate threshold | 20 |
| periodic | false positive / not credible | 9 |
| periodic | survives automated vetting with warnings | 1 |
| single | false positive / not credible | 7 |
| single | survives automated vetting | 1 |

Tests that failed or warned, counted over all vetted signals (a signal can appear under several): systematics 6, crossmatch 6, sectors 5, coverage 4, depth_snr 4, common_mode 4, known_alias 3, triceratops 2, shape 2, sap 2, sector_noise 2, centroid_moments 1, background 1.

## Search summary per target

| TIC | known | P_known (d) | sectors | span (d) | search-cadence scatter (ppm) | TLS peaks SDE>9 | above threshold | single dips S/N>=7 | brightenings S/N>=7 |
|---|---|---|---|---|---|---|---|---|---|
| 157768969 | TOI-5744.01 | 5.7488 | 9 (3/4/2) | 1656 | 361 | 0 | 0 | 1 | 0 |
| 361218772 | TOI-6283.01 | 51.6708 | 8 (3/3/2) | 1524 | 1336 | 3 | 3 | 0 | 0 |
| 126322519 | TOI-5502.01 | 11.6259 | 6 (1/3/2) | 2193 | 526 | 2 | 0 | 0 | 0 |
| 97866515 | TOI-4730.01 | 4.0681 | 6 (1/4/1) | 1817 | 1116 | 0 | 0 | 0 | 0 |
| 224293782 | TOI-5603.01 | 0.5736 | 6 (3/2/1) | 1656 | 967 | 0 | 0 | 0 | 0 |
| 22038430 | TOI-7052.01 | 2.8862 | 6 (1/3/2) | 1496 | 492 | 3 | 2 | 1 | 0 |
| 147821208 | TOI-6393.01 | 9.5317 | 6 (2/3/1) | 1279 | 1201 | 4 | 0 | 0 | 0 |
| 298297931 | TOI-4492.01 | 4.4331 | 5 (2/2/1) | 1876 | 1850 | 3 | 3 | 0 | 0 |
| 367439938 | TOI-6915.01 | 2.4915 | 5 (1/3/1) | 1847 | 659 | 0 | 0 | 0 | 1 |
| 441697509 | TOI-3899.01 | 5.2071 | 5 (4/0/1) | 1712 | 562 | 0 | 0 | 0 | 0 |
| 411930845 | TOI-5109.01 | 3.2105 | 5 (0/3/2) | 1588 | 553 | 0 | 0 | 2 | 1 |
| 6785559 | TOI-5085.01 | 4.5112 | 5 (0/3/2) | 1588 | 507 | 2 | 0 | 2 | 0 |
| 115899725 | TOI-6372.01 | 6.5587 | 5 (1/3/1) | 1497 | 1061 | 1 | 0 | 1 | 0 |
| 380671216 | TOI-5495.01 | 9.6570 | 5 (1/3/1) | 1386 | 730 | 5 | 1 | 1 | 0 |
| 231949697 | TOI-7537.01 | 0.9072 | 5 (2/3/0) | 786 | 833 | 1 | 0 | 0 | 0 |
| 232941965 | TOI-5882.01 | 7.1490 | 4 (1/2/1) | 1656 | 752 | 1 | 0 | 0 | 0 |
| 50592053 | TOI-7050.01 | 1.4183 | 4 (1/2/1) | 1496 | 624 | 4 | 1 | 0 | 1 |
| 8599009 | TOI-4463.01 | 2.8807 | 4 (1/2/1) | 1496 | 736 | 0 | 0 | 0 | 0 |
| 58825110 | TOI-5301.01 | 5.8589 | 4 (1/2/1) | 1468 | 824 | 0 | 0 | 0 | 0 |
| 14156936 | TOI-5340.01 | 4.9395 | 4 (0/3/1) | 812 | 1248 | 0 | 0 | 0 | 1 |
| 269838674 | TOI-5413.01 | 12.6127 | 4 (0/3/1) | 811 | 776 | 0 | 0 | 0 | 0 |
| 30300445 | TOI-2930.01 | 7.2042 | 4 (2/2/0) | 788 | 1079 | 1 | 0 | 0 | 0 |
| 60189629 | TOI-6435.01 | 6.1162 | 4 (1/3/0) | 788 | 774 | 0 | 0 | 0 | 0 |
| 346855283 | TOI-6646.01 | 17.7506 | 4 (1/3/0) | 786 | 535 | 0 | 0 | 0 | 0 |
| 458890024 | TOI-6380.01 | 5.1405 | 3 (2/0/1) | 1872 | 995 | 0 | 0 | 0 | 0 |

Sectors: total (30-min / 10-min / 200-s full-frame sectors).

## Periodic signals above threshold: vetting table

`pass` / `warn` / **FAIL** per test; `-` = not applicable or not run (pixel files and TRICERATOPS are only used for signals that fail none of the light-curve tests).

| TIC | signal | P (d) | depth (ppm) | Rp (Re) | N tr | SDE | S/N | known alias | depth snr | odd even | secondary | shape | sectors | systematics | centroid moments | crossmatch | inverted control | difference image | triceratops | FPP | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 22038430 | [periodic_it2_long_P23.317d](results/22038430/periodic_it2_long_P23.317d/) | 23.3133 | 811+-162 | 2.0 | 4 | 16.5 | 11.6 | pass | **FAIL** | pass | pass | warn | pass | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 22038430 | [periodic_it1_long_P37.174d](results/22038430/periodic_it1_long_P37.174d/) | 37.1744 | 623+-242 | 1.7 | 4 | 10.4 | 10.9 | pass | **FAIL** | pass | pass | **FAIL** | warn | pass | pass | pass | - | - | - | - | false positive / not credible |
| 50592053 | [periodic_it1_short_P1.418d](results/50592053/periodic_it1_short_P1.418d/) | 1.4183 | 704+-26 | 5.1 | 50 | 36.7 | 18.9 | **FAIL** | pass | pass | - | **FAIL** | pass | pass | pass | **FAIL** | - | - | - | - | false positive / not credible |
| 298297931 | [periodic_it2_short_P0.870d](results/298297931/periodic_it2_short_P0.870d/) | 0.8700 | 1247+-126 | 4.9 | 68 | 27.4 | 8.3 | pass | pass | pass | pass | warn | **FAIL** | pass | pass | **FAIL** | - | - | - | - | false positive / not credible |
| 298297931 | [periodic_it3_short_P0.871d](results/298297931/periodic_it3_short_P0.871d/) | 0.8706 | 1069+-119 | 4.5 | 70 | 25.2 | 7.8 | pass | pass | pass | pass | pass | **FAIL** | pass | pass | **FAIL** | - | - | - | - | false positive / not credible |
| 298297931 | [periodic_it1_short_P0.873d](results/298297931/periodic_it1_short_P0.873d/) | 0.8725 | 1262+-129 | 4.9 | 66 | 30.5 | 9.5 | pass | pass | pass | pass | warn | **FAIL** | pass | pass | **FAIL** | - | - | - | - | false positive / not credible |
| 361218772 | [periodic_it3_short_P1.427d](results/361218772/periodic_it3_short_P1.427d/) | 1.4267 | 843+-106 | 6.1 | 76 | 15.1 | 11.3 | pass | pass | pass | pass | pass | pass | pass | pass | warn | warn | - | **FAIL** | 0.965 | false positive / not credible |
| 361218772 | [periodic_it2_short_P1.498d](results/361218772/periodic_it2_short_P1.498d/) | 1.4979 | -62+-38 | 0.0 | 108 | 22.8 | 10.6 | pass | **FAIL** | pass | pass | warn | **FAIL** | warn | pass | **FAIL** | - | - | - | - | false positive / not credible |
| 361218772 | [periodic_it1_short_P1.498d](results/361218772/periodic_it1_short_P1.498d/) | 1.4979 | 839+-117 | 6.0 | 85 | 17.2 | 12.8 | pass | pass | pass | pass | pass | warn | warn | pass | **FAIL** | - | - | - | - | false positive / not credible |
| 380671216 | [periodic_it2_short_P5.576d](results/380671216/periodic_it2_short_P5.576d/) | 5.5758 | 321+-55 | 2.0 | 18 | 9.7 | 9.4 | pass | warn | pass | pass | pass | warn | pass | pass | pass | pass | - | warn | 0.096 | survives automated vetting with warnings |

## Single dips (S/N >= 7): vetting table

| TIC | event | sector | t_mid (BTJD) | dur (h) | depth (ppm) | S/N | periodic overlap | known alias | systematics | coverage | sap | background | centroid moments | common mode | sector noise | duration | difference image | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6785559 | [single_s045_t2527.51](results/6785559/single_s045_t2527.51/) | 45 | 2527.508 | 3.0 | 985 | - | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | - | survives automated vetting |
| 6785559 | [single_s045_t2549.86](results/6785559/single_s045_t2549.86/) | 45 | 2549.856 | 3.0 | 2943 | - | pass | pass | **FAIL** | **FAIL** | pass | **FAIL** | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 22038430 | [single_s080_t3485.93](results/22038430/single_s080_t3485.93/) | 80 | 3485.933 | 3.0 | 1357 | - | pass | pass | **FAIL** | **FAIL** | pass | pass | **FAIL** | **FAIL** | pass | pass | - | false positive / not credible |
| 115899725 | [single_s019_t1820.91](results/115899725/single_s019_t1820.91/) | 19 | 1820.912 | 12.0 | 2230 | - | pass | pass | **FAIL** | pass | pass | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 157768969 | [single_s074_t3317.89](results/157768969/single_s074_t3317.89/) | 74 | 3317.886 | 6.0 | 677 | - | pass | pass | **FAIL** | **FAIL** | pass | pass | pass | warn | pass | pass | - | false positive / not credible |
| 380671216 | [single_s049_t2643.86](results/380671216/single_s049_t2643.86/) | 49 | 2643.856 | 8.0 | 2288 | - | pass | pass | **FAIL** | pass | **FAIL** | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 411930845 | [single_s071_t3244.26](results/411930845/single_s071_t3244.26/) | 71 | 3244.257 | 12.0 | 521 | - | pass | **FAIL** | pass | **FAIL** | pass | pass | pass | pass | **FAIL** | pass | - | false positive / not credible |
| 411930845 | [single_s071_t3245.26](results/411930845/single_s071_t3245.26/) | 71 | 3245.257 | 12.0 | 1162 | - | pass | **FAIL** | pass | pass | **FAIL** | pass | pass | pass | **FAIL** | pass | - | false positive / not credible |

## Signals listed but not vetted

| TIC | signal | P (d) | depth (ppm) | SDE | S/N | transits | why |
|---|---|---|---|---|---|---|---|
| 126322519 | periodic_it1_long_P103.317d | 103.3169 | 537 | 9.2 | 6.8 | 3 | below candidate threshold: SDE>9 but S/N=6.8, 3 transits with data |
| 126322519 | periodic_it2_long_P19.308d | 19.3079 | 322 | 10.3 | 5.3 | 6 | below candidate threshold: SDE>9 but S/N=5.3, 6 transits with data |
| 22038430 | periodic_it3_long_P360.589d | 360.5888 | 991 | 12.8 | -4.0 | 0 | below candidate threshold: SDE>9 but S/N=-4.0, 0 transits with data |
| 147821208 | periodic_it1_short_P13.573d | 13.5729 | 477 | 10.9 | 6.7 | 10 | below candidate threshold: SDE>9 but S/N=6.7, 10 transits with data |
| 147821208 | periodic_it1_long_P43.103d | 43.1026 | 708 | 9.7 | 6.0 | 4 | below candidate threshold: SDE>9 but S/N=6.0, 4 transits with data |
| 147821208 | periodic_it2_short_P1.018d | 1.0182 | 247 | 10.4 | 5.4 | 103 | below candidate threshold: SDE>9 but S/N=5.4, 103 transits with data |
| 147821208 | periodic_it3_short_P3.293d | 3.2931 | 621 | 10.3 | 4.6 | 26 | below candidate threshold: SDE>9 but S/N=4.6, 26 transits with data |
| 6785559 | periodic_it1_long_P70.524d | 70.5242 | 3467 | 10.5 | 20.2 | 1 | below candidate threshold: SDE>9 but S/N=20.2, 1 transits with data |
| 6785559 | periodic_it2_long_P28.928d | 28.9284 | 662 | 13.6 | 10.5 | 2 | below candidate threshold: SDE>9 but S/N=10.5, 2 transits with data |
| 115899725 | periodic_it1_long_P37.741d | 37.7406 | 1706 | 10.9 | 3.3 | 1 | below candidate threshold: SDE>9 but S/N=3.3, 1 transits with data |
| 380671216 | periodic_it1_long_P61.717d | 61.7165 | 2108 | 13.4 | 15.4 | 1 | below candidate threshold: SDE>9 but S/N=15.4, 1 transits with data |
| 380671216 | periodic_it2_long_P39.545d | 39.5455 | 605 | 12.9 | 7.6 | 2 | below candidate threshold: SDE>9 but S/N=7.6, 2 transits with data |
| 380671216 | periodic_it3_short_P9.667d | 9.6674 | 587 | 13.4 | 3.6 | 4 | below candidate threshold: SDE>9 but S/N=3.6, 4 transits with data |
| 380671216 | periodic_it3_long_P18.627d | 18.6268 | 548 | 12.0 | 6.4 | 6 | below candidate threshold: SDE>9 but S/N=6.4, 6 transits with data |
| 231949697 | periodic_it1_long_P27.526d | 27.5265 | 810 | 9.1 | 4.9 | 4 | below candidate threshold: SDE>9 but S/N=4.9, 4 transits with data |
| 232941965 | periodic_it1_long_P26.253d | 26.2532 | 802 | 9.6 | 8.1 | 2 | below candidate threshold: SDE>9 but S/N=8.1, 2 transits with data |
| 50592053 | periodic_it2_short_P1.418d | 1.4183 | 244 | 13.8 | 6.7 | 53 | below candidate threshold: SDE>9 but S/N=6.7, 53 transits with data |
| 50592053 | periodic_it3_short_P1.413d | 1.4129 | 315 | 11.2 | 3.8 | 15 | below candidate threshold: SDE>9 but S/N=3.8, 15 transits with data |
| 50592053 | periodic_it3_long_P10.903d | 10.9026 | 440 | 10.1 | 2.3 | 5 | below candidate threshold: SDE>9 but S/N=2.3, 5 transits with data |
| 30300445 | periodic_it1_long_P19.252d | 19.2518 | 1001 | 9.1 | 3.2 | 6 | below candidate threshold: SDE>9 but S/N=3.2, 6 transits with data |

## Signal by signal

### TIC 6785559 - single_s045_t2527.51

Single dip at 2527.508 BTJD (sector 45), duration 3.0 h, depth 985 ppm, S/N -; host of TOI-5085.01.

**Verdict:** **Artefact of one reduction, not a transit.** The dip (985 +- 137 ppm, 3 h) is clean in the TESS-SPOC light curve and passes every automated test, but it is not in the pixels: the QLP light curve of the same sector gives 194 +- 176 ppm at that time and my own aperture photometry on the full-frame cutout gives 408 +- 178 ppm (3x3 pixels), 36 +- 248 ppm (2x2) and 528 +- 235 ppm (5x5) (`scripts/10_cutout_lc.py --compare 2527.508`). With the empirical error of a 3 h box in this sector the TESS-SPOC dip itself is 939 +- 151 ppm, 6.2 sigma. It lies 16 h after the start of the sector, right where the scattered-light background stops falling (3500 to 2150 e-/s over the preceding day) and while the centroid is still drifting. It is in the TESS-SPOC simple-aperture flux too (966 ppm), so the systematics correction did not make it, and the difference image of the event puts 15 +- 178 ppm on the target. Most likely an error of the TESS-SPOC background estimate at the end of the ramp.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=28.93 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: pass - data coverage in/left/right = 0.94/1.00/1.00
- `sap`: pass - SAP depth 966 ppm vs PDCSAP 985 ppm
- `background`: pass - background changes by -66.6 e-/s during the event (-1.5 sigma)
- `centroid_moments`: pass - centroid shift col -0.07 mpx (-0.3 sigma), row +0.15 mpx (+0.2 sigma)
- `common_mode`: pass - 0/16 other targets show a >3 sigma dip at the same time (max 1.3 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 2 d (longer if grazing)
- `difference_image`: - - signal too weak at pixel level with 1 sectors / 1 dump-free events combined (difference-image detection 3.7 sigma, needs 4.0; depth at target 15+-178 ppm); no localisation
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/6785559/single_s045_t2527.51/`

### TIC 6785559 - single_s045_t2549.86

Single dip at 2549.856 BTJD (sector 45), duration 3.0 h, depth 2943 ppm, S/N -; host of TOI-5085.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=70.52 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.72/0.00/1.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 4016 ppm vs PDCSAP 2943 ppm
- `background`: **FAIL** - background changes by +40.5 e-/s during the event (+25.9 sigma)
- `centroid_moments`: pass - centroid shift col +2.15 mpx (+1.1 sigma), row -5.51 mpx (-1.6 sigma)
- `common_mode`: **FAIL** - 1/16 other targets show a >3 sigma dip at the same time (max 4.1 sigma; 1 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 2 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, background, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/6785559/single_s045_t2549.86/`

### TIC 22038430 - periodic_it2_long_P23.317d

P = 23.31327 d, T0 = 2019.5226 BTJD, duration 8.7 h, depth 811 +- 162 ppm, 4 transits, SDE 16.5, TLS S/N 11.6; host of TOI-7052.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 8.0775: not a low-order alias
- `depth_snr`: **FAIL** - depth from 4 individual transits 811+-162 ppm (error includes transit-to-transit scatter, chi2_red=17.7): 5.0 sigma; TLS S/N 11.6 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 658+-253 ppm, even 959+-221 ppm (0.9 sigma)
- `secondary`: pass - phase 0.5: -111 ppm (-1.2 sigma); deepest other dip 388 ppm at phase +0.47 (4.2 sigma, expected max from noise ~2.8)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.030) is as good as any (dchi2=0.1); no fit with stellar density within x2 of TIC (2.56 rho_sun) is acceptable (dchi2=227.7; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=22.99; max sector share 44%; S/N 21.0 -> 18.5 without the strongest sector
- `systematics`: **FAIL** - 80% of the signal comes from transits next to momentum dumps (0%) or gap edges (80%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.833+-0.737, dy=-0.157+-0.130 mpx (1.7 sigma); implied source offset 22+-19 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 2 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/22038430/periodic_it2_long_P23.317d/`

### TIC 22038430 - periodic_it1_long_P37.174d

P = 37.17437 d, T0 = 2020.0326 BTJD, duration 13.9 h, depth 623 +- 242 ppm, 4 transits, SDE 10.4, TLS S/N 10.9; host of TOI-7052.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 12.8800: not a low-order alias
- `depth_snr`: **FAIL** - depth from 4 individual transits 623+-242 ppm (error includes transit-to-transit scatter, chi2_red=53.4): 2.6 sigma; TLS S/N 10.9 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 756+-66 ppm, even 450+-587 ppm (0.5 sigma)
- `secondary`: pass - phase 0.5: -144 ppm (-1.7 sigma); deepest other dip 331 ppm at phase -0.21 (3.9 sigma, expected max from noise ~2.8)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.13) preferred by dchi2=15.6; no fit with stellar density within x2 of TIC (2.56 rho_sun) is acceptable (dchi2=84.8; non-grazing fit wants 0.21): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=53.4)
- `systematics`: pass - 0% of signal near dumps, 36% near gap edges (unweighted share of epochs near either: 50%)
- `centroid_moments`: pass - in-transit centroid shift dx=+1.182+-0.962, dy=-0.097+-0.387 mpx (1.3 sigma); implied source offset 40+-35 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 2 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape
- `triceratops`: - - not run: failed depth_snr, shape

Plots and parameters: `results/22038430/periodic_it1_long_P37.174d/`

### TIC 22038430 - single_s080_t3485.93

Single dip at 3485.933 BTJD (sector 80), duration 3.0 h, depth 1357 ppm, S/N -; host of TOI-7052.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 0-event peak at P=360.59 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.72/1.00/0.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 2477 ppm vs PDCSAP 1357 ppm
- `background`: pass - background changes by +21.0 e-/s during the event (+0.6 sigma)
- `centroid_moments`: **FAIL** - centroid shift col +15.47 mpx (+18.1 sigma), row +4.81 mpx (+17.3 sigma)
- `common_mode`: **FAIL** - 3/7 other targets show a >3 sigma dip at the same time (max 5.9 sigma; 3 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 12 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, centroid_moments, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/22038430/single_s080_t3485.93/`

### TIC 50592053 - periodic_it1_short_P1.418d

P = 1.41830 d, T0 = 2012.1660 BTJD, duration 4.1 h, depth 704 +- 26 ppm, 50 transits, SDE 36.7, TLS S/N 18.9; host of TOI-7050.01.

**Verdict:** **The known signal again, with a broad dip around it.** Same period and epoch as TOI-7050.01 (1.41830 d): a 4.1 h wide, 704 ppm dip left around the 1 h transit after the mask. The cause is a brightness variation of the star at half the TOI period, with its minimum at the transit: outside the transits every sector has its strongest periodicity at 0.708-0.710 d, semi-amplitude 290 to 350 ppm, minimum at phase 0.99-0.01 of the TOI ephemeris (`rotation_check.json`). No secondary eclipse (97 +- 41 ppm at phase 0.5).

Side remark on TOI-7050.01 itself: a variation at exactly half the orbital period with minima at both conjunctions is what a tidally distorted star shows (ellipsoidal variation). At about 300 ppm on a star of this size at 1.42 d that takes a companion of very roughly 25 Jupiter masses or more (order of magnitude only; more if the light is diluted), not a planet. Together with the V shape that ExoFOP already notes, the TOI looks like a grazing eclipsing binary or a brown-dwarf/low-mass-star companion. Spots on a star rotating in step with the orbit could mimic it, less plausibly on a 9300 K star.

- `known_alias`: **FAIL** - period is 1:1 x the known planet's period (1.41831 d) and the transit epochs coincide (offset 0.1 h): the known signal again (residual, or the known planet's true period is a sub-multiple of the catalog value)
- `depth_snr`: pass - depth from 50 individual transits 704+-26 ppm (error includes transit-to-transit scatter, chi2_red=0.7): 26.6 sigma; TLS S/N 18.9
- `odd_even`: pass - odd 698+-39 ppm, even 709+-36 ppm (0.2 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: **FAIL** - V-shaped: grazing fit (b=0.97) preferred by dchi2=55.7; no fit with stellar density within x2 of TIC (0.44 rho_sun) is acceptable (dchi2=577.1; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: pass - 4/4 sectors show a dip; chi2_red=0.09; max sector share 40%; S/N 26.6 -> 20.7 without the strongest sector
- `systematics`: pass - 5% of signal near dumps, 14% near gap edges (unweighted share of epochs near either: 20%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.080+-0.059, dy=+0.019+-0.046 mpx (1.4 sigma); implied source offset 2+-2 arcsec
- `crossmatch`: **FAIL** - period matches a catalogued variable/EB: VSX ASASSN-V J183408.55+170936.5 (EA, P=4.297, 151.3 arcsec)
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed known_alias, shape, crossmatch
- `triceratops`: - - not run: failed known_alias, shape, crossmatch

Plots and parameters: `results/50592053/periodic_it1_short_P1.418d/`

### TIC 115899725 - single_s019_t1820.91

Single dip at 1820.912 BTJD (sector 19), duration 12.0 h, depth 2230 ppm, S/N -; host of TOI-6372.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=37.74 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: pass - data coverage in/left/right = 0.92/1.00/0.96
- `sap`: pass - SAP depth 3751 ppm vs PDCSAP 2230 ppm
- `background`: pass - background changes by +2.1 e-/s during the event (+0.6 sigma)
- `centroid_moments`: pass - centroid shift col +0.02 mpx (+0.0 sigma), row +0.81 mpx (+0.3 sigma)
- `common_mode`: **FAIL** - 1/20 other targets show a >3 sigma dip at the same time (max 5.6 sigma; 1 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 689 d (longer if grazing)
- `difference_image`: - - not run: systematics, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/115899725/single_s019_t1820.91/`

### TIC 157768969 - single_s074_t3317.89

Single dip at 3317.886 BTJD (sector 74), duration 6.0 h, depth 677 ppm, S/N -; host of TOI-5744.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.97/0.36/1.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 342 ppm vs PDCSAP 677 ppm
- `background`: pass - background changes by +18.4 e-/s during the event (+0.1 sigma)
- `centroid_moments`: pass - centroid shift col +0.05 mpx (+0.0 sigma), row +0.07 mpx (+0.1 sigma)
- `common_mode`: warn - 0/7 other targets show a >3 sigma dip at the same time (max 1.7 sigma; 1 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 11 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/157768969/single_s074_t3317.89/`

### TIC 298297931 - periodic_it2_short_P0.870d

P = 0.86998 d, T0 = 1684.2401 BTJD, duration 0.5 h, depth 1247 +- 126 ppm, 68 transits, SDE 27.4, TLS S/N 8.3; host of TOI-4492.01.

**Verdict:** **Pulsation in the aperture, not a transit.** The light curve of TIC 298297931 (TOI-4492) oscillates at 27.506, 28.736 and 25.274 cycles/day (52.4, 50.1 and 57.0 min) with semi-amplitudes of about 1600-2100, 1300 and 900-1300 ppm in the three sectors with 10-min or 200-s cadence (41, 55, 82; `pulsation_check.json`); the 30-min sectors 14 and 15 cannot resolve it. The three TLS peaks are multiples of the three modes: 0.87254 d is 24 cycles of the first, 0.86998 d is 25 cycles of the second, 0.87060 d is 22 cycles of the third. The folded light curve shows the oscillation directly. ExoFOP already notes 'part of visual binary; underlying variability' for this star; whether the pulsator is the planet host or its visual companion cannot be told from these data. The automatic failure by a period match with a contact binary 177 arcsec away is a coincidence.

- `known_alias`: pass - period ratio to the known planet 0.1962: not a low-order alias
- `depth_snr`: pass - depth from 68 individual transits 1247+-126 ppm (error includes transit-to-transit scatter, chi2_red=0.9): 9.9 sigma; TLS S/N 8.3
- `odd_even`: pass - odd 1245+-180 ppm, even 1249+-194 ppm (0.0 sigma)
- `secondary`: pass - phase 0.5: -264 ppm (-0.5 sigma); deepest other dip 926 ppm at phase -0.32 (1.7 sigma, expected max from noise ~2.7)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.69, Rp/Rs=0.046) is as good as any (dchi2=3.1); no fit with stellar density within x2 of TIC (0.50 rho_sun) is acceptable (dchi2=16.8; non-grazing fit wants 47.68): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 82 carries 63% of the signal
- `systematics`: pass - 0% of signal near dumps, 43% near gap edges (unweighted share of epochs near either: 38%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.070+-0.069, dy=-0.018+-0.069 mpx (1.0 sigma); implied source offset 1+-2 arcsec
- `crossmatch`: **FAIL** - period matches a catalogued variable/EB: VSX ZTF J203436.80+291714.7 (EW, P=0.5754816, 176.5 arcsec), VSX ZTF J203435.81+291121.2 (EW, P=0.2892662, 177.2 arcsec), Gaia-DR3-EB 1857593941314769792 (EB, P=0.5754794641776205, 176.4 arcsec), Gaia-DR3-EB 1857592287736951296 (EB, P=0.2892684072269117, 177.3 arcsec)
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed sectors, crossmatch
- `triceratops`: - - not run: failed sectors, crossmatch

Plots and parameters: `results/298297931/periodic_it2_short_P0.870d/`

### TIC 298297931 - periodic_it3_short_P0.871d

P = 0.87060 d, T0 = 1684.0656 BTJD, duration 0.5 h, depth 1069 +- 119 ppm, 70 transits, SDE 25.2, TLS S/N 7.8; host of TOI-4492.01.

**Verdict:** **Pulsation in the aperture, not a transit.** The light curve of TIC 298297931 (TOI-4492) oscillates at 27.506, 28.736 and 25.274 cycles/day (52.4, 50.1 and 57.0 min) with semi-amplitudes of about 1600-2100, 1300 and 900-1300 ppm in the three sectors with 10-min or 200-s cadence (41, 55, 82; `pulsation_check.json`); the 30-min sectors 14 and 15 cannot resolve it. The three TLS peaks are multiples of the three modes: 0.87254 d is 24 cycles of the first, 0.86998 d is 25 cycles of the second, 0.87060 d is 22 cycles of the third. The folded light curve shows the oscillation directly. ExoFOP already notes 'part of visual binary; underlying variability' for this star; whether the pulsator is the planet host or its visual companion cannot be told from these data. The automatic failure by a period match with a contact binary 177 arcsec away is a coincidence.

- `known_alias`: pass - period ratio to the known planet 0.1964: not a low-order alias
- `depth_snr`: pass - depth from 70 individual transits 1069+-119 ppm (error includes transit-to-transit scatter, chi2_red=0.6): 9.0 sigma; TLS S/N 7.8
- `odd_even`: pass - odd 1049+-164 ppm, even 1092+-173 ppm (0.2 sigma)
- `secondary`: pass - phase 0.5: 290 ppm (+0.6 sigma); deepest other dip 680 ppm at phase +0.32 (1.3 sigma, expected max from noise ~2.7)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.65, Rp/Rs=0.043) is as good as any (dchi2=1.9); duration consistent with the TIC stellar density (0.50 rho_sun; fit with rho=1.01, b=1.16 within dchi2=7.8 of the best)
- `sectors`: **FAIL** - sector 82 carries 59% of the signal
- `systematics`: pass - 2% of signal near dumps, 34% near gap edges (unweighted share of epochs near either: 33%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.015+-0.066, dy=-0.099+-0.067 mpx (1.5 sigma); implied source offset 2+-2 arcsec
- `crossmatch`: **FAIL** - period matches a catalogued variable/EB: VSX ZTF J203436.80+291714.7 (EW, P=0.5754816, 176.5 arcsec), VSX ZTF J203435.81+291121.2 (EW, P=0.2892662, 177.2 arcsec), Gaia-DR3-EB 1857593941314769792 (EB, P=0.5754794641776205, 176.4 arcsec), Gaia-DR3-EB 1857592287736951296 (EB, P=0.2892684072269117, 177.3 arcsec)
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed sectors, crossmatch
- `triceratops`: - - not run: failed sectors, crossmatch

Plots and parameters: `results/298297931/periodic_it3_short_P0.871d/`

### TIC 298297931 - periodic_it1_short_P0.873d

P = 0.87254 d, T0 = 1684.5159 BTJD, duration 0.5 h, depth 1262 +- 129 ppm, 66 transits, SDE 30.5, TLS S/N 9.5; host of TOI-4492.01.

**Verdict:** **Pulsation in the aperture, not a transit.** The light curve of TIC 298297931 (TOI-4492) oscillates at 27.506, 28.736 and 25.274 cycles/day (52.4, 50.1 and 57.0 min) with semi-amplitudes of about 1600-2100, 1300 and 900-1300 ppm in the three sectors with 10-min or 200-s cadence (41, 55, 82; `pulsation_check.json`); the 30-min sectors 14 and 15 cannot resolve it. The three TLS peaks are multiples of the three modes: 0.87254 d is 24 cycles of the first, 0.86998 d is 25 cycles of the second, 0.87060 d is 22 cycles of the third. The folded light curve shows the oscillation directly. ExoFOP already notes 'part of visual binary; underlying variability' for this star; whether the pulsator is the planet host or its visual companion cannot be told from these data. The automatic failure by a period match with a contact binary 177 arcsec away is a coincidence.

- `known_alias`: pass - period ratio to the known planet 0.1968: not a low-order alias
- `depth_snr`: pass - depth from 66 individual transits 1262+-129 ppm (error includes transit-to-transit scatter, chi2_red=0.6): 9.8 sigma; TLS S/N 9.5
- `odd_even`: pass - odd 1255+-185 ppm, even 1268+-180 ppm (0.0 sigma)
- `secondary`: pass - phase 0.5: 954 ppm (+1.0 sigma); deepest other dip 1010 ppm at phase +0.08 (1.0 sigma, expected max from noise ~2.7)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.048) is as good as any (dchi2=2.4); no fit with stellar density within x2 of TIC (0.50 rho_sun) is acceptable (dchi2=15.5; non-grazing fit wants 27.34): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 82 carries 51% of the signal
- `systematics`: pass - 1% of signal near dumps, 34% near gap edges (unweighted share of epochs near either: 36%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.124+-0.064, dy=+0.022+-0.065 mpx (2.0 sigma); implied source offset 2+-2 arcsec
- `crossmatch`: **FAIL** - period matches a catalogued variable/EB: VSX ZTF J203435.81+291121.2 (EW, P=0.2892662, 177.2 arcsec), Gaia-DR3-EB 1857592287736951296 (EB, P=0.2892684072269117, 177.3 arcsec)
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed sectors, crossmatch
- `triceratops`: - - not run: failed sectors, crossmatch

Plots and parameters: `results/298297931/periodic_it1_short_P0.873d/`

### TIC 361218772 - periodic_it3_short_P1.427d

P = 1.42671 d, T0 = 1545.5913 BTJD, duration 0.7 h, depth 843 +- 106 ppm, 76 transits, SDE 15.1, TLS S/N 11.3; host of TOI-6283.01.

**Verdict:** **Pulsation of the star, not a transit.** TIC 361218772 (Teff 7115 K, 1.9 R_Sun) pulsates at 14.022 cycles/day (102.7 min) with a semi-amplitude of 620 to 940 ppm in every one of its eight sectors, plus weaker modes at 11.06, 11.6 and 14.7 cycles/day (`pulsation_check.json`). The detrending does not remove variability this fast, and TLS locks on to multiples of the pulsation period: 1.4979 d is 21 cycles and 1.4267 d is 20 cycles of the main mode. The 'transits' are 0.7 h wide, half a pulsation cycle. The inverted light curve gives an equally strong fake signal (SDE 17.7 at 1.28 d against 15.1), as expected for a pulsator. TRICERATOPS FPP 0.97.

- `known_alias`: pass - period ratio to the known planet 0.0276: not a low-order alias
- `depth_snr`: pass - depth from 76 individual transits 843+-106 ppm (error includes transit-to-transit scatter, chi2_red=2.4): 7.9 sigma; TLS S/N 11.3
- `odd_even`: pass - odd 650+-150 ppm, even 1028+-146 ppm (1.8 sigma)
- `secondary`: pass - phase 0.5: 346 ppm (+0.8 sigma); deepest other dip 759 ppm at phase +0.05 (1.8 sigma, expected max from noise ~2.8)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.59, Rp/Rs=0.030) is as good as any (dchi2=8.7); duration consistent with the TIC stellar density (0.23 rho_sun; fit with rho=0.27, b=1.16 within dchi2=-0.0 of the best)
- `sectors`: pass - 7/8 sectors show a dip; chi2_red=1.02; max sector share 41%; S/N 12.4 -> 9.0 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 16% near gap edges (unweighted share of epochs near either: 16%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.072+-0.044, dy=-0.058+-0.053 mpx (2.0 sigma); implied source offset 2+-2 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX Gaia DR3 5249299000433502720 P=0.33856 at 171.7 arcsec, Gaia-DR3-EB 5249299000433502720 P=0.3385595592905113 at 171.8 arcsec
- `inverted_control`: warn - strongest fake 'transit' in the inverted light curve (short-period regime): P=1.28 d, SDE 17.7, S/N 11.8, 107 events; this signal: SDE 15.1, S/N 11.3 -> NOT clearly stronger than what noise alone produces in this light curve
- `difference_image`: - - signal too weak at pixel level with 7 sectors / 88 dump-free events combined (difference-image detection 1.6 sigma, needs 4.0; depth at target 856+-576 ppm); no localisation
- `triceratops`: **FAIL** - FPP=0.965+-0.014, NFPP=0.347 -> likely nearby false positive (NFPP>0.1) [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/361218772/periodic_it3_short_P1.427d/`

### TIC 361218772 - periodic_it2_short_P1.498d

P = 1.49789 d, T0 = 1545.6760 BTJD, duration 1.9 h, depth -62 +- 38 ppm, 108 transits, SDE 22.8, TLS S/N 10.6; host of TOI-6283.01.

**Verdict:** **Pulsation of the star, not a transit.** TIC 361218772 (Teff 7115 K, 1.9 R_Sun) pulsates at 14.022 cycles/day (102.7 min) with a semi-amplitude of 620 to 940 ppm in every one of its eight sectors, plus weaker modes at 11.06, 11.6 and 14.7 cycles/day (`pulsation_check.json`). The detrending does not remove variability this fast, and TLS locks on to multiples of the pulsation period: 1.4979 d is 21 cycles and 1.4267 d is 20 cycles of the main mode. The 'transits' are 0.7 h wide, half a pulsation cycle. Second pass at the same period: no dimming left (-62 +- 38 ppm).

- `known_alias`: pass - period ratio to the known planet 0.0290: not a low-order alias
- `depth_snr`: **FAIL** - depth from 108 individual transits -62+-38 ppm (error includes transit-to-transit scatter, chi2_red=1.0): -1.6 sigma; TLS S/N 10.6 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd -18+-54 ppm, even -108+-56 ppm (1.2 sigma)
- `secondary`: pass - phase 0.5: 95 ppm (+1.1 sigma); deepest other dip 173 ppm at phase -0.12 (1.9 sigma, expected max from noise ~2.3)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.60, Rp/Rs=0.031) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (0.23 rho_sun) is acceptable (dchi2=195.6; non-grazing fit wants 14.66): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - S/N drops from -1.6 to -1.5 without sector 9
- `systematics`: warn - 0% of signal near dumps, 14% near gap edges (unweighted share of epochs near either: 19%); period is close to 3/2 x 1 day (1.0 d)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.019+-0.024, dy=-0.031+-0.029 mpx (1.3 sigma); implied source offset -12+--13 arcsec
- `crossmatch`: **FAIL** - period matches a catalogued variable/EB: VSX ASASSN-V J093529.75-651543.6 (ROT, P=0.997761, 171.8 arcsec)
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, crossmatch
- `triceratops`: - - not run: failed depth_snr, sectors, crossmatch

Plots and parameters: `results/361218772/periodic_it2_short_P1.498d/`

### TIC 361218772 - periodic_it1_short_P1.498d

P = 1.49789 d, T0 = 1545.5953 BTJD, duration 0.7 h, depth 839 +- 117 ppm, 85 transits, SDE 17.2, TLS S/N 12.8; host of TOI-6283.01.

**Verdict:** **Pulsation of the star, not a transit.** TIC 361218772 (Teff 7115 K, 1.9 R_Sun) pulsates at 14.022 cycles/day (102.7 min) with a semi-amplitude of 620 to 940 ppm in every one of its eight sectors, plus weaker modes at 11.06, 11.6 and 14.7 cycles/day (`pulsation_check.json`). The detrending does not remove variability this fast, and TLS locks on to multiples of the pulsation period: 1.4979 d is 21 cycles and 1.4267 d is 20 cycles of the main mode. The 'transits' are 0.7 h wide, half a pulsation cycle. The automatic failure (a rotational variable 172 arcsec away with a period near 2/3 of this one) is a coincidence; the reason above is the real one.

- `known_alias`: pass - period ratio to the known planet 0.0290: not a low-order alias
- `depth_snr`: pass - depth from 85 individual transits 839+-117 ppm (error includes transit-to-transit scatter, chi2_red=3.4): 7.2 sigma; TLS S/N 12.8
- `odd_even`: pass - odd 817+-184 ppm, even 860+-147 ppm (0.2 sigma)
- `secondary`: pass - phase 0.5: -719 ppm (-1.4 sigma); deepest other dip 839 ppm at phase +0.05 (1.6 sigma, expected max from noise ~2.8)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.033) is as good as any (dchi2=4.7); duration consistent with the TIC stellar density (0.23 rho_sun; fit with rho=0.45, b=0.99 within dchi2=0.3 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=4.7)
- `systematics`: warn - 0% of signal near dumps, 28% near gap edges (unweighted share of epochs near either: 19%); period is close to 3/2 x 1 day (1.0 d)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.005+-0.040, dy=-0.055+-0.049 mpx (1.1 sigma); implied source offset 1+-2 arcsec
- `crossmatch`: **FAIL** - period matches a catalogued variable/EB: VSX ASASSN-V J093529.75-651543.6 (ROT, P=0.997761, 171.8 arcsec)
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed crossmatch
- `triceratops`: - - not run: failed crossmatch

Plots and parameters: `results/361218772/periodic_it1_short_P1.498d/`

### TIC 380671216 - periodic_it2_short_P5.576d

P = 5.57585 d, T0 = 1904.6926 BTJD, duration 4.6 h, depth 321 +- 55 ppm, 18 transits, SDE 9.7, TLS S/N 9.4; host of TOI-5495.01.

**Verdict:** **Probably noise. Not a candidate.** It passes the automated tests with warnings, and a second reduction sees a dip of the same size (QLP 371 +- 60 ppm; SPOC 2-min data of sector 72: 340 +- 79 ppm). Three things count against it (`followup.json`). (1) The same box at 372 neighbouring periods reaches 7.0 sigma in 1 % of the trials and 7.5 sigma at most; this signal is 7.1 sigma. For the candidates of the earlier reports the largest control value is 4.5 to 5.7 sigma. The light curve has correlated noise on the 4.6 h scale of this 'transit', and the search picked its best alignment. (2) An ephemeris fitted to sectors 22-49 predicts only 188 +- 69 ppm (2.7 sigma) in sector 72, against 385 ppm in the sectors it was fitted to; 1.4 % of all phases in sector 72 are as deep. (3) The depth differs between sectors (57 +- 86 ppm in sector 22, 402 +- 44 ppm in sectors 45-49, 187 +- 69 ppm in sector 72), and with the scatter between transits counted it is 321 +- 55 ppm, 5.8 sigma. Too weak to localise in the pixels (3.9 sigma). TRICERATOPS FPP 0.096, NFPP 0.082 (lower bounds; 10 % on the Tmag 10.9 neighbour TIC 380671215 at 45 arcsec). Not in RAVEN, which searched four of the five sectors, and no SPOC TCE. If it were real: 2.0 R_Earth at 5.576 d, inside the 9.657 d candidate TOI-5495.01.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `known_alias`: pass - period ratio to the known planet 0.5774: not a low-order alias
- `depth_snr`: warn - depth from 18 individual transits 321+-55 ppm (error includes transit-to-transit scatter, chi2_red=2.0): 5.8 sigma; TLS S/N 9.4
- `odd_even`: pass - odd 333+-87 ppm, even 307+-68 ppm (0.2 sigma)
- `secondary`: pass - phase 0.5: 100 ppm (+2.5 sigma); deepest other dip 124 ppm at phase +0.07 (3.0 sigma, expected max from noise ~2.5)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.75, Rp/Rs=0.021) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (0.91 rho_sun; fit with rho=0.53, b=0.06 within dchi2=0.1 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=3.3)
- `systematics`: pass - 0% of signal near dumps, 33% near gap edges (unweighted share of epochs near either: 33%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.021+-0.035, dy=-0.034+-0.091 mpx (0.7 sigma); implied source offset 3+-6 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: pass - no brightening 'signal' with SDE > 9 in the short-period regime of the inverted light curve
- `difference_image`: - - signal too weak at pixel level with 5 sectors / 17 dump-free events combined (difference-image detection 3.9 sigma, needs 4.0; depth at target 287+-73 ppm); no localisation
- `triceratops`: warn - FPP=0.096+-0.021, NFPP=0.0817 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/380671216/periodic_it2_short_P5.576d/`

### TIC 380671216 - single_s049_t2643.86

Single dip at 2643.856 BTJD (sector 49), duration 8.0 h, depth 2288 ppm, S/N -; host of TOI-5495.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=61.72 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: pass - data coverage in/left/right = 0.90/1.00/1.00
- `sap`: **FAIL** - SAP depth 615 ppm vs PDCSAP 2288 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -1.7 e-/s during the event (-0.1 sigma)
- `centroid_moments`: pass - centroid shift col +0.62 mpx (+0.3 sigma), row -0.26 mpx (-0.1 sigma)
- `common_mode`: **FAIL** - 3/7 other targets show a >3 sigma dip at the same time (max 5.3 sigma; 3 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 78 d (longer if grazing)
- `difference_image`: - - not run: systematics, sap, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/380671216/single_s049_t2643.86/`

### TIC 411930845 - single_s071_t3244.26

Single dip at 3244.257 BTJD (sector 71), duration 12.0 h, depth 521 ppm, S/N -; host of TOI-5109.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal
- `known_alias`: **FAIL** - event falls 4.8 h from a half-period epoch of the known planet (P=3.2105 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.99/0.97 (event not fully bracketed by data)
- `sap`: pass - SAP depth 771 ppm vs PDCSAP 521 ppm
- `background`: pass - background changes by +1.5 e-/s during the event (+0.4 sigma)
- `centroid_moments`: pass - centroid shift col -0.35 mpx (-0.4 sigma), row +2.06 mpx (+0.3 sigma)
- `common_mode`: pass - 0/12 other targets show a >3 sigma dip at the same time (max 1.4 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 6 d (longer if grazing)
- `difference_image`: - - not run: known_alias, coverage, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/411930845/single_s071_t3244.26/`

### TIC 411930845 - single_s071_t3245.26

Single dip at 3245.257 BTJD (sector 71), duration 12.0 h, depth 1162 ppm, S/N -; host of TOI-5109.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal
- `known_alias`: **FAIL** - event falls 9.7 h from a half-period epoch of the known planet (P=3.2105 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: pass - data coverage in/left/right = 0.99/0.97/1.00
- `sap`: **FAIL** - SAP depth 552 ppm vs PDCSAP 1162 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -78.8 e-/s during the event (-0.6 sigma)
- `centroid_moments`: pass - centroid shift col -0.28 mpx (-0.2 sigma), row -1.61 mpx (-0.2 sigma)
- `common_mode`: pass - 0/12 other targets show a >3 sigma dip at the same time (max 2.3 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 6 d (longer if grazing)
- `difference_image`: - - not run: known_alias, sap, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/411930845/single_s071_t3245.26/`

