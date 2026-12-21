# TESS residual planet search, full-frame targets: report

Search of 25 single-TOI host stars that have been searched much less than the
first list: at most 2 sectors of 2-min data (11 have none), but 3 to 35
sectors of TESS-SPOC full-frame-image (FFI) light curves (median 7 sectors,
baselines 2.1 to 7.2 years, Tmag 8.6 to 11.9). Known planet masked, residuals
searched for periodic signals and single dips. Data public on 2026-12-17.
Nothing was submitted, uploaded or sent anywhere.

The first list (25 heavily observed stars, 2-min data) is in
[`REPORT.md`](REPORT.md).

## Bottom line

**Two signals are credible planet candidates that I could not find in any
public list. Both are worth considering as CTOIs. Everything else is a false
positive, noise, or a re-detection of something already known.**

Note added 2026-12-21: ExoFOP accepts a CTOI only for a candidate published in
the refereed literature; see "Submitting a CTOI" in
[`REPORT_FFI2.md`](REPORT_FFI2.md), which also reports a second batch of 25
full-frame stars.

Two further notes from 2026-12-21. (1) MAST also holds TESS-SPOC full-frame
Data Validation products (a pipeline transit search of sectors 56-69) for
some stars. Neither candidate star has one; TIC 430930679 does, and its
events were not parsed. (2) The target builder counted such a product as a
200-s sector, so three stars of this list (TIC 288769849, 410399327,
453677947) have two real 200-s sectors, not the three the selection asked
for. The search used the real light curves; no result changes.

| signal | what it is | my call |
|---|---|---|
| **TIC 459189798** (TOI-5777), **P = 2.9221 d**, 611 +- 73 ppm, 60 transits | A strictly periodic 1.2 h dip on the target (within about 8 arcsec), inside the orbit of the validated 6.92 d planet TOI-5777 b. If on the target: a 1.8 R_Earth planet. | **Credible candidate.** One caveat: the dip is twice as deep in the last two sectors as before. |
| **TIC 141524447** (TOI-7526 host), **P = 9.160 d**, 290 +- 41 ppm, 23 transits | A strictly periodic 3.2 h dip on the target (within about 11 arcsec), inside the orbit of the 33.0 d candidate TOI-7526.01. If on the target: a 2.3 R_Earth planet. | **Credible candidate, weaker** (7 sigma). |
| TIC 430930679 (TOI-7030 host), P = 18.65 d, 400 +- 71 ppm | Seven 14 h dips of very unequal depth on a star flagged as a crowded visual binary. | Not credible: variability or systematics. |

Why I believe the two candidates are real signals and not products of this
pipeline (details in [Signal by signal](#signal-by-signal)):

- **Prediction test.** For each, the period and epoch were refitted using
  only the early sectors; the later sectors then dim at the predicted times
  (TIC 459189798: 6.7 sigma in sectors 73-74 from a fit to sectors 19-60;
  TIC 141524447: 6.1 sigma in sectors 59-86 from a fit to sectors 19-53), and
  the deepest dip in the later data is within 0.2 h of the predicted phase. A chance alignment of noise does not keep its phase for
  years.
- **Other reductions of the same images.** The dips are in SAP flux (no
  systematics correction), are unchanged for detrending windows from 0.5 to
  3 d, and are in the MIT QLP light curves, which use a different aperture,
  background and detrending (5.3 and 5.2 sigma).
- **On target.** Centroid shifts are zero within 3 and 5 arcsec, the
  difference images put the source on the target, and no TIC star within
  30 arcsec is bright enough to cause either signal.
- **Not already listed.** Neither is in the ExoFOP TOI or CTOI tables
  (downloaded 2026-12-17), in SPOC's threshold-crossing events (MAST has no
  SPOC Data Validation products for either star), or in the RAVEN catalogue
  (Lafarga et al. 2026), which searched the same FFI light curves for sectors
  1 to 55, validated TOI-5777 b, and lists only the 6.92 d planet on that
  star.

What limits them:

1. **TESS is the only data.** Every check above uses the same exposures. A
   real eclipse on an unresolved star within about 10 arcsec cannot be
   excluded here; that takes high-resolution imaging or spectroscopy.
2. **The TRICERATOPS false-positive probabilities are lower bounds** (0.15
   and 0.03). The TRILEGAL service needed for background-star scenarios was
   unreachable, so those scenarios are missing. In both cases most of the
   quoted FPP is "planet on an unresolved companion star", not an eclipsing
   binary.
3. **TIC 459189798: depth not constant.** 480 +- 84 ppm in sectors 19-60,
   1065 +- 159 ppm in sectors 73-74 (3.3 sigma apart; the test over all ten
   sectors gives p = 0.05). A planet has a constant depth. This may be noise;
   it is the first thing a reviewer would ask about.
4. **TIC 141524447 is a 7-sigma detection** (7.1 from individual transits,
   7.6 from the fold). It passes everything, but it is close to the level
   where the first list produced signals I rejected.

Other findings about the known TOIs, not new candidates:

- **TOI-5122.01** (TIC 116668723): the search finds a second dip at exactly
  the TOI's period, 458 +- 53 ppm, at phase 0.55. The TOI's own ExoFOP comment
  already says "possible secondary not at half phase; possible eccentric
  NEB/BEB". This confirms that note: the system looks like an eccentric
  eclipsing binary, not a planet.
- **TOI-3128.01** (TIC 453677947): strong signals at 1.1595 and 1.1578 d,
  half the TOI period, with matching epochs and a 3.3 h width (the catalogue
  transit lasts 0.65 h). The star varies at half the TOI period; the TOI
  itself may be part of that variability.

## What was searched

Targets (`targets_ffi.csv`): stars hosting exactly one TOI, Tmag < 12, at most
2 sectors of SPOC 2-min data and at least 3 sectors of TESS-SPOC FFI light
curves. Most are faint-star QLP TOIs. SPOC runs its transit search on 2-min
targets, so these stars have had far fewer independent searches than the
first list; that is the reason to look here.

## Pipeline

The same pipeline as the first list (see `REPORT.md`), with these differences
for FFI light curves:

1. **Mixed cadence.** TESS-SPOC light curves are 30 min in sectors 1-26,
   10 min in 27-55 and 200 s from 56 on. 200-s data are binned to 10 min;
   10- and 30-min points are searched as they are, each weighted by its own
   error. The native cadence of each sector is used wherever a test counts
   points or models a transit (the model is integrated over the exposure).
2. **Gap handling.** PDCSAP flux is missing wherever scattered light is
   flagged, and ramps by about 0.5 % next to those gaps. Gaps longer than
   0.2 d split the light curve, 0.5 d is cut next to each, segments shorter
   than 1.5 d are dropped. This costs about 13 % of the data.
3. **Few-event peaks.** A long-period peak with one or two events cannot
   reach the 3-transit cut. Only its individually significant events are
   masked, the pass does not count (up to 3 extra passes), and those dips go
   to the single-event search.
4. **Pixel tests** use the TESS-SPOC target pixel files.

Candidate threshold, vetting tests and their pass/fail rules are unchanged.

## Validation of the full-frame mode

Full results: [`results/validation/VALIDATION_FFI.md`](results/validation/VALIDATION_FFI.md).

- **Known planets, blind:** 4 of 4 TOIs of this list recovered at the
  catalogue period as the strongest peak (SDE 19 to 102).
- **Injections** (transits integrated over each exposure, 21 cases on two
  stars): 18 of 18 recovered where the expected S/N is 12 or more; 0 of 3
  below that (one found below threshold).
- **Same star, FFI instead of 2-min data** (TIC 198206613): the known planet
  is recovered. The 198.31 d candidate of the first report is **not**: the
  FFI light curve has no data at one of its four complete events, and the
  remaining three give SDE 7.8 at P = 198.314 d, under the threshold of 9.
  The event depths agree with the 2-min data. So this mode is weak for
  long-period signals with three events near S/N 7 to 10.
- 2-min results are unchanged by the code changes (identical search series
  and vetting output on two stars of the first list).

## Limitations

- TRICERATOPS FPPs are lower bounds (no TRILEGAL background scenarios).
- TESS pixels are 21 arcsec. Nothing here can separate the target from a
  star closer than about 10 arcsec.
- Transits shorter than about an hour are smeared in 30-min sectors; the
  search loses sensitivity to them there.
- Long-period, few-event signals: see the validation note above. Ten of the
  25 stars have 5 sectors or fewer, where anything beyond about 30 d has too
  few transits to pass.
- The literature check is limited to ExoFOP (TOI, CTOI), SPOC TCEs, the
  NASA Exoplanet Archive, the RAVEN catalogue and a web search. One recent
  preprint with K/M-dwarf candidates (arXiv:2612.26493) could only be read
  in part; the TIC IDs of both candidates were not found in it.

## Outcome counts

68 signals on 19 targets (65 periodic TLS peaks with SDE > 9, 3 single dips with S/N >= 7).

| kind | outcome | signals |
|---|---|---|
| periodic | below candidate threshold | 43 |
| periodic | false positive / not credible | 19 |
| periodic | survives automated vetting with warnings | 3 |
| single | false positive / not credible | 3 |

Tests that failed or warned, counted over all vetted signals (a signal can appear under several): systematics 13, depth_snr 10, shape 9, sectors 5, triceratops 4, known_alias 3, coverage 2, background 2, centroid_moments 1, odd_even 1.

## Search summary per target

| TIC | known | P_known (d) | sectors | span (d) | search-cadence scatter (ppm) | TLS peaks SDE>9 | above threshold | single dips S/N>=7 | brightenings S/N>=7 |
|---|---|---|---|---|---|---|---|---|---|
| 348899056 | TOI-7615.01 | 2.1670 | 35 (13/13/9) | 1880 | 1157 | 4 | 1 | 0 | 2 |
| 141610717 | TOI-7890.01 | 33.2969 | 31 (13/12/6) | 1881 | 1042 | 4 | 1 | 0 | 1 |
| 235057120 | TOI-7552.01 | 13.1741 | 20 (9/6/5) | 1853 | 727 | 3 | 1 | 0 | 1 |
| 141524447 | TOI-7526.01 | 33.0185 | 13 (3/4/6) | 1847 | 726 | 2 | 1 | 0 | 0 |
| 323407659 | TOI-7337.01 | 4.2619 | 8 (3/0/5) | 1897 | 953 | 1 | 1 | 0 | 0 |
| 195933415 | TOI-7089.01 | 1.5852 | 8 (1/2/5) | 1873 | 362 | 3 | 2 | 0 | 1 |
| 420191136 | TOI-7171.01 | 23.5367 | 7 (1/0/6) | 1872 | 273 | 2 | 0 | 0 | 0 |
| 58726656 | TOI-6870.01 | 6.6970 | 5 (0/2/3) | 1562 | 523 | 0 | 0 | 0 | 1 |
| 286382849 | TOI-7118.01 | 37.8024 | 5 (0/0/5) | 811 | 705 | 0 | 0 | 0 | 0 |
| 196201652 | TOI-7179.01 | 2.7384 | 5 (0/0/5) | 759 | 659 | 0 | 0 | 0 | 0 |
| 288769849 | TOI-7922.01 | 1.2295 | 3 (0/1/2) | 760 | 587 | 0 | 0 | 0 | 0 |
| 410774020 | TOI-7690.01 | 37.3521 | 9 (4/0/5) | 1897 | 213 | 4 | 0 | 0 | 1 |
| 430930679 | TOI-7030.01 | 2.5604 | 8 (2/0/6) | 1872 | 463 | 8 | 3 | 0 | 0 |
| 160428500 | TOI-7069.01 | 8.7201 | 5 (1/1/3) | 1873 | 644 | 4 | 2 | 0 | 0 |
| 26999884 | TOI-7175.01 | 2.9946 | 5 (2/0/3) | 1846 | 2365 | 3 | 1 | 0 | 0 |
| 410399327 | TOI-7925.01 | 2.6071 | 4 (1/1/2) | 1494 | 573 | 5 | 0 | 1 | 0 |
| 421005422 | TOI-6944.01 | 12.3028 | 4 (1/0/3) | 2571 | 620 | 0 | 0 | 0 | 0 |
| 67181830 | TOI-6912.01 | 7.6378 | 4 (1/0/3) | 1847 | 225 | 0 | 0 | 0 | 0 |
| 259330386 | TOI-6992.01 | 15.1388 | 4 (1/0/3) | 1847 | 674 | 2 | 0 | 0 | 0 |
| 459189798 | TOI-5777.01 | 6.9172 | 10 (3/3/4) | 1523 | 1210 | 6 | 2 | 0 | 0 |
| 271017537 | TOI-7336.01 | 0.5419 | 8 (2/0/6) | 1871 | 237 | 4 | 1 | 0 | 0 |
| 283605976 | TOI-4679.01 | 6.8171 | 8 (1/4/3) | 2624 | 1235 | 1 | 0 | 1 | 1 |
| 453677947 | TOI-3128.01 | 2.3154 | 7 (3/2/2) | 1523 | 1284 | 3 | 2 | 0 | 2 |
| 247906954 | TOI-5125.01 | 5.9096 | 7 (1/3/3) | 2595 | 390 | 3 | 3 | 0 | 0 |
| 116668723 | TOI-5122.01 | 3.3886 | 7 (1/3/3) | 2247 | 432 | 3 | 1 | 1 | 0 |

Sectors: total (30-min / 10-min / 200-s full-frame sectors).

## Periodic signals above threshold: vetting table

`pass` / `warn` / **FAIL** per test; `-` = not applicable or not run (pixel files and TRICERATOPS are only used for signals that fail none of the light-curve tests).

| TIC | signal | P (d) | depth (ppm) | Rp (Re) | N tr | SDE | S/N | known alias | depth snr | odd even | secondary | shape | sectors | systematics | centroid moments | crossmatch | inverted control | difference image | triceratops | FPP | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26999884 | [periodic_it1_short_P2.462d](results/26999884/periodic_it1_short_P2.462d/) | 2.4619 | 2007+-225 | 14.8 | 27 | 16.0 | 8.7 | pass | pass | pass | pass | warn | pass | pass | pass | pass | warn | - | **FAIL** | 0.933 | false positive / not credible |
| 116668723 | [periodic_it1_short_P3.389d](results/116668723/periodic_it1_short_P3.389d/) | 3.3886 | 458+-53 | 3.1 | 33 | 20.4 | 13.8 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | warn | **FAIL** | 0.647 | false positive / not credible |
| 141524447 | [periodic_it1_short_P9.160d](results/141524447/periodic_it1_short_P9.160d/) | 9.1600 | 290+-41 | 2.3 | 23 | 14.3 | 7.3 | pass | pass | pass | pass | pass | pass | warn | pass | pass | pass | pass | warn | 0.033 | survives automated vetting with warnings |
| 141610717 | [periodic_it2_long_P96.730d](results/141610717/periodic_it2_long_P96.730d/) | 96.7297 | 820+-281 | 2.3 | 5 | 10.0 | 7.4 | pass | **FAIL** | - | pass | **FAIL** | warn | pass | pass | pass | - | - | - | - | false positive / not credible |
| 160428500 | [periodic_it1_short_P7.677d](results/160428500/periodic_it1_short_P7.677d/) | 7.6767 | 295+-77 | 1.6 | 12 | 9.2 | 7.9 | pass | **FAIL** | pass | pass | pass | warn | pass | pass | pass | - | - | - | - | false positive / not credible |
| 160428500 | [periodic_it1_long_P15.667d](results/160428500/periodic_it1_long_P15.667d/) | 15.6666 | 689+-228 | 2.4 | 3 | 11.5 | 7.0 | pass | **FAIL** | - | pass | pass | **FAIL** | pass | pass | pass | - | - | - | - | false positive / not credible |
| 195933415 | [periodic_it1_short_P3.061d](results/195933415/periodic_it1_short_P3.061d/) | 3.0606 | 270+-26 | 4.9 | 52 | 12.3 | 14.3 | pass | pass | pass | - | warn | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 195933415 | [periodic_it2_short_P3.141d](results/195933415/periodic_it2_short_P3.141d/) | 3.1409 | 233+-30 | 4.6 | 37 | 11.5 | 9.9 | **FAIL** | pass | pass | - | **FAIL** | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 235057120 | [periodic_it2_long_P125.073d](results/235057120/periodic_it2_long_P125.073d/) | 125.0732 | 961+-377 | 2.3 | 2 | 11.6 | 8.3 | pass | **FAIL** | - | pass | warn | pass | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 247906954 | [periodic_it1_short_P1.874d](results/247906954/periodic_it1_short_P1.874d/) | 1.8740 | 305+-35 | 3.0 | 56 | 14.5 | 21.1 | pass | pass | pass | - | **FAIL** | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 247906954 | [periodic_it2_short_P2.811d](results/247906954/periodic_it2_short_P2.811d/) | 2.8109 | 273+-61 | 2.8 | 21 | 12.9 | 16.3 | pass | **FAIL** | - | - | **FAIL** | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 247906954 | [periodic_it3_short_P4.741d](results/247906954/periodic_it3_short_P4.741d/) | 4.7410 | 391+-74 | 3.3 | 10 | 10.1 | 14.0 | pass | warn | pass | pass | **FAIL** | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 271017537 | [periodic_it1_long_P27.751d](results/271017537/periodic_it1_long_P27.751d/) | 27.7514 | 340+-108 | 1.5 | 4 | 11.6 | 9.9 | pass | **FAIL** | - | pass | warn | **FAIL** | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 323407659 | [periodic_it1_short_P5.810d](results/323407659/periodic_it1_short_P5.810d/) | 5.8104 | 1072+-173 | 9.7 | 25 | 10.3 | 17.8 | pass | warn | pass | pass | **FAIL** | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 348899056 | [periodic_it1_short_P50.679d](results/348899056/periodic_it1_short_P50.679d/) | 50.6795 | 606+-173 | 1.7 | 13 | 12.5 | 7.9 | pass | **FAIL** | pass | pass | **FAIL** | warn | pass | pass | pass | - | - | - | - | false positive / not credible |
| 430930679 | [periodic_it6_short_P9.281d](results/430930679/periodic_it6_short_P9.281d/) | 9.2808 | 244+-60 | 1.3 | 15 | 9.4 | 10.8 | pass | **FAIL** | pass | pass | warn | warn | pass | pass | pass | - | - | - | - | false positive / not credible |
| 430930679 | [periodic_it5_short_P18.649d](results/430930679/periodic_it5_short_P18.649d/) | 18.6490 | 400+-71 | 1.7 | 7 | 10.5 | 9.8 | pass | warn | pass | pass | warn | warn | pass | pass | pass | pass | - | error | - | survives automated vetting with warnings |
| 430930679 | [periodic_it2_long_P35.281d](results/430930679/periodic_it2_long_P35.281d/) | 35.2812 | 910+-236 | 2.5 | 4 | 14.5 | 17.7 | pass | **FAIL** | - | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 453677947 | [periodic_it3_short_P1.158d](results/453677947/periodic_it3_short_P1.158d/) | 1.1579 | 522+-49 | 3.6 | 81 | 25.1 | 7.7 | **FAIL** | pass | **FAIL** | - | warn | pass | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 453677947 | [periodic_it1_short_P1.160d](results/453677947/periodic_it1_short_P1.160d/) | 1.1595 | 503+-49 | 3.6 | 65 | 23.1 | 12.8 | **FAIL** | pass | pass | - | warn | pass | pass | pass | pass | - | - | - | - | false positive / not credible |
| 459189798 | [periodic_it1_short_P2.922d](results/459189798/periodic_it1_short_P2.922d/) | 2.9221 | 611+-73 | 1.8 | 60 | 15.6 | 8.0 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | warn | 0.148 | survives automated vetting with warnings |
| 459189798 | [periodic_it2_long_P68.335d](results/459189798/periodic_it2_long_P68.335d/) | 68.3350 | 1251+-160 | 2.6 | 3 | 10.7 | 7.2 | pass | pass | - | pass | warn | **FAIL** | **FAIL** | - | pass | - | - | - | - | false positive / not credible |

## Single dips (S/N >= 7): vetting table

| TIC | event | sector | t_mid (BTJD) | dur (h) | depth (ppm) | S/N | periodic overlap | known alias | systematics | coverage | sap | background | centroid moments | common mode | sector noise | duration | difference image | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 116668723 | [single_s019_t1824.97](results/116668723/single_s019_t1824.97/) | 19 | 1824.975 | 4.0 | 1168 | - | pass | pass | pass | **FAIL** | pass | **FAIL** | pass | pass | pass | pass | - | false positive / not credible |
| 283605976 | [single_s042_t2463.66](results/283605976/single_s042_t2463.66/) | 42 | 2463.664 | 3.0 | 16071 | - | pass | pass | pass | pass | pass | **FAIL** | **FAIL** | - | pass | pass | - | false positive / not credible |
| 410399327 | [single_s067_t3134.19](results/410399327/single_s067_t3134.19/) | 67 | 3134.193 | 4.0 | 1476 | - | warn | pass | **FAIL** | **FAIL** | pass | pass | pass | warn | pass | pass | - | false positive / not credible |

## Signals listed but not vetted

| TIC | signal | P (d) | depth (ppm) | SDE | S/N | transits | why |
|---|---|---|---|---|---|---|---|
| 348899056 | periodic_it1_long_P778.764d | 778.7643 | 1128 | 11.9 | 0.7 | 1 | below candidate threshold: SDE>9 but S/N=0.7, 1 transits with data |
| 348899056 | periodic_it2_short_P49.279d | 49.2794 | 646 | 10.7 | 6.3 | 12 | below candidate threshold: SDE>9 but S/N=6.3, 12 transits with data |
| 348899056 | periodic_it2_long_P187.722d | 187.7222 | 676 | 9.0 | 5.5 | 6 | below candidate threshold: SDE>9 but S/N=5.5, 6 transits with data |
| 141610717 | periodic_it1_long_P251.790d | 251.7898 | 856 | 11.4 | 8.1 | 2 | below candidate threshold: SDE>9 but S/N=8.1, 2 transits with data |
| 141610717 | periodic_it3_long_P145.282d | 145.2815 | 793 | 10.9 | 6.8 | 4 | below candidate threshold: SDE>9 but S/N=6.8, 4 transits with data |
| 141610717 | periodic_it4_short_P1.599d | 1.5985 | 213 | 9.0 | 5.7 | 286 | below candidate threshold: SDE>9 but S/N=5.7, 286 transits with data |
| 235057120 | periodic_it1_long_P737.607d | 737.6074 | 796 | 15.1 | 5.7 | 2 | below candidate threshold: SDE>9 but S/N=5.7, 2 transits with data |
| 235057120 | periodic_it3_short_P23.971d | 23.9709 | 233 | 10.6 | 5.5 | 16 | below candidate threshold: SDE>9 but S/N=5.5, 16 transits with data |
| 141524447 | periodic_it1_long_P298.353d | 298.3526 | 1175 | 9.6 | 5.1 | 2 | below candidate threshold: SDE>9 but S/N=5.1, 2 transits with data |
| 195933415 | periodic_it3_short_P12.435d | 12.4355 | 316 | 10.5 | 4.4 | 7 | below candidate threshold: SDE>9 but S/N=4.4, 7 transits with data |
| 420191136 | periodic_it1_short_P1.844d | 1.8443 | 56 | 10.0 | 6.8 | 73 | below candidate threshold: SDE>9 but S/N=6.8, 73 transits with data |
| 420191136 | periodic_it2_short_P1.847d | 1.8466 | 78 | 9.8 | 4.0 | 32 | below candidate threshold: SDE>9 but S/N=4.0, 32 transits with data |
| 410774020 | periodic_it1_long_P78.044d | 78.0441 | 410 | 11.1 | 5.2 | 3 | below candidate threshold: SDE>9 but S/N=5.2, 3 transits with data |
| 410774020 | periodic_it2_long_P24.680d | 24.6800 | 175 | 11.2 | 5.0 | 4 | below candidate threshold: SDE>9 but S/N=5.0, 4 transits with data |
| 410774020 | periodic_it2_short_P3.767d | 3.7674 | 70 | 9.4 | 5.3 | 44 | below candidate threshold: SDE>9 but S/N=5.3, 44 transits with data |
| 410774020 | periodic_it3_short_P6.911d | 6.9106 | 136 | 10.6 | 4.9 | 19 | below candidate threshold: SDE>9 but S/N=4.9, 19 transits with data |
| 160428500 | periodic_it2_long_P12.348d | 12.3482 | 465 | 10.1 | 6.3 | 6 | below candidate threshold: SDE>9 but S/N=6.3, 6 transits with data |
| 160428500 | periodic_it3_long_P33.586d | 33.5861 | 936 | 10.8 | 6.3 | 3 | below candidate threshold: SDE>9 but S/N=6.3, 3 transits with data |
| 26999884 | periodic_it2_short_P2.462d | 2.4619 | 2262 | 13.7 | 6.9 | 4 | below candidate threshold: SDE>9 but S/N=6.9, 4 transits with data |
| 26999884 | periodic_it3_short_P2.462d | 2.4619 | 2065 | 13.7 | 6.4 | 22 | below candidate threshold: SDE>9 but S/N=6.4, 22 transits with data |
| 410399327 | periodic_it1_long_P28.773d | 28.7731 | 865 | 14.3 | 10.6 | 2 | below candidate threshold: SDE>9 but S/N=10.6, 2 transits with data |
| 410399327 | periodic_it2_long_P29.709d | 29.7092 | 694 | 9.6 | 3.2 | 4 | below candidate threshold: SDE>9 but S/N=3.2, 4 transits with data |
| 410399327 | periodic_it2_short_P2.899d | 2.8993 | 267 | 9.0 | 4.9 | 20 | below candidate threshold: SDE>9 but S/N=4.9, 20 transits with data |
| 410399327 | periodic_it3_short_P0.886d | 0.8864 | 193 | 9.6 | 5.3 | 66 | below candidate threshold: SDE>9 but S/N=5.3, 66 transits with data |
| 410399327 | periodic_it4_short_P1.068d | 1.0681 | 231 | 10.6 | 5.0 | 46 | below candidate threshold: SDE>9 but S/N=5.0, 46 transits with data |
| 259330386 | periodic_it1_short_P5.886d | 5.8861 | 255 | 9.3 | 6.5 | 10 | below candidate threshold: SDE>9 but S/N=6.5, 10 transits with data |
| 259330386 | periodic_it2_short_P1.821d | 1.8209 | 451 | 9.1 | 4.7 | 28 | below candidate threshold: SDE>9 but S/N=4.7, 28 transits with data |
| 459189798 | periodic_it1_long_P358.411d | 358.4107 | 1298 | 11.9 | 4.9 | 0 | below candidate threshold: SDE>9 but S/N=4.9, 0 transits with data |
| 459189798 | periodic_it2_short_P16.124d | 16.1241 | 848 | 14.9 | 6.7 | 11 | below candidate threshold: SDE>9 but S/N=6.7, 11 transits with data |
| 459189798 | periodic_it3_short_P9.676d | 9.6764 | 451 | 10.1 | 6.0 | 16 | below candidate threshold: SDE>9 but S/N=6.0, 16 transits with data |
| 459189798 | periodic_it3_long_P90.871d | 90.8712 | 1135 | 10.0 | 4.6 | 4 | below candidate threshold: SDE>9 but S/N=4.6, 4 transits with data |
| 271017537 | periodic_it2_long_P79.221d | 79.2207 | 333 | 9.4 | 6.7 | 2 | below candidate threshold: SDE>9 but S/N=6.7, 2 transits with data |
| 271017537 | periodic_it3_short_P7.915d | 7.9153 | 139 | 9.3 | 4.8 | 14 | below candidate threshold: SDE>9 but S/N=4.8, 14 transits with data |
| 271017537 | periodic_it4_short_P1.657d | 1.6566 | 73 | 10.3 | 5.4 | 75 | below candidate threshold: SDE>9 but S/N=5.4, 75 transits with data |
| 283605976 | periodic_it1_long_P254.496d | 254.4957 | 20680 | 12.9 | 37.5 | 1 | below candidate threshold: SDE>9 but S/N=37.5, 1 transits with data |
| 453677947 | periodic_it2_short_P2.316d | 2.3155 | 430 | 24.6 | 4.9 | 32 | below candidate threshold: SDE>9 but S/N=4.9, 32 transits with data |
| 116668723 | periodic_it1_long_P725.274d | 725.2739 | 1122 | 9.8 | 3.3 | 1 | below candidate threshold: SDE>9 but S/N=3.3, 1 transits with data |
| 116668723 | periodic_it2_short_P8.316d | 8.3160 | 337 | 11.0 | 6.2 | 13 | below candidate threshold: SDE>9 but S/N=6.2, 13 transits with data |
| 430930679 | periodic_it1_long_P189.282d | 189.2825 | 1361 | 15.8 | 11.6 | 2 | below candidate threshold: SDE>9 but S/N=11.6, 2 transits with data |
| 430930679 | periodic_it3_long_P38.864d | 38.8640 | 2120 | 14.6 | 16.0 | 1 | below candidate threshold: SDE>9 but S/N=16.0, 1 transits with data |
| 430930679 | periodic_it4_long_P191.073d | 191.0725 | 1022 | 19.8 | 7.4 | 1 | below candidate threshold: SDE>9 but S/N=7.4, 1 transits with data |
| 430930679 | periodic_it5_long_P44.807d | 44.8070 | 992 | 10.5 | 12.1 | 1 | below candidate threshold: SDE>9 but S/N=12.1, 1 transits with data |
| 430930679 | periodic_it6_long_P115.147d | 115.1474 | 767 | 13.1 | 12.8 | 1 | below candidate threshold: SDE>9 but S/N=12.8, 1 transits with data |

## Signal by signal

### TIC 26999884 - periodic_it1_short_P2.462d

P = 2.46189 d, T0 = 1766.7409 BTJD, duration 0.7 h, depth 2007 +- 225 ppm, 27 transits, SDE 16.0, TLS S/N 8.7; host of TOI-7175.01.

**Verdict:** **Noise on a pulsating star.** The host is flagged as pulsating (search-cadence scatter 2365 ppm). The inverted light curve gives a fake signal that is stronger than this one (P = 2.52 d, SDE 16.5 against 16.0), the duration does not fit the star's density, and TRICERATOPS gives FPP 0.93.

- `known_alias`: pass - period ratio to the known planet 0.8221: not a low-order alias
- `depth_snr`: pass - depth from 27 individual transits 2007+-225 ppm (error includes transit-to-transit scatter, chi2_red=1.9): 8.9 sigma; TLS S/N 8.7
- `odd_even`: pass - odd 1971+-347 ppm, even 2034+-306 ppm (0.1 sigma)
- `secondary`: pass - phase 0.5: -1581 ppm (-1.6 sigma); deepest other dip 1605 ppm at phase -0.49 (1.6 sigma, expected max from noise ~2.9)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.057) is as good as any (dchi2=4.8); no fit with stellar density within x2 of TIC (0.06 rho_sun) is acceptable (dchi2=147.8; non-grazing fit wants 16.72): large eccentricity, or the transit is on a different star
- `sectors`: pass - 5/5 sectors show a dip; chi2_red=2.33; max sector share 46%; S/N 12.2 -> 8.5 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 47% near gap edges (unweighted share of epochs near either: 41%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.043+-0.054, dy=+0.099+-0.082 mpx (1.4 sigma); implied source offset 1+-1 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: warn - strongest fake 'transit' in the inverted light curve (short-period regime): P=2.52 d, SDE 16.5, S/N 9.1, 22 events; this signal: SDE 16.0, S/N 8.7 -> NOT clearly stronger than what noise alone produces in this light curve
- `difference_image`: - - signal too weak at pixel level with 4 sectors / 26 dump-free events combined (difference-image detection 4.0 sigma, needs 4.0; depth at target 1280+-336 ppm); no localisation
- `triceratops`: **FAIL** - FPP=0.933+-0.036, NFPP=0.0502 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/26999884/periodic_it1_short_P2.462d/`

### TIC 116668723 - periodic_it1_short_P3.389d

P = 3.38860 d, T0 = 1818.6623 BTJD, duration 0.8 h, depth 458 +- 53 ppm, 33 transits, SDE 20.4, TLS S/N 13.8; host of TOI-5122.01.

**Verdict:** **Known feature of the TOI, not a new signal.** Same period as TOI-5122.01 (3.38860 d), offset by 0.554 in phase, 458 +- 53 ppm, 0.8 h. The TOI's ExoFOP comment already reads "possible secondary not at half phase; possible eccentric NEB/BEB". This is that secondary, detected at 8.6 sigma: it supports the eclipsing-binary reading of TOI-5122.01. The difference image puts the source 12 +- 4 arcsec from the target and cannot exclude one neighbour.

- `known_alias`: pass - period is within 1% of 1:1 x the known planet's period, but the transit epochs do not coincide (offset 1.5 d, tolerance 0.1 d): not the known signal
- `depth_snr`: pass - depth from 33 individual transits 458+-53 ppm (error includes transit-to-transit scatter, chi2_red=1.8): 8.6 sigma; TLS S/N 13.8
- `odd_even`: pass - odd 397+-85 ppm, even 503+-68 ppm (1.0 sigma)
- `secondary`: pass - phase 0.5: -57 ppm (-1.6 sigma); deepest other dip 141 ppm at phase -0.21 (3.9 sigma, expected max from noise ~3.0)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.78, Rp/Rs=0.026) is as good as any (dchi2=0.2); duration consistent with the TIC stellar density (0.48 rho_sun; fit with rho=0.32, b=1.13 within dchi2=0.1 of the best)
- `sectors`: pass - 7/7 sectors show a dip; chi2_red=1.82; max sector share 24%; S/N 11.4 -> 9.6 without the strongest sector
- `systematics`: pass - 3% of signal near dumps, 20% near gap edges (unweighted share of epochs near either: 27%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.115+-0.066, dy=-0.026+-0.078 mpx (1.8 sigma); implied source offset 5+-5 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: pass - strongest fake 'transit' in the inverted light curve (short-period regime): P=1.04 d, SDE 8.5, S/N 5.3, 109 events; this signal: SDE 20.4, S/N 13.8 -> stronger than the noise peaks of this light curve
- `difference_image`: warn - difference images (6 sectors, 33 dump-free transits, 6.9 sigma): best source position 12 arcsec from target (1-sigma radius ~4 arcsec); target position dchi2=8.4 (off-target threshold 11.8); depth at target 449+-72 ppm (correlated-noise inflation x1.0); leave-one-sector-out scatter of the position 18 arcsec; on target within 3 sigma but 1 neighbour(s) bright enough to cause the signal cannot be excluded (nearest at 4 arcsec)
- `triceratops`: **FAIL** - FPP=0.647+-0.036, NFPP=0.00493 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/116668723/periodic_it1_short_P3.389d/`

### TIC 116668723 - single_s019_t1824.97

Single dip at 1824.975 BTJD (sector 19), duration 4.0 h, depth 1168 ppm, S/N -; host of TOI-5122.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=725.27 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: **FAIL** - data coverage in/left/right = 0.75/1.00/1.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 1113 ppm vs PDCSAP 1168 ppm
- `background`: **FAIL** - background changes by +29.8 e-/s during the event (+9.1 sigma)
- `centroid_moments`: pass - centroid shift col +0.20 mpx (+0.8 sigma), row -0.93 mpx (-0.5 sigma)
- `common_mode`: pass - 0/11 other targets show a >3 sigma dip at the same time (max 1.2 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 5 d (longer if grazing)
- `difference_image`: - - not run: coverage, background
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/116668723/single_s019_t1824.97/`

### TIC 141524447 - periodic_it1_short_P9.160d

P = 9.15997 d, T0 = 1819.9882 BTJD, duration 3.2 h, depth 290 +- 41 ppm, 23 transits, SDE 14.3, TLS S/N 7.3; host of TOI-7526.01.

**Verdict:** **Credible candidate, weaker than the one above.**

Ephemeris: P = 9.1600 +- 0.0011 d, T0 = BJD 2458819.9882 (BTJD 1819.9882), duration 3.25 h, depth 290 +- 41 ppm (7.1 sigma from 23 individual transits; TLS SDE 14.3). Star: F dwarf, 1.25 R_Sun, 6185 K, Tmag 11.0, about 300 pc. If on the target: 2.3 R_Earth, a = 0.091 au, about 250 times Earth's insolation. The known candidate TOI-7526.01 orbits at 33.02 d (period ratio 3.60). The CTOI on this star (Montalto 2022) is that 33 d signal, not this one.

What is solid:

- **Strictly periodic over 5 years.** A fit to sectors 19-53 only (5.0 sigma, 15 transits) predicts the times in sectors 59-86 to about 1 h; the 8 transits there give 359 +- 59 ppm (6.1 sigma), the deepest phase in those sectors is 0.2 h from the prediction, and no other phase is as deep.
- **All 13 sectors show a dip**, consistent with one depth (chi2 = 13.9 for 12, p = 0.31); 30-min, 10-min and 200-s sectors give 242 +- 60, 233 +- 63, 378 +- 59 ppm.
- **Not made by one reduction.** SAP flux: 320 +- 44 ppm. Detrending windows 0.5 to 3 d: 323 to 348 ppm. QLP light curves (11 sectors): 320 +- 62 ppm, 5.2 sigma.
- **On target.** Centroid offset 2 +- 5 arcsec. Difference images (10 sectors, 5.3 sigma): source 9 arcsec from the target, 1-sigma radius 11 arcsec; the nearest star bright enough to matter is 30 arcsec away (TIC 141524445, Tmag 16.7).
- **Shape and controls.** Odd/even agree (283 +- 52, 301 +- 66 ppm), no secondary, not V-shaped, duration consistent with the star's density, nothing comparable in the inverted light curve, 372 other trial periods reach at most 4.5 sigma against 7.6.
- TRICERATOPS: FPP 0.033, NFPP 0.0006 (lower bounds); 77 % planet on the target, 23 % planet on an unresolved companion.
- Not in the ExoFOP TOI or CTOI tables (2026-12-17), no SPOC TCEs exist for this star, not in the RAVEN catalogue.

What is open:

- **Significance.** 7 sigma is a detection, not a strong one. In the first list, signals at 5 to 6 sigma that passed the shape tests turned out to be noise. What sets this one apart is the prediction test and the 13 of 13 sectors.
- The automated warning "period close to 1/3 of a sector" does not hold up: the transits fall at all positions within the spacecraft orbits, and a sector-locked artefact would not keep phase across sectors that are years apart.
- Unresolved stars within about 10 arcsec cannot be tested with TESS.

Reasonable to submit as a CTOI with the significance stated plainly. It would be the inner companion of the 33 d candidate.

Follow-up numbers: `results/141524447/periodic_it1_short_P9.160d/followup.json`, produced by `scripts/07_followup_ffi.py`.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `known_alias`: pass - period ratio to the known planet 0.2774: not a low-order alias
- `depth_snr`: pass - depth from 23 individual transits 290+-41 ppm (error includes transit-to-transit scatter, chi2_red=0.7): 7.1 sigma; TLS S/N 7.3
- `odd_even`: pass - odd 283+-52 ppm, even 301+-66 ppm (0.2 sigma)
- `secondary`: pass - phase 0.5: 4 ppm (+0.1 sigma); deepest other dip 92 ppm at phase +0.18 (2.2 sigma, expected max from noise ~2.9)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.72, Rp/Rs=0.020) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (0.61 rho_sun; fit with rho=0.38, b=0.72 within dchi2=0.0 of the best)
- `sectors`: pass - 13/13 sectors show a dip; chi2_red=0.88; max sector share 12%; S/N 7.1 -> 6.5 without the strongest sector
- `systematics`: warn - 0% of signal near dumps, 11% near gap edges (unweighted share of epochs near either: 13%); period is close to 1/3 x sector (27.4 d)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.006+-0.043, dy=-0.033+-0.046 mpx (0.7 sigma); implied source offset 2+-5 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: pass - no brightening 'signal' with SDE > 9 in the short-period regime of the inverted light curve
- `difference_image`: pass - difference images (10 sectors, 21 dump-free transits, 5.3 sigma): best source position 9 arcsec from target (1-sigma radius ~11 arcsec); target position dchi2=1.4 (off-target threshold 11.8); depth at target 325+-63 ppm (correlated-noise inflation x1.0); leave-one-sector-out scatter of the position 27 arcsec; consistent with the target, all capable neighbours excluded at 3 sigma
- `triceratops`: warn - FPP=0.0329+-0.0016, NFPP=0.000578 -> likely planet range (FPP<0.5, NFPP<1e-3) [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/141524447/periodic_it1_short_P9.160d/`

### TIC 141610717 - periodic_it2_long_P96.730d

P = 96.72970 d, T0 = 1421.8469 BTJD, duration 8.3 h, depth 820 +- 281 ppm, 5 transits, SDE 10.0, TLS S/N 7.4; host of TOI-7890.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 2.9051: not a low-order alias
- `depth_snr`: **FAIL** - depth from 5 individual transits 820+-281 ppm (error includes transit-to-transit scatter, chi2_red=10.5): 2.9 sigma; TLS S/N 7.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 4 even)
- `secondary`: pass - phase 0.5: -13 ppm (-0.1 sigma); deepest other dip 328 ppm at phase -0.14 (3.3 sigma, expected max from noise ~3.3)
- `shape`: **FAIL** - V-shaped: grazing fit (b=0.99) preferred by dchi2=12.0; no fit with stellar density within x2 of TIC (1.69 rho_sun) is acceptable (dchi2=89.4; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=10.5)
- `systematics`: pass - 0% of signal near dumps, 45% near gap edges (unweighted share of epochs near either: 60%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.226+-0.219, dy=-0.157+-0.325 mpx (1.1 sigma); implied source offset 7+-10 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape
- `triceratops`: - - not run: failed depth_snr, shape

Plots and parameters: `results/141610717/periodic_it2_long_P96.730d/`

### TIC 160428500 - periodic_it1_short_P7.677d

P = 7.67675 d, T0 = 1716.4772 BTJD, duration 4.6 h, depth 295 +- 77 ppm, 12 transits, SDE 9.2, TLS S/N 7.9; host of TOI-7069.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.8803: not a low-order alias
- `depth_snr`: **FAIL** - depth from 12 individual transits 295+-77 ppm (error includes transit-to-transit scatter, chi2_red=3.4): 3.8 sigma; TLS S/N 7.9 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 289+-97 ppm, even 306+-142 ppm (0.1 sigma)
- `secondary`: pass - phase 0.5: -32 ppm (-0.6 sigma); deepest other dip 97 ppm at phase -0.38 (1.7 sigma, expected max from noise ~2.7)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.09, Rp/Rs=0.019) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (1.56 rho_sun; fit with rho=0.78, b=0.01 within dchi2=4.2 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=6.7)
- `systematics`: pass - 0% of signal near dumps, 36% near gap edges (unweighted share of epochs near either: 42%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.004+-0.054, dy=+0.009+-0.054 mpx (0.2 sigma); implied source offset 1+-5 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 4 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/160428500/periodic_it1_short_P7.677d/`

### TIC 160428500 - periodic_it1_long_P15.667d

P = 15.66665 d, T0 = 1725.6224 BTJD, duration 2.1 h, depth 689 +- 228 ppm, 3 transits, SDE 11.5, TLS S/N 7.0; host of TOI-7069.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.7966: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 689+-228 ppm (error includes transit-to-transit scatter, chi2_red=2.9): 3.0 sigma; TLS S/N 7.0 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: 159 ppm (+1.4 sigma); deepest other dip 318 ppm at phase -0.14 (2.9 sigma, expected max from noise ~3.2)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.35, Rp/Rs=0.025) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (1.56 rho_sun; fit with rho=0.78, b=0.01 within dchi2=3.5 of the best)
- `sectors`: **FAIL** - sector 83 carries 58% of the signal; one transit (t=3574.29) carries 58% of the signal
- `systematics`: pass - 0% of signal near dumps, 42% near gap edges (unweighted share of epochs near either: 67%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.151+-0.215, dy=+0.137+-0.186 mpx (1.0 sigma); implied source offset 6+-9 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 4 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors
- `triceratops`: - - not run: failed depth_snr, sectors

Plots and parameters: `results/160428500/periodic_it1_long_P15.667d/`

### TIC 195933415 - periodic_it1_short_P3.061d

P = 3.06057 d, T0 = 1712.0419 BTJD, duration 8.8 h, depth 270 +- 26 ppm, 52 transits, SDE 12.3, TLS S/N 14.3; host of TOI-7089.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.9307: not a low-order alias
- `depth_snr`: pass - depth from 52 individual transits 270+-26 ppm (error includes transit-to-transit scatter, chi2_red=8.5): 10.4 sigma; TLS S/N 14.3
- `odd_even`: pass - odd 286+-40 ppm, even 254+-33 ppm (0.6 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.016) is as good as any (dchi2=185.0); no fit with stellar density within x2 of TIC (0.15 rho_sun) is acceptable (dchi2=911.2; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=38.5)
- `systematics`: **FAIL** - 71% of the signal comes from transits next to momentum dumps (0%) or gap edges (71%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.044+-0.069, dy=-0.041+-0.092 mpx (0.8 sigma); implied source offset 5+-9 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 10 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed systematics
- `triceratops`: - - not run: failed systematics

Plots and parameters: `results/195933415/periodic_it1_short_P3.061d/`

### TIC 195933415 - periodic_it2_short_P3.141d

P = 3.14092 d, T0 = 1714.4662 BTJD, duration 9.0 h, depth 233 +- 30 ppm, 37 transits, SDE 11.5, TLS S/N 9.9; host of TOI-7089.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: **FAIL** - period is 2:1 x the known planet's period (1.58520 d) and the transit epochs coincide (offset 8.3 h): the known signal again (residual, or the known planet's true period is a sub-multiple of the catalog value)
- `depth_snr`: pass - depth from 37 individual transits 233+-30 ppm (error includes transit-to-transit scatter, chi2_red=8.2): 7.8 sigma; TLS S/N 9.9
- `odd_even`: pass - odd 210+-42 ppm, even 255+-44 ppm (0.7 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.11) preferred by dchi2=92.4; no fit with stellar density within x2 of TIC (0.15 rho_sun) is acceptable (dchi2=390.4; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=29.1)
- `systematics`: **FAIL** - 84% of the signal comes from transits next to momentum dumps (3%) or gap edges (84%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.058+-0.098, dy=+0.223+-0.132 mpx (1.8 sigma); implied source offset 21+-15 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 10 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed known_alias, shape, systematics
- `triceratops`: - - not run: failed known_alias, shape, systematics

Plots and parameters: `results/195933415/periodic_it2_short_P3.141d/`

### TIC 235057120 - periodic_it2_long_P125.073d

P = 125.07322 d, T0 = 1382.9530 BTJD, duration 15.3 h, depth 961 +- 377 ppm, 2 transits, SDE 11.6, TLS S/N 8.3; host of TOI-7552.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 9.4939: not a low-order alias
- `depth_snr`: **FAIL** - depth from 2 individual transits 961+-377 ppm (error includes transit-to-transit scatter, chi2_red=30.2): 2.5 sigma; TLS S/N 8.3 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 1 even)
- `secondary`: pass - phase 0.5: 22 ppm (+0.3 sigma); deepest other dip 361 ppm at phase -0.24 (4.6 sigma, expected max from noise ~3.2)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.37, Rp/Rs=0.030) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (2.47 rho_sun) is acceptable (dchi2=148.9; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: pass - 2/2 sectors show a dip; chi2_red=30.17; max sector share 66%; S/N 14.0 -> 6.5 without the strongest sector
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `centroid_moments`: pass - in-transit centroid shift dx=-0.274+-0.215, dy=-0.025+-0.105 mpx (1.3 sigma); implied source offset 6+-5 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/235057120/periodic_it2_long_P125.073d/`

### TIC 247906954 - periodic_it1_short_P1.874d

P = 1.87401 d, T0 = 1469.8264 BTJD, duration 5.4 h, depth 305 +- 35 ppm, 56 transits, SDE 14.5, TLS S/N 21.1; host of TOI-5125.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.3171: not a low-order alias
- `depth_snr`: pass - depth from 56 individual transits 305+-35 ppm (error includes transit-to-transit scatter, chi2_red=11.7): 8.6 sigma; TLS S/N 21.1
- `odd_even`: pass - odd 272+-50 ppm, even 342+-50 ppm (1.0 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: **FAIL** - V-shaped: grazing fit (b=0.99) preferred by dchi2=81.3; no fit with stellar density within x2 of TIC (0.38 rho_sun) is acceptable (dchi2=610.5; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=16.4)
- `systematics`: **FAIL** - 78% of the signal comes from transits next to momentum dumps (3%) or gap edges (77%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.101+-0.057, dy=+0.027+-0.075 mpx (1.8 sigma); implied source offset 7+-6 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 3 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed shape, systematics
- `triceratops`: - - not run: failed shape, systematics

Plots and parameters: `results/247906954/periodic_it1_short_P1.874d/`

### TIC 247906954 - periodic_it2_short_P2.811d

P = 2.81093 d, T0 = 1468.9654 BTJD, duration 7.8 h, depth 273 +- 61 ppm, 21 transits, SDE 12.9, TLS S/N 16.3; host of TOI-5125.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.4757: not a low-order alias
- `depth_snr`: **FAIL** - depth from 21 individual transits 273+-61 ppm (error includes transit-to-transit scatter, chi2_red=17.1): 4.4 sigma; TLS S/N 16.3 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (0 odd, 21 even)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.11) preferred by dchi2=43.4; no fit with stellar density within x2 of TIC (0.38 rho_sun) is acceptable (dchi2=191.7; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=19.5)
- `systematics`: **FAIL** - 69% of the signal comes from transits next to momentum dumps (1%) or gap edges (69%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.465+-0.221, dy=+0.434+-0.426 mpx (2.3 sigma); implied source offset 49+-37 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 3 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, systematics
- `triceratops`: - - not run: failed depth_snr, shape, systematics

Plots and parameters: `results/247906954/periodic_it2_short_P2.811d/`

### TIC 247906954 - periodic_it3_short_P4.741d

P = 4.74105 d, T0 = 1469.6212 BTJD, duration 7.5 h, depth 391 +- 74 ppm, 10 transits, SDE 10.1, TLS S/N 14.0; host of TOI-5125.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.8023: not a low-order alias
- `depth_snr`: warn - depth from 10 individual transits 391+-74 ppm (error includes transit-to-transit scatter, chi2_red=12.3): 5.3 sigma; TLS S/N 14.0
- `odd_even`: pass - odd 389+-146 ppm, even 392+-91 ppm (0.0 sigma)
- `secondary`: pass - phase 0.5: 24 ppm (+0.4 sigma); deepest other dip 105 ppm at phase +0.17 (1.8 sigma, expected max from noise ~2.2)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.13) preferred by dchi2=23.3; no fit with stellar density within x2 of TIC (0.38 rho_sun) is acceptable (dchi2=117.0; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=10.2)
- `systematics`: **FAIL** - 100% of the signal comes from transits next to momentum dumps (0%) or gap edges (100%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.197+-0.175, dy=-0.681+-0.422 mpx (2.0 sigma); implied source offset 38+-25 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 3 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed shape, systematics
- `triceratops`: - - not run: failed shape, systematics

Plots and parameters: `results/247906954/periodic_it3_short_P4.741d/`

### TIC 271017537 - periodic_it1_long_P27.751d

P = 27.75143 d, T0 = 1792.4708 BTJD, duration 6.1 h, depth 340 +- 108 ppm, 4 transits, SDE 11.6, TLS S/N 9.9; host of TOI-7336.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 51.2154: not a low-order alias
- `depth_snr`: **FAIL** - depth from 4 individual transits 340+-108 ppm (error includes transit-to-transit scatter, chi2_red=15.1): 3.1 sigma; TLS S/N 9.9 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 3 even)
- `secondary`: pass - phase 0.5: 34 ppm (+1.2 sigma); deepest other dip 61 ppm at phase -0.15 (2.1 sigma, expected max from noise ~3.0)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.51, Rp/Rs=0.018) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.83 rho_sun) is acceptable (dchi2=64.3; non-grazing fit wants 0.05): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 85 carries 54% of the signal; one transit (t=3624.07) carries 54% of the signal; per-sector depths inconsistent (chi2_red=15.1)
- `systematics`: **FAIL** - 100% of the signal comes from transits next to momentum dumps (0%) or gap edges (100%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.833+-0.357, dy=+0.207+-0.460 mpx (2.4 sigma); implied source offset 53+-36 arcsec
- `crossmatch`: warn - 4 catalogued EB(s) within 3 arcmin (period does not match): VSX Gaia DR3 2209479340550549504 P=0.370273 at 142.4 arcsec, VSX Gaia DR3 2209479576780466432 P=0.8561 at 159.2 arcsec, Gaia-DR3-EB 2209479340550549504 P=0.3702728102707075 at 142.4 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, sectors, systematics

Plots and parameters: `results/271017537/periodic_it1_long_P27.751d/`

### TIC 283605976 - single_s042_t2463.66

Single dip at 2463.664 BTJD (sector 42), duration 3.0 h, depth 16071 ppm, S/N -; host of TOI-4679.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=254.50 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: pass - data coverage in/left/right = 0.94/0.83/1.00
- `sap`: pass - SAP depth 15462 ppm vs PDCSAP 16071 ppm
- `background`: **FAIL** - background changes by +50.3 e-/s during the event (+8.2 sigma)
- `centroid_moments`: **FAIL** - centroid shift col -2.77 mpx (-7.2 sigma), row -4.45 mpx (-4.3 sigma)
- `common_mode`: - - no other target observed at that time
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 2 d (longer if grazing)
- `difference_image`: - - not run: background, centroid_moments
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/283605976/single_s042_t2463.66/`

### TIC 323407659 - periodic_it1_short_P5.810d

P = 5.81036 d, T0 = 1740.8238 BTJD, duration 3.9 h, depth 1072 +- 173 ppm, 25 transits, SDE 10.3, TLS S/N 17.8; host of TOI-7337.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.3633: not a low-order alias
- `depth_snr`: warn - depth from 25 individual transits 1072+-173 ppm (error includes transit-to-transit scatter, chi2_red=19.5): 6.2 sigma; TLS S/N 17.8
- `odd_even`: pass - odd 959+-220 ppm, even 1222+-281 ppm (0.7 sigma)
- `secondary`: pass - phase 0.5: -138 ppm (-0.6 sigma); deepest other dip 464 ppm at phase -0.06 (1.9 sigma, expected max from noise ~2.6)
- `shape`: **FAIL** - V-shaped: grazing fit (b=0.96) preferred by dchi2=19.4; duration consistent with the TIC stellar density (0.07 rho_sun; fit with rho=0.04, b=0.93 within dchi2=5.8 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=20.7)
- `systematics`: **FAIL** - 73% of the signal comes from transits next to momentum dumps (0%) or gap edges (73%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.299+-0.199, dy=-0.067+-0.063 mpx (1.8 sigma); implied source offset 6+-4 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed shape, systematics
- `triceratops`: - - not run: failed shape, systematics

Plots and parameters: `results/323407659/periodic_it1_short_P5.810d/`

### TIC 348899056 - periodic_it1_short_P50.679d

P = 50.67947 d, T0 = 1360.9212 BTJD, duration 11.1 h, depth 606 +- 173 ppm, 13 transits, SDE 12.5, TLS S/N 7.9; host of TOI-7615.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 23.3868: not a low-order alias
- `depth_snr`: **FAIL** - depth from 13 individual transits 606+-173 ppm (error includes transit-to-transit scatter, chi2_red=11.8): 3.5 sigma; TLS S/N 7.9 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 723+-301 ppm, even 465+-139 ppm (0.8 sigma)
- `secondary`: pass - phase 0.5: 98 ppm (+1.2 sigma); deepest other dip 166 ppm at phase -0.18 (2.1 sigma, expected max from noise ~3.0)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.08) preferred by dchi2=12.8; no fit with stellar density within x2 of TIC (2.44 rho_sun) is acceptable (dchi2=75.7; non-grazing fit wants 0.04): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=11.8)
- `systematics`: pass - 0% of signal near dumps, 48% near gap edges (unweighted share of epochs near either: 31%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.015+-0.181, dy=+0.110+-0.081 mpx (1.4 sigma); implied source offset 4+-7 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape
- `triceratops`: - - not run: failed depth_snr, shape

Plots and parameters: `results/348899056/periodic_it1_short_P50.679d/`

### TIC 410399327 - single_s067_t3134.19

Single dip at 3134.193 BTJD (sector 67), duration 4.0 h, depth 1476 ppm, S/N -; host of TOI-7925.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: warn - event coincides with a transit of periodic signal(s) P=1.068 d; the periodic search reported this dip as part of a 2-event peak at P=28.77 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.75/0.58/1.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 1413 ppm vs PDCSAP 1476 ppm
- `background`: pass - background changes by -31.5 e-/s during the event (-1.3 sigma)
- `centroid_moments`: pass - centroid shift col -1.35 mpx (-0.6 sigma), row +0.11 mpx (+0.1 sigma)
- `common_mode`: warn - 1/19 other targets show a >3 sigma dip at the same time (max 3.7 sigma; 1 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 17 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/410399327/single_s067_t3134.19/`

### TIC 430930679 - periodic_it6_short_P9.281d

P = 9.28084 d, T0 = 1739.9030 BTJD, duration 6.5 h, depth 244 +- 60 ppm, 15 transits, SDE 9.4, TLS S/N 10.8; host of TOI-7030.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 3.6247: not a low-order alias
- `depth_snr`: **FAIL** - depth from 15 individual transits 244+-60 ppm (error includes transit-to-transit scatter, chi2_red=6.6): 4.1 sigma; TLS S/N 10.8 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 228+-91 ppm, even 273+-67 ppm (0.4 sigma)
- `secondary`: pass - phase 0.5: -38 ppm (-0.9 sigma); deepest other dip 112 ppm at phase -0.06 (2.5 sigma, expected max from noise ~2.6)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.020) is as good as any (dchi2=15.2); no fit with stellar density within x2 of TIC (1.67 rho_sun) is acceptable (dchi2=189.7; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=9.6)
- `systematics`: pass - 0% of signal near dumps, 14% near gap edges (unweighted share of epochs near either: 27%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.006+-0.046, dy=+0.025+-0.042 mpx (0.6 sigma); implied source offset 2+-5 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 4 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/430930679/periodic_it6_short_P9.281d/`

### TIC 430930679 - periodic_it5_short_P18.649d

P = 18.64898 d, T0 = 1755.5386 BTJD, duration 14.1 h, depth 400 +- 71 ppm, 7 transits, SDE 10.5, TLS S/N 9.8; host of TOI-7030.01.

**Verdict:** **Not credible.** Seven dips of 14 h with very unequal depths (chi2_red = 10.6 between transits and between sectors), found only in the fifth search pass. No transit model with a stellar density near the catalogue value fits. One other phase of the fold has a 4.2-sigma dip, which says the light curve has structure on this timescale. The difference images cannot see it (2.2 sigma). The TOI comment for this star says "visual binary; crowded field". TRICERATOPS did not run on it (the tool stops with an internal error for this star, twice). This is variability or residual systematics that happened to pass the automated cuts with warnings.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: s0056-s0069 (a full-frame pipeline search flagged something on this star; its events were not parsed).

- `known_alias`: pass - period ratio to the known planet 7.2835: not a low-order alias
- `depth_snr`: warn - depth from 7 individual transits 400+-71 ppm (error includes transit-to-transit scatter, chi2_red=10.6): 5.6 sigma; TLS S/N 9.8
- `odd_even`: pass - odd 369+-91 ppm, even 438+-132 ppm (0.4 sigma)
- `secondary`: pass - phase 0.5: -25 ppm (-0.6 sigma); deepest other dip 177 ppm at phase -0.25 (4.2 sigma, expected max from noise ~2.6)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.65, Rp/Rs=0.036) is as good as any (dchi2=0.4); no fit with stellar density within x2 of TIC (1.67 rho_sun) is acceptable (dchi2=1345.6; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=10.7)
- `systematics`: pass - 0% of signal near dumps, 38% near gap edges (unweighted share of epochs near either: 29%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.138+-0.181, dy=+0.447+-0.167 mpx (2.8 sigma); implied source offset 25+-13 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 4 catalogued variable(s) in the cone
- `inverted_control`: pass - no brightening 'signal' with SDE > 9 in the short-period regime of the inverted light curve
- `difference_image`: - - signal too weak at pixel level with 5 sectors / 5 dump-free events combined (difference-image detection 2.2 sigma, needs 4.0; depth at target -24+-137 ppm); no localisation
- `triceratops`: error - TRICERATOPS failed: IndexError('list index out of range')

Plots and parameters: `results/430930679/periodic_it5_short_P18.649d/`

### TIC 430930679 - periodic_it2_long_P35.281d

P = 35.28120 d, T0 = 1760.2638 BTJD, duration 10.3 h, depth 910 +- 236 ppm, 4 transits, SDE 14.5, TLS S/N 17.7; host of TOI-7030.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 13.7794: not a low-order alias
- `depth_snr`: **FAIL** - depth from 4 individual transits 910+-236 ppm (error includes transit-to-transit scatter, chi2_red=30.8): 3.8 sigma; TLS S/N 17.7 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 3 even)
- `secondary`: pass - phase 0.5: 127 ppm (+1.4 sigma); deepest other dip 299 ppm at phase -0.42 (3.4 sigma, expected max from noise ~2.9)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.11) preferred by dchi2=26.0; no fit with stellar density within x2 of TIC (1.67 rho_sun) is acceptable (dchi2=65.2; non-grazing fit wants 0.05): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 84 carries 55% of the signal; one transit (t=3594.89) carries 55% of the signal; per-sector depths inconsistent (chi2_red=30.8)
- `systematics`: **FAIL** - 76% of the signal comes from transits next to momentum dumps (0%) or gap edges (76%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.258+-0.300, dy=-0.171+-0.155 mpx (1.4 sigma); implied source offset 7+-8 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 4 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, shape, sectors, systematics

Plots and parameters: `results/430930679/periodic_it2_long_P35.281d/`

### TIC 453677947 - periodic_it3_short_P1.158d

P = 1.15788 d, T0 = 1571.6225 BTJD, duration 3.3 h, depth 522 +- 49 ppm, 81 transits, SDE 25.1, TLS S/N 7.7; host of TOI-3128.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: **FAIL** - period is 1:2 x the known planet's period (2.31544 d) and the transit epochs coincide (offset 2.2 h): the known signal again (residual, or the known planet's true period is a sub-multiple of the catalog value)
- `depth_snr`: pass - depth from 81 individual transits 522+-49 ppm (error includes transit-to-transit scatter, chi2_red=1.4): 10.6 sigma; TLS S/N 7.7
- `odd_even`: **FAIL** - odd 420+-50 ppm, even 935+-92 ppm (4.9 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.028) is as good as any (dchi2=1.4); no fit with stellar density within x2 of TIC (0.36 rho_sun) is acceptable (dchi2=311.9; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: pass - 7/7 sectors show a dip; chi2_red=1.67; max sector share 25%; S/N 12.7 -> 10.9 without the strongest sector
- `systematics`: **FAIL** - 75% of the signal comes from transits next to momentum dumps (4%) or gap edges (72%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.016+-0.028, dy=-0.019+-0.037 mpx (0.8 sigma); implied source offset 1+-2 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed known_alias, odd_even, systematics
- `triceratops`: - - not run: failed known_alias, odd_even, systematics

Plots and parameters: `results/453677947/periodic_it3_short_P1.158d/`

### TIC 453677947 - periodic_it1_short_P1.160d

P = 1.15954 d, T0 = 1572.7216 BTJD, duration 3.3 h, depth 503 +- 49 ppm, 65 transits, SDE 23.1, TLS S/N 12.8; host of TOI-3128.01.

**Verdict:** **Not a new signal.** Half the period of TOI-3128.01 with coinciding epochs, 3.3 h wide (the catalogue transit lasts 0.65 h), and a second peak at 1.1578 d two passes later. The star varies quasi-periodically at half the TOI period; the search is picking up that modulation, and the refined ephemeris of the "known planet" itself locked onto a 6.7 h wide feature. Worth knowing for anyone following up TOI-3128.01; nothing to submit.

- `known_alias`: **FAIL** - period is 1:2 x the known planet's period (2.31544 d) and the transit epochs coincide (offset 0.8 h): the known signal again (residual, or the known planet's true period is a sub-multiple of the catalog value)
- `depth_snr`: pass - depth from 65 individual transits 503+-49 ppm (error includes transit-to-transit scatter, chi2_red=1.2): 10.4 sigma; TLS S/N 12.8
- `odd_even`: pass - odd 472+-109 ppm, even 516+-53 ppm (0.4 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.61, Rp/Rs=0.023) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (0.36 rho_sun) is acceptable (dchi2=140.4; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: pass - 7/7 sectors show a dip; chi2_red=1.70; max sector share 18%; S/N 11.2 -> 9.8 without the strongest sector
- `systematics`: pass - 5% of signal near dumps, 35% near gap edges (unweighted share of epochs near either: 40%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.041+-0.035, dy=+0.070+-0.034 mpx (2.4 sigma); implied source offset 3+-2 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed known_alias
- `triceratops`: - - not run: failed known_alias

Plots and parameters: `results/453677947/periodic_it1_short_P1.160d/`

### TIC 459189798 - periodic_it1_short_P2.922d

P = 2.92207 d, T0 = 1819.4865 BTJD, duration 1.2 h, depth 611 +- 73 ppm, 60 transits, SDE 15.6, TLS S/N 8.0; host of TOI-5777.01.

**Verdict:** **Credible candidate, the cleanest new signal of this list; one open question (depth).**

Ephemeris: P = 2.92207 +- 0.00016 d, T0 = BJD 2458819.4865 (BTJD 1819.4865), duration 1.18 h, depth 611 +- 73 ppm (8.4 sigma from 60 individual transits; TLS SDE 15.6). Star: K dwarf, 0.67 R_Sun, 4208 K, Tmag 11.9. If on the target: 1.8 R_Earth, a = 0.035 au, about 105 times Earth's insolation. The validated planet TOI-5777 b orbits at 6.917 d (period ratio 2.37, not a resonance or an alias).

What is solid:

- **Strictly periodic over 4 years.** A fit to sectors 19-60 only (5.7 sigma) predicts the transit times in sectors 73-74 to about 0.3 h; those sectors show a 1065 +- 159 ppm dip (6.7 sigma) there, and the deepest dip at any phase in them is 0.1 h from the prediction. Fitting sectors 19-53 only and predicting 59-74 works too (4.9 sigma, deepest phase 0.4 h away).
- **All 10 sectors show a dip**, in 30-min, 10-min and 200-s data (441 +- 109, 477 +- 99, 752 +- 107 ppm).
- **Not made by one reduction.** SAP flux: 662 +- 75 ppm. Detrending windows 0.5 to 3 d: 645 to 680 ppm. QLP light curves (9 sectors): 508 +- 96 ppm, 5.3 sigma. SPOC 2-min light curves of sectors 73-74: 1103 +- 149 ppm (FFI, same sectors: 1118 +- 159).
- **On target.** Centroid offset 1 +- 3 arcsec. Difference images (10 sectors, 7.3 sigma): source 7 arcsec from the target, 1-sigma radius 8 arcsec. The nearest star bright enough to matter is 39 arcsec away (TIC 459189800, Tmag 16.2) and is excluded by both.
- **Shape and controls.** Odd and even transits agree (650 +- 101, 570 +- 105 ppm), no secondary (29 ppm), flat-bottomed fit as good as a grazing one, duration consistent with the star's density, no comparable signal in the inverted light curve, and 372 other trial periods give at most 5.1 sigma against 8.7.
- **Not listed anywhere I can check**: ExoFOP TOI and CTOI tables (2026-12-17), SPOC TCEs (none exist for this star), NASA Exoplanet Archive (one planet), RAVEN catalogue of Lafarga et al. 2026 (same FFI data, sectors 1-55; only the 6.917 d planet).

What is open:

- **Depth.** 480 +- 84 ppm in sectors 19-60 against 1065 +- 159 ppm in sectors 73-74, 3.3 sigma apart (all ten sectors against a constant depth: chi2 = 16.7 for 9, p = 0.05). QLP gives 656 +- 235 ppm for sector 73, so part of the excess may be reduction noise. A real change of depth would argue against a planet.
- **Unresolved companions.** TRICERATOPS: FPP 0.148, NFPP 0.0098, both lower bounds (no background-star scenarios). The scenario split is 69 % planet on the target, 29 % planet on an unresolved bound companion, under 1.5 % eclipsing binaries.
- A second transiting signal on a star that already has a validated planet is more likely to be a planet than the same signal on a random star, but that is a statistical argument, not a test.

If you submit it as a CTOI: quote the 611 ppm depth with the sector-73/74 caveat, and say that the FPP is a lower bound.

Follow-up numbers: `results/459189798/periodic_it1_short_P2.922d/followup.json`, produced by `scripts/07_followup_ffi.py`.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `known_alias`: pass - period ratio to the known planet 0.4224: not a low-order alias
- `depth_snr`: pass - depth from 60 individual transits 611+-73 ppm (error includes transit-to-transit scatter, chi2_red=0.9): 8.4 sigma; TLS S/N 8.0
- `odd_even`: pass - odd 650+-101 ppm, even 570+-105 ppm (0.5 sigma)
- `secondary`: pass - phase 0.5: 29 ppm (+0.4 sigma); deepest other dip 181 ppm at phase -0.32 (2.3 sigma, expected max from noise ~2.8)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.12, Rp/Rs=0.027) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (2.17 rho_sun; fit with rho=4.34, b=0.80 within dchi2=0.1 of the best)
- `sectors`: pass - 10/10 sectors show a dip; chi2_red=1.41; max sector share 16%; S/N 8.4 -> 7.3 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 35% near gap edges (unweighted share of epochs near either: 35%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.028+-0.055, dy=+0.005+-0.058 mpx (0.5 sigma); implied source offset 1+-3 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 2 catalogued variable(s) in the cone
- `inverted_control`: pass - no brightening 'signal' with SDE > 9 in the short-period regime of the inverted light curve
- `difference_image`: pass - difference images (10 sectors, 68 dump-free transits, 7.3 sigma): best source position 7 arcsec from target (1-sigma radius ~8 arcsec); target position dchi2=0.5 (off-target threshold 11.8); depth at target 626+-86 ppm (correlated-noise inflation x1.0); leave-one-sector-out scatter of the position 7 arcsec; consistent with the target, all capable neighbours excluded at 3 sigma
- `triceratops`: warn - FPP=0.148+-0.0056, NFPP=0.00985 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/459189798/periodic_it1_short_P2.922d/`

### TIC 459189798 - periodic_it2_long_P68.335d

P = 68.33503 d, T0 = 1829.3521 BTJD, duration 8.4 h, depth 1251 +- 160 ppm, 3 transits, SDE 10.7, TLS S/N 7.2; host of TOI-5777.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 9.8790: not a low-order alias
- `depth_snr`: pass - depth from 3 individual transits 1251+-160 ppm (error includes transit-to-transit scatter, chi2_red=1.2): 7.8 sigma; TLS S/N 7.2
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: 128 ppm (+0.6 sigma); deepest other dip 921 ppm at phase -0.18 (4.6 sigma, expected max from noise ~3.2)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.035) is as good as any (dchi2=0.4); no fit with stellar density within x2 of TIC (2.17 rho_sun) is acceptable (dchi2=39.5; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 74 carries 50% of the signal; one transit (t=3332.72) carries 50% of the signal
- `systematics`: **FAIL** - 100% of the signal comes from transits next to momentum dumps (0%) or gap edges (100%)
- `centroid_moments`: - - in-transit centroid shift dx=+1.009+-1.493, dy=+2.005+-2.010 mpx (1.2 sigma); implied source offset 38+-42 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 2 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed sectors, systematics
- `triceratops`: - - not run: failed sectors, systematics

Plots and parameters: `results/459189798/periodic_it2_long_P68.335d/`

