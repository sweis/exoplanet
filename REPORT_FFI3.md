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

## Outcome counts

23 signals on 10 targets (22 periodic TLS peaks with SDE > 9, 1 single dips with S/N >= 7).

| kind | outcome | signals |
|---|---|---|
| periodic | below candidate threshold | 14 |
| periodic | false positive / not credible | 6 |
| periodic | survives automated vetting with warnings | 2 |
| single | false positive / not credible | 1 |

Tests that failed or warned, counted over all vetted signals (a signal can appear under several): systematics 5, depth_snr 4, triceratops 3, sectors 1, secondary 1, difference_image 1, odd_even 1, centroid_moments 1, shape 1, background 1, sector_noise 1.

## Search summary per target

| TIC | known | P_known (d) | sectors | span (d) | search-cadence scatter (ppm) | TLS peaks SDE>9 | above threshold | single dips S/N>=7 | brightenings S/N>=7 |
|---|---|---|---|---|---|---|---|---|---|
| 239823606 | TOI-6061.01 | 8.1311 | 5 (1/3/1) | 1121 | 275 | 4 | 2 | 0 | 0 |
| 383829317 | TOI-6995.01 | 9.9446 | 5 (2/3/0) | 1113 | 926 | 0 | 0 | 0 | 0 |
| 331619598 | TOI-7151.01 | 7.1466 | 5 (3/2/0) | 953 | 1084 | 0 | 0 | 0 | 0 |
| 468350765 | TOI-7155.01 | 3.8949 | 5 (4/1/0) | 952 | 993 | 1 | 1 | 0 | 0 |
| 327996774 | TOI-7696.01 | 2.5824 | 4 (1/1/2) | 1879 | 456 | 0 | 0 | 0 | 0 |
| 445276138 | TOI-7341.01 | 0.4925 | 4 (2/0/2) | 1871 | 494 | 2 | 1 | 0 | 0 |
| 298658399 | TOI-7072.01 | 0.8119 | 4 (1/1/2) | 1848 | 466 | 2 | 0 | 0 | 0 |
| 279871772 | TOI-7423.01 | 2.8899 | 4 (2/0/2) | 1659 | 689 | 0 | 0 | 0 | 0 |
| 263350617 | TOI-7924.01 | 12.5335 | 4 (1/1/2) | 1491 | 410 | 0 | 0 | 0 | 0 |
| 233287217 | TOI-7020.01 | 3.1643 | 4 (2/2/0) | 1141 | 968 | 0 | 0 | 0 | 0 |
| 276909255 | TOI-7298.01 | 5.2555 | 4 (2/2/0) | 1113 | 895 | 0 | 0 | 0 | 0 |
| 136992839 | TOI-5637.01 | 17.7912 | 4 (3/1/0) | 953 | 999 | 1 | 0 | 0 | 0 |
| 153725446 | TOI-2722.01 | 0.7085 | 4 (2/2/0) | 789 | 713 | 0 | 0 | 0 | 0 |
| 178658245 | TOI-7750.01 | 1.3404 | 4 (2/2/0) | 788 | 1005 | 0 | 0 | 0 | 0 |
| 455733237 | TOI-7402.01 | 14.3639 | 3 (1/0/2) | 1846 | 539 | 2 | 0 | 0 | 0 |
| 23326828 | TOI-7752.01 | 7.0938 | 3 (1/1/1) | 1496 | 545 | 1 | 1 | 0 | 0 |
| 405421485 | TOI-7827.01 | 13.1404 | 3 (1/1/1) | 1496 | 1073 | 0 | 0 | 0 | 0 |
| 47055436 | TOI-7739.01 | 1.3451 | 3 (1/1/1) | 1496 | 1259 | 0 | 0 | 0 | 0 |
| 263723967 | TOI-7044.01 | 15.9671 | 3 (1/1/1) | 1496 | 431 | 0 | 0 | 0 | 0 |
| 296882354 | TOI-7733.01 | 1.1839 | 3 (1/1/1) | 1469 | 775 | 4 | 1 | 0 | 2 |
| 317916466 | TOI-7820.01 | 14.1899 | 3 (0/2/1) | 1112 | 1052 | 0 | 0 | 0 | 0 |
| 364955057 | TOI-6879.01 | 13.5848 | 3 (0/2/1) | 759 | 612 | 0 | 0 | 0 | 0 |
| 172463434 | TOI-7570.01 | 11.8109 | 3 (2/1/0) | 759 | 721 | 5 | 1 | 0 | 0 |
| 457039843 | TOI-6947.01 | 6.5206 | 3 (0/3/0) | 349 | 1493 | 0 | 0 | 1 | 10 |
| 154293917 | TOI-3976.01 | 6.6077 | 3 (3/0/0) | 244 | 779 | 0 | 0 | 0 | 0 |

Sectors: total (30-min / 10-min / 200-s full-frame sectors).

## Periodic signals above threshold: vetting table

`pass` / `warn` / **FAIL** per test; `-` = not applicable or not run (pixel files and TRICERATOPS are only used for signals that fail none of the light-curve tests).

| TIC | signal | P (d) | depth (ppm) | Rp (Re) | N tr | SDE | S/N | known alias | depth snr | odd even | secondary | shape | sectors | systematics | centroid moments | crossmatch | inverted control | difference image | triceratops | FPP | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 23326828 | [periodic_it1_short_P1.254d](results/23326828/periodic_it1_short_P1.254d/) | 1.2537 | 206+-35 | 2.3 | 45 | 10.6 | 10.3 | pass | warn | pass | - | pass | pass | pass | pass | pass | warn | - | **FAIL** | 0.192 | false positive / not credible |
| 172463434 | [periodic_it1_short_P5.195d](results/172463434/periodic_it1_short_P5.195d/) | 5.1952 | 621+-78 | 2.7 | 13 | 16.3 | 7.0 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | warn | 0.138 | survives automated vetting with warnings (S/N below the cut; vetted on request) |
| 172463434 | [periodic_it1_long_P17.298d](results/172463434/periodic_it1_long_P17.298d/) | 17.2974 | 1166+-139 | 3.8 | 3 | 15.4 | 7.5 | pass | pass | - | pass | pass | pass | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 239823606 | [periodic_it1_short_P11.656d](results/239823606/periodic_it1_short_P11.656d/) | 11.6562 | 128+-47 | 1.2 | 9 | 10.9 | 8.7 | pass | **FAIL** | pass | pass | warn | **FAIL** | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 239823606 | [periodic_it1_long_P19.625d](results/239823606/periodic_it1_long_P19.625d/) | 19.6339 | 296+-82 | 1.8 | 6 | 9.2 | 8.8 | pass | **FAIL** | pass | **FAIL** | warn | warn | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 296882354 | [periodic_it1_short_P1.188d](results/296882354/periodic_it1_short_P1.188d/) | 1.1882 | 544+-35 | 2.7 | 44 | 18.8 | 16.5 | pass | pass | pass | - | **FAIL** | pass | pass | pass | pass | - | - | - | - | false positive / not credible |
| 445276138 | [periodic_it1_long_P10.803d](results/445276138/periodic_it1_long_P10.803d/) | 10.8030 | 557+-135 | 3.5 | 5 | 10.4 | 8.9 | pass | **FAIL** | **FAIL** | pass | warn | warn | pass | **FAIL** | warn | - | - | - | - | false positive / not credible |
| 468350765 | [periodic_it1_short_P9.130d](results/468350765/periodic_it1_short_P9.130d/) | 9.1298 | 883+-141 | 2.2 | 12 | 21.3 | 7.8 | pass | warn | pass | pass | pass | pass | warn | pass | pass | pass | warn | warn | 0.026 | survives automated vetting with warnings |

## Single dips (S/N >= 7): vetting table

| TIC | event | sector | t_mid (BTJD) | dur (h) | depth (ppm) | S/N | periodic overlap | known alias | systematics | coverage | sap | background | centroid moments | common mode | sector noise | duration | difference image | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 457039843 | [single_s033_t2204.29](results/457039843/single_s033_t2204.29/) | 33 | 2204.287 | 3.0 | 3251 | - | pass | pass | **FAIL** | pass | pass | **FAIL** | pass | pass | **FAIL** | pass | - | false positive / not credible |

## Signals listed but not vetted

| TIC | signal | P (d) | depth (ppm) | SDE | S/N | transits | why |
|---|---|---|---|---|---|---|---|
| 239823606 | periodic_it2_short_P3.975d | 3.9749 | 86 | 10.2 | 6.9 | 13 | below candidate threshold: SDE>9 but S/N=6.9, 13 transits with data |
| 239823606 | periodic_it3_long_P21.355d | 21.3555 | 307 | 9.1 | 5.3 | 2 | below candidate threshold: SDE>9 but S/N=5.3, 2 transits with data |
| 445276138 | periodic_it2_long_P11.451d | 11.4507 | 562 | 10.6 | 5.5 | 6 | below candidate threshold: SDE>9 but S/N=5.5, 6 transits with data |
| 298658399 | periodic_it1_long_P8.900d | 8.9002 | 224 | 10.6 | 5.9 | 8 | below candidate threshold: SDE>9 but S/N=5.9, 8 transits with data |
| 298658399 | periodic_it1_short_P3.237d | 3.2368 | 223 | 10.3 | 6.3 | 24 | below candidate threshold: SDE>9 but S/N=6.3, 24 transits with data |
| 136992839 | periodic_it1_short_P3.159d | 3.1591 | 863 | 9.2 | 5.1 | 15 | below candidate threshold: SDE>9 but S/N=5.1, 15 transits with data |
| 455733237 | periodic_it1_short_P2.752d | 2.7524 | 264 | 12.5 | 6.8 | 20 | below candidate threshold: SDE>9 but S/N=6.8, 20 transits with data |
| 455733237 | periodic_it2_short_P0.876d | 0.8762 | 250 | 9.3 | 4.8 | 41 | below candidate threshold: SDE>9 but S/N=4.8, 41 transits with data |
| 296882354 | periodic_it2_short_P1.181d | 1.1814 | 308 | 17.3 | 5.7 | 36 | below candidate threshold: SDE>9 but S/N=5.7, 36 transits with data |
| 296882354 | periodic_it3_short_P2.123d | 2.1233 | 432 | 11.2 | 2.2 | 9 | below candidate threshold: SDE>9 but S/N=2.2, 9 transits with data |
| 296882354 | periodic_it3_long_P32.353d | 32.3527 | 1136 | 11.1 | -0.5 | 2 | below candidate threshold: SDE>9 but S/N=-0.5, 2 transits with data |
| 172463434 | periodic_it2_short_P1.299d | 1.2988 | 488 | 9.4 | 4.4 | 15 | below candidate threshold: SDE>9 but S/N=4.4, 15 transits with data |
| 172463434 | periodic_it2_long_P9.480d | 9.4801 | 847 | 9.1 | 4.1 | 6 | below candidate threshold: SDE>9 but S/N=4.1, 6 transits with data |
| 172463434 | periodic_it3_short_P4.351d | 4.3509 | 710 | 9.2 | 4.3 | 10 | below candidate threshold: SDE>9 but S/N=4.3, 10 transits with data |

## Signal by signal

### TIC 23326828 - periodic_it1_short_P1.254d

P = 1.25368 d, T0 = 1545.9283 BTJD, duration 3.6 h, depth 206 +- 35 ppm, 45 transits, SDE 10.6, TLS S/N 10.3; host of TOI-7752.01.

**Verdict:** Not credible. 206 +- 35 ppm (5.9 sigma once the scatter between transits is counted), and the inverted light curve gives an equally strong fake 'transit' signal (SDE 11.0 at 1.03 d against 10.6), so this light curve produces peaks of this size from noise. Too weak to localise in the pixels (0.8 sigma). TRICERATOPS: NFPP 0.17, FPP 0.19 (lower bounds).

- `known_alias`: pass - period ratio to the known planet 0.1767: not a low-order alias
- `depth_snr`: warn - depth from 45 individual transits 206+-35 ppm (error includes transit-to-transit scatter, chi2_red=2.6): 5.9 sigma; TLS S/N 10.3
- `odd_even`: pass - odd 225+-47 ppm, even 187+-52 ppm (0.5 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.67, Rp/Rs=0.012) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (0.46 rho_sun; fit with rho=0.23, b=0.00 within dchi2=8.6 of the best)
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=3.22; max sector share 40%; S/N 9.4 -> 6.8 without the strongest sector
- `systematics`: pass - 7% of signal near dumps, 25% near gap edges (unweighted share of epochs near either: 38%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.013+-0.035, dy=-0.034+-0.063 mpx (0.7 sigma); implied source offset 4+-7 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: warn - strongest fake 'transit' in the inverted light curve (short-period regime): P=1.03 d, SDE 11.0, S/N 10.5, 53 events; this signal: SDE 10.6, S/N 10.3 -> NOT clearly stronger than what noise alone produces in this light curve
- `difference_image`: - - signal too weak at pixel level with 3 sectors / 42 dump-free events combined (difference-image detection 0.8 sigma, needs 4.0; depth at target 113+-190 ppm); no localisation
- `triceratops`: **FAIL** - FPP=0.192+-0.17, NFPP=0.172 -> likely nearby false positive (NFPP>0.1) [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/23326828/periodic_it1_short_P1.254d/`

### TIC 172463434 - periodic_it1_short_P5.195d

P = 5.19519 d, T0 = 1470.3607 BTJD, duration 2.1 h, depth 621 +- 78 ppm, 13 transits, SDE 16.3, TLS S/N 7.0; host of TOI-7570.01.

**Verdict:** **Real signal, already published: RAVEN lists it as a vetted candidate** (candidate 4 of this star in `vet_table.csv`: P = 5.19523 d, 863 ppm, RAVEN probability 0.993; not validated, no TOI or CTOI on ExoFOP). This search found it at the same period with S/N 6.96, just under its own cut of 7, so it was first listed as 'below candidate threshold' and vetted only after the RAVEN cross-match. That is a miss by this pipeline, by a hair, on a signal that passes every light-curve test once vetted: 621 +- 78 ppm from 13 transits (8.0 sigma, scatter between transits as expected), equal in all three sectors, odd/even equal, flat-bottomed with the right duration for the star, no secondary, difference image on the target within 12 arcsec (1 sigma 8 arcsec) with every neighbour that could cause it excluded. Same depth in SAP flux (549 +- 74 ppm) and QLP (601 +- 101 ppm). With RAVEN's ephemeris: 646 +- 90 ppm, unchanged with or without the mask on the known 11.81 d candidate (`ephemeris_check_raven_c4.json`). About 2.7 R_Earth.

Weak points: TRICERATOPS gives FPP 0.138 and NFPP 0.044 (lower bounds, no TRILEGAL), well short of validation; a star 20 arcsec away (TIC 172463429, Tmag 14.6) would need only 1.4 % eclipses. QLP sector 87, not used in the search, is too noisy to decide (220 +- 194 ppm from 3 transits; the known 11.81 d transit, 1071 ppm in the TESS-SPOC data, shows 601 +- 199 ppm there).

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `known_alias`: pass - period ratio to the known planet 0.4399: not a low-order alias
- `depth_snr`: pass - depth from 13 individual transits 621+-78 ppm (error includes transit-to-transit scatter, chi2_red=0.8): 8.0 sigma; TLS S/N 7.0
- `odd_even`: pass - odd 645+-106 ppm, even 593+-115 ppm (0.3 sigma)
- `secondary`: pass - phase 0.5: -118 ppm (-1.7 sigma); deepest other dip 259 ppm at phase -0.46 (3.7 sigma, expected max from noise ~2.8)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.026) is as good as any (dchi2=0.5); duration consistent with the TIC stellar density (0.98 rho_sun; fit with rho=1.95, b=0.63 within dchi2=0.6 of the best)
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=0.49; max sector share 41%; S/N 8.0 -> 5.9 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 25% near gap edges (unweighted share of epochs near either: 23%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.046+-0.086, dy=-0.109+-0.103 mpx (1.2 sigma); implied source offset 4+-5 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 2 catalogued variable(s) in the cone
- `inverted_control`: pass - strongest fake 'transit' in the inverted light curve (short-period regime): P=4.08 d, SDE 7.9, S/N 4.1, 13 events; this signal: SDE 16.3, S/N 7.0 -> stronger than the noise peaks of this light curve
- `difference_image`: pass - difference images (3 sectors, 13 dump-free transits, 7.1 sigma): best source position 12 arcsec from target (1-sigma radius ~8 arcsec); target position dchi2=2.9 (off-target threshold 11.8); depth at target 661+-96 ppm (correlated-noise inflation x1.0); leave-one-sector-out scatter of the position 15 arcsec; consistent with the target, all capable neighbours excluded at 3 sigma
- `triceratops`: warn - FPP=0.138+-0.012, NFPP=0.0439 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/172463434/periodic_it1_short_P5.195d/`

### TIC 172463434 - periodic_it1_long_P17.298d

P = 17.29740 d, T0 = 1474.1494 BTJD, duration 2.8 h, depth 1166 +- 139 ppm, 3 transits, SDE 15.4, TLS S/N 7.5; host of TOI-7570.01.

**Verdict:** Not credible: three events, 73 % of the signal next to data gaps. Not made of the 5.195 d transits either (its three events are 34, 7 and 48 h away from that ephemeris).

- `known_alias`: pass - period ratio to the known planet 1.4645: not a low-order alias
- `depth_snr`: pass - depth from 3 individual transits 1166+-139 ppm (error includes transit-to-transit scatter, chi2_red=0.7): 8.4 sigma; TLS S/N 7.5
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: pass - phase 0.5: 122 ppm (+0.9 sigma); deepest other dip 304 ppm at phase +0.20 (2.3 sigma, expected max from noise ~3.1)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.038) is as good as any (dchi2=0.1); duration consistent with the TIC stellar density (0.98 rho_sun; fit with rho=0.49, b=0.88 within dchi2=0.1 of the best)
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=0.73; max sector share 39%; S/N 8.4 -> 6.2 without the strongest sector
- `systematics`: **FAIL** - 73% of the signal comes from transits next to momentum dumps (0%) or gap edges (73%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.136+-0.154, dy=+0.086+-0.185 mpx (1.0 sigma); implied source offset 3+-4 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 2 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed systematics
- `triceratops`: - - not run: failed systematics

Plots and parameters: `results/172463434/periodic_it1_long_P17.298d/`

### TIC 239823606 - periodic_it1_short_P11.656d

P = 11.65616 d, T0 = 1820.3660 BTJD, duration 11.3 h, depth 128 +- 47 ppm, 9 transits, SDE 10.9, TLS S/N 8.7; host of TOI-6061.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.4335: not a low-order alias
- `depth_snr`: **FAIL** - depth from 9 individual transits 128+-47 ppm (error includes transit-to-transit scatter, chi2_red=10.8): 2.7 sigma; TLS S/N 8.7 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 91+-73 ppm, even 161+-64 ppm (0.7 sigma)
- `secondary`: pass - phase 0.5: -33 ppm (-0.9 sigma); deepest other dip 74 ppm at phase -0.36 (1.9 sigma, expected max from noise ~2.5)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.41, Rp/Rs=0.013) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.08 rho_sun) is acceptable (dchi2=71.2; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 59 carries 52% of the signal; per-sector depths inconsistent (chi2_red=6.8)
- `systematics`: **FAIL** - 67% of the signal comes from transits next to momentum dumps (8%) or gap edges (60%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.001+-0.131, dy=+0.184+-0.105 mpx (1.7 sigma); implied source offset 30+-28 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, sectors, systematics

Plots and parameters: `results/239823606/periodic_it1_short_P11.656d/`

### TIC 239823606 - periodic_it1_long_P19.625d

P = 19.63387 d, T0 = 1816.6429 BTJD, duration 17.8 h, depth 296 +- 82 ppm, 6 transits, SDE 9.2, TLS S/N 8.8; host of TOI-6061.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 2.4147: not a low-order alias
- `depth_snr`: **FAIL** - depth from 6 individual transits 296+-82 ppm (error includes transit-to-transit scatter, chi2_red=32.3): 3.6 sigma; TLS S/N 8.8 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 278+-42 ppm, even 332+-299 ppm (0.2 sigma)
- `secondary`: **FAIL** - phase 0.5: -15 ppm (-0.6 sigma); deepest other dip 124 ppm at phase -0.21 (5.3 sigma, expected max from noise ~2.5)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.78, Rp/Rs=0.018) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.08 rho_sun) is acceptable (dchi2=369.6; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=36.4)
- `systematics`: **FAIL** - 100% of the signal comes from transits next to momentum dumps (19%) or gap edges (100%)
- `centroid_moments`: - - in-transit centroid shift dx=+0.488+-0.576, dy=+0.018+-0.197 mpx (0.9 sigma); implied source offset 35+-43 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, secondary, systematics
- `triceratops`: - - not run: failed depth_snr, secondary, systematics

Plots and parameters: `results/239823606/periodic_it1_long_P19.625d/`

### TIC 296882354 - periodic_it1_short_P1.188d

P = 1.18819 d, T0 = 1546.7433 BTJD, duration 3.4 h, depth 544 +- 35 ppm, 44 transits, SDE 18.8, TLS S/N 16.5; host of TOI-7733.01.

**Verdict:** **Stellar variability, not a transit.** The dip is broad (3.4 h of a 28.5 h period) and V-shaped, and its period is within 0.4 % of the known candidate's (1.18388 d). Two explanations were tested (`rotation_check.json`). (1) A secondary eclipse of the known signal: no. At phase 0.5 of the known ephemeris the depth is 63 +- 57 ppm. (2) Brightness modulation of the star: yes. Outside the known transits each sector has a modulation with a period of 1.180, 1.187 and 1.183 d and a semi-amplitude of 300 to 400 ppm, whose minimum falls at phase 0.45, 0.51 and 0.87 of the known period in sectors 9, 35 and 62. The residual 'dips' sit at those minima (phase 0.38-0.45, 0.56-0.63, 0.80-0.87). The 1.5 d detrending window cannot remove a 1.18 d modulation, and the search fitted its minima. The peak at 1.181 d on the same star is the same thing.

Side remark on the known candidate, TOI-7733.01: a star whose brightness varies with the period of its 1.18 d companion (spots on a star rotating in step with the orbit, or ellipsoidal and reflection effects) is what a close stellar companion produces; a 5 R_Earth planet could not spin up its star. The modulation drifts in phase, so it is not strictly locked, and a young fast rotator with a coincidentally similar period is not excluded. No secondary eclipse and no odd/even difference (1505 +- 79 against 1620 +- 72 ppm) are seen. A hint that the TOI may be an eclipsing binary, not a finding.

- `known_alias`: pass - period is within 1% of 1:1 x the known planet's period, but the transit epochs do not coincide (offset 0.5 d, tolerance 0.2 d): not the known signal
- `depth_snr`: pass - depth from 44 individual transits 544+-35 ppm (error includes transit-to-transit scatter, chi2_red=1.1): 15.6 sigma; TLS S/N 16.5
- `odd_even`: pass - odd 537+-54 ppm, even 551+-47 ppm (0.2 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: **FAIL** - V-shaped: grazing fit (b=0.98) preferred by dchi2=28.5; no fit with stellar density within x2 of TIC (0.80 rho_sun) is acceptable (dchi2=206.0; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=4.81; max sector share 46%; S/N 16.7 -> 11.8 without the strongest sector
- `systematics`: pass - 6% of signal near dumps, 15% near gap edges (unweighted share of epochs near either: 23%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.034+-0.036, dy=+0.018+-0.044 mpx (1.0 sigma); implied source offset 1+-2 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed shape
- `triceratops`: - - not run: failed shape

Plots and parameters: `results/296882354/periodic_it1_short_P1.188d/`

### TIC 445276138 - periodic_it1_long_P10.803d

P = 10.80301 d, T0 = 1765.5479 BTJD, duration 13.1 h, depth 557 +- 135 ppm, 5 transits, SDE 10.4, TLS S/N 8.9; host of TOI-7341.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 21.9332: not a low-order alias
- `depth_snr`: **FAIL** - depth from 5 individual transits 557+-135 ppm (error includes transit-to-transit scatter, chi2_red=14.4): 4.1 sigma; TLS S/N 8.9 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: **FAIL** - odd 706+-134 ppm, even 238+-63 ppm (3.1 sigma)
- `secondary`: pass - phase 0.5: -26 ppm (-0.4 sigma); deepest other dip 178 ppm at phase +0.35 (2.9 sigma, expected max from noise ~2.3)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.027) is as good as any (dchi2=1.0); no fit with stellar density within x2 of TIC (0.63 rho_sun) is acceptable (dchi2=246.9; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=15.1)
- `systematics`: pass - 0% of signal near dumps, 5% near gap edges (unweighted share of epochs near either: 20%)
- `centroid_moments`: **FAIL** - in-transit centroid shift dx=-0.770+-0.271, dy=+0.206+-0.158 mpx (3.1 sigma); implied source offset 30+-12 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX Gaia DR3 417639321328849152 P=1.15535 at 171.6 arcsec, Gaia-DR3-EB 417639321328849152 P=1.1553464281314159 at 171.4 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, odd_even, centroid_moments
- `triceratops`: - - not run: failed depth_snr, odd_even, centroid_moments

Plots and parameters: `results/445276138/periodic_it1_long_P10.803d/`

### TIC 457039843 - single_s033_t2204.29

Single dip at 2204.287 BTJD (sector 33), duration 3.0 h, depth 3251 ppm, S/N -; host of TOI-6947.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: pass - data coverage in/left/right = 0.94/1.00/1.00
- `sap`: pass - SAP depth 3112 ppm vs PDCSAP 3251 ppm
- `background`: **FAIL** - background changes by +6.1 e-/s during the event (+10.5 sigma)
- `centroid_moments`: pass - centroid shift col -0.42 mpx (-1.1 sigma), row -0.53 mpx (-0.4 sigma)
- `common_mode`: pass - 0/23 other targets show a >3 sigma dip at the same time (max 1.3 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 1 d (longer if grazing)
- `difference_image`: - - not run: systematics, background, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/457039843/single_s033_t2204.29/`

### TIC 468350765 - periodic_it1_short_P9.130d

P = 9.12983 d, T0 = 1794.1964 BTJD, duration 3.1 h, depth 883 +- 141 ppm, 12 transits, SDE 21.3, TLS S/N 7.8; host of TOI-7155.01.

**Verdict:** **Real signal, probably a second planet, but not new: the RAVEN survey already lists it.** RAVEN (Lafarga et al. 2026, the paper that validated TOI-7155 b) has it in its table of detections as candidate 2 of this star: P = 9.13021 d, 951 ppm, T0 within 0.5 h of mine. RAVEN did not vet or validate it (it is in neither of those tables), and it is not an ExoFOP TOI or CTOI. So this is an independent recovery plus some extra evidence, not a discovery.

What the extra checks add (`followup.json`, `events_check.json`, `ephemeris_refined.json`):

- **Out-of-sample confirmation.** The QLP light curves of sectors 58, 59, 73 and 85, which neither this search nor RAVEN (sectors 1-55) used, show it at the predicted times: 993 +- 134 ppm (7.4 sigma, 8 transits).
- Same depth in SAP flux (947 +- 96 ppm), in QLP for the searched sectors (827 +- 150 ppm), and for detrending windows of 0.5 to 3 d (894 to 941 ppm). 30-min sectors 765 +- 108 ppm, the 10-min sector 1117 +- 190 ppm (the 30-min cadence smears a 2-3 h transit).
- At 372 other periods the same box reaches at most 5.4 sigma; the signal is 9.1 sigma.
- **The automated warning 'period close to 1/3 of a sector' does not explain it.** A systematic tied to the spacecraft orbit would sit in one of the three epoch classes or next to the data gaps. The depth is 1153 +- 128, 825 +- 176 and 520 +- 170 ppm in the three classes (all positive; chi2 of 28 for 11 degrees of freedom over the single events, so the per-event errors are too small by about 1.6), and 601 +- 145 ppm within 2 d of a segment edge against 1077 +- 112 ppm away from the edges.
- The split test (fit on sectors 18-26, predict sector 52) did not pass as designed: nothing at the exact predicted time, the dip 2.8 h later. The four early sectors fix the period to about 0.001 d, which is 2.5 h after the 81 orbits to sector 52, so the test had no power here. With RAVEN's period sector 52 alone gives 1363 +- 267 ppm.
- On target as far as TESS can tell: difference image 5.3 sigma, 3 arcsec from the target (1 sigma 8 arcsec), centroid shift 2 +- 3 arcsec. The one star inside that circle, TIC 609689642 (3.4 arcsec, Tmag 18.3), would need 34 % eclipses. It cannot be excluded with TESS; the same is true for the validated planet b.
- TRICERATOPS: FPP 0.026, NFPP 0.0036. Both are lower bounds (no TRILEGAL background scenarios).

Ephemeris from the TESS-SPOC sectors 18-52 and the QLP sectors 58-85 together (20 full transits): P = 9.12999 +- 0.00013 d, T0 = BTJD 2917.182 +- 0.009, box depth 1060 +- 86 ppm in a 2.5 h window, about 2.4 R_Earth on this 0.67 R_Sun K dwarf: the same size as planet b (2.4 R_Earth, 3.895 d), period ratio 2.344.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `known_alias`: pass - period ratio to the known planet 2.3441: not a low-order alias
- `depth_snr`: warn - depth from 12 individual transits 883+-141 ppm (error includes transit-to-transit scatter, chi2_red=1.7): 6.3 sigma; TLS S/N 7.8
- `odd_even`: pass - odd 743+-201 ppm, even 979+-197 ppm (0.8 sigma)
- `secondary`: pass - phase 0.5: 111 ppm (+0.9 sigma); deepest other dip 287 ppm at phase +0.14 (2.2 sigma, expected max from noise ~2.9)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.033) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (2.50 rho_sun; fit with rho=5.00, b=0.26 within dchi2=0.0 of the best)
- `sectors`: pass - 5/5 sectors show a dip; chi2_red=1.18; max sector share 27%; S/N 8.2 -> 6.7 without the strongest sector
- `systematics`: warn - 8% of signal near dumps, 16% near gap edges (unweighted share of epochs near either: 17%); period is close to 1/3 x sector (27.4 d)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.027+-0.081, dy=+0.071+-0.084 mpx (0.9 sigma); implied source offset 2+-3 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: pass - no brightening 'signal' with SDE > 9 in the short-period regime of the inverted light curve
- `difference_image`: warn - difference images (5 sectors, 10 dump-free transits, 5.3 sigma): best source position 3 arcsec from target (1-sigma radius ~8 arcsec); target position dchi2=0.0 (off-target threshold 11.8); depth at target 986+-185 ppm (correlated-noise inflation x1.0); leave-one-sector-out scatter of the position 9 arcsec; on target within 3 sigma but 1 neighbour(s) bright enough to cause the signal cannot be excluded (nearest at 3 arcsec)
- `triceratops`: warn - FPP=0.0261+-0.0047, NFPP=0.00361 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/468350765/periodic_it1_short_P9.130d/`

