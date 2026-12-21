# TESS residual planet search: report

Search of 25 single-TOI host stars in the TESS continuous viewing zones for
additional transiting planets (known planet masked, residuals searched) and
for single transit-like dips. Data: every SPOC 2-min sector public on
2026-12-17 (41 to 45 sectors per star, baselines of 5.4 to 7.4 years,
Tmag 8.2 to 11.7).
Nothing was submitted, uploaded or sent anywhere.

A second list of 25 less-searched stars, searched in full-frame data, is in
[`REPORT_FFI.md`](REPORT_FFI.md); it has two further candidates.

## Bottom line

**One signal is worth your attention as a possible CTOI. Everything else is a
false positive, noise, or too weak to call.**

Note added 2026-12-21: ExoFOP accepts a CTOI only for a candidate published in
the refereed literature; see "Submitting a CTOI" in
[`REPORT_FFI2.md`](REPORT_FFI2.md).

| signal | what it is | my call |
|---|---|---|
| **TIC 198206613** (TOI-1741 host), **P = 198.31 d**, 548 +- 49 ppm, 5 events | A real, strictly periodic dimming on or within about 20 arcsec of the target. Already flagged by SPOC as a threshold-crossing event (never made a TOI or CTOI). If on the target: a 1.6 R_Earth planet receiving about a third of Earth's insolation. | **Credible candidate with open questions.** Read the verdict before deciding. |
| TIC 260004324 (LHS 1815, TOI-704 host), P = 2.4734 d, 65 +- 12 ppm | A 5.7-sigma dip that passes the shape tests but not the significance bar; SPOC does not see it. | Marginal. Not CTOI grade. |
| TIC 198360694 (TOI-2071 host), P = 36.99 d, 256 +- 48 ppm | 5.3 sigma; the *inverted* light curve produces a stronger fake signal. | Noise. |
| TIC 141770198 (TOI-4555 host), P = 247.0 d, 149 +- 27 ppm | Three broad dips of unequal depth near 2/3 of a year. | Stellar variability / chance alignment. |

The verdicts are in [Signal by signal](#signal-by-signal); the four above are
the only signals that failed no test outright.

Two things to keep in mind when reading the rest:

1. **The TRICERATOPS false-positive probabilities in this report are lower
   bounds.** The TRILEGAL service it needs for background-star scenarios was
   unreachable from this environment, so those scenarios are missing. An FPP
   quoted here cannot validate anything.
2. **The 198.31 d signal is not an unseen signal.** SPOC's multi-sector runs
   list it as TCE 2 of this star (MES 7.6 to 9.0). What this work adds is the
   check that the bright variable star SPOC's centroid points at is not the
   source, and a vetting record. ExoFOP's TOI and CTOI lists (downloaded
   2026-12-17) do not contain it.

## What was searched

Targets (`targets.csv`): stars hosting exactly one TOI (disposition CP, KP or
PC) and no CTOI, Tmag < 12, at least 3 sectors of SPOC 2-min data, ranked by
number of sectors; the top 25 are all in or near the continuous viewing
zones. This is the best-observed and therefore the most-searched sample
there is, which is the main reason the yield is low.

## Pipeline

1. **Light curves.** SPOC PDCSAP, default quality mask, normalised per
   sector, stitched.
2. **Detrending.** wotan biweight with a 1.5 d window per continuous segment
   (three times the longest duration searched); 0.25 d removed at every gap
   longer than 0.5 d; the known planet masked over 1.5 x its duration using
   both the catalogue ephemeris and one refined on the data; upward 4-sigma
   clipping; binned to 10 minutes for the search.
3. **Periodic search.** Transit Least Squares from 0.5 d to half the
   baseline, stellar parameters from the TIC. In each pass the strongest peak
   is taken separately below and above the period at which a signal has about
   8 transits in the data, because few-transit chance alignments at long
   period otherwise outrank real many-transit signals. Harmonics of the
   stronger peak are not reported twice. Every peak with SDE > 9 is masked and
   the search repeated, up to 3 passes.
4. **Single events.** Box matched filter, 1 to 12 h, noise taken from the
   filter output in the same sector; dips with S/N >= 7 are vetted (at most
   10 per star). The filter runs on all data except the transits of periodic
   detections with 3 or more events, so the one- and two-event peaks that the
   periodic search reports (and that can never pass the 3-transit cut) are
   vetted here as single dips.
5. **Candidate threshold.** SDE > 9, TLS S/N > 7 and at least 3 transits
   with data; weaker peaks are listed, not vetted.

## Vetting tests

Periodic signals:

| test | question | fails when |
|---|---|---|
| known alias | Is it the known planet again? | period commensurate with the known planet's *and* the epochs coincide |
| depth S/N | Is the dimming significant when measured transit by transit on the 2-min data, with the error inflated by the scatter between transits? | < 5 sigma fails, 5 to 7 warns |
| odd/even | Do alternate transits differ (eclipsing binary at twice the period)? | > 3 sigma |
| secondary | Is there an eclipse at phase 0.5, or any other dip as deep as the noise does not explain? | > 3 sigma at phase 0.5 |
| shape | V-shaped? Is the duration compatible with the TIC stellar density within a factor 2? | only grazing fits work, or no density-compatible fit |
| sectors | Does the signal come from one sector or one transit? | one sector or transit carries > 50 % of the S/N^2, or the depths are inconsistent |
| systematics | Do the transits sit on momentum dumps or gap edges? Is the period a spacecraft or yearly period? | > 50 % of the S/N^2 near dumps or edges |
| centroid moments | Does the SPOC flux-weighted centroid move in transit? | > 3 sigma shift implying an off-target source |
| crossmatch | ExoFOP TOI/CTOI, VSX, TESS-EB, Gaia DR3 eclipsing binaries within 3 arcmin | a catalogued object with a matching period |
| inverted control | Does the same search on the flipped light curve (brightenings cannot be transits) find something as strong? | warns only |
| difference image | Pixel-level localisation from the target pixel files, common depth across sectors, thresholds calibrated on control epochs | source localised away from the target |
| TRICERATOPS | FPP and NFPP (lower bounds, see above) | FPP > 0.5 or NFPP > 0.1 |

Single dips: overlap with a periodic signal or the known planet, momentum
dumps and gap edges, coverage, presence in SAP flux, background flux,
centroid, common mode (do the other 24 stars of this project dim at the same
time), sector noise, duration, difference image.

Pixel files and TRICERATOPS are only used for signals that fail none of the
light-curve tests.

## Validation (Phase 2)

Full tables and plots: [`results/validation/VALIDATION.md`](results/validation/VALIDATION.md).

- **Known planets, searched blind (no mask): 4 of 4 recovered** at the
  catalogue period (TOI-1437.01, TOI-486.01, TOI-705.01, TOI-1221.01; SDE 91
  to 142, period errors below 2e-5).
- **Periodic injections** (60 cells: 3 stars x 5 periods from 1.7 to 212 d x
  4 depths; injected before detrending):

  | expected S/N (white noise) | recovered above threshold |
  |---|---|
  | >= 12 | 28 / 28 |
  | 7 to 12 | 3 / 10 |
  | < 7 | 1 / 22 (11 of these not run: far below the floor) |

  TLS returns about 75 to 80 % of the white-noise S/N, so the practical
  floor is an expected S/N of 9 to 12. Long-period signals with 3 or 4
  transits are the weakest regime.
- **Single-transit injections** (432): a 1200 ppm, 3 to 8 h transit is
  recovered essentially always at Tmag 8.7 and 9.4; at Tmag 11.5 about
  2500 ppm is needed.
- **Vetting self-test**: a synthetic planet passes; synthetic eclipsing
  binaries (unequal eclipses, secondary, V shape) are each failed by the
  intended test.
- **Pixel self-test**: nothing injected, 0 of 8 false detections; on-target
  injections never called off-target (4 pass, 4 undecided); a source 41
  arcsec away flagged 8 of 8 times, 21 arcsec away 12 of 16 times.

## Limitations

- TRICERATOPS FPPs are lower bounds (no TRILEGAL background scenarios).
- A long-period signal with 3 to 5 events cannot be tested for odd/even
  differences and is only weakly constrained at pixel level.
- The inverted-light-curve control compares the single strongest brightening
  peak per regime; it does not distinguish a one-event spike from a
  multi-event signal, so it warns conservatively.
- TESS pixels are 21 arcsec. Nothing here can separate the target from a
  star closer than about 10 to 15 arcsec; that needs ground-based imaging.
- A bug in the vetting was found and fixed during this phase: cadences of
  *other* peaks on the same star were removed before a signal was vetted, so
  a weak peak sharing one event with a strong signal deleted that event (35
  signals on 15 stars were affected and re-vetted; it is how the 198.31 d
  signal went from three to four complete events). The search itself was not
  affected.
- Up to 10 single dips per star were vetted; 8 further dips on one noisy
  star (TIC 177308364) are listed but not vetted.
- Corrected after the first version of this report: the single-dip filter
  originally ran only on data left unmasked by the periodic search, which
  hid the dips that TLS had reported as one- or two-event peaks (42 peaks,
  S/N up to 62) from single-event vetting. The filter was rerun on the
  full residuals (`scripts/03b_refresh_singles.py`): 26 more dips were
  vetted and all fail at least two tests (gap edges, absence from SAP flux,
  or other stars dimming at the same time). No conclusion changed.

## Outcome counts

172 signals on 25 targets (124 periodic TLS peaks with SDE > 9, 48 single dips with S/N >= 7).

| kind | outcome | signals |
|---|---|---|
| periodic | below candidate threshold | 75 |
| periodic | false positive / not credible | 45 |
| periodic | survives automated vetting with warnings | 4 |
| single | false positive / not credible | 40 |
| single | not vetted | 8 |

Tests that failed or warned, counted over all vetted signals (a signal can appear under several): systematics 57, depth_snr 38, coverage 35, common_mode 24, sap 22, centroid_moments 16, sector_noise 14, shape 12, sectors 8, known_alias 8, triceratops 6, background 4, inverted_control 3, secondary 3, crossmatch 1, difference_image 1.

## Search summary per target

| TIC | known | P_known (d) | sectors | span (d) | search-cadence scatter (ppm) | TLS peaks SDE>9 | above threshold | single dips S/N>=7 | brightenings S/N>=7 |
|---|---|---|---|---|---|---|---|---|---|
| 141770198 | TOI-4555.01 | 522.6273 | 45 | 2721 | 190 | 5 | 1 | 1 | 4 |
| 350299588 | TOI-4348.01 | 602.2451 | 44 | 2721 | 213 | 4 | 1 | 0 | 0 |
| 260708537 | TOI-486.01 | 1.7447 | 44 | 2721 | 352 | 6 | 5 | 0 | 0 |
| 177308364 | TOI-2327.01 | 82.7790 | 44 | 2721 | 574 | 5 | 2 | 18 | 8 |
| 349095149 | TOI-1221.01 | 91.6823 | 44 | 2721 | 465 | 5 | 0 | 0 | 0 |
| 232982558 | TOI-1439.01 | 27.6432 | 43 | 1979 | 449 | 5 | 0 | 1 | 0 |
| 167719618 | TOI-4503.01 | 710.7305 | 43 | 2721 | 312 | 6 | 4 | 9 | 5 |
| 300038935 | TOI-1228.01 | 29.0496 | 42 | 2721 | 289 | 6 | 0 | 0 | 1 |
| 38571020 | TOI-721.01 | 12.2876 | 43 | 2721 | 503 | 4 | 1 | 2 | 1 |
| 38846515 | TOI-106.01 | 2.8494 | 43 | 2719 | 536 | 5 | 2 | 1 | 2 |
| 294781547 | TOI-1218.01 | 13.7738 | 43 | 2721 | 561 | 6 | 2 | 0 | 2 |
| 391904697 | TOI-705.01 | 47.0199 | 43 | 2721 | 1028 | 6 | 3 | 2 | 2 |
| 299945285 | TOI-794.01 | 52.4099 | 43 | 2692 | 448 | 3 | 0 | 1 | 2 |
| 177077336 | TOI-723.01 | 1.4179 | 43 | 2692 | 487 | 6 | 3 | 7 | 3 |
| 198356533 | TOI-1437.01 | 18.8412 | 42 | 1979 | 245 | 3 | 2 | 1 | 1 |
| 198206613 | TOI-1741.01 | 10.9409 | 42 | 1979 | 623 | 4 | 2 | 1 | 2 |
| 230017324 | TOI-1280.01 | 9.6927 | 42 | 1979 | 922 | 4 | 4 | 0 | 2 |
| 229944666 | TOI-1464.01 | 11.3124 | 42 | 1979 | 781 | 5 | 4 | 0 | 1 |
| 198360694 | TOI-2071.01 | 5.6740 | 42 | 1979 | 816 | 6 | 4 | 1 | 0 |
| 287152495 | TOI-6253.01 | 9.2347 | 43 | 1979 | 1136 | 5 | 0 | 0 | 0 |
| 220414682 | TOI-4558.01 | 6.5813 | 42 | 2721 | 248 | 4 | 0 | 0 | 1 |
| 364393429 | TOI-1207.01 | 2.6282 | 42 | 2721 | 305 | 6 | 0 | 1 | 1 |
| 350584963 | TOI-787.01 | 2.1263 | 41 | 2721 | 396 | 6 | 6 | 0 | 0 |
| 30037565 | TOI-1209.01 | 40.7189 | 42 | 2721 | 397 | 3 | 0 | 2 | 1 |
| 260004324 | TOI-704.01 | 3.8143 | 42 | 2721 | 505 | 6 | 3 | 0 | 1 |

## Periodic signals above threshold: vetting table

`pass` / `warn` / **FAIL** per test; `-` = not applicable or not run (pixel files and TRICERATOPS are only used for signals that fail none of the light-curve tests).

| TIC | signal | P (d) | depth (ppm) | Rp (Re) | N tr | SDE | S/N | known alias | depth snr | odd even | secondary | shape | sectors | systematics | centroid moments | crossmatch | inverted control | difference image | triceratops | FPP | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 38571020 | [periodic_it1_long_P463.266d](results/38571020/periodic_it1_long_P463.266d/) | 463.3347 | 689+-313 | 3.7 | 3 | 17.0 | 11.5 | pass | **FAIL** | - | pass | **FAIL** | **FAIL** | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 38846515 | [periodic_it2_short_P69.889d](results/38846515/periodic_it2_short_P69.889d/) | 69.8909 | 323+-61 | 3.5 | 10 | 9.5 | 8.0 | pass | warn | pass | pass | **FAIL** | warn | pass | pass | warn | - | - | - | - | false positive / not credible |
| 38846515 | [periodic_it2_long_P188.971d](results/38846515/periodic_it2_long_P188.971d/) | 188.9898 | 567+-93 | 4.6 | 4 | 16.2 | 8.9 | pass | warn | pass | **FAIL** | pass | warn | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 141770198 | [periodic_it1_long_P247.000d](results/141770198/periodic_it1_long_P247.000d/) | 247.0005 | 149+-27 | 1.9 | 3 | 19.3 | 8.6 | pass | warn | - | pass | pass | pass | warn | pass | pass | warn | - | warn | 0.110 | survives automated vetting with warnings |
| 167719618 | [periodic_it3_short_P92.264d](results/167719618/periodic_it3_short_P92.264d/) | 92.2640 | 326+-137 | 1.6 | 12 | 12.5 | 13.0 | pass | **FAIL** | pass | pass | **FAIL** | warn | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 167719618 | [periodic_it2_short_P92.266d](results/167719618/periodic_it2_short_P92.266d/) | 92.2696 | 413+-122 | 1.8 | 11 | 11.2 | 13.5 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 167719618 | [periodic_it1_short_P92.420d](results/167719618/periodic_it1_short_P92.420d/) | 92.4231 | 426+-186 | 1.8 | 9 | 13.3 | 17.8 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 167719618 | [periodic_it2_long_P376.174d](results/167719618/periodic_it2_long_P376.174d/) | 376.2190 | 967+-343 | 2.7 | 3 | 20.2 | 17.7 | pass | **FAIL** | - | **FAIL** | **FAIL** | pass | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 177077336 | [periodic_it3_short_P87.799d](results/177077336/periodic_it3_short_P87.799d/) | 87.7994 | 338+-159 | 1.5 | 10 | 9.2 | 11.6 | pass | **FAIL** | pass | pass | **FAIL** | warn | pass | - | pass | - | - | - | - | false positive / not credible |
| 177077336 | [periodic_it2_short_P101.333d](results/177077336/periodic_it2_short_P101.333d/) | 101.3358 | 522+-154 | 1.9 | 9 | 10.2 | 10.4 | pass | **FAIL** | pass | pass | **FAIL** | warn | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 177077336 | [periodic_it1_short_P102.984d](results/177077336/periodic_it1_short_P102.984d/) | 102.9856 | 659+-465 | 2.1 | 8 | 10.3 | 16.6 | pass | **FAIL** | pass | pass | pass | warn | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 177308364 | [periodic_it3_short_P94.033d](results/177308364/periodic_it3_short_P94.033d/) | 94.0400 | 1280+-523 | 3.7 | 7 | 9.9 | 24.0 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 177308364 | [periodic_it1_short_P95.171d](results/177308364/periodic_it1_short_P95.171d/) | 95.1714 | 1763+-1100 | 4.4 | 5 | 11.3 | 28.4 | pass | **FAIL** | pass | pass | **FAIL** | **FAIL** | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 198206613 | [periodic_it3_long_P191.932d](results/198206613/periodic_it3_long_P191.932d/) | 191.9356 | 640+-256 | 1.7 | 3 | 11.8 | 7.4 | pass | **FAIL** | - | pass | pass | **FAIL** | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 198206613 | [periodic_it1_long_P198.311d](results/198206613/periodic_it1_long_P198.311d/) | 198.3114 | 548+-49 | 1.6 | 4 | 23.5 | 10.3 | pass | pass | - | pass | pass | pass | pass | pass | warn | warn | - | warn | 0.041 | survives automated vetting with warnings |
| 198356533 | [periodic_it2_long_P308.754d](results/198356533/periodic_it2_long_P308.754d/) | 308.7275 | 398+-354 | 2.7 | 3 | 14.0 | 8.5 | pass | **FAIL** | - | pass | pass | **FAIL** | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 198356533 | [periodic_it3_long_P368.526d](results/198356533/periodic_it3_long_P368.526d/) | 368.5260 | 232+-30 | 2.0 | 3 | 15.8 | 7.6 | pass | pass | - | pass | warn | pass | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 198360694 | [periodic_it2_short_P36.992d](results/198360694/periodic_it2_short_P36.992d/) | 36.9917 | 256+-48 | 1.8 | 23 | 10.0 | 7.1 | pass | warn | pass | pass | pass | pass | pass | - | pass | warn | - | warn | 0.075 | survives automated vetting with warnings |
| 198360694 | [periodic_it1_short_P65.818d](results/198360694/periodic_it1_short_P65.818d/) | 65.8148 | 488+-196 | 2.4 | 7 | 10.7 | 7.3 | pass | **FAIL** | pass | pass | pass | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 198360694 | [periodic_it2_long_P145.572d](results/198360694/periodic_it2_long_P145.572d/) | 145.5910 | 369+-104 | 2.1 | 6 | 15.9 | 9.4 | pass | **FAIL** | pass | pass | pass | warn | pass | - | pass | - | - | - | - | false positive / not credible |
| 198360694 | [periodic_it3_long_P385.431d](results/198360694/periodic_it3_long_P385.431d/) | 385.4314 | 857+-315 | 3.2 | 3 | 17.2 | 9.7 | pass | **FAIL** | - | pass | pass | **FAIL** | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 229944666 | [periodic_it3_short_P91.967d](results/229944666/periodic_it3_short_P91.967d/) | 91.9665 | 363+-100 | 1.8 | 10 | 9.1 | 7.5 | pass | **FAIL** | pass | pass | pass | warn | warn | - | pass | - | - | - | - | false positive / not credible |
| 229944666 | [periodic_it1_short_P101.538d](results/229944666/periodic_it1_short_P101.538d/) | 101.5377 | 612+-234 | 2.3 | 8 | 10.4 | 8.6 | pass | **FAIL** | pass | pass | warn | warn | pass | - | pass | - | - | - | - | false positive / not credible |
| 229944666 | [periodic_it3_long_P166.200d](results/229944666/periodic_it3_long_P166.200d/) | 166.2045 | 950+-231 | 2.9 | 4 | 12.1 | 9.3 | pass | **FAIL** | - | pass | pass | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 229944666 | [periodic_it1_long_P366.435d](results/229944666/periodic_it1_long_P366.435d/) | 366.4050 | 1086+-662 | 3.1 | 2 | 14.7 | 10.1 | pass | **FAIL** | - | pass | **FAIL** | **FAIL** | warn | - | pass | - | - | - | - | false positive / not credible |
| 230017324 | [periodic_it2_short_P97.235d](results/230017324/periodic_it2_short_P97.235d/) | 97.2349 | 400+-136 | 1.6 | 10 | 12.6 | 7.5 | pass | **FAIL** | pass | pass | warn | warn | pass | - | warn | - | - | - | - | false positive / not credible |
| 230017324 | [periodic_it2_long_P201.631d](results/230017324/periodic_it2_long_P201.631d/) | 201.6308 | 1080+-208 | 2.7 | 3 | 15.2 | 8.2 | pass | warn | - | pass | warn | pass | pass | pass | warn | warn | **FAIL** | - | - | false positive / not credible |
| 230017324 | [periodic_it3_long_P202.653d](results/230017324/periodic_it3_long_P202.653d/) | 202.6407 | 821+-261 | 2.3 | 4 | 13.2 | 9.1 | pass | **FAIL** | pass | pass | pass | warn | pass | - | warn | - | - | - | - | false positive / not credible |
| 230017324 | [periodic_it1_long_P494.130d](results/230017324/periodic_it1_long_P494.130d/) | 494.1479 | 972+-534 | 2.5 | 3 | 18.2 | 10.4 | pass | **FAIL** | - | pass | **FAIL** | **FAIL** | pass | - | warn | - | - | - | - | false positive / not credible |
| 260004324 | [periodic_it1_short_P2.473d](results/260004324/periodic_it1_short_P2.473d/) | 2.4734 | 65+-12 | 0.4 | 351 | 14.3 | 7.8 | pass | warn | pass | pass | pass | pass | pass | pass | pass | pass | - | warn | 0.143 | survives automated vetting with warnings |
| 260004324 | [periodic_it2_short_P62.514d](results/260004324/periodic_it2_short_P62.514d/) | 62.5143 | 216+-61 | 0.8 | 14 | 10.9 | 7.4 | pass | **FAIL** | pass | pass | pass | warn | pass | - | pass | - | - | - | - | false positive / not credible |
| 260004324 | [periodic_it2_long_P319.971d](results/260004324/periodic_it2_long_P319.971d/) | 319.9358 | 637+-219 | 1.4 | 4 | 15.7 | 8.2 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 260708537 | [periodic_it3_short_P100.385d](results/260708537/periodic_it3_short_P100.385d/) | 100.3847 | 184+-58 | 0.6 | 8 | 12.2 | 7.3 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 260708537 | [periodic_it1_short_P102.010d](results/260708537/periodic_it1_short_P102.010d/) | 102.0102 | 191+-65 | 0.6 | 10 | 11.1 | 7.7 | pass | **FAIL** | pass | pass | pass | warn | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 260708537 | [periodic_it3_long_P375.488d](results/260708537/periodic_it3_long_P375.488d/) | 375.4876 | 251+-38 | 0.7 | 2 | 19.8 | 9.4 | pass | warn | - | **FAIL** | pass | pass | pass | - | pass | - | - | - | - | false positive / not credible |
| 260708537 | [periodic_it1_long_P390.778d](results/260708537/periodic_it1_long_P390.778d/) | 390.7776 | 430+-57 | 1.0 | 3 | 23.7 | 11.2 | pass | pass | - | pass | warn | pass | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 260708537 | [periodic_it2_long_P460.328d](results/260708537/periodic_it2_long_P460.328d/) | 460.3277 | 336+-170 | 0.9 | 3 | 17.9 | 7.6 | pass | **FAIL** | - | pass | pass | **FAIL** | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 294781547 | [periodic_it1_short_P87.155d](results/294781547/periodic_it1_short_P87.155d/) | 87.1573 | 205+-57 | 1.6 | 10 | 11.0 | 7.9 | pass | **FAIL** | pass | pass | warn | warn | pass | **FAIL** | pass | - | - | - | - | false positive / not credible |
| 294781547 | [periodic_it1_long_P584.401d](results/294781547/periodic_it1_long_P584.401d/) | 584.6491 | 434+-65 | 2.3 | 1 | 16.8 | 8.7 | pass | warn | - | pass | warn | warn | **FAIL** | **FAIL** | pass | - | - | - | - | false positive / not credible |
| 350299588 | [periodic_it1_long_P150.343d](results/350299588/periodic_it1_long_P150.343d/) | 150.3426 | 347+-99 | 3.8 | 3 | 15.8 | 8.0 | pass | **FAIL** | - | pass | pass | pass | pass | - | pass | - | - | - | - | false positive / not credible |
| 350584963 | [periodic_it2_short_P43.844d](results/350584963/periodic_it2_short_P43.844d/) | 43.8436 | 402+-115 | 2.9 | 20 | 12.7 | 16.5 | pass | **FAIL** | pass | pass | warn | warn | pass | pass | pass | - | - | - | - | false positive / not credible |
| 350584963 | [periodic_it3_short_P53.988d](results/350584963/periodic_it3_short_P53.988d/) | 53.9880 | 727+-96 | 3.9 | 13 | 16.6 | 19.5 | pass | pass | pass | pass | warn | warn | pass | pass | pass | warn | - | **FAIL** | 1.000 | false positive / not credible |
| 350584963 | [periodic_it1_short_P67.344d](results/350584963/periodic_it1_short_P67.344d/) | 67.3437 | 599+-102 | 3.5 | 14 | 13.2 | 18.7 | pass | warn | pass | pass | warn | warn | pass | - | pass | warn | - | **FAIL** | 1.000 | false positive / not credible |
| 350584963 | [periodic_it1_long_P158.159d](results/350584963/periodic_it1_long_P158.159d/) | 158.1403 | 1120+-230 | 4.8 | 5 | 12.4 | 17.7 | pass | **FAIL** | pass | pass | **FAIL** | warn | pass | - | pass | - | - | - | - | false positive / not credible |
| 350584963 | [periodic_it2_long_P266.818d](results/350584963/periodic_it2_long_P266.818d/) | 266.8377 | 922+-269 | 4.4 | 2 | 10.1 | 16.4 | pass | **FAIL** | - | pass | **FAIL** | pass | pass | **FAIL** | pass | - | - | - | - | false positive / not credible |
| 350584963 | [periodic_it3_long_P307.435d](results/350584963/periodic_it3_long_P307.435d/) | 307.4282 | 1104+-169 | 4.8 | 3 | 11.5 | 15.3 | pass | warn | - | pass | **FAIL** | pass | pass | - | pass | - | - | - | - | false positive / not credible |
| 391904697 | [periodic_it3_short_P53.045d](results/391904697/periodic_it3_short_P53.045d/) | 53.0447 | 487+-152 | 2.1 | 15 | 10.1 | 7.1 | pass | **FAIL** | pass | pass | pass | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 391904697 | [periodic_it2_short_P97.099d](results/391904697/periodic_it2_short_P97.099d/) | 97.0987 | 583+-257 | 2.3 | 7 | 9.3 | 7.5 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 391904697 | [periodic_it1_short_P106.595d](results/391904697/periodic_it1_short_P106.595d/) | 106.5945 | 862+-475 | 2.8 | 9 | 13.0 | 10.0 | pass | **FAIL** | pass | pass | pass | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |

## Single dips (S/N >= 7): vetting table

| TIC | event | sector | t_mid (BTJD) | dur (h) | depth (ppm) | S/N | periodic overlap | known alias | systematics | coverage | sap | background | centroid moments | common mode | sector noise | duration | difference image | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30037565 | [single_s098_t3995.50](results/30037565/single_s098_t3995.50/) | 98 | 3995.501 | 12.0 | 4300 | - | pass | pass | **FAIL** | **FAIL** | pass | pass | **FAIL** | warn | **FAIL** | pass | - | false positive / not credible |
| 30037565 | [single_s098_t4035.34](results/30037565/single_s098_t4035.34/) | 98 | 4035.335 | 10.0 | - | - | pass | pass | **FAIL** | **FAIL** | - | pass | **FAIL** | pass | **FAIL** | pass | - | false positive / not credible |
| 38571020 | [single_s013_t1682.02](results/38571020/single_s013_t1682.02/) | 13 | 1682.022 | 10.0 | - | - | pass | **FAIL** | **FAIL** | **FAIL** | - | **FAIL** | **FAIL** | **FAIL** | pass | pass | - | false positive / not credible |
| 38571020 | [single_s066_t3122.78](results/38571020/single_s066_t3122.78/) | 66 | 3122.778 | 6.0 | 1075 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | pass | pass | pass | - | false positive / not credible |
| 38846515 | [single_s065_t3083.13](results/38846515/single_s065_t3083.13/) | 65 | 3083.135 | 12.0 | 2898 | - | warn | **FAIL** | **FAIL** | **FAIL** | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | - | false positive / not credible |
| 141770198 | [single_s066_t3111.96](results/141770198/single_s066_t3111.96/) | 66 | 3111.961 | 1.5 | - | - | pass | pass | **FAIL** | **FAIL** | - | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 167719618 | [single_s001_t1348.95](results/167719618/single_s001_t1348.95/) | 1 | 1348.947 | 1.5 | 1040 | - | pass | pass | pass | **FAIL** | **FAIL** | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 167719618 | [single_s004_t1421.54](results/167719618/single_s004_t1421.54/) | 4 | 1421.537 | 8.0 | - | - | pass | pass | **FAIL** | **FAIL** | - | pass | **FAIL** | **FAIL** | pass | pass | - | false positive / not credible |
| 167719618 | [single_s010_t1571.54](results/167719618/single_s010_t1571.54/) | 10 | 1571.536 | 6.0 | 989 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | pass | pass | pass | - | false positive / not credible |
| 167719618 | [single_s061_t2969.58](results/167719618/single_s061_t2969.58/) | 61 | 2969.577 | 3.0 | 945 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | **FAIL** | warn | **FAIL** | pass | - | false positive / not credible |
| 167719618 | [single_s066_t3111.95](results/167719618/single_s066_t3111.95/) | 66 | 3111.946 | 1.5 | - | - | pass | pass | **FAIL** | **FAIL** | - | pass | pass | **FAIL** | **FAIL** | pass | - | false positive / not credible |
| 167719618 | [single_s087_t3683.38](results/167719618/single_s087_t3683.38/) | 87 | 3683.383 | 3.0 | 1058 | - | pass | pass | pass | **FAIL** | pass | pass | pass | warn | **FAIL** | pass | - | false positive / not credible |
| 167719618 | [single_s088_t3703.81](results/167719618/single_s088_t3703.81/) | 88 | 3703.814 | 8.0 | 921 | - | pass | pass | **FAIL** | **FAIL** | pass | pass | pass | warn | **FAIL** | pass | - | false positive / not credible |
| 167719618 | [single_s094_t3862.54](results/167719618/single_s094_t3862.54/) | 94 | 3862.544 | 1.0 | 1814 | - | pass | pass | **FAIL** | **FAIL** | pass | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 167719618 | [single_s094_t3876.04](results/167719618/single_s094_t3876.04/) | 94 | 3876.044 | 1.5 | 985 | - | pass | pass | **FAIL** | **FAIL** | pass | **FAIL** | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 177077336 | [single_s063_t3034.03](results/177077336/single_s063_t3034.03/) | 63 | 3034.030 | 3.0 | 1981 | - | pass | **FAIL** | pass | **FAIL** | **FAIL** | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 177077336 | [single_s068_t3175.01](results/177077336/single_s068_t3175.01/) | 68 | 3175.009 | 1.5 | 1580 | - | pass | pass | pass | **FAIL** | **FAIL** | pass | pass | pass | pass | pass | - | false positive / not credible |
| 177077336 | [single_s087_t3683.81](results/177077336/single_s087_t3683.81/) | 87 | 3683.808 | 12.0 | 1235 | - | pass | **FAIL** | **FAIL** | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** | pass | pass | - | false positive / not credible |
| 177077336 | [single_s090_t3768.15](results/177077336/single_s090_t3768.15/) | 90 | 3768.154 | 4.0 | 1973 | - | pass | pass | pass | **FAIL** | **FAIL** | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 177077336 | [single_s094_t3876.04](results/177077336/single_s094_t3876.04/) | 94 | 3876.043 | 1.5 | 1192 | - | pass | pass | **FAIL** | **FAIL** | pass | pass | **FAIL** | **FAIL** | pass | pass | - | false positive / not credible |
| 177077336 | [single_s098_t4009.78](results/177077336/single_s098_t4009.78/) | 98 | 4009.780 | 3.0 | 1796 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | **FAIL** | **FAIL** | pass | - | false positive / not credible |
| 177077336 | [single_s098_t4024.21](results/177077336/single_s098_t4024.21/) | 98 | 4024.210 | 8.0 | 2168 | - | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 177308364 | [single_s009_t1562.70](results/177308364/single_s009_t1562.70/) | 9 | 1562.704 | 2.0 | 291 | - | pass | **FAIL** | **FAIL** | **FAIL** | **FAIL** | pass | pass | pass | pass | pass | - | false positive / not credible |
| 177308364 | [single_s013_t1654.47](results/177308364/single_s013_t1654.47/) | 13 | 1654.467 | 1.0 | 3158 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | pass | pass | pass | - | false positive / not credible |
| 177308364 | [single_s013_t1682.07](results/177308364/single_s013_t1682.07/) | 13 | 1682.072 | 4.0 | 2523 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | **FAIL** | **FAIL** | pass | - | false positive / not credible |
| 177308364 | [single_s034_t2248.18](results/177308364/single_s034_t2248.18/) | 34 | 2248.183 | 8.0 | 4932 | - | pass | pass | **FAIL** | pass | **FAIL** | pass | **FAIL** | warn | pass | pass | - | false positive / not credible |
| 177308364 | [single_s037_t2322.27](results/177308364/single_s037_t2322.27/) | 37 | 2322.267 | 6.0 | 3668 | - | pass | pass | **FAIL** | pass | **FAIL** | pass | pass | warn | **FAIL** | pass | - | false positive / not credible |
| 177308364 | [single_s066_t3121.50](results/177308364/single_s066_t3121.50/) | 66 | 3121.503 | 3.0 | 2319 | - | pass | pass | pass | pass | **FAIL** | pass | pass | pass | pass | pass | - | false positive / not credible |
| 177308364 | [single_s089_t3739.93](results/177308364/single_s089_t3739.93/) | 89 | 3739.935 | 1.5 | 2915 | - | pass | pass | **FAIL** | **FAIL** | pass | pass | **FAIL** | **FAIL** | pass | pass | - | false positive / not credible |
| 177308364 | [single_s094_t3862.56](results/177308364/single_s094_t3862.56/) | 94 | 3862.557 | 1.5 | 4637 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** | **FAIL** | pass | - | false positive / not credible |
| 177308364 | [single_s094_t3876.05](results/177308364/single_s094_t3876.05/) | 94 | 3876.045 | 1.0 | 6332 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | **FAIL** | **FAIL** | pass | - | false positive / not credible |
| 177308364 | [single_s097_t3936.79](results/177308364/single_s097_t3936.79/) | 97 | 3936.787 | 2.0 | 2861 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | pass | pass | pass | - | false positive / not credible |
| 198206613 | [single_s086_t3655.70](results/198206613/single_s086_t3655.70/) | 86 | 3655.699 | 12.0 | 1265 | - | pass | pass | **FAIL** | **FAIL** | pass | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 198356533 | [single_s078_t3441.88](results/198356533/single_s078_t3441.88/) | 78 | 3441.882 | 10.0 | 474 | - | pass | pass | pass | pass | **FAIL** | pass | pass | warn | **FAIL** | pass | - | false positive / not credible |
| 198360694 | [single_s056_t2835.37](results/198360694/single_s056_t2835.37/) | 56 | 2835.374 | 6.0 | 1316 | - | pass | **FAIL** | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | pass | pass | - | false positive / not credible |
| 232982558 | [single_s057_t2867.17](results/232982558/single_s057_t2867.17/) | 57 | 2867.172 | 8.0 | 884 | - | pass | pass | **FAIL** | **FAIL** | pass | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 299945285 | [single_s035_t2266.39](results/299945285/single_s035_t2266.39/) | 35 | 2266.391 | 1.5 | 1331 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | **FAIL** | **FAIL** | pass | pass | - | false positive / not credible |
| 364393429 | [single_s098_t4024.25](results/364393429/single_s098_t4024.25/) | 98 | 4024.251 | 4.0 | 725 | - | pass | pass | pass | **FAIL** | pass | pass | pass | **FAIL** | **FAIL** | pass | - | false positive / not credible |
| 391904697 | [single_s028_t2081.04](results/391904697/single_s028_t2081.04/) | 28 | 2081.044 | 8.0 | 1520 | - | pass | **FAIL** | **FAIL** | pass | pass | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |
| 391904697 | [single_s098_t4024.22](results/391904697/single_s098_t4024.22/) | 98 | 4024.224 | 6.0 | 3373 | - | pass | pass | **FAIL** | **FAIL** | **FAIL** | pass | pass | **FAIL** | pass | pass | - | false positive / not credible |

## Signals listed but not vetted

| TIC | signal | P (d) | depth (ppm) | SDE | S/N | transits | why |
|---|---|---|---|---|---|---|---|
| 141770198 | periodic_it1_short_P50.781d | 50.7806 | 42 | 9.7 | 6.5 | 19 | below candidate threshold: SDE>9 but S/N=6.5, 19 transits with data |
| 141770198 | periodic_it2_long_P924.856d | 924.8560 | 319 | 14.5 | 7.7 | 1 | below candidate threshold: SDE>9 but S/N=7.7, 1 transits with data |
| 141770198 | periodic_it3_long_P410.430d | 410.4296 | 131 | 13.9 | 7.2 | 2 | below candidate threshold: SDE>9 but S/N=7.2, 2 transits with data |
| 141770198 | periodic_it3_short_P23.183d | 23.1833 | 51 | 9.2 | 5.6 | 38 | below candidate threshold: SDE>9 but S/N=5.6, 38 transits with data |
| 350299588 | periodic_it1_short_P60.233d | 60.2333 | 67 | 9.9 | 6.7 | 16 | below candidate threshold: SDE>9 but S/N=6.7, 16 transits with data |
| 350299588 | periodic_it2_long_P296.053d | 296.0535 | 203 | 12.6 | 5.7 | 1 | below candidate threshold: SDE>9 but S/N=5.7, 1 transits with data |
| 350299588 | periodic_it3_long_P236.888d | 236.8875 | 104 | 11.9 | 6.5 | 5 | below candidate threshold: SDE>9 but S/N=6.5, 5 transits with data |
| 260708537 | periodic_it2_short_P104.625d | 104.6246 | 225 | 10.7 | 7.0 | 10 | below candidate threshold: SDE>9 but S/N=7.0, 10 transits with data |
| 177308364 | periodic_it1_long_P584.090d | 584.0905 | 3882 | 25.5 | 50.3 | 2 | below candidate threshold: SDE>9 but S/N=50.3, 2 transits with data |
| 177308364 | periodic_it2_long_P151.930d | 151.9304 | 2165 | 23.6 | 29.0 | 2 | below candidate threshold: SDE>9 but S/N=29.0, 2 transits with data |
| 177308364 | periodic_it3_long_P482.962d | 482.9616 | 3036 | 19.8 | 42.1 | 2 | below candidate threshold: SDE>9 but S/N=42.1, 2 transits with data |
| 177308364 | single_s094_t3874.67 | - | 2314 | - | 7.5 | 1 | not vetted: more than 10 dips on this target |
| 177308364 | single_s036_t2286.74 | - | 4658 | - | 7.4 | 1 | not vetted: more than 10 dips on this target |
| 177308364 | single_s061_t2982.11 | - | 2057 | - | 7.4 | 1 | not vetted: more than 10 dips on this target |
| 177308364 | single_s013_t1668.89 | - | 2678 | - | 7.4 | 1 | not vetted: more than 10 dips on this target |
| 177308364 | single_s030_t2136.68 | - | 2621 | - | 7.3 | 1 | not vetted: more than 10 dips on this target |
| 177308364 | single_s067_t3147.47 | - | 3696 | - | 7.3 | 1 | not vetted: more than 10 dips on this target |
| 177308364 | single_s036_t2285.61 | - | 4128 | - | 7.2 | 1 | not vetted: more than 10 dips on this target |
| 177308364 | single_s098_t4009.75 | - | 2142 | - | 7.2 | 1 | not vetted: more than 10 dips on this target |
| 349095149 | periodic_it1_long_P635.742d | 635.7425 | 387 | 15.9 | 7.2 | 2 | below candidate threshold: SDE>9 but S/N=7.2, 2 transits with data |
| 349095149 | periodic_it2_long_P893.545d | 893.5448 | 678 | 13.6 | 4.5 | 2 | below candidate threshold: SDE>9 but S/N=4.5, 2 transits with data |
| 349095149 | periodic_it2_short_P94.972d | 94.9716 | 169 | 10.0 | 6.1 | 8 | below candidate threshold: SDE>9 but S/N=6.1, 8 transits with data |
| 349095149 | periodic_it3_long_P528.573d | 528.5725 | 571 | 11.2 | 6.3 | 2 | below candidate threshold: SDE>9 but S/N=6.3, 2 transits with data |
| 349095149 | periodic_it3_short_P67.221d | 67.2206 | 151 | 9.3 | 5.2 | 18 | below candidate threshold: SDE>9 but S/N=5.2, 18 transits with data |
| 232982558 | periodic_it1_long_P551.773d | 551.7733 | 685 | 18.9 | 11.7 | 2 | below candidate threshold: SDE>9 but S/N=11.7, 2 transits with data |
| 232982558 | periodic_it2_long_P317.445d | 317.4451 | 546 | 12.5 | 7.2 | 2 | below candidate threshold: SDE>9 but S/N=7.2, 2 transits with data |
| 232982558 | periodic_it2_short_P100.753d | 100.7527 | 235 | 10.4 | 6.6 | 5 | below candidate threshold: SDE>9 but S/N=6.6, 5 transits with data |
| 232982558 | periodic_it3_long_P130.298d | 130.2984 | 153 | 11.4 | 6.4 | 7 | below candidate threshold: SDE>9 but S/N=6.4, 7 transits with data |
| 232982558 | periodic_it3_short_P48.890d | 48.8898 | 186 | 9.7 | 5.7 | 15 | below candidate threshold: SDE>9 but S/N=5.7, 15 transits with data |
| 167719618 | periodic_it1_long_P797.578d | 797.5776 | 889 | 23.1 | 12.9 | 2 | below candidate threshold: SDE>9 but S/N=12.9, 2 transits with data |
| 167719618 | periodic_it3_long_P532.668d | 532.6678 | 701 | 21.1 | 18.4 | 2 | below candidate threshold: SDE>9 but S/N=18.4, 2 transits with data |
| 300038935 | periodic_it1_long_P245.415d | 245.4151 | 251 | 17.2 | 7.0 | 2 | below candidate threshold: SDE>9 but S/N=7.0, 2 transits with data |
| 300038935 | periodic_it1_short_P102.640d | 102.6396 | 160 | 10.5 | 5.8 | 6 | below candidate threshold: SDE>9 but S/N=5.8, 6 transits with data |
| 300038935 | periodic_it2_long_P551.473d | 551.4731 | 322 | 12.7 | 5.4 | 2 | below candidate threshold: SDE>9 but S/N=5.4, 2 transits with data |
| 300038935 | periodic_it2_short_P72.864d | 72.8637 | 127 | 9.1 | 5.8 | 12 | below candidate threshold: SDE>9 but S/N=5.8, 12 transits with data |
| 300038935 | periodic_it3_long_P152.046d | 152.0455 | 176 | 11.1 | 3.4 | 2 | below candidate threshold: SDE>9 but S/N=3.4, 2 transits with data |
| 300038935 | periodic_it3_short_P92.223d | 92.2233 | 152 | 9.2 | 5.2 | 9 | below candidate threshold: SDE>9 but S/N=5.2, 9 transits with data |
| 38571020 | periodic_it2_long_P417.253d | 417.2530 | 686 | 19.7 | 10.0 | 2 | below candidate threshold: SDE>9 but S/N=10.0, 2 transits with data |
| 38571020 | periodic_it3_long_P227.111d | 227.1113 | 591 | 20.8 | 6.7 | 2 | below candidate threshold: SDE>9 but S/N=6.7, 2 transits with data |
| 38571020 | periodic_it3_short_P94.503d | 94.5034 | 208 | 9.3 | 6.7 | 7 | below candidate threshold: SDE>9 but S/N=6.7, 7 transits with data |
| 38846515 | periodic_it1_long_P231.102d | 231.1020 | 1558 | 15.7 | 13.6 | 1 | below candidate threshold: SDE>9 but S/N=13.6, 1 transits with data |
| 38846515 | periodic_it3_long_P367.334d | 367.3339 | 448 | 12.2 | 8.0 | 2 | below candidate threshold: SDE>9 but S/N=8.0, 2 transits with data |
| 38846515 | periodic_it3_short_P1.425d | 1.4247 | 47 | 10.6 | 4.0 | 315 | below candidate threshold: SDE>9 but S/N=4.0, 315 transits with data |
| 294781547 | periodic_it2_long_P278.450d | 278.4499 | 478 | 16.5 | 7.3 | 2 | below candidate threshold: SDE>9 but S/N=7.3, 2 transits with data |
| 294781547 | periodic_it2_short_P103.180d | 103.1803 | 382 | 9.9 | 6.3 | 9 | below candidate threshold: SDE>9 but S/N=6.3, 9 transits with data |
| 294781547 | periodic_it3_long_P314.386d | 314.3859 | 351 | 11.5 | 6.7 | 3 | below candidate threshold: SDE>9 but S/N=6.7, 3 transits with data |
| 294781547 | periodic_it3_short_P99.820d | 99.8201 | 228 | 11.3 | 5.7 | 5 | below candidate threshold: SDE>9 but S/N=5.7, 5 transits with data |
| 391904697 | periodic_it1_long_P435.536d | 435.5361 | 3031 | 31.8 | 6.9 | 1 | below candidate threshold: SDE>9 but S/N=6.9, 1 transits with data |
| 391904697 | periodic_it2_long_P815.101d | 815.1008 | 1250 | 20.1 | 7.8 | 2 | below candidate threshold: SDE>9 but S/N=7.8, 2 transits with data |
| 391904697 | periodic_it3_long_P738.882d | 738.8822 | 1783 | 16.0 | 8.7 | 2 | below candidate threshold: SDE>9 but S/N=8.7, 2 transits with data |
| 299945285 | periodic_it1_long_P167.072d | 167.0720 | 314 | 11.5 | 6.6 | 4 | below candidate threshold: SDE>9 but S/N=6.6, 4 transits with data |
| 299945285 | periodic_it2_long_P412.223d | 412.2229 | 277 | 11.3 | 6.7 | 3 | below candidate threshold: SDE>9 but S/N=6.7, 3 transits with data |
| 299945285 | periodic_it3_long_P857.995d | 857.9945 | 611 | 9.6 | 5.4 | 2 | below candidate threshold: SDE>9 but S/N=5.4, 2 transits with data |
| 177077336 | periodic_it1_long_P500.582d | 500.5820 | 2014 | 34.8 | 26.7 | 2 | below candidate threshold: SDE>9 but S/N=26.7, 2 transits with data |
| 177077336 | periodic_it2_long_P487.793d | 487.7932 | 1643 | 25.5 | 14.4 | 1 | below candidate threshold: SDE>9 but S/N=14.4, 1 transits with data |
| 177077336 | periodic_it3_long_P340.572d | 340.5721 | 1343 | 25.4 | 14.7 | 1 | below candidate threshold: SDE>9 but S/N=14.7, 1 transits with data |
| 198356533 | periodic_it1_long_P186.578d | 186.5776 | 254 | 19.8 | 8.5 | 2 | below candidate threshold: SDE>9 but S/N=8.5, 2 transits with data |
| 198206613 | periodic_it1_short_P77.917d | 77.9170 | 255 | 10.2 | 6.9 | 11 | below candidate threshold: SDE>9 but S/N=6.9, 11 transits with data |
| 198206613 | periodic_it2_long_P372.870d | 372.8700 | 705 | 19.6 | 9.6 | 1 | below candidate threshold: SDE>9 but S/N=9.6, 1 transits with data |
| 229944666 | periodic_it2_long_P264.717d | 264.7167 | 718 | 12.6 | 9.0 | 2 | below candidate threshold: SDE>9 but S/N=9.0, 2 transits with data |
| 198360694 | periodic_it1_long_P364.817d | 364.8171 | 1031 | 18.0 | 9.6 | 1 | below candidate threshold: SDE>9 but S/N=9.6, 1 transits with data |
| 198360694 | periodic_it3_short_P80.381d | 80.3809 | 260 | 10.4 | 7.0 | 8 | below candidate threshold: SDE>9 but S/N=7.0, 8 transits with data |
| 287152495 | periodic_it1_long_P977.207d | 977.2067 | 1725 | 10.5 | 5.3 | 2 | below candidate threshold: SDE>9 but S/N=5.3, 2 transits with data |
| 287152495 | periodic_it1_short_P32.758d | 32.7581 | 418 | 9.7 | 6.2 | 26 | below candidate threshold: SDE>9 but S/N=6.2, 26 transits with data |
| 287152495 | periodic_it2_long_P126.356d | 126.3561 | 535 | 9.8 | 5.8 | 8 | below candidate threshold: SDE>9 but S/N=5.8, 8 transits with data |
| 287152495 | periodic_it3_long_P330.544d | 330.5438 | 807 | 9.6 | 6.6 | 3 | below candidate threshold: SDE>9 but S/N=6.6, 3 transits with data |
| 287152495 | periodic_it3_short_P6.956d | 6.9557 | 253 | 9.1 | 5.6 | 120 | below candidate threshold: SDE>9 but S/N=5.6, 120 transits with data |
| 220414682 | periodic_it1_long_P432.263d | 432.2634 | 291 | 17.4 | 7.3 | 1 | below candidate threshold: SDE>9 but S/N=7.3, 1 transits with data |
| 220414682 | periodic_it1_short_P49.149d | 49.1485 | 87 | 10.2 | 6.8 | 18 | below candidate threshold: SDE>9 but S/N=6.8, 18 transits with data |
| 220414682 | periodic_it2_long_P182.742d | 182.7423 | 178 | 13.0 | 6.7 | 5 | below candidate threshold: SDE>9 but S/N=6.7, 5 transits with data |
| 220414682 | periodic_it2_short_P103.284d | 103.2840 | 115 | 9.2 | 4.4 | 4 | below candidate threshold: SDE>9 but S/N=4.4, 4 transits with data |
| 364393429 | periodic_it1_long_P831.517d | 831.5172 | 503 | 16.7 | 8.3 | 2 | below candidate threshold: SDE>9 but S/N=8.3, 2 transits with data |
| 364393429 | periodic_it1_short_P79.852d | 79.8520 | 199 | 10.9 | 6.6 | 14 | below candidate threshold: SDE>9 but S/N=6.6, 14 transits with data |
| 364393429 | periodic_it2_long_P985.410d | 985.4104 | 430 | 13.8 | 6.2 | 1 | below candidate threshold: SDE>9 but S/N=6.2, 1 transits with data |
| 364393429 | periodic_it2_short_P16.402d | 16.4019 | 101 | 11.0 | 5.5 | 56 | below candidate threshold: SDE>9 but S/N=5.5, 56 transits with data |
| 364393429 | periodic_it3_short_P82.608d | 82.6080 | 186 | 12.5 | 5.7 | 11 | below candidate threshold: SDE>9 but S/N=5.7, 11 transits with data |
| 364393429 | periodic_it3_long_P808.362d | 808.3623 | 409 | 11.4 | 6.0 | 2 | below candidate threshold: SDE>9 but S/N=6.0, 2 transits with data |
| 30037565 | periodic_it1_long_P870.243d | 870.2429 | 4862 | 18.1 | 61.7 | 1 | below candidate threshold: SDE>9 but S/N=61.7, 1 transits with data |
| 30037565 | periodic_it2_long_P939.211d | 939.2106 | 2709 | 17.0 | 35.7 | 1 | below candidate threshold: SDE>9 but S/N=35.7, 1 transits with data |
| 30037565 | periodic_it3_long_P883.721d | 883.7214 | 2333 | 16.7 | 29.9 | 1 | below candidate threshold: SDE>9 but S/N=29.9, 1 transits with data |
| 260004324 | periodic_it1_long_P650.525d | 650.5246 | 1094 | 26.5 | 13.9 | 2 | below candidate threshold: SDE>9 but S/N=13.9, 2 transits with data |
| 260004324 | periodic_it3_long_P334.014d | 334.0142 | 415 | 17.7 | 7.6 | 2 | below candidate threshold: SDE>9 but S/N=7.6, 2 transits with data |
| 260004324 | periodic_it3_short_P81.661d | 81.6614 | 192 | 10.6 | 6.2 | 14 | below candidate threshold: SDE>9 but S/N=6.2, 14 transits with data |

## Signal by signal

### TIC 30037565 - single_s098_t3995.50

Single dip at 3995.501 BTJD (sector 98), duration 12.0 h, depth 4300 ppm, S/N -; host of TOI-1209.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=870.24 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.71/1.00/0.88 (event not fully bracketed by data)
- `sap`: pass - SAP depth 7236 ppm vs PDCSAP 4300 ppm
- `background`: pass - background changes by -559.4 e-/s during the event (-1.2 sigma)
- `centroid_moments`: **FAIL** - centroid shift col -12.09 mpx (-4.7 sigma), row -15.04 mpx (-3.5 sigma)
- `common_mode`: warn - 0/10 other targets show a >3 sigma dip at the same time (max 2.8 sigma; 3 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 0 brightening(s) of comparable significance and 3 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 82 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, centroid_moments, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/30037565/single_s098_t3995.50/`

### TIC 30037565 - single_s098_t4035.34

Single dip at 4035.335 BTJD (sector 98), duration 10.0 h, depth - ppm, S/N -; host of TOI-1209.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=939.21 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event has too little data on its flanks to measure a depth
- `coverage`: **FAIL** - data coverage in/left/right = 0.70/0.00/0.83 (event not fully bracketed by data)
- `sap`: - - SAP flux unusable around the event
- `background`: pass - background changes by -92.7 e-/s during the event (-1.4 sigma)
- `centroid_moments`: **FAIL** - centroid shift col -4.13 mpx (-9.4 sigma), row +0.59 mpx (+2.1 sigma)
- `common_mode`: pass - 0/1 other targets show a >3 sigma dip at the same time (max -0.8 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 3 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 48 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, centroid_moments, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/30037565/single_s098_t4035.34/`

### TIC 38571020 - periodic_it1_long_P463.266d

P = 463.33467 d, T0 = 1685.8480 BTJD, duration 15.3 h, depth 689 +- 313 ppm, 3 transits, SDE 17.0, TLS S/N 11.5; host of TOI-721.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 37.7075: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 689+-313 ppm (error includes transit-to-transit scatter, chi2_red=56.6): 2.2 sigma; TLS S/N 11.5 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (3 odd, 0 even)
- `secondary`: pass - phase 0.5: -23 ppm (-0.7 sigma); deepest other dip 133 ppm at phase -0.37 (3.8 sigma, expected max from noise ~3.6)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.15) preferred by dchi2=20.0; no fit with stellar density within x2 of TIC (0.51 rho_sun) is acceptable (dchi2=19.9; non-grazing fit wants 0.61): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 98 carries 57% of the signal; one transit (t=4002.52) carries 57% of the signal
- `systematics`: **FAIL** - 99% of the signal comes from transits next to momentum dumps (42%) or gap edges (57%)
- `centroid_moments`: - - in-transit centroid shift dx=-8.883+-9.321, dy=+2.218+-2.409 mpx (1.3 sigma); implied source offset 279+-293 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, shape, sectors, systematics

Plots and parameters: `results/38571020/periodic_it1_long_P463.266d/`

### TIC 38571020 - single_s013_t1682.02

Single dip at 1682.022 BTJD (sector 13), duration 10.0 h, depth - ppm, S/N -; host of TOI-721.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=417.25 d
- `known_alias`: **FAIL** - event falls 7.4 h from a half-period epoch of the known planet (P=12.2876 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: **FAIL** - event has too little data on its flanks to measure a depth
- `coverage`: **FAIL** - data coverage in/left/right = 0.70/1.00/0.00 (event not fully bracketed by data)
- `sap`: - - SAP flux unusable around the event
- `background`: **FAIL** - background changes by +12.2 e-/s during the event (+6.0 sigma)
- `centroid_moments`: **FAIL** - centroid shift col -6.62 mpx (-6.8 sigma), row +1.23 mpx (+4.5 sigma)
- `common_mode`: **FAIL** - 4/15 other targets show a >3 sigma dip at the same time (max 13.0 sigma; 5 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 85 d (longer if grazing)
- `difference_image`: - - not run: known_alias, systematics, coverage, background, centroid_moments, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/38571020/single_s013_t1682.02/`

### TIC 38571020 - single_s066_t3122.78

Single dip at 3122.778 BTJD (sector 66), duration 6.0 h, depth 1075 ppm, S/N -; host of TOI-721.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=227.11 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.72/1.00/0.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 142 ppm vs PDCSAP 1075 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +423.1 e-/s during the event (+2.8 sigma)
- `centroid_moments`: pass - centroid shift col -0.08 mpx (-0.5 sigma), row +0.04 mpx (+0.3 sigma)
- `common_mode`: pass - 0/1 other targets show a >3 sigma dip at the same time (max -0.9 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 18 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/38571020/single_s066_t3122.78/`

### TIC 38846515 - periodic_it2_short_P69.889d

P = 69.89094 d, T0 = 1332.2707 BTJD, duration 7.2 h, depth 323 +- 61 ppm, 10 transits, SDE 9.5, TLS S/N 8.0; host of TOI-106.01.

**Verdict:** **False positive.** V-shaped and incompatible with the stellar density; depths vary from 75 to 680 ppm between transits.

- `known_alias`: pass - period ratio to the known planet 24.5283: not a low-order alias
- `depth_snr`: warn - depth from 10 individual transits 323+-61 ppm (error includes transit-to-transit scatter, chi2_red=4.3): 5.3 sigma; TLS S/N 8.0
- `odd_even`: pass - odd 360+-97 ppm, even 286+-83 ppm (0.6 sigma)
- `secondary`: pass - phase 0.5: -24 ppm (-0.8 sigma); deepest other dip 69 ppm at phase +0.07 (2.2 sigma, expected max from noise ~3.3)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.03) preferred by dchi2=16.0; no fit with stellar density within x2 of TIC (0.26 rho_sun) is acceptable (dchi2=9.6; non-grazing fit wants 0.15): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=4.3)
- `systematics`: pass - 0% of signal near dumps, 6% near gap edges (unweighted share of epochs near either: 10%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.344+-0.308, dy=+0.012+-0.190 mpx (1.1 sigma); implied source offset 22+-24 arcsec
- `crossmatch`: warn - 1 catalogued EB(s) within 3 arcmin (period does not match): TESS-EB 0038846515 P=2.8493839 at 0.0 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed shape
- `triceratops`: - - not run: failed shape

Plots and parameters: `results/38846515/periodic_it2_short_P69.889d/`

### TIC 38846515 - periodic_it2_long_P188.971d

P = 188.98979 d, T0 = 1504.7587 BTJD, duration 6.0 h, depth 567 +- 93 ppm, 4 transits, SDE 16.2, TLS S/N 8.9; host of TOI-106.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 66.3261: not a low-order alias
- `depth_snr`: warn - depth from 4 individual transits 567+-93 ppm (error includes transit-to-transit scatter, chi2_red=3.3): 6.1 sigma; TLS S/N 8.9
- `odd_even`: pass - odd 618+-160 ppm, even 523+-149 ppm (0.4 sigma)
- `secondary`: **FAIL** - phase 0.5: -48 ppm (-0.8 sigma); deepest other dip 541 ppm at phase +0.35 (8.9 sigma, expected max from noise ~3.6)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.59, Rp/Rs=0.021) is as good as any (dchi2=7.4); duration consistent with the TIC stellar density (0.26 rho_sun; fit with rho=0.40, b=0.59 within dchi2=7.4 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=3.3)
- `systematics`: **FAIL** - 50% of the signal comes from transits next to momentum dumps (0%) or gap edges (50%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.074+-0.113, dy=+0.257+-0.122 mpx (2.2 sigma); implied source offset 10+-6 arcsec
- `crossmatch`: warn - 1 catalogued EB(s) within 3 arcmin (period does not match): TESS-EB 0038846515 P=2.8493839 at 0.0 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed secondary, systematics
- `triceratops`: - - not run: failed secondary, systematics

Plots and parameters: `results/38846515/periodic_it2_long_P188.971d/`

### TIC 38846515 - single_s065_t3083.13

Single dip at 3083.135 BTJD (sector 65), duration 12.0 h, depth 2898 ppm, S/N -; host of TOI-106.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: warn - event coincides with a transit of periodic signal(s) P=1.425 d; the periodic search reported this dip as part of a 1-event peak at P=231.10 d
- `known_alias`: **FAIL** - event falls 6.2 h from a half-period epoch of the known planet (P=2.8494 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/1.00/0.29 (event not fully bracketed by data)
- `sap`: pass - SAP depth 1680 ppm vs PDCSAP 2898 ppm
- `background`: pass - background changes by -1108.7 e-/s during the event (-2.5 sigma)
- `centroid_moments`: **FAIL** - centroid shift col +1.68 mpx (+2.8 sigma), row +3.36 mpx (+4.6 sigma)
- `common_mode`: **FAIL** - 2/15 other targets show a >3 sigma dip at the same time (max 4.4 sigma; 2 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 74 d (longer if grazing)
- `difference_image`: - - not run: known_alias, systematics, coverage, centroid_moments, common_mode, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/38846515/single_s065_t3083.13/`

### TIC 141770198 - periodic_it1_long_P247.000d

P = 247.00049 d, T0 = 1421.5431 BTJD, duration 8.3 h, depth 149 +- 27 ppm, 3 transits, SDE 19.3, TLS S/N 8.6; host of TOI-4555.01.

**Verdict:** **Not credible: stellar variability or chance alignment.** Three dips (sectors 31, 67, 95) of unequal depth (chi2_red 2.4) that are broad and not box-shaped when looked at individually; 44 % of the S/N comes from one of them and the rest is under 6 sigma. The period is within 1.5 % of two thirds of a year, and the inverted light curve of this F star yields a fake long-period peak of S/N 12.4. The pixel data show no dimming at the target (-14 +- 167 ppm). SPOC did not flag it.

SPOC's own multi-sector searches (3 runs, 3 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `known_alias`: pass - period ratio to the known planet 0.4726: not a low-order alias
- `depth_snr`: warn - depth from 3 individual transits 149+-27 ppm (error includes transit-to-transit scatter, chi2_red=2.4): 5.5 sigma; TLS S/N 8.6
- `odd_even`: - - too few transits for odd/even (2 odd, 1 even)
- `secondary`: pass - phase 0.5: -19 ppm (-1.2 sigma); deepest other dip 50 ppm at phase +0.46 (3.2 sigma, expected max from noise ~3.6)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.014) is as good as any (dchi2=0.1); duration consistent with the TIC stellar density (0.42 rho_sun; fit with rho=0.22, b=0.88 within dchi2=0.0 of the best)
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=2.42; max sector share 44%; S/N 8.6 -> 5.8 without the strongest sector
- `systematics`: warn - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%); period is close to 2/3 x 1 year (365.25 d)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.047+-0.090, dy=+0.156+-0.112 mpx (1.5 sigma); implied source offset 23+-20 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: warn - strongest fake 'transit' in the inverted light curve (long-period regime): P=511.95 d, SDE 11.2, S/N 12.4, 2 events; this signal: SDE 19.3, S/N 8.6 -> NOT clearly stronger than what noise alone produces in this light curve
- `difference_image`: - - signal too weak at pixel level with 3 sectors / 3 dump-free events combined (difference-image detection 2.4 sigma, needs 4.0; depth at target -14+-167 ppm); no localisation
- `triceratops`: warn - FPP=0.11+-0.043, NFPP=0.00264 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/141770198/periodic_it1_long_P247.000d/`

### TIC 141770198 - single_s066_t3111.96

Single dip at 3111.961 BTJD (sector 66), duration 1.5 h, depth - ppm, S/N -; host of TOI-4555.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=924.86 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event has too little data on its flanks to measure a depth
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.33/0.00 (event not fully bracketed by data)
- `sap`: - - SAP flux unusable around the event
- `background`: pass - background changes by -108.6 e-/s during the event (-1.8 sigma)
- `centroid_moments`: pass - centroid shift col +0.03 mpx (+0.1 sigma), row +2.12 mpx (+2.5 sigma)
- `common_mode`: **FAIL** - 1/7 other targets show a >3 sigma dip at the same time (max 7.4 sigma; 2 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 0 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/141770198/single_s066_t3111.96/`

### TIC 167719618 - periodic_it3_short_P92.264d

P = 92.26401 d, T0 = 1369.1824 BTJD, duration 8.6 h, depth 326 +- 137 ppm, 12 transits, SDE 12.5, TLS S/N 13.0; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.1298: not a low-order alias
- `depth_snr`: **FAIL** - depth from 12 individual transits 326+-137 ppm (error includes transit-to-transit scatter, chi2_red=100.1): 2.4 sigma; TLS S/N 13.0 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 281+-210 ppm, even 370+-194 ppm (0.3 sigma)
- `secondary`: pass - phase 0.5: -19 ppm (-0.7 sigma); deepest other dip 113 ppm at phase -0.38 (4.1 sigma, expected max from noise ~3.3)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.11) preferred by dchi2=27.9; no fit with stellar density within x2 of TIC (1.80 rho_sun) is acceptable (dchi2=64.1; non-grazing fit wants 0.16): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=100.1)
- `systematics`: **FAIL** - 55% of the signal comes from transits next to momentum dumps (0%) or gap edges (55%); period is close to 1/4 x 1 year (365.25 d)
- `centroid_moments`: - - in-transit centroid shift dx=-0.689+-0.567, dy=-2.972+-2.182 mpx (1.8 sigma); implied source offset 197+-145 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, systematics
- `triceratops`: - - not run: failed depth_snr, shape, systematics

Plots and parameters: `results/167719618/periodic_it3_short_P92.264d/`

### TIC 167719618 - periodic_it2_short_P92.266d

P = 92.26959 d, T0 = 1334.5708 BTJD, duration 18.4 h, depth 413 +- 122 ppm, 11 transits, SDE 11.2, TLS S/N 13.5; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.1298: not a low-order alias
- `depth_snr`: **FAIL** - depth from 11 individual transits 413+-122 ppm (error includes transit-to-transit scatter, chi2_red=157.5): 3.4 sigma; TLS S/N 13.5 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 549+-213 ppm, even 301+-137 ppm (1.0 sigma)
- `secondary`: pass - phase 0.5: -46 ppm (-2.2 sigma); deepest other dip 62 ppm at phase -0.15 (2.9 sigma, expected max from noise ~3.1)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.48, Rp/Rs=0.019) is as good as any (dchi2=29.8); no fit with stellar density within x2 of TIC (1.80 rho_sun) is acceptable (dchi2=1079.3; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=157.5)
- `systematics`: **FAIL** - 71% of the signal comes from transits next to momentum dumps (71%) or gap edges (0%); period is close to 1/4 x 1 year (365.25 d)
- `centroid_moments`: - - in-transit centroid shift dx=+1.321+-0.998, dy=+4.952+-2.330 mpx (2.5 sigma); implied source offset 260+-129 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/167719618/periodic_it2_short_P92.266d/`

### TIC 167719618 - periodic_it1_short_P92.420d

P = 92.42310 d, T0 = 1369.2883 BTJD, duration 8.9 h, depth 426 +- 186 ppm, 9 transits, SDE 13.3, TLS S/N 17.8; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.1300: not a low-order alias
- `depth_snr`: **FAIL** - depth from 9 individual transits 426+-186 ppm (error includes transit-to-transit scatter, chi2_red=144.5): 2.3 sigma; TLS S/N 17.8 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 265+-240 ppm, even 562+-286 ppm (0.8 sigma)
- `secondary`: pass - phase 0.5: -31 ppm (-1.1 sigma); deepest other dip 71 ppm at phase +0.11 (2.5 sigma, expected max from noise ~3.3)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.019) is as good as any (dchi2=4.3); no fit with stellar density within x2 of TIC (1.80 rho_sun) is acceptable (dchi2=94.1; non-grazing fit wants 0.17): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=144.5)
- `systematics`: **FAIL** - 58% of the signal comes from transits next to momentum dumps (25%) or gap edges (33%); period is close to 1/4 x 1 year (365.25 d)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.037+-0.105, dy=-0.098+-0.280 mpx (0.5 sigma); implied source offset 5+-15 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/167719618/periodic_it1_short_P92.420d/`

### TIC 167719618 - periodic_it2_long_P376.174d

P = 376.21896 d, T0 = 1412.6528 BTJD, duration 15.8 h, depth 967 +- 343 ppm, 3 transits, SDE 20.2, TLS S/N 17.7; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.5293: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 967+-343 ppm (error includes transit-to-transit scatter, chi2_red=278.8): 2.8 sigma; TLS S/N 17.7 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (0 odd, 3 even)
- `secondary`: **FAIL** - phase 0.5: 37 ppm (+0.8 sigma); deepest other dip 354 ppm at phase -0.21 (8.0 sigma, expected max from noise ~3.5)
- `shape`: **FAIL** - V-shaped: grazing fit (b=0.97) preferred by dchi2=52.5; no fit with stellar density within x2 of TIC (1.80 rho_sun) is acceptable (dchi2=387.3; non-grazing fit wants 0.06): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=278.84; max sector share 45%; S/N 47.1 -> 31.5 without the strongest sector
- `systematics`: **FAIL** - 89% of the signal comes from transits next to momentum dumps (89%) or gap edges (0%)
- `centroid_moments`: - - in-transit centroid shift dx=-11.253+-19.577, dy=-6.476+-3.117 mpx (2.2 sigma); implied source offset 282+-431 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, secondary, shape, systematics
- `triceratops`: - - not run: failed depth_snr, secondary, shape, systematics

Plots and parameters: `results/167719618/periodic_it2_long_P376.174d/`

### TIC 167719618 - single_s001_t1348.95

Single dip at 1348.947 BTJD (sector 1), duration 1.5 h, depth 1040 ppm, S/N -; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.11/0.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 217 ppm vs PDCSAP 1040 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +142.0 e-/s during the event (+3.7 sigma)
- `centroid_moments`: pass - centroid shift col +2.65 mpx (+3.5 sigma), row +5.76 mpx (+1.6 sigma)
- `common_mode`: **FAIL** - 3/13 other targets show a >3 sigma dip at the same time (max 4.1 sigma; 3 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 1 d (longer if grazing)
- `difference_image`: - - not run: coverage, sap, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/167719618/single_s001_t1348.95/`

### TIC 167719618 - single_s004_t1421.54

Single dip at 1421.537 BTJD (sector 4), duration 8.0 h, depth - ppm, S/N -; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event has too little data on its flanks to measure a depth
- `coverage`: **FAIL** - data coverage in/left/right = 0.71/0.00/1.00 (event not fully bracketed by data)
- `sap`: - - SAP flux unusable around the event
- `background`: pass - background changes by -480.1 e-/s during the event (-1.2 sigma)
- `centroid_moments`: **FAIL** - centroid shift col +118.96 mpx (+13.4 sigma), row -59.51 mpx (-15.5 sigma)
- `common_mode`: **FAIL** - 1/15 other targets show a >3 sigma dip at the same time (max 4.0 sigma; 6 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 154 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, centroid_moments, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/167719618/single_s004_t1421.54/`

### TIC 167719618 - single_s010_t1571.54

Single dip at 1571.536 BTJD (sector 10), duration 6.0 h, depth 989 ppm, S/N -; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.00/1.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 4 ppm vs PDCSAP 989 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +342.9 e-/s during the event (+1.5 sigma)
- `centroid_moments`: pass - centroid shift col +2.27 mpx (+2.7 sigma), row -3.25 mpx (-2.7 sigma)
- `common_mode`: pass - 0/6 other targets show a >3 sigma dip at the same time (max 1.6 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 65 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/167719618/single_s010_t1571.54/`

### TIC 167719618 - single_s061_t2969.58

Single dip at 2969.577 BTJD (sector 61), duration 3.0 h, depth 945 ppm, S/N -; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.72/0.00/1.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 236 ppm vs PDCSAP 945 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +1.0 e-/s during the event (+1.8 sigma)
- `centroid_moments`: **FAIL** - centroid shift col -9.77 mpx (-1.4 sigma), row -6.44 mpx (-7.5 sigma)
- `common_mode`: warn - 1/13 other targets show a >3 sigma dip at the same time (max 3.1 sigma; 1 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 8 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap, centroid_moments, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/167719618/single_s061_t2969.58/`

### TIC 167719618 - single_s066_t3111.95

Single dip at 3111.946 BTJD (sector 66), duration 1.5 h, depth - ppm, S/N -; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event has too little data on its flanks to measure a depth
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.00/0.00 (event not fully bracketed by data)
- `sap`: - - SAP flux unusable around the event
- `background`: pass - background changes by -516.9 e-/s during the event (-2.0 sigma)
- `centroid_moments`: pass - centroid shift col -1.16 mpx (-3.0 sigma), row +1.09 mpx (+2.4 sigma)
- `common_mode`: **FAIL** - 1/9 other targets show a >3 sigma dip at the same time (max 7.9 sigma; 3 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 1 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, common_mode, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/167719618/single_s066_t3111.95/`

### TIC 167719618 - single_s087_t3683.38

Single dip at 3683.383 BTJD (sector 87), duration 3.0 h, depth 1058 ppm, S/N -; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=532.67 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: **FAIL** - data coverage in/left/right = 0.94/1.00/0.28 (event not fully bracketed by data)
- `sap`: pass - SAP depth 1377 ppm vs PDCSAP 1058 ppm
- `background`: pass - background changes by +1.7 e-/s during the event (+2.2 sigma)
- `centroid_moments`: pass - centroid shift col -0.81 mpx (-0.9 sigma), row -6.13 mpx (-0.9 sigma)
- `common_mode`: warn - 0/17 other targets show a >3 sigma dip at the same time (max 2.3 sigma; 2 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 8 d (longer if grazing)
- `difference_image`: - - not run: coverage, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/167719618/single_s087_t3683.38/`

### TIC 167719618 - single_s088_t3703.81

Single dip at 3703.814 BTJD (sector 88), duration 8.0 h, depth 921 ppm, S/N -; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=797.58 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.71/1.00/0.12 (event not fully bracketed by data)
- `sap`: pass - SAP depth 654 ppm vs PDCSAP 921 ppm
- `background`: pass - background changes by -243.2 e-/s during the event (-1.0 sigma)
- `centroid_moments`: pass - centroid shift col -1.26 mpx (-1.2 sigma), row -0.17 mpx (-0.0 sigma)
- `common_mode`: warn - 0/15 other targets show a >3 sigma dip at the same time (max 2.4 sigma; 1 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 154 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/167719618/single_s088_t3703.81/`

### TIC 167719618 - single_s094_t3862.54

Single dip at 3862.544 BTJD (sector 94), duration 1.0 h, depth 1814 ppm, S/N -; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.83/0.00/1.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 1991 ppm vs PDCSAP 1814 ppm
- `background`: pass - background changes by +5.5 e-/s during the event (+3.7 sigma)
- `centroid_moments`: pass - centroid shift col +0.65 mpx (+2.1 sigma), row +1.01 mpx (+2.8 sigma)
- `common_mode`: **FAIL** - 2/8 other targets show a >3 sigma dip at the same time (max 5.2 sigma; 2 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 0 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/167719618/single_s094_t3862.54/`

### TIC 167719618 - single_s094_t3876.04

Single dip at 3876.044 BTJD (sector 94), duration 1.5 h, depth 985 ppm, S/N -; host of TOI-4503.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.00/1.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 551 ppm vs PDCSAP 985 ppm
- `background`: **FAIL** - background changes by +4.0 e-/s during the event (+4.4 sigma)
- `centroid_moments`: pass - centroid shift col -0.12 mpx (-0.7 sigma), row +0.65 mpx (+2.5 sigma)
- `common_mode`: **FAIL** - 5/17 other targets show a >3 sigma dip at the same time (max 13.8 sigma; 7 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 1 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, background, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/167719618/single_s094_t3876.04/`

### TIC 177077336 - periodic_it3_short_P87.799d

P = 87.79942 d, T0 = 1369.0718 BTJD, duration 6.4 h, depth 338 +- 159 ppm, 10 transits, SDE 9.2, TLS S/N 11.6; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 61.9240: not a low-order alias
- `depth_snr`: **FAIL** - depth from 10 individual transits 338+-159 ppm (error includes transit-to-transit scatter, chi2_red=30.2): 2.1 sigma; TLS S/N 11.6 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 321+-184 ppm, even 380+-380 ppm (0.1 sigma)
- `secondary`: pass - phase 0.5: -39 ppm (-0.9 sigma); deepest other dip 174 ppm at phase -0.07 (3.8 sigma, expected max from noise ~3.4)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.11) preferred by dchi2=23.3; no fit with stellar density within x2 of TIC (1.85 rho_sun) is acceptable (dchi2=22.8; non-grazing fit wants 1.42): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=30.2)
- `systematics`: pass - 0% of signal near dumps, 34% near gap edges (unweighted share of epochs near either: 40%)
- `centroid_moments`: - - in-transit centroid shift dx=-0.352+-0.391, dy=-3.022+-1.687 mpx (2.0 sigma); implied source offset 189+-108 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape
- `triceratops`: - - not run: failed depth_snr, shape

Plots and parameters: `results/177077336/periodic_it3_short_P87.799d/`

### TIC 177077336 - periodic_it2_short_P101.333d

P = 101.33577 d, T0 = 1361.3575 BTJD, duration 15.7 h, depth 522 +- 154 ppm, 9 transits, SDE 10.2, TLS S/N 10.4; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 71.4710: not a low-order alias
- `depth_snr`: **FAIL** - depth from 9 individual transits 522+-154 ppm (error includes transit-to-transit scatter, chi2_red=63.3): 3.4 sigma; TLS S/N 10.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 443+-170 ppm, even 583+-255 ppm (0.5 sigma)
- `secondary`: pass - phase 0.5: -21 ppm (-0.6 sigma); deepest other dip 106 ppm at phase -0.40 (3.1 sigma, expected max from noise ~3.1)
- `shape`: **FAIL** - V-shaped: grazing fit (b=0.97) preferred by dchi2=39.3; no fit with stellar density within x2 of TIC (1.85 rho_sun) is acceptable (dchi2=306.1; non-grazing fit wants 0.04): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=63.3)
- `systematics`: **FAIL** - 83% of the signal comes from transits next to momentum dumps (68%) or gap edges (15%)
- `centroid_moments`: - - in-transit centroid shift dx=-2.396+-0.932, dy=+2.878+-2.875 mpx (2.8 sigma); implied source offset 151+-122 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, systematics
- `triceratops`: - - not run: failed depth_snr, shape, systematics

Plots and parameters: `results/177077336/periodic_it2_short_P101.333d/`

### TIC 177077336 - periodic_it1_short_P102.984d

P = 102.98560 d, T0 = 1442.6177 BTJD, duration 8.3 h, depth 659 +- 465 ppm, 8 transits, SDE 10.3, TLS S/N 16.6; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 72.6346: not a low-order alias
- `depth_snr`: **FAIL** - depth from 8 individual transits 659+-465 ppm (error includes transit-to-transit scatter, chi2_red=267.2): 1.4 sigma; TLS S/N 16.6 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 555+-764 ppm, even 757+-652 ppm (0.2 sigma)
- `secondary`: pass - phase 0.5: -2 ppm (-0.1 sigma); deepest other dip 115 ppm at phase +0.07 (2.5 sigma, expected max from noise ~3.3)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.028) is as good as any (dchi2=7.1); duration consistent with the TIC stellar density (1.85 rho_sun; fit with rho=1.18, b=0.00 within dchi2=8.1 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=267.2)
- `systematics`: **FAIL** - 90% of the signal comes from transits next to momentum dumps (41%) or gap edges (90%)
- `centroid_moments`: - - in-transit centroid shift dx=-9.040+-7.395, dy=-4.649+-3.269 mpx (1.9 sigma); implied source offset 324+-258 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/177077336/periodic_it1_short_P102.984d/`

### TIC 177077336 - single_s063_t3034.03

Single dip at 3034.030 BTJD (sector 63), duration 3.0 h, depth 1981 ppm, S/N -; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=487.79 d
- `known_alias`: **FAIL** - event falls 2.0 h from a half-period epoch of the known planet (P=1.4179 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: **FAIL** - data coverage in/left/right = 0.72/1.00/0.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth -872 ppm vs PDCSAP 1981 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -1.4 e-/s during the event (-2.9 sigma)
- `centroid_moments`: pass - centroid shift col -2.63 mpx (-1.2 sigma), row -7.99 mpx (-1.0 sigma)
- `common_mode`: **FAIL** - 2/15 other targets show a >3 sigma dip at the same time (max 5.2 sigma; 3 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 8 d (longer if grazing)
- `difference_image`: - - not run: known_alias, coverage, sap, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177077336/single_s063_t3034.03/`

### TIC 177077336 - single_s068_t3175.01

Single dip at 3175.009 BTJD (sector 68), duration 1.5 h, depth 1580 ppm, S/N -; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/1.00/0.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth -665 ppm vs PDCSAP 1580 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -0.7 e-/s during the event (-1.3 sigma)
- `centroid_moments`: pass - centroid shift col +0.23 mpx (+0.8 sigma), row +0.44 mpx (+0.7 sigma)
- `common_mode`: pass - 0/17 other targets show a >3 sigma dip at the same time (max 1.7 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 1 d (longer if grazing)
- `difference_image`: - - not run: coverage, sap
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177077336/single_s068_t3175.01/`

### TIC 177077336 - single_s087_t3683.81

Single dip at 3683.808 BTJD (sector 87), duration 12.0 h, depth 1235 ppm, S/N -; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=340.57 d
- `known_alias`: **FAIL** - event falls 7.6 h from a half-period epoch of the known planet (P=1.4179 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.72/0.76/1.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 229 ppm vs PDCSAP 1235 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -1.3 e-/s during the event (-0.5 sigma)
- `centroid_moments`: **FAIL** - centroid shift col -1.96 mpx (-5.2 sigma), row -17.30 mpx (-1.9 sigma)
- `common_mode`: **FAIL** - 2/15 other targets show a >3 sigma dip at the same time (max 11.6 sigma; 4 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 533 d (longer if grazing)
- `difference_image`: - - not run: known_alias, systematics, coverage, sap, centroid_moments, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177077336/single_s087_t3683.81/`

### TIC 177077336 - single_s090_t3768.15

Single dip at 3768.154 BTJD (sector 90), duration 4.0 h, depth 1973 ppm, S/N -; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=500.58 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: **FAIL** - data coverage in/left/right = 0.71/1.00/0.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 389 ppm vs PDCSAP 1973 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +1.2 e-/s during the event (+1.4 sigma)
- `centroid_moments`: pass - centroid shift col -6.66 mpx (-1.5 sigma), row -17.66 mpx (-1.7 sigma)
- `common_mode`: **FAIL** - 3/15 other targets show a >3 sigma dip at the same time (max 6.2 sigma; 6 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 20 d (longer if grazing)
- `difference_image`: - - not run: coverage, sap, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177077336/single_s090_t3768.15/`

### TIC 177077336 - single_s094_t3876.04

Single dip at 3876.043 BTJD (sector 94), duration 1.5 h, depth 1192 ppm, S/N -; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.00/1.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 724 ppm vs PDCSAP 1192 ppm
- `background`: pass - background changes by -0.9 e-/s during the event (-1.3 sigma)
- `centroid_moments`: **FAIL** - centroid shift col +0.35 mpx (+1.3 sigma), row -1.25 mpx (-4.5 sigma)
- `common_mode`: **FAIL** - 5/17 other targets show a >3 sigma dip at the same time (max 13.8 sigma; 7 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 1 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, centroid_moments, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177077336/single_s094_t3876.04/`

### TIC 177077336 - single_s098_t4009.78

Single dip at 4009.780 BTJD (sector 98), duration 3.0 h, depth 1796 ppm, S/N -; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=487.79 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.56/0.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 654 ppm vs PDCSAP 1796 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -392.4 e-/s during the event (-1.6 sigma)
- `centroid_moments`: pass - centroid shift col -6.67 mpx (-1.3 sigma), row -13.03 mpx (-1.4 sigma)
- `common_mode`: **FAIL** - 2/16 other targets show a >3 sigma dip at the same time (max 6.6 sigma; 5 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 8 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap, common_mode, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177077336/single_s098_t4009.78/`

### TIC 177077336 - single_s098_t4024.21

Single dip at 4024.210 BTJD (sector 98), duration 8.0 h, depth 2168 ppm, S/N -; host of TOI-723.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=340.57 d
- `known_alias`: **FAIL** - event falls 6.6 h from a half-period epoch of the known planet (P=1.4179 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.71/0.69/0.54 (event not fully bracketed by data)
- `sap`: pass - SAP depth 2086 ppm vs PDCSAP 2168 ppm
- `background`: pass - background changes by -465.7 e-/s during the event (-1.1 sigma)
- `centroid_moments`: pass - centroid shift col -12.45 mpx (-2.3 sigma), row -21.24 mpx (-2.4 sigma)
- `common_mode`: **FAIL** - 3/13 other targets show a >3 sigma dip at the same time (max 6.0 sigma; 3 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 158 d (longer if grazing)
- `difference_image`: - - not run: known_alias, systematics, coverage, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177077336/single_s098_t4024.21/`

### TIC 177308364 - periodic_it3_short_P94.033d

P = 94.03998 d, T0 = 1328.5001 BTJD, duration 10.6 h, depth 1280 +- 523 ppm, 7 transits, SDE 9.9, TLS S/N 24.0; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.1360: not a low-order alias
- `depth_snr`: **FAIL** - depth from 7 individual transits 1280+-523 ppm (error includes transit-to-transit scatter, chi2_red=447.6): 2.4 sigma; TLS S/N 24.0 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 1248+-898 ppm, even 1326+-526 ppm (0.1 sigma)
- `secondary`: pass - phase 0.5: -2 ppm (-0.0 sigma); deepest other dip 311 ppm at phase -0.41 (3.2 sigma, expected max from noise ~3.2)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.038) is as good as any (dchi2=76.7); no fit with stellar density within x2 of TIC (1.18 rho_sun) is acceptable (dchi2=2398.0; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=447.6)
- `systematics`: **FAIL** - 55% of the signal comes from transits next to momentum dumps (5%) or gap edges (50%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.300+-0.522, dy=+0.172+-1.110 mpx (0.6 sigma); implied source offset 6+-20 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/177308364/periodic_it3_short_P94.033d/`

### TIC 177308364 - periodic_it1_short_P95.171d

P = 95.17143 d, T0 = 1409.3446 BTJD, duration 6.1 h, depth 1763 +- 1100 ppm, 5 transits, SDE 11.3, TLS S/N 28.4; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.1497: not a low-order alias
- `depth_snr`: **FAIL** - depth from 5 individual transits 1763+-1100 ppm (error includes transit-to-transit scatter, chi2_red=777.8): 1.6 sigma; TLS S/N 28.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 1279+-1332 ppm, even 2561+-2436 ppm (0.5 sigma)
- `secondary`: pass - phase 0.5: 66 ppm (+0.5 sigma); deepest other dip 817 ppm at phase -0.14 (5.7 sigma, expected max from noise ~3.4)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.20) preferred by dchi2=242.0; no fit with stellar density within x2 of TIC (1.18 rho_sun) is acceptable (dchi2=962.9; non-grazing fit wants 0.04): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 11 carries 54% of the signal; one transit (t=1599.69) carries 54% of the signal; per-sector depths inconsistent (chi2_red=777.8)
- `systematics`: **FAIL** - 61% of the signal comes from transits next to momentum dumps (0%) or gap edges (61%)
- `centroid_moments`: - - in-transit centroid shift dx=+6.285+-8.345, dy=+1.596+-2.208 mpx (1.0 sigma); implied source offset 77+-103 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, shape, sectors, systematics

Plots and parameters: `results/177308364/periodic_it1_short_P95.171d/`

### TIC 177308364 - single_s009_t1562.70

Single dip at 1562.704 BTJD (sector 9), duration 2.0 h, depth 291 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=151.93 d
- `known_alias`: **FAIL** - event falls 10.9 h from a half-period epoch of the known planet (P=82.7790 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.75/0.00/1.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 117 ppm vs PDCSAP 291 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +0.9 e-/s during the event (+1.2 sigma)
- `centroid_moments`: pass - centroid shift col -0.23 mpx (-1.2 sigma), row -0.29 mpx (-0.5 sigma)
- `common_mode`: pass - 0/15 other targets show a >3 sigma dip at the same time (max 1.5 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 2 d (longer if grazing)
- `difference_image`: - - not run: known_alias, systematics, coverage, sap
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s009_t1562.70/`

### TIC 177308364 - single_s013_t1654.47

Single dip at 1654.467 BTJD (sector 13), duration 1.0 h, depth 3158 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.83/1.00/0.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 126 ppm vs PDCSAP 3158 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: **FAIL** - background changes by +256.0 e-/s during the event (+6.0 sigma)
- `centroid_moments`: **FAIL** - centroid shift col +2.07 mpx (+5.6 sigma), row +0.14 mpx (+0.3 sigma)
- `common_mode`: pass - 0/5 other targets show a >3 sigma dip at the same time (max 0.5 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 1 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 0 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap, background, centroid_moments
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s013_t1654.47/`

### TIC 177308364 - single_s013_t1682.07

Single dip at 1682.072 BTJD (sector 13), duration 4.0 h, depth 2523 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=584.09 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.71/1.00/0.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth -259 ppm vs PDCSAP 2523 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +5.6 e-/s during the event (+0.7 sigma)
- `centroid_moments`: pass - centroid shift col -4.68 mpx (-2.2 sigma), row +4.65 mpx (+1.7 sigma)
- `common_mode`: **FAIL** - 4/15 other targets show a >3 sigma dip at the same time (max 6.7 sigma; 5 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 0 brightening(s) of comparable significance and 2 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 13 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap, common_mode, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s013_t1682.07/`

### TIC 177308364 - single_s034_t2248.18

Single dip at 2248.183 BTJD (sector 34), duration 8.0 h, depth 4932 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=482.96 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: pass - data coverage in/left/right = 0.94/1.00/1.00
- `sap`: **FAIL** - SAP depth -84 ppm vs PDCSAP 4932 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +3.5 e-/s during the event (+1.8 sigma)
- `centroid_moments`: **FAIL** - centroid shift col +0.71 mpx (+4.1 sigma), row -0.18 mpx (-1.0 sigma)
- `common_mode`: warn - 0/16 other targets show a >3 sigma dip at the same time (max 1.5 sigma; 2 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 101 d (longer if grazing)
- `difference_image`: - - not run: systematics, sap, centroid_moments
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s034_t2248.18/`

### TIC 177308364 - single_s037_t2322.27

Single dip at 2322.267 BTJD (sector 37), duration 6.0 h, depth 3668 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=151.93 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: pass - data coverage in/left/right = 0.97/1.00/1.00
- `sap`: **FAIL** - SAP depth -102 ppm vs PDCSAP 3668 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -152.8 e-/s during the event (-0.5 sigma)
- `centroid_moments`: pass - centroid shift col -0.08 mpx (-1.3 sigma), row -0.23 mpx (-0.2 sigma)
- `common_mode`: warn - 1/6 other targets show a >3 sigma dip at the same time (max 3.5 sigma; 2 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 2 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 43 d (longer if grazing)
- `difference_image`: - - not run: systematics, sap, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s037_t2322.27/`

### TIC 177308364 - single_s066_t3121.50

Single dip at 3121.503 BTJD (sector 66), duration 3.0 h, depth 2319 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: pass - data coverage in/left/right = 1.06/1.00/1.00
- `sap`: **FAIL** - SAP depth 54 ppm vs PDCSAP 2319 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -191.1 e-/s during the event (-1.1 sigma)
- `centroid_moments`: pass - centroid shift col +0.06 mpx (+0.9 sigma), row +0.00 mpx (+0.0 sigma)
- `common_mode`: pass - 0/9 other targets show a >3 sigma dip at the same time (max 2.3 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 5 d (longer if grazing)
- `difference_image`: - - not run: sap
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s066_t3121.50/`

### TIC 177308364 - single_s089_t3739.93

Single dip at 3739.935 BTJD (sector 89), duration 1.5 h, depth 2915 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.00/1.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 2296 ppm vs PDCSAP 2915 ppm
- `background`: pass - background changes by +2.3 e-/s during the event (+3.0 sigma)
- `centroid_moments`: **FAIL** - centroid shift col +0.21 mpx (+0.9 sigma), row -0.99 mpx (-10.0 sigma)
- `common_mode`: **FAIL** - 2/16 other targets show a >3 sigma dip at the same time (max 5.4 sigma; 7 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 1 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, centroid_moments, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s089_t3739.93/`

### TIC 177308364 - single_s094_t3862.56

Single dip at 3862.557 BTJD (sector 94), duration 1.5 h, depth 4637 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.00/1.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 707 ppm vs PDCSAP 4637 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +0.2 e-/s during the event (+0.3 sigma)
- `centroid_moments`: **FAIL** - centroid shift col +1.42 mpx (+6.0 sigma), row -0.71 mpx (-6.4 sigma)
- `common_mode`: **FAIL** - 5/16 other targets show a >3 sigma dip at the same time (max 11.5 sigma; 5 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 0 brightening(s) of comparable significance and 3 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 1 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap, centroid_moments, common_mode, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s094_t3862.56/`

### TIC 177308364 - single_s094_t3876.05

Single dip at 3876.045 BTJD (sector 94), duration 1.0 h, depth 6332 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 1.00/0.00/1.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 687 ppm vs PDCSAP 6332 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +0.5 e-/s during the event (+0.8 sigma)
- `centroid_moments`: pass - centroid shift col -0.20 mpx (-0.6 sigma), row -0.41 mpx (-1.6 sigma)
- `common_mode`: **FAIL** - 5/17 other targets show a >3 sigma dip at the same time (max 7.9 sigma; 6 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 0 brightening(s) of comparable significance and 3 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 0 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap, common_mode, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s094_t3876.05/`

### TIC 177308364 - single_s097_t3936.79

Single dip at 3936.787 BTJD (sector 97), duration 2.0 h, depth 2861 ppm, S/N -; host of TOI-2327.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a detected periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.75/0.00/1.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 829 ppm vs PDCSAP 2861 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +688.2 e-/s during the event (+1.9 sigma)
- `centroid_moments`: pass - centroid shift col -0.18 mpx (-0.4 sigma), row +0.21 mpx (+0.5 sigma)
- `common_mode`: pass - 0/13 other targets show a >3 sigma dip at the same time (max 1.0 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 2 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/177308364/single_s097_t3936.79/`

### TIC 198206613 - periodic_it3_long_P191.932d

P = 191.93556 d, T0 = 1692.5208 BTJD, duration 3.8 h, depth 640 +- 256 ppm, 3 transits, SDE 11.8, TLS S/N 7.4; host of TOI-1741.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 17.5429: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 640+-256 ppm (error includes transit-to-transit scatter, chi2_red=8.2): 2.5 sigma; TLS S/N 7.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: -92 ppm (-1.2 sigma); deepest other dip 295 ppm at phase +0.37 (4.0 sigma, expected max from noise ~3.7)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.50, Rp/Rs=0.025) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (2.97 rho_sun; fit with rho=4.20, b=0.50 within dchi2=0.0 of the best)
- `sectors`: **FAIL** - sector 77 carries 51% of the signal; one transit (t=3419.94) carries 51% of the signal
- `systematics`: **FAIL** - 84% of the signal comes from transits next to momentum dumps (34%) or gap edges (51%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.081+-0.256, dy=+0.150+-0.209 mpx (0.8 sigma); implied source offset 6+-11 arcsec
- `crossmatch`: warn - 1 catalogued EB(s) within 3 arcmin (period does not match): VSX TIC 198206622 P=202.655 at 126.0 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, sectors, systematics

Plots and parameters: `results/198206613/periodic_it3_long_P191.932d/`

### TIC 198206613 - periodic_it1_long_P198.311d

P = 198.31136 d, T0 = 1865.2679 BTJD, duration 8.2 h, depth 548 +- 49 ppm, 4 transits, SDE 23.5, TLS S/N 10.3; host of TOI-1741.01.

**Verdict:** **Credible candidate; the only signal in this report I would consider for a CTOI, and it has open questions.**

What is solid:

- The star dims by 548 +- 49 ppm (11 sigma) for 8.2 h at every one of the five predicted epochs that has data: sectors 20, 49, 57, 78 complete (528, 493, 528, 679 ppm) and sector 86 partial (36 % coverage, 690 +- 150 ppm). No predicted epoch with data lacks a dip. Events n = 0, 4, 5, 8, 9 fix the period uniquely at 198.31 d.
- The ephemeris was set by the first three events (SPOC's sectors 14-60 run already had P = 198.31 d), so the sector 78 and 86 dips are successful predictions. This light curve produces a 5-sigma, 8-h dip about twice in 2200 independent windows, so chance is not a serious explanation.
- Depths are consistent (chi2_red 0.6), the duration matches the TIC stellar density, there is no secondary, the flux-weighted centroid in the light-curve files does not move (0.9 sigma), and none of the other northern-CVZ stars in this project dims at those times.
- Added with the full-frame work: the TESS-SPOC full-frame light curves of this star (same images, separate reduction) show the same events: 575 +- 73, 375 +- 81 and 433 +- 83 ppm in sectors 20, 49, 57, against 491 +- 86, 442 +- 81 and 514 +- 94 ppm measured the same way in the 2-min data, and 662 +- 165 ppm for the partial sector-86 event. They have no data at the sector-78 event. On their own they give a peak at 198.314 d with SDE 7.8, below the detection threshold, so they support the signal but would not have found it.

What I checked because it looked too good:

1. SPOC's own difference-image centroid for this event is 37 to 80 arcsec to the south-west, towards TIC 198206610 (Tmag 9.9, 93 arcsec away, brighter than the target). That star is a red giant at 1.5 kpc that oscillates by about +-2000 ppm on a ~1 day timescale. Its own light curve shows no coherent dimming at the event times (flat in sector 20, a 0.1 % brightening in sector 57, a 0.25 % dip in sector 49 that is one of its ordinary oscillation troughs), whereas hosting the events would need it to dim by several per cent each time. Only 1.5 to 2 % of its variability leaks into the target aperture (6.5 % in sector 86; measured by regression over whole sectors), i.e. 40 ppm or less of any complete event and about 80 ppm of the partial one. Its oscillations are however large enough to dominate a difference image made from 3 to 5 events, which explains SPOC's unstable offset (37 +- 3, then 78 +- 34, then 80 +- 26 arcsec as events were added).
2. The catalogued eclipsing binary 126 arcsec north (VSX, P = 202.655 d) does not eclipse at these times and is too far away.
3. A per-pixel regression of the four complete events, with the giant's light as a nuisance term, detects the dimming at the target position at 6 to 7 sigma and disfavours every catalogued star more than 20 arcsec away. That analysis is not calibrated: the same code on the known 10.94 d planet detects it at only 3.5 sigma and is pulled towards the giant, so treat the localisation as indicative.

What is not settled:

- TESS cannot separate the target from TIC 198206614 (Tmag 17.1, 7 arcsec away), which could produce the signal with 22 % eclipses, or from an unresolved background or bound eclipsing binary. The target's high proper motion (127 mas/yr) means archival images can test the background case.
- Each event is individually only about 5 sigma. Only the sector 20 event looks like a clean box by eye, and the sector 78 and 86 events sit next to data gaps.
- Odd/even cannot be tested properly (one complete odd event).
- The TRICERATOPS FPP of 0.04 is a lower bound without background-star scenarios, and is not below the 0.015 usually required for validation anyway.
- The automatic inverted-light-curve warning is caused by a single 2000 ppm brightening; a three-pass search of the inverted curve finds no multi-event fake signal above S/N 7.1, so I do not weigh it.
- SPOC has flagged this as TCE 2 in three multi-sector runs (MES 9.0, 8.4, 7.6) and it has not been made a TOI, although the TOI-1741.01 entry was last updated on 2026-12-09 from that same sectors 14-86 report; the centroid offset in point 1 is a plausible reason. It is not in the TOI or CTOI lists downloaded 2026-12-17. A web search found no publication on this system, which does not prove there is none.

If it is a planet on the target (K dwarf, 0.61 R_sun, 4324 K, 62 pc): about 1.6 R_Earth at 0.58 au, receiving roughly 0.34 times Earth's insolation. That would be an unusually interesting object, which is a reason for more suspicion, not less. TOI-1741.01 itself is still only a planet candidate.

SPOC's own multi-sector search flagged this period as a threshold-crossing event: s0014-s0060 TCE 2 (P=198.315 d, MES 9.0, 3 transits); s0014-s0078 TCE 2 (P=198.313 d, MES 8.4, 4 transits); s0014-s0086 TCE 2 (P=198.312 d, MES 7.6, 5 transits).

TESS-SPOC full-frame Data Validation products at MAST for this star: s0056-s0069 (a full-frame pipeline search flagged something on this star; its events were not parsed).

- `known_alias`: pass - period ratio to the known planet 18.1256: not a low-order alias
- `depth_snr`: pass - depth from 4 individual transits 548+-49 ppm (error includes transit-to-transit scatter, chi2_red=0.6): 11.1 sigma; TLS S/N 10.3
- `odd_even`: - - too few transits for odd/even (1 odd, 3 even)
- `secondary`: pass - phase 0.5: -16 ppm (-0.3 sigma); deepest other dip 250 ppm at phase -0.39 (5.1 sigma, expected max from noise ~3.5)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.55, Rp/Rs=0.024) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (2.97 rho_sun; fit with rho=1.73, b=0.42 within dchi2=0.0 of the best)
- `sectors`: pass - 4/4 sectors show a dip; chi2_red=0.60; max sector share 26%; S/N 11.1 -> 9.7 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 24% near gap edges (unweighted share of epochs near either: 25%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.056+-0.175, dy=-0.094+-0.110 mpx (0.9 sigma); implied source offset 4+-8 arcsec
- `crossmatch`: warn - 1 catalogued EB(s) within 3 arcmin (period does not match): VSX TIC 198206622 P=202.655 at 126.0 arcsec
- `inverted_control`: warn - strongest fake 'transit' in the inverted light curve (long-period regime): P=809.40 d, SDE 16.9, S/N 16.0, 1 events; this signal: SDE 23.5, S/N 10.3 -> NOT clearly stronger than what noise alone produces in this light curve
- `difference_image`: - - signal too weak at pixel level with 2 sectors / 2 dump-free events combined (difference-image detection 2.8 sigma, needs 4.0; depth at target 570+-265 ppm); no localisation
- `triceratops`: warn - FPP=0.0412+-0.027, NFPP=0.000548 -> likely planet range (FPP<0.5, NFPP<1e-3) [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/198206613/periodic_it1_long_P198.311d/`

Manual follow-up checks: `results/198206613/followup/`

### TIC 198206613 - single_s086_t3655.70

Single dip at 3655.699 BTJD (sector 86), duration 12.0 h, depth 1265 ppm, S/N -; host of TOI-1741.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=372.87 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.75/1.00/0.81 (event not fully bracketed by data)
- `sap`: pass - SAP depth 2827 ppm vs PDCSAP 1265 ppm
- `background`: pass - background changes by +131.9 e-/s during the event (+0.5 sigma)
- `centroid_moments`: pass - centroid shift col -15.17 mpx (-2.2 sigma), row -16.24 mpx (-2.2 sigma)
- `common_mode`: **FAIL** - 1/3 other targets show a >3 sigma dip at the same time (max 4.2 sigma; 1 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 856 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/198206613/single_s086_t3655.70/`

### TIC 198356533 - periodic_it2_long_P308.754d

P = 308.72747 d, T0 = 1891.2727 BTJD, duration 12.5 h, depth 398 +- 354 ppm, 3 transits, SDE 14.0, TLS S/N 8.5; host of TOI-1437.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 16.3858: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 398+-354 ppm (error includes transit-to-transit scatter, chi2_red=330.2): 1.1 sigma; TLS S/N 8.5 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (2 odd, 1 even)
- `secondary`: pass - phase 0.5: -12 ppm (-0.6 sigma); deepest other dip 65 ppm at phase +0.21 (3.2 sigma, expected max from noise ~3.5)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.46, Rp/Rs=0.022) is as good as any (dchi2=8.8); duration consistent with the TIC stellar density (0.63 rho_sun; fit with rho=0.64, b=0.46 within dchi2=8.8 of the best)
- `sectors`: **FAIL** - sector 78 carries 75% of the signal; S/N drops from 20.5 to 5.8 without sector 78; one transit (t=3434.91) carries 75% of the signal
- `systematics`: **FAIL** - 100% of the signal comes from transits next to momentum dumps (25%) or gap edges (75%)
- `centroid_moments`: - - in-transit centroid shift dx=-5.959+-7.733, dy=+22.427+-27.860 mpx (1.1 sigma); implied source offset 1224+-1525 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, sectors, systematics

Plots and parameters: `results/198356533/periodic_it2_long_P308.754d/`

### TIC 198356533 - periodic_it3_long_P368.526d

P = 368.52604 d, T0 = 1761.5667 BTJD, duration 8.5 h, depth 232 +- 30 ppm, 3 transits, SDE 15.8, TLS S/N 7.6; host of TOI-1437.01.

**Verdict:** **Systematic.** Period within 1 % of a year; all three events are next to gap edges or momentum dumps.

- `known_alias`: pass - period ratio to the known planet 19.5596: not a low-order alias
- `depth_snr`: pass - depth from 3 individual transits 232+-30 ppm (error includes transit-to-transit scatter, chi2_red=1.5): 7.7 sigma; TLS S/N 7.6
- `odd_even`: - - too few transits for odd/even (2 odd, 1 even)
- `secondary`: pass - phase 0.5: -30 ppm (-1.1 sigma); deepest other dip 126 ppm at phase +0.46 (4.8 sigma, expected max from noise ~3.7)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.53, Rp/Rs=0.014) is as good as any (dchi2=7.8); no fit with stellar density within x2 of TIC (0.63 rho_sun) is acceptable (dchi2=17.8; non-grazing fit wants 0.08): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=1.54; max sector share 43%; S/N 9.6 -> 6.8 without the strongest sector
- `systematics`: **FAIL** - 100% of the signal comes from transits next to momentum dumps (26%) or gap edges (74%); period is close to 3/3 x 1 year (365.25 d)
- `centroid_moments`: - - in-transit centroid shift dx=-2.026+-1.153, dy=+5.226+-3.051 mpx (2.5 sigma); implied source offset 508+-296 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed systematics
- `triceratops`: - - not run: failed systematics

Plots and parameters: `results/198356533/periodic_it3_long_P368.526d/`

### TIC 198356533 - single_s078_t3441.88

Single dip at 3441.882 BTJD (sector 78), duration 10.0 h, depth 474 ppm, S/N -; host of TOI-1437.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=186.58 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: pass - data coverage in/left/right = 1.02/1.00/1.00
- `sap`: **FAIL** - SAP depth 158 ppm vs PDCSAP 474 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -640.0 e-/s during the event (-0.8 sigma)
- `centroid_moments`: pass - centroid shift col +0.28 mpx (+1.1 sigma), row -0.10 mpx (-0.0 sigma)
- `common_mode`: warn - 0/4 other targets show a >3 sigma dip at the same time (max 0.3 sigma; 1 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 105 d (longer if grazing)
- `difference_image`: - - not run: sap, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/198356533/single_s078_t3441.88/`

### TIC 198360694 - periodic_it2_short_P36.992d

P = 36.99170 d, T0 = 1691.5561 BTJD, duration 4.8 h, depth 256 +- 48 ppm, 23 transits, SDE 10.0, TLS S/N 7.1; host of TOI-2071.01.

**Verdict:** **Noise.** 256 +- 48 ppm (5.3 sigma) from 23 transits, SDE 10.0, TLS S/N 7.1: at the threshold on every measure. The same search on the inverted light curve returns a stronger fake signal (SDE 11.0, S/N 8.0), which is the false-alarm level of this light curve. SPOC did not flag it. It survives only because nothing fails outright.

SPOC's own multi-sector searches (9 runs, 10 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: s0056-s0069 (a full-frame pipeline search flagged something on this star; its events were not parsed).

- `known_alias`: pass - period ratio to the known planet 6.5195: not a low-order alias
- `depth_snr`: warn - depth from 23 individual transits 256+-48 ppm (error includes transit-to-transit scatter, chi2_red=1.7): 5.3 sigma; TLS S/N 7.1
- `odd_even`: pass - odd 282+-75 ppm, even 236+-65 ppm (0.5 sigma)
- `secondary`: pass - phase 0.5: 51 ppm (+1.0 sigma); deepest other dip 98 ppm at phase +0.16 (2.0 sigma, expected max from noise ~3.2)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.019) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (1.05 rho_sun; fit with rho=0.53, b=0.83 within dchi2=0.0 of the best)
- `sectors`: pass - 22/23 sectors show a dip; chi2_red=1.71; max sector share 16%; S/N 6.9 -> 6.0 without the strongest sector
- `systematics`: pass - 16% of signal near dumps, 7% near gap edges (unweighted share of epochs near either: 22%)
- `centroid_moments`: - - in-transit centroid shift dx=+0.343+-0.548, dy=+0.406+-0.773 mpx (0.8 sigma); implied source offset 44+-78 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: warn - strongest fake 'transit' in the inverted light curve (short-period regime): P=78.27 d, SDE 11.0, S/N 8.0, 7 events; this signal: SDE 10.0, S/N 7.1 -> NOT clearly stronger than what noise alone produces in this light curve
- `difference_image`: - - signal too weak at pixel level with 9 sectors / 9 dump-free events combined (difference-image detection 2.7 sigma, needs 4.0; depth at target 274+-120 ppm); no localisation
- `triceratops`: warn - FPP=0.0754+-0.015, NFPP=0.00367 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/198360694/periodic_it2_short_P36.992d/`

### TIC 198360694 - periodic_it1_short_P65.818d

P = 65.81485 d, T0 = 1722.4017 BTJD, duration 7.1 h, depth 488 +- 196 ppm, 7 transits, SDE 10.7, TLS S/N 7.3; host of TOI-2071.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 11.5993: not a low-order alias
- `depth_snr`: **FAIL** - depth from 7 individual transits 488+-196 ppm (error includes transit-to-transit scatter, chi2_red=14.6): 2.5 sigma; TLS S/N 7.3 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 155+-332 ppm, even 628+-233 ppm (1.2 sigma)
- `secondary`: pass - phase 0.5: 52 ppm (+1.1 sigma); deepest other dip 115 ppm at phase +0.36 (2.5 sigma, expected max from noise ~3.3)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.022) is as good as any (dchi2=0.3); duration consistent with the TIC stellar density (1.05 rho_sun; fit with rho=0.53, b=0.76 within dchi2=0.4 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=14.6)
- `systematics`: **FAIL** - 70% of the signal comes from transits next to momentum dumps (70%) or gap edges (0%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.501+-0.201, dy=+0.327+-0.302 mpx (2.7 sigma); implied source offset 26+-16 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/198360694/periodic_it1_short_P65.818d/`

### TIC 198360694 - periodic_it2_long_P145.572d

P = 145.59096 d, T0 = 1775.7000 BTJD, duration 12.4 h, depth 369 +- 104 ppm, 6 transits, SDE 15.9, TLS S/N 9.4; host of TOI-2071.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 25.6593: not a low-order alias
- `depth_snr`: **FAIL** - depth from 6 individual transits 369+-104 ppm (error includes transit-to-transit scatter, chi2_red=6.0): 3.5 sigma; TLS S/N 9.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 442+-147 ppm, even 303+-166 ppm (0.6 sigma)
- `secondary`: pass - phase 0.5: 17 ppm (+0.3 sigma); deepest other dip 154 ppm at phase -0.16 (3.0 sigma, expected max from noise ~3.3)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.64, Rp/Rs=0.021) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (1.05 rho_sun; fit with rho=0.53, b=0.00 within dchi2=0.0 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=6.0)
- `systematics`: pass - 0% of signal near dumps, 29% near gap edges (unweighted share of epochs near either: 17%)
- `centroid_moments`: - - in-transit centroid shift dx=+0.833+-1.026, dy=-0.159+-0.210 mpx (1.1 sigma); implied source offset 48+-60 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/198360694/periodic_it2_long_P145.572d/`

### TIC 198360694 - periodic_it3_long_P385.431d

P = 385.43145 d, T0 = 2030.4065 BTJD, duration 11.3 h, depth 857 +- 315 ppm, 3 transits, SDE 17.2, TLS S/N 9.7; host of TOI-2071.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 67.9292: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 857+-315 ppm (error includes transit-to-transit scatter, chi2_red=19.5): 2.7 sigma; TLS S/N 9.7 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: 6 ppm (+0.1 sigma); deepest other dip 420 ppm at phase +0.30 (4.5 sigma, expected max from noise ~3.6)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.58, Rp/Rs=0.027) is as good as any (dchi2=2.3); duration consistent with the TIC stellar density (1.05 rho_sun; fit with rho=0.82, b=0.58 within dchi2=2.3 of the best)
- `sectors`: **FAIL** - sector 83 carries 62% of the signal; one transit (t=3572.13) carries 62% of the signal
- `systematics`: **FAIL** - 62% of the signal comes from transits next to momentum dumps (62%) or gap edges (0%)
- `centroid_moments`: - - in-transit centroid shift dx=+2.178+-1.122, dy=+4.651+-2.846 mpx (2.5 sigma); implied source offset 126+-75 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, sectors, systematics

Plots and parameters: `results/198360694/periodic_it3_long_P385.431d/`

### TIC 198360694 - single_s056_t2835.37

Single dip at 2835.374 BTJD (sector 56), duration 6.0 h, depth 1316 ppm, S/N -; host of TOI-2071.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=364.82 d
- `known_alias`: **FAIL** - event falls 3.3 h from a half-period epoch of the known planet (P=5.6740 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: **FAIL** - data coverage in/left/right = 0.72/1.00/0.61 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 524 ppm vs PDCSAP 1316 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: **FAIL** - background changes by -273.5 e-/s during the event (-4.9 sigma)
- `centroid_moments`: pass - centroid shift col -0.14 mpx (-0.3 sigma), row -0.14 mpx (-0.5 sigma)
- `common_mode`: pass - 0/4 other targets show a >3 sigma dip at the same time (max 2.4 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 38 d (longer if grazing)
- `difference_image`: - - not run: known_alias, coverage, sap, background
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/198360694/single_s056_t2835.37/`

### TIC 229944666 - periodic_it3_short_P91.967d

P = 91.96655 d, T0 = 1704.3701 BTJD, duration 5.3 h, depth 363 +- 100 ppm, 10 transits, SDE 9.1, TLS S/N 7.5; host of TOI-1464.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 8.1297: not a low-order alias
- `depth_snr`: **FAIL** - depth from 10 individual transits 363+-100 ppm (error includes transit-to-transit scatter, chi2_red=4.1): 3.6 sigma; TLS S/N 7.5 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 254+-81 ppm, even 525+-208 ppm (1.2 sigma)
- `secondary`: pass - phase 0.5: 25 ppm (+0.4 sigma); deepest other dip 183 ppm at phase +0.17 (3.1 sigma, expected max from noise ~3.4)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.56, Rp/Rs=0.019) is as good as any (dchi2=2.3); duration consistent with the TIC stellar density (1.46 rho_sun; fit with rho=0.91, b=0.56 within dchi2=2.3 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=4.1)
- `systematics`: warn - 0% of signal near dumps, 22% near gap edges (unweighted share of epochs near either: 20%); period is close to 1/4 x 1 year (365.25 d)
- `centroid_moments`: - - in-transit centroid shift dx=-1.919+-1.046, dy=-0.367+-0.428 mpx (2.0 sigma); implied source offset 113+-65 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/229944666/periodic_it3_short_P91.967d/`

### TIC 229944666 - periodic_it1_short_P101.538d

P = 101.53769 d, T0 = 1693.8892 BTJD, duration 6.6 h, depth 612 +- 234 ppm, 8 transits, SDE 10.4, TLS S/N 8.6; host of TOI-1464.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 8.9758: not a low-order alias
- `depth_snr`: **FAIL** - depth from 8 individual transits 612+-234 ppm (error includes transit-to-transit scatter, chi2_red=21.0): 2.6 sigma; TLS S/N 8.6 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 602+-434 ppm, even 622+-263 ppm (0.0 sigma)
- `secondary`: pass - phase 0.5: 35 ppm (+0.6 sigma); deepest other dip 205 ppm at phase +0.15 (3.8 sigma, expected max from noise ~3.4)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.40, Rp/Rs=0.022) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.46 rho_sun) is acceptable (dchi2=12.2; non-grazing fit wants 0.36): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=21.0)
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 12%)
- `centroid_moments`: - - in-transit centroid shift dx=-2.774+-2.349, dy=-1.811+-1.888 mpx (1.5 sigma); implied source offset 114+-103 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/229944666/periodic_it1_short_P101.538d/`

### TIC 229944666 - periodic_it3_long_P166.200d

P = 166.20454 d, T0 = 1775.9656 BTJD, duration 2.9 h, depth 950 +- 231 ppm, 4 transits, SDE 12.1, TLS S/N 9.3; host of TOI-1464.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 14.6922: not a low-order alias
- `depth_snr`: **FAIL** - depth from 4 individual transits 950+-231 ppm (error includes transit-to-transit scatter, chi2_red=4.1): 4.1 sigma; TLS S/N 9.3 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 3 even)
- `secondary`: pass - phase 0.5: -189 ppm (-1.9 sigma); deepest other dip 385 ppm at phase +0.31 (3.9 sigma, expected max from noise ~3.8)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.031) is as good as any (dchi2=8.1); duration consistent with the TIC stellar density (1.46 rho_sun; fit with rho=0.73, b=0.84 within dchi2=7.9 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=4.1)
- `systematics`: **FAIL** - 57% of the signal comes from transits next to momentum dumps (57%) or gap edges (0%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.579+-0.372, dy=-1.619+-0.841 mpx (2.5 sigma); implied source offset 38+-20 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/229944666/periodic_it3_long_P166.200d/`

### TIC 229944666 - periodic_it1_long_P366.435d

P = 366.40496 d, T0 = 1791.0891 BTJD, duration 7.8 h, depth 1086 +- 662 ppm, 2 transits, SDE 14.7, TLS S/N 10.1; host of TOI-1464.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 32.3896: not a low-order alias
- `depth_snr`: **FAIL** - depth from 2 individual transits 1086+-662 ppm (error includes transit-to-transit scatter, chi2_red=54.5): 1.6 sigma; TLS S/N 10.1 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (2 odd, 0 even)
- `secondary`: pass - phase 0.5: 225 ppm (+2.4 sigma); deepest other dip 394 ppm at phase -0.26 (4.2 sigma, expected max from noise ~3.7)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.18) preferred by dchi2=9.2; no fit with stellar density within x2 of TIC (1.46 rho_sun) is acceptable (dchi2=9.2; non-grazing fit wants 0.74): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - S/N drops from 12.1 to 4.1 without sector 85
- `systematics`: warn - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%); period is close to 3/3 x 1 year (365.25 d)
- `centroid_moments`: - - in-transit centroid shift dx=-8.136+-7.711, dy=-5.718+-5.216 mpx (1.5 sigma); implied source offset 192+-180 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, sectors
- `triceratops`: - - not run: failed depth_snr, shape, sectors

Plots and parameters: `results/229944666/periodic_it1_long_P366.435d/`

### TIC 230017324 - periodic_it2_short_P97.235d

P = 97.23493 d, T0 = 1736.2420 BTJD, duration 12.0 h, depth 400 +- 136 ppm, 10 transits, SDE 12.6, TLS S/N 7.5; host of TOI-1280.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 10.0318: not a low-order alias
- `depth_snr`: **FAIL** - depth from 10 individual transits 400+-136 ppm (error includes transit-to-transit scatter, chi2_red=11.7): 2.9 sigma; TLS S/N 7.5 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 214+-51 ppm, even 703+-305 ppm (1.6 sigma)
- `secondary`: pass - phase 0.5: -69 ppm (-1.3 sigma); deepest other dip 110 ppm at phase -0.38 (2.1 sigma, expected max from noise ~3.2)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.020) is as good as any (dchi2=1.5); no fit with stellar density within x2 of TIC (1.78 rho_sun) is acceptable (dchi2=13.9; non-grazing fit wants 0.39): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=11.7)
- `systematics`: pass - 13% of signal near dumps, 2% near gap edges (unweighted share of epochs near either: 20%)
- `centroid_moments`: - - in-transit centroid shift dx=-0.587+-0.470, dy=-3.894+-1.850 mpx (2.4 sigma); implied source offset 207+-100 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: warn - 1 catalogued EB(s) within 3 arcmin (period does not match): TESS-EB 0230017324 P=19.3876438 at 0.0 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/230017324/periodic_it2_short_P97.235d/`

### TIC 230017324 - periodic_it2_long_P201.631d

P = 201.63081 d, T0 = 1876.3952 BTJD, duration 7.6 h, depth 1080 +- 208 ppm, 3 transits, SDE 15.2, TLS S/N 8.2; host of TOI-1280.01.

**Verdict:** **False positive: the source is not the target.** Three dips of 690 to 1430 ppm; the difference images place the source 44 arcsec from the target at high confidence, and the depths are inconsistent.

- `known_alias`: pass - period ratio to the known planet 20.8023: not a low-order alias
- `depth_snr`: warn - depth from 3 individual transits 1080+-208 ppm (error includes transit-to-transit scatter, chi2_red=6.0): 5.2 sigma; TLS S/N 8.2
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: 102 ppm (+1.2 sigma); deepest other dip 361 ppm at phase +0.13 (4.2 sigma, expected max from noise ~3.6)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.033) is as good as any (dchi2=5.2); no fit with stellar density within x2 of TIC (1.78 rho_sun) is acceptable (dchi2=22.8; non-grazing fit wants 0.11): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=5.95; max sector share 40%; S/N 12.7 -> 9.1 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.001+-0.105, dy=-0.044+-0.125 mpx (0.3 sigma); implied source offset 1+-3 arcsec
- `crossmatch`: warn - 1 catalogued EB(s) within 3 arcmin (period does not match): TESS-EB 0230017324 P=19.3876438 at 0.0 arcsec
- `inverted_control`: warn - strongest fake 'transit' in the inverted light curve (long-period regime): P=318.77 d, SDE 21.8, S/N 20.9, 1 events; this signal: SDE 15.2, S/N 8.2 -> NOT clearly stronger than what noise alone produces in this light curve
- `difference_image`: **FAIL** - difference images (2 sectors, 2 dump-free transits, 14.7 sigma): best source position 44 arcsec from target (1-sigma radius ~2 arcsec); target position dchi2=204.5 (off-target threshold 124.9); depth at target 672+-194 ppm (correlated-noise inflation x1.1) -> source is NOT on the target
- `triceratops`: - - not run: failed the difference-image test

Plots and parameters: `results/230017324/periodic_it2_long_P201.631d/`

### TIC 230017324 - periodic_it3_long_P202.653d

P = 202.64068 d, T0 = 1825.6905 BTJD, duration 8.2 h, depth 821 +- 261 ppm, 4 transits, SDE 13.2, TLS S/N 9.1; host of TOI-1280.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 20.9065: not a low-order alias
- `depth_snr`: **FAIL** - depth from 4 individual transits 821+-261 ppm (error includes transit-to-transit scatter, chi2_red=12.5): 3.1 sigma; TLS S/N 9.1 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 992+-545 ppm, even 651+-234 ppm (0.6 sigma)
- `secondary`: pass - phase 0.5: -71 ppm (-0.8 sigma); deepest other dip 494 ppm at phase +0.23 (5.8 sigma, expected max from noise ~3.5)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.55, Rp/Rs=0.028) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (1.78 rho_sun; fit with rho=1.37, b=0.55 within dchi2=0.0 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=12.5)
- `systematics`: pass - 17% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 25%)
- `centroid_moments`: - - in-transit centroid shift dx=-4.619+-3.644, dy=-3.346+-1.851 mpx (2.2 sigma); implied source offset 146+-105 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: warn - 1 catalogued EB(s) within 3 arcmin (period does not match): TESS-EB 0230017324 P=19.3876438 at 0.0 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/230017324/periodic_it3_long_P202.653d/`

### TIC 230017324 - periodic_it1_long_P494.130d

P = 494.14794 d, T0 = 1952.9894 BTJD, duration 17.0 h, depth 972 +- 534 ppm, 3 transits, SDE 18.2, TLS S/N 10.4; host of TOI-1280.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 50.9814: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 972+-534 ppm (error includes transit-to-transit scatter, chi2_red=65.1): 1.8 sigma; TLS S/N 10.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: -267 ppm (-3.6 sigma); deepest other dip 358 ppm at phase -0.44 (4.8 sigma, expected max from noise ~3.6)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.16) preferred by dchi2=14.3; no fit with stellar density within x2 of TIC (1.78 rho_sun) is acceptable (dchi2=14.4; non-grazing fit wants 0.26): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 78 carries 63% of the signal; one transit (t=3435.43) carries 63% of the signal
- `systematics`: pass - 0% of signal near dumps, 36% near gap edges (unweighted share of epochs near either: 33%)
- `centroid_moments`: - - in-transit centroid shift dx=-20.673+-26.009, dy=+4.474+-4.046 mpx (1.4 sigma); implied source offset 457+-569 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: warn - 1 catalogued EB(s) within 3 arcmin (period does not match): TESS-EB 0230017324 P=19.3876438 at 0.0 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, sectors
- `triceratops`: - - not run: failed depth_snr, shape, sectors

Plots and parameters: `results/230017324/periodic_it1_long_P494.130d/`

### TIC 232982558 - single_s057_t2867.17

Single dip at 2867.172 BTJD (sector 57), duration 8.0 h, depth 884 ppm, S/N -; host of TOI-1439.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=551.77 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.71/1.00/0.62 (event not fully bracketed by data)
- `sap`: pass - SAP depth 2112 ppm vs PDCSAP 884 ppm
- `background`: pass - background changes by -621.2 e-/s during the event (-1.5 sigma)
- `centroid_moments`: pass - centroid shift col +6.71 mpx (+0.6 sigma), row +3.22 mpx (+0.4 sigma)
- `common_mode`: **FAIL** - 2/6 other targets show a >3 sigma dip at the same time (max 6.4 sigma; 3 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 21 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/232982558/single_s057_t2867.17/`

### TIC 260004324 - periodic_it1_short_P2.473d

P = 2.47340 d, T0 = 1325.7532 BTJD, duration 1.5 h, depth 65 +- 12 ppm, 351 transits, SDE 14.3, TLS S/N 7.8; host of TOI-704.01.

**Verdict:** **Marginal; not CTOI grade.** A 65 +- 12 ppm, 1.5 h dip every 2.4734 d on LHS 1815 (0.44 R_Earth if real), from 351 transits. It passes odd/even, secondary, shape, per-sector consistency and the inverted control, and its depth is the same in SAP flux and with detrending windows of 0.75 and 3 d. Against it: the transit-by-transit significance is 5.7 sigma, below the 7 sigma I require; the depth shrinks with time (76, 76, 67, 41 ppm in the four observing years); a search of the second half of the data alone does not recover it (it prefers 2.5014 d); SPOC's multi-sector searches, which reach MES 7.1, did not flag it in any of 10 runs; the centroid shifts by 2.8 sigma; a Tmag 14.4 star 34 arcsec away could produce it with 0.3 % eclipses; and the pixel data cannot localise a 65 ppm signal. The period is not near a resonance with TOI-704 b (ratio 1.54). I would not submit this. It would become interesting if future sectors raise the significance instead of diluting it.

SPOC's own multi-sector searches (10 runs, 13 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: s0056-s0069 (a full-frame pipeline search flagged something on this star; its events were not parsed).

- `known_alias`: pass - period ratio to the known planet 0.6485: not a low-order alias
- `depth_snr`: warn - depth from 351 individual transits 65+-12 ppm (error includes transit-to-transit scatter, chi2_red=1.3): 5.7 sigma; TLS S/N 7.8
- `odd_even`: pass - odd 72+-17 ppm, even 58+-16 ppm (0.6 sigma)
- `secondary`: pass - phase 0.5: -15 ppm (-1.7 sigma); deepest other dip 11 ppm at phase +0.05 (1.2 sigma, expected max from noise ~2.7)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.02, Rp/Rs=0.009) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (3.92 rho_sun; fit with rho=6.10, b=0.00 within dchi2=0.0 of the best)
- `sectors`: pass - 36/42 sectors show a dip; chi2_red=1.13; max sector share 9%; S/N 6.5 -> 6.0 without the strongest sector
- `systematics`: pass - 1% of signal near dumps, 11% near gap edges (unweighted share of epochs near either: 14%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.075+-0.028, dy=-0.056+-0.053 mpx (2.8 sigma); implied source offset 30+-19 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: pass - no brightening 'signal' with SDE > 9 in the short-period regime of the inverted light curve
- `difference_image`: - - signal too weak at pixel level with 10 sectors / 108 dump-free events combined (difference-image detection 2.7 sigma, needs 4.0; depth at target 69+-32 ppm); no localisation
- `triceratops`: warn - FPP=0.143+-0.029, NFPP=0.0137 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/260004324/periodic_it1_short_P2.473d/`

### TIC 260004324 - periodic_it2_short_P62.514d

P = 62.51433 d, T0 = 1348.6745 BTJD, duration 5.7 h, depth 216 +- 61 ppm, 14 transits, SDE 10.9, TLS S/N 7.4; host of TOI-704.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 16.3894: not a low-order alias
- `depth_snr`: **FAIL** - depth from 14 individual transits 216+-61 ppm (error includes transit-to-transit scatter, chi2_red=5.2): 3.6 sigma; TLS S/N 7.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 281+-97 ppm, even 127+-43 ppm (1.4 sigma)
- `secondary`: pass - phase 0.5: -24 ppm (-0.9 sigma); deepest other dip 70 ppm at phase -0.09 (2.7 sigma, expected max from noise ~3.3)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.23, Rp/Rs=0.013) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (3.92 rho_sun; fit with rho=1.96, b=0.00 within dchi2=4.2 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=5.2)
- `systematics`: pass - 0% of signal near dumps, 20% near gap edges (unweighted share of epochs near either: 14%)
- `centroid_moments`: - - in-transit centroid shift dx=+0.528+-0.437, dy=-0.364+-0.838 mpx (1.3 sigma); implied source offset 62+-92 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/260004324/periodic_it2_short_P62.514d/`

### TIC 260004324 - periodic_it2_long_P319.971d

P = 319.93576 d, T0 = 1350.3234 BTJD, duration 14.9 h, depth 637 +- 219 ppm, 4 transits, SDE 15.7, TLS S/N 8.2; host of TOI-704.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 83.8777: not a low-order alias
- `depth_snr`: **FAIL** - depth from 4 individual transits 637+-219 ppm (error includes transit-to-transit scatter, chi2_red=40.6): 2.9 sigma; TLS S/N 8.2 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 705+-121 ppm, even 558+-532 ppm (0.3 sigma)
- `secondary`: pass - phase 0.5: 67 ppm (+1.8 sigma); deepest other dip 173 ppm at phase +0.39 (4.6 sigma, expected max from noise ~3.5)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.69, Rp/Rs=0.026) is as good as any (dchi2=0.5); no fit with stellar density within x2 of TIC (3.92 rho_sun) is acceptable (dchi2=127.3; non-grazing fit wants 0.15): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=40.6)
- `systematics`: **FAIL** - 63% of the signal comes from transits next to momentum dumps (0%) or gap edges (63%)
- `centroid_moments`: pass - in-transit centroid shift dx=-1.057+-0.590, dy=+0.082+-0.373 mpx (1.8 sigma); implied source offset 35+-23 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/260004324/periodic_it2_long_P319.971d/`

### TIC 260708537 - periodic_it3_short_P100.385d

P = 100.38471 d, T0 = 1370.6054 BTJD, duration 7.4 h, depth 184 +- 58 ppm, 8 transits, SDE 12.2, TLS S/N 7.3; host of TOI-486.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 57.5371: not a low-order alias
- `depth_snr`: **FAIL** - depth from 8 individual transits 184+-58 ppm (error includes transit-to-transit scatter, chi2_red=7.3): 3.2 sigma; TLS S/N 7.3 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 192+-53 ppm, even 167+-154 ppm (0.2 sigma)
- `secondary`: pass - phase 0.5: 15 ppm (+0.8 sigma); deepest other dip 61 ppm at phase +0.13 (3.1 sigma, expected max from noise ~3.4)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.58, Rp/Rs=0.014) is as good as any (dchi2=4.4); no fit with stellar density within x2 of TIC (5.42 rho_sun) is acceptable (dchi2=10.2; non-grazing fit wants 0.80): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=7.3)
- `systematics`: **FAIL** - 57% of the signal comes from transits next to momentum dumps (22%) or gap edges (35%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.047+-0.205, dy=-0.119+-0.187 mpx (0.7 sigma); implied source offset 15+-32 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/260708537/periodic_it3_short_P100.385d/`

### TIC 260708537 - periodic_it1_short_P102.010d

P = 102.01025 d, T0 = 1357.9161 BTJD, duration 6.7 h, depth 191 +- 65 ppm, 10 transits, SDE 11.1, TLS S/N 7.7; host of TOI-486.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 58.4688: not a low-order alias
- `depth_snr`: **FAIL** - depth from 10 individual transits 191+-65 ppm (error includes transit-to-transit scatter, chi2_red=9.9): 2.9 sigma; TLS S/N 7.7 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 196+-100 ppm, even 188+-96 ppm (0.1 sigma)
- `secondary`: pass - phase 0.5: -7 ppm (-0.3 sigma); deepest other dip 62 ppm at phase -0.37 (2.7 sigma, expected max from noise ~3.4)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.09, Rp/Rs=0.014) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (5.42 rho_sun; fit with rho=2.86, b=0.04 within dchi2=3.7 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=9.9)
- `systematics`: **FAIL** - 84% of the signal comes from transits next to momentum dumps (69%) or gap edges (14%)
- `centroid_moments`: - - in-transit centroid shift dx=-1.187+-0.761, dy=-2.043+-2.617 mpx (1.7 sigma); implied source offset 259+-299 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/260708537/periodic_it1_short_P102.010d/`

### TIC 260708537 - periodic_it3_long_P375.488d

P = 375.48762 d, T0 = 1681.9261 BTJD, duration 10.8 h, depth 251 +- 38 ppm, 2 transits, SDE 19.8, TLS S/N 9.4; host of TOI-486.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 215.2168: not a low-order alias
- `depth_snr`: warn - depth from 2 individual transits 251+-38 ppm (error includes transit-to-transit scatter, chi2_red=0.6): 6.6 sigma; TLS S/N 9.4
- `odd_even`: - - too few transits for odd/even (1 odd, 1 even)
- `secondary`: **FAIL** - phase 0.5: -29 ppm (-0.9 sigma); deepest other dip 222 ppm at phase +0.15 (6.5 sigma, expected max from noise ~3.6)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.61, Rp/Rs=0.017) is as good as any (dchi2=5.3); duration consistent with the TIC stellar density (5.42 rho_sun; fit with rho=2.93, b=0.17 within dchi2=5.4 of the best)
- `sectors`: pass - 2/2 sectors show a dip; chi2_red=0.60; max sector share 56%; S/N 6.6 -> 4.1 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `centroid_moments`: - - in-transit centroid shift dx=+4.357+-4.091, dy=-4.532+-4.852 mpx (1.4 sigma); implied source offset 527+-532 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed secondary
- `triceratops`: - - not run: failed secondary

Plots and parameters: `results/260708537/periodic_it3_long_P375.488d/`

### TIC 260708537 - periodic_it1_long_P390.778d

P = 390.77764 d, T0 = 1663.8494 BTJD, duration 14.4 h, depth 430 +- 57 ppm, 3 transits, SDE 23.7, TLS S/N 11.2; host of TOI-486.01.

**Verdict:** **Systematic.** All three events sit next to momentum dumps or gap edges, and the 14 h duration is incompatible with the density of this M dwarf.

- `known_alias`: pass - period ratio to the known planet 223.9805: not a low-order alias
- `depth_snr`: pass - depth from 3 individual transits 430+-57 ppm (error includes transit-to-transit scatter, chi2_red=4.1): 7.5 sigma; TLS S/N 11.2
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: -30 ppm (-1.1 sigma); deepest other dip 101 ppm at phase +0.23 (3.6 sigma, expected max from noise ~3.6)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.022) is as good as any (dchi2=2.1); no fit with stellar density within x2 of TIC (5.42 rho_sun) is acceptable (dchi2=66.8; non-grazing fit wants 0.14): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=4.10; max sector share 43%; S/N 15.2 -> 10.8 without the strongest sector
- `systematics`: **FAIL** - 100% of the signal comes from transits next to momentum dumps (69%) or gap edges (31%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.047+-0.088, dy=+0.177+-0.148 mpx (1.3 sigma); implied source offset 9+-8 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed systematics
- `triceratops`: - - not run: failed systematics

Plots and parameters: `results/260708537/periodic_it1_long_P390.778d/`

### TIC 260708537 - periodic_it2_long_P460.328d

P = 460.32774 d, T0 = 1378.7752 BTJD, duration 9.5 h, depth 336 +- 170 ppm, 3 transits, SDE 17.9, TLS S/N 7.6; host of TOI-486.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 263.8443: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 336+-170 ppm (error includes transit-to-transit scatter, chi2_red=28.8): 2.0 sigma; TLS S/N 7.6 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: 51 ppm (+1.3 sigma); deepest other dip 131 ppm at phase +0.44 (3.2 sigma, expected max from noise ~3.7)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.06, Rp/Rs=0.020) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (5.42 rho_sun; fit with rho=9.68, b=0.01 within dchi2=-0.0 of the best)
- `sectors`: **FAIL** - sector 87 carries 55% of the signal; one transit (t=3680.41) carries 55% of the signal
- `systematics`: **FAIL** - 95% of the signal comes from transits next to momentum dumps (39%) or gap edges (55%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.035+-0.158, dy=+0.079+-0.140 mpx (0.6 sigma); implied source offset 5+-13 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, sectors, systematics

Plots and parameters: `results/260708537/periodic_it2_long_P460.328d/`

### TIC 294781547 - periodic_it1_short_P87.155d

P = 87.15725 d, T0 = 1334.8759 BTJD, duration 12.2 h, depth 205 +- 57 ppm, 10 transits, SDE 11.0, TLS S/N 7.9; host of TOI-1218.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 6.3277: not a low-order alias
- `depth_snr`: **FAIL** - depth from 10 individual transits 205+-57 ppm (error includes transit-to-transit scatter, chi2_red=5.8): 3.6 sigma; TLS S/N 7.9 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 303+-84 ppm, even 120+-61 ppm (1.8 sigma)
- `secondary`: pass - phase 0.5: -1 ppm (-0.0 sigma); deepest other dip 69 ppm at phase +0.35 (2.5 sigma, expected max from noise ~3.2)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.63, Rp/Rs=0.015) is as good as any (dchi2=4.3); no fit with stellar density within x2 of TIC (0.90 rho_sun) is acceptable (dchi2=16.8; non-grazing fit wants 0.07): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=5.8)
- `systematics`: pass - 6% of signal near dumps, 13% near gap edges (unweighted share of epochs near either: 20%)
- `centroid_moments`: **FAIL** - in-transit centroid shift dx=-0.028+-0.069, dy=+0.154+-0.050 mpx (3.1 sigma); implied source offset 16+-9 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 9 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, centroid_moments
- `triceratops`: - - not run: failed depth_snr, centroid_moments

Plots and parameters: `results/294781547/periodic_it1_short_P87.155d/`

### TIC 294781547 - periodic_it1_long_P584.401d

P = 584.64913 d, T0 = 1421.3193 BTJD, duration 18.3 h, depth 434 +- 65 ppm, 1 transits, SDE 16.8, TLS S/N 8.7; host of TOI-1218.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 42.4464: not a low-order alias
- `depth_snr`: warn - depth from 1 individual transits 434+-65 ppm (error includes transit-to-transit scatter, chi2_red=nan): 6.7 sigma; TLS S/N 8.7
- `odd_even`: - - too few transits for odd/even (1 odd, 0 even)
- `secondary`: pass - phase 0.5: -39 ppm (-0.8 sigma); deepest other dip 219 ppm at phase +0.21 (4.8 sigma, expected max from noise ~3.6)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.49, Rp/Rs=0.019) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (0.90 rho_sun) is acceptable (dchi2=13.8; non-grazing fit wants 0.04): large eccentricity, or the transit is on a different star
- `sectors`: warn - signal only observable in one sector
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `centroid_moments`: **FAIL** - in-transit centroid shift dx=+2.361+-0.105, dy=+13.901+-0.143 mpx (99.7 sigma); implied source offset 682+-9 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 9 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed systematics, centroid_moments
- `triceratops`: - - not run: failed systematics, centroid_moments

Plots and parameters: `results/294781547/periodic_it1_long_P584.401d/`

### TIC 299945285 - single_s035_t2266.39

Single dip at 2266.391 BTJD (sector 35), duration 1.5 h, depth 1331 ppm, S/N -; host of TOI-794.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=857.99 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.78/0.00/1.00 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth 361 ppm vs PDCSAP 1331 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by +3.4 e-/s during the event (+1.7 sigma)
- `centroid_moments`: **FAIL** - centroid shift col +15.59 mpx (+13.5 sigma), row +5.04 mpx (+9.0 sigma)
- `common_mode`: **FAIL** - 2/13 other targets show a >3 sigma dip at the same time (max 14.2 sigma; 7 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 0 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap, centroid_moments, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/299945285/single_s035_t2266.39/`

### TIC 350299588 - periodic_it1_long_P150.343d

P = 150.34259 d, T0 = 1421.5212 BTJD, duration 2.9 h, depth 347 +- 99 ppm, 3 transits, SDE 15.8, TLS S/N 8.0; host of TOI-4348.01.

**Verdict:** **Not significant.** Three events of 559, 268 and 243 ppm; once the scatter between them is counted the dimming is 3.5 sigma, and half the signal is next to gap edges.

- `known_alias`: pass - period is within 1% of 1:4 x the known planet's period, but the transit epochs do not coincide (offset 64.4 d, tolerance 0.6 d): not the known signal
- `depth_snr`: **FAIL** - depth from 3 individual transits 347+-99 ppm (error includes transit-to-transit scatter, chi2_red=9.4): 3.5 sigma; TLS S/N 8.0 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: -9 ppm (-0.4 sigma); deepest other dip 79 ppm at phase +0.20 (3.3 sigma, expected max from noise ~3.7)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.35, Rp/Rs=0.017) is as good as any (dchi2=1.4); duration consistent with the TIC stellar density (0.18 rho_sun; fit with rho=0.09, b=0.96 within dchi2=0.6 of the best)
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=9.37; max sector share 49%; S/N 10.8 -> 6.6 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 49% near gap edges (unweighted share of epochs near either: 33%)
- `centroid_moments`: - - in-transit centroid shift dx=-16.271+-22.212, dy=-16.971+-28.288 mpx (0.9 sigma); implied source offset 1422+-2175 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/350299588/periodic_it1_long_P150.343d/`

### TIC 350584963 - periodic_it2_short_P43.844d

P = 43.84358 d, T0 = 1330.9692 BTJD, duration 17.6 h, depth 402 +- 115 ppm, 20 transits, SDE 12.7, TLS S/N 16.5; host of TOI-787.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 20.6194: not a low-order alias
- `depth_snr`: **FAIL** - depth from 20 individual transits 402+-115 ppm (error includes transit-to-transit scatter, chi2_red=159.5): 3.5 sigma; TLS S/N 16.5 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 289+-169 ppm, even 510+-157 ppm (1.0 sigma)
- `secondary`: pass - phase 0.5: -60 ppm (-1.7 sigma); deepest other dip 66 ppm at phase +0.11 (1.9 sigma, expected max from noise ~2.8)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.58, Rp/Rs=0.020) is as good as any (dchi2=43.8); no fit with stellar density within x2 of TIC (0.63 rho_sun) is acceptable (dchi2=753.0; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=159.5)
- `systematics`: pass - 18% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 15%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.018+-0.347, dy=-0.710+-0.391 mpx (1.8 sigma); implied source offset 37+-27 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/350584963/periodic_it2_short_P43.844d/`

### TIC 350584963 - periodic_it3_short_P53.988d

P = 53.98797 d, T0 = 1372.7386 BTJD, duration 14.9 h, depth 727 +- 96 ppm, 13 transits, SDE 16.6, TLS S/N 19.5; host of TOI-787.01.

**Verdict:** **Not a transit: stellar variability.** Same star and same character as the 67.3 d peak: 15 h duration incompatible with the stellar density, depths inconsistent between transits (chi2_red 61), equally strong fake signal in the inverted light curve.

- `known_alias`: pass - period ratio to the known planet 25.3902: not a low-order alias
- `depth_snr`: pass - depth from 13 individual transits 727+-96 ppm (error includes transit-to-transit scatter, chi2_red=61.3): 7.6 sigma; TLS S/N 19.5
- `odd_even`: pass - odd 730+-160 ppm, even 725+-126 ppm (0.0 sigma)
- `secondary`: pass - phase 0.5: 48 ppm (+1.2 sigma); deepest other dip 96 ppm at phase +0.42 (2.4 sigma, expected max from noise ~2.9)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.026) is as good as any (dchi2=24.8); no fit with stellar density within x2 of TIC (0.63 rho_sun) is acceptable (dchi2=1705.1; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=61.3)
- `systematics`: pass - 11% of signal near dumps, 30% near gap edges (unweighted share of epochs near either: 31%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.960+-0.556, dy=-0.013+-0.200 mpx (1.7 sigma); implied source offset 28+-17 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: warn - strongest fake 'transit' in the inverted light curve (short-period regime): P=4.36 d, SDE 11.9, S/N 20.2, 200 events; this signal: SDE 16.6, S/N 19.5 -> NOT clearly stronger than what noise alone produces in this light curve
- `difference_image`: - - signal too weak at pixel level with 6 sectors / 6 dump-free events combined (difference-image detection 3.1 sigma, needs 4.0; depth at target 488+-350 ppm); no localisation
- `triceratops`: **FAIL** - FPP=1+-4.2e-12, NFPP=1 -> likely nearby false positive (NFPP>0.1) [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/350584963/periodic_it3_short_P53.988d/`

### TIC 350584963 - periodic_it1_short_P67.344d

P = 67.34371 d, T0 = 1343.4509 BTJD, duration 15.0 h, depth 599 +- 102 ppm, 14 transits, SDE 13.2, TLS S/N 18.7; host of TOI-787.01.

**Verdict:** **Not a transit: stellar variability.** A 15 h 'transit' at 67 d on a 1.3 R_sun F star would need a stellar density near 0.01 solar; individual depths are wildly inconsistent (chi2_red 74) and the inverted light curve gives an equally strong fake signal. This star (Teff 6740 K) varies on roughly half-day timescales and the biweight leaves residuals. TRICERATOPS assigns it to a neighbour, which is its way of saying the shape is wrong for the target.

- `known_alias`: pass - period ratio to the known planet 31.6713: not a low-order alias
- `depth_snr`: warn - depth from 14 individual transits 599+-102 ppm (error includes transit-to-transit scatter, chi2_red=74.2): 5.9 sigma; TLS S/N 18.7
- `odd_even`: pass - odd 589+-134 ppm, even 611+-170 ppm (0.1 sigma)
- `secondary`: pass - phase 0.5: -17 ppm (-0.4 sigma); deepest other dip 119 ppm at phase -0.28 (2.5 sigma, expected max from noise ~3.0)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.024) is as good as any (dchi2=71.9); no fit with stellar density within x2 of TIC (0.63 rho_sun) is acceptable (dchi2=1028.6; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=74.2)
- `systematics`: pass - 18% of signal near dumps, 3% near gap edges (unweighted share of epochs near either: 21%)
- `centroid_moments`: - - in-transit centroid shift dx=+0.841+-0.604, dy=+3.042+-2.114 mpx (2.0 sigma); implied source offset 111+-77 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: warn - strongest fake 'transit' in the inverted light curve (short-period regime): P=4.36 d, SDE 11.9, S/N 20.2, 200 events; this signal: SDE 13.2, S/N 18.7 -> NOT clearly stronger than what noise alone produces in this light curve
- `difference_image`: - - signal too weak at pixel level with 3 sectors / 3 dump-free events combined (difference-image detection 1.1 sigma, needs 4.0; depth at target 238+-436 ppm); no localisation
- `triceratops`: **FAIL** - FPP=1+-0.00033, NFPP=1 -> likely nearby false positive (NFPP>0.1) [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/350584963/periodic_it1_short_P67.344d/`

### TIC 350584963 - periodic_it1_long_P158.159d

P = 158.14032 d, T0 = 1436.5254 BTJD, duration 20.6 h, depth 1120 +- 230 ppm, 5 transits, SDE 12.4, TLS S/N 17.7; host of TOI-787.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 74.3724: not a low-order alias
- `depth_snr`: **FAIL** - depth from 5 individual transits 1120+-230 ppm (error includes transit-to-transit scatter, chi2_red=166.9): 4.9 sigma; TLS S/N 17.7 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 1003+-96 ppm, even 1186+-397 ppm (0.4 sigma)
- `secondary`: pass - phase 0.5: -34 ppm (-0.6 sigma); deepest other dip 185 ppm at phase -0.41 (3.3 sigma, expected max from noise ~3.2)
- `shape`: **FAIL** - V-shaped: grazing fit (b=0.96) preferred by dchi2=243.7; no fit with stellar density within x2 of TIC (0.63 rho_sun) is acceptable (dchi2=1472.5; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=166.9)
- `systematics`: pass - 0% of signal near dumps, 14% near gap edges (unweighted share of epochs near either: 20%)
- `centroid_moments`: - - in-transit centroid shift dx=-1.293+-1.110, dy=-3.293+-3.310 mpx (1.5 sigma); implied source offset 66+-65 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape
- `triceratops`: - - not run: failed depth_snr, shape

Plots and parameters: `results/350584963/periodic_it1_long_P158.159d/`

### TIC 350584963 - periodic_it2_long_P266.818d

P = 266.83775 d, T0 = 1563.9442 BTJD, duration 24.7 h, depth 922 +- 269 ppm, 2 transits, SDE 10.1, TLS S/N 16.4; host of TOI-787.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 125.4921: not a low-order alias
- `depth_snr`: **FAIL** - depth from 2 individual transits 922+-269 ppm (error includes transit-to-transit scatter, chi2_red=109.7): 3.4 sigma; TLS S/N 16.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 1 even)
- `secondary`: pass - phase 0.5: -130 ppm (-2.2 sigma); deepest other dip 255 ppm at phase -0.31 (4.3 sigma, expected max from noise ~3.3)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.01) preferred by dchi2=85.1; no fit with stellar density within x2 of TIC (0.63 rho_sun) is acceptable (dchi2=325.5; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: pass - 2/2 sectors show a dip; chi2_red=109.67; max sector share 63%; S/N 35.9 -> 18.4 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `centroid_moments`: **FAIL** - in-transit centroid shift dx=+0.475+-1.529, dy=-2.830+-0.634 mpx (4.5 sigma); implied source offset 65+-38 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, centroid_moments
- `triceratops`: - - not run: failed depth_snr, shape, centroid_moments

Plots and parameters: `results/350584963/periodic_it2_long_P266.818d/`

### TIC 350584963 - periodic_it3_long_P307.435d

P = 307.42823 d, T0 = 1426.4577 BTJD, duration 24.9 h, depth 1104 +- 169 ppm, 3 transits, SDE 11.5, TLS S/N 15.3; host of TOI-787.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 144.5815: not a low-order alias
- `depth_snr`: warn - depth from 3 individual transits 1104+-169 ppm (error includes transit-to-transit scatter, chi2_red=70.7): 6.5 sigma; TLS S/N 15.3
- `odd_even`: - - too few transits for odd/even (0 odd, 3 even)
- `secondary`: pass - phase 0.5: -44 ppm (-0.8 sigma); deepest other dip 215 ppm at phase +0.25 (3.7 sigma, expected max from noise ~3.3)
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.06) preferred by dchi2=186.6; no fit with stellar density within x2 of TIC (0.63 rho_sun) is acceptable (dchi2=677.0; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=70.71; max sector share 42%; S/N 54.8 -> 38.7 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `centroid_moments`: - - in-transit centroid shift dx=-2.191+-2.674, dy=-1.472+-2.756 mpx (1.0 sigma); implied source offset 50+-73 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed shape
- `triceratops`: - - not run: failed shape

Plots and parameters: `results/350584963/periodic_it3_long_P307.435d/`

### TIC 364393429 - single_s098_t4024.25

Single dip at 4024.251 BTJD (sector 98), duration 4.0 h, depth 725 ppm, S/N -; host of TOI-1207.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=831.52 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: **FAIL** - data coverage in/left/right = 0.71/1.00/0.00 (event not fully bracketed by data)
- `sap`: pass - SAP depth 1440 ppm vs PDCSAP 725 ppm
- `background`: pass - background changes by -74.6 e-/s during the event (-1.0 sigma)
- `centroid_moments`: pass - centroid shift col -9.84 mpx (-1.8 sigma), row -16.59 mpx (-1.6 sigma)
- `common_mode`: **FAIL** - 2/10 other targets show a >3 sigma dip at the same time (max 9.6 sigma; 3 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 9 d (longer if grazing)
- `difference_image`: - - not run: coverage, common_mode, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/364393429/single_s098_t4024.25/`

### TIC 391904697 - periodic_it3_short_P53.045d

P = 53.04468 d, T0 = 1332.7888 BTJD, duration 4.4 h, depth 487 +- 152 ppm, 15 transits, SDE 10.1, TLS S/N 7.1; host of TOI-705.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.1281: not a low-order alias
- `depth_snr`: **FAIL** - depth from 15 individual transits 487+-152 ppm (error includes transit-to-transit scatter, chi2_red=6.5): 3.2 sigma; TLS S/N 7.1 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 466+-143 ppm, even 494+-205 ppm (0.1 sigma)
- `secondary`: pass - phase 0.5: -83 ppm (-1.4 sigma); deepest other dip 253 ppm at phase -0.26 (4.4 sigma, expected max from noise ~3.3)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.55, Rp/Rs=0.021) is as good as any (dchi2=1.0); duration consistent with the TIC stellar density (1.33 rho_sun; fit with rho=1.65, b=0.55 within dchi2=1.0 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=6.5)
- `systematics`: **FAIL** - 56% of the signal comes from transits next to momentum dumps (3%) or gap edges (53%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.019+-0.226, dy=-0.199+-0.158 mpx (1.3 sigma); implied source offset 9+-12 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/391904697/periodic_it3_short_P53.045d/`

### TIC 391904697 - periodic_it2_short_P97.099d

P = 97.09873 d, T0 = 1380.8204 BTJD, duration 8.1 h, depth 583 +- 257 ppm, 7 transits, SDE 9.3, TLS S/N 7.5; host of TOI-705.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 2.0651: not a low-order alias
- `depth_snr`: **FAIL** - depth from 7 individual transits 583+-257 ppm (error includes transit-to-transit scatter, chi2_red=15.7): 2.3 sigma; TLS S/N 7.5 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 703+-238 ppm, even 498+-440 ppm (0.4 sigma)
- `secondary`: pass - phase 0.5: -70 ppm (-1.0 sigma); deepest other dip 217 ppm at phase -0.43 (3.2 sigma, expected max from noise ~3.3)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.04, Rp/Rs=0.025) is as good as any (dchi2=0.5); no fit with stellar density within x2 of TIC (1.33 rho_sun) is acceptable (dchi2=10.5; non-grazing fit wants 0.48): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=15.7)
- `systematics`: **FAIL** - 74% of the signal comes from transits next to momentum dumps (16%) or gap edges (58%)
- `centroid_moments`: - - in-transit centroid shift dx=+2.233+-1.865, dy=+2.451+-1.726 mpx (1.9 sigma); implied source offset 119+-91 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/391904697/periodic_it2_short_P97.099d/`

### TIC 391904697 - periodic_it1_short_P106.595d

P = 106.59455 d, T0 = 1338.6969 BTJD, duration 3.8 h, depth 862 +- 475 ppm, 9 transits, SDE 13.0, TLS S/N 10.0; host of TOI-705.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 2.2670: not a low-order alias
- `depth_snr`: **FAIL** - depth from 9 individual transits 862+-475 ppm (error includes transit-to-transit scatter, chi2_red=33.5): 1.8 sigma; TLS S/N 10.0 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 1204+-1089 ppm, even 601+-274 ppm (0.5 sigma)
- `secondary`: pass - phase 0.5: 44 ppm (+0.5 sigma); deepest other dip 317 ppm at phase -0.06 (3.3 sigma, expected max from noise ~3.6)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.58, Rp/Rs=0.030) is as good as any (dchi2=4.7); duration consistent with the TIC stellar density (1.33 rho_sun; fit with rho=0.67, b=0.92 within dchi2=3.3 of the best)
- `sectors`: warn - per-sector depths inconsistent (chi2_red=33.5)
- `systematics`: **FAIL** - 72% of the signal comes from transits next to momentum dumps (21%) or gap edges (51%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.037+-0.101, dy=-1.480+-1.173 mpx (1.3 sigma); implied source offset 36+-29 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/391904697/periodic_it1_short_P106.595d/`

### TIC 391904697 - single_s028_t2081.04

Single dip at 2081.044 BTJD (sector 28), duration 8.0 h, depth 1520 ppm, S/N -; host of TOI-705.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=815.10 d
- `known_alias`: **FAIL** - event falls 2.6 h from a half-period epoch of the known planet (P=47.0199 d): the catalogued period is probably twice the true one, or this is its secondary eclipse
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: pass - data coverage in/left/right = 0.98/1.00/1.00
- `sap`: pass - SAP depth 1731 ppm vs PDCSAP 1520 ppm
- `background`: pass - background changes by -0.2 e-/s during the event (-0.0 sigma)
- `centroid_moments`: pass - centroid shift col +0.34 mpx (+0.6 sigma), row +0.28 mpx (+0.3 sigma)
- `common_mode`: **FAIL** - 2/16 other targets show a >3 sigma dip at the same time (max 6.0 sigma; 5 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 114 d (longer if grazing)
- `difference_image`: - - not run: known_alias, systematics, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/391904697/single_s028_t2081.04/`

### TIC 391904697 - single_s098_t4024.22

Single dip at 4024.224 BTJD (sector 98), duration 6.0 h, depth 3373 ppm, S/N -; host of TOI-705.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 1-event peak at P=435.54 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: **FAIL** - data coverage in/left/right = 0.72/0.14/0.28 (event not fully bracketed by data)
- `sap`: **FAIL** - SAP depth -5030 ppm vs PDCSAP 3373 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -69.7 e-/s during the event (-0.6 sigma)
- `centroid_moments`: pass - centroid shift col -11.08 mpx (-3.0 sigma), row -16.63 mpx (-3.4 sigma)
- `common_mode`: **FAIL** - 4/14 other targets show a >3 sigma dip at the same time (max 9.4 sigma; 5 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 48 d (longer if grazing)
- `difference_image`: - - not run: systematics, coverage, sap, common_mode
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/391904697/single_s098_t4024.22/`

