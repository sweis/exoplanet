# TESS residual planet search, full-frame targets, second batch: report

Search of 25 more single-TOI host stars with little 2-min data: 16 with two
sectors of 2-min data and at least three 200-s full-frame sectors (the rest
of the pool the first full-frame list was drawn from), and 9 with no 2-min
data at all. 2 to 25 sectors of TESS-SPOC full-frame-image (FFI) light curves
each (median 5, baselines 54 d to 5.1 years, Tmag 8.8 to 11.7). Known planet
masked, residuals searched for periodic signals and single dips. ExoFOP
tables of 2026-12-17, light curves downloaded 2026-12-21. Nothing was
submitted, uploaded or sent anywhere.

Earlier lists: [`REPORT.md`](REPORT.md) (25 heavily observed stars, 2-min
data) and [`REPORT_FFI.md`](REPORT_FFI.md) (first 25 full-frame stars).

## Bottom line

**Two new candidates: a Jupiter-size object on an 81.46-day orbit (found as
two single dips; period added on 2026-12-21, see the update below), and a
weak 7.7-day signal. One further signal is probably real but cannot be tied
to the target star. Everything else is noise, stellar variability or a
light-curve artefact.**

**Update 2026-12-21, TIC 269130683.** The period is no longer open. Light
curves cut from the full-frame images of sectors 74, 75 and 81 (no pipeline
light curve exists for 74-75) show a third full transit at the time
predicted by spacing/13 (BTJD 3357.406, 2699 +- 377 ppm, 7.2 sigma), the
egress of a fourth right after a data gap (BTJD 3520.33), and no transit at
the two other predicted times, which removes seven of the other eleven
periods. **P = 81.4637 +- 0.0005 d, T0 = BTJD 3357.3985 +- 0.0060**, about
1 R_Jup on a high-impact-parameter chord, period ratio 1.655 (near 5:3) to
the known 49.2 d candidate. With a period TRICERATOPS can be run: **FPP
0.50, NFPP 0.13** (lower bounds), most of it eclipsing-binary scenarios on
the target itself. So: a secure periodic signal that is either a giant
planet or a grazing or low-mass stellar companion; radial velocities would
decide. The per-event significance quoted below (13 sigma) used the point
scatter; against the red noise of each sector the three events are 8.3, 7.4
and 7.2 sigma. Details in the verdict under
[Signal by signal](#signal-by-signal); the text below this paragraph is
kept as written before the period was found, except where marked.

| signal | what it is | my call |
|---|---|---|
| **TIC 269130683** (TOI-7263 host), **two dips** at BTJD 1728.127 and 2787.140, 3490 ppm, 4.8 h | Two dips of the same shape 1059 d apart, in both the TESS-SPOC and the QLP light curves, on the target within about 10 arcsec, and not transits of the known 49.2 d candidate. If on the target: 10 R_Earth. Period = 1059.013 d / 13 = 81.46 d (update above). | **Credible candidate.** The detection is secure; the period is now known (81.4637 d, see the update above); what it is, is open (FPP 0.50). |
| **TIC 229155120** (TOI-7874 host), **P = 7.7349 d**, 550 +- 74 ppm, 12 transits | A periodic 3.7 h dip in all 5 sectors, inside the orbit of the 29.5 d candidate TOI-7874.01. If on the target: 3.1 R_Earth. | **Credible candidate, weak** (7.4 sigma). Weaker than both candidates of the first full-frame list. |
| TIC 395745531 (TOI-7844 host), P = 25.709 d, 839 +- 123 ppm, 4 transits | Seen in both reductions and, at 3.6 sigma, in a QLP sector the search never used. But TRICERATOPS gives a 29 % chance that it is an eclipsing binary on a neighbour, and the light curve produces dips this strong at other periods. | Not a candidate as it stands. Needs the neighbours resolved. |
| TIC 410449566 (TOI-7546 host), P = 5.737 d, 2186 ppm | Passed the automated tests with warnings. 11 h "transits" of very unequal depth, and an equally strong brightening signal at the same period. | Not credible: stellar variability. |

Why the two candidates are believed (details in
[Signal by signal](#signal-by-signal)):

- **Two reductions of the same images.** Both are in the MIT QLP light
  curves (different aperture, background, detrending) and in SAP flux.
- **On target as far as TESS can tell.** Difference images put both sources
  within about 10 arcsec of the target; no star within 22 arcsec is bright
  enough to cause either.
- **Duo-transit:** the two dips have one shape, each is far from data gaps
  and momentum dumps, no other star dims at those times, and the known
  candidate's ephemeris does not predict them.
- **7.7 d signal:** a fit to sectors 2-30 predicts the sector 69 transits
  three years later (4.1 sigma, deepest phase at the predicted time), and the
  one transit in QLP sector 96, never used in the search, has the right sign
  and size (2.2 sigma).
- **Not already listed** in the ExoFOP TOI or CTOI tables (2026-12-17 and
  2026-12-21), SPOC's threshold-crossing events (MAST has no Data
  Validation products for these stars, neither from the 2-min search nor
  from the TESS-SPOC full-frame search of sectors 56-69), the RAVEN
  catalogue (Lafarga et al. 2026), or a web search.

What limits them:

1. **Duo-transit: no period, so no false-positive probability and no
   ephemeris to follow up.** The 4.8 h duration is short for this star at
   every allowed period, which means a high impact parameter, a smaller star
   than catalogued, or a grazing eclipsing binary. A grazing binary is a
   common outcome for signals like this.
2. **7.7 d signal: 7.4 sigma from 12 transits in 5 sectors.** TRICERATOPS:
   FPP 0.029, NFPP 0.006. Both are lower bounds (the TRILEGAL service for
   background-star scenarios was unreachable), and the NFPP is above the
   0.001 level the tool uses for "likely planet".
3. **TESS is the only data.** Nothing here can separate the target from a
   star closer than about 10 arcsec.

Cheapest next data: for TIC 269130683 the sectors 74-75 named here before
have now been used (update above); what is left is spectroscopy. For
TIC 229155120, the TESS-SPOC light curve of sector 96 once it exists.

## Submitting a CTOI: what ExoFOP requires

Read on 2026-12-21 from ExoFOP's help page, its "Guidelines for Submitting
Published Planet Candidates" and the bulk-upload template. The dedicated
CTOI help page returned no content, and the upload-request form is behind a
login, so its fields were not seen.

- **Only published candidates are accepted.** "ExoFOP will only allow upload
  of Community Candidates accepted and published in the refereed literature.
  The URL link to the paper must be provided." The only stated exception is
  a Research Note of the AAS, and only if the detection and vetting method
  was itself published in a peer-reviewed journal and is cited. The page
  adds that RNAAS no longer takes notes that only apply standard open tools
  to open data. **None of the candidates in these three reports can be
  uploaded as they stand.**
- An ExoFOP account is needed, and then a separate "Published Candidate
  Upload Request" has to be approved. TFOP membership is not required.
- Before uploading: cross-check against existing TOIs, CTOIs and confirmed
  planets (duplicates are removed; repeated duplicates can suspend the
  account), and upload supporting material (for example the light curve with
  the fitted transit) to the host star's page under the same tag.
- A candidate needs at least two of period, epoch and depth; the TOI working
  group considers a CTOI only with all four of period, epoch, depth and
  duration. A duo-transit without a period does not qualify for that;
  TIC 269130683 now has all four.
- Upload is a web form on the target page ("Add new" next to Planet
  Parameters) or a pipe-delimited file `params_planet_YYYYMMDD_nnn.txt` with
  46 columns: target `TIC<id>.01`, flag `newctoi`, disposition `PC`, period
  (d), epoch (BJD), depth (ppm), duration (h), optional fit parameters, a
  tag `YYYYMMDD_username_description_nnnnn`, proprietary period 0, the paper
  URL and a note of at most 120 characters. The bulk upload has a verify
  option.
- New CTOIs are public at once; the initial parameters cannot be edited
  afterwards, only added to. ExoFOP staff review uploads and can remove
  them. The pages describe no route for an unpublished candidate other than
  asking ExoFOP staff before uploading.

## What was searched

Targets (`targets_ffi2.csv`, built by `scripts/01b_build_targets_ffi.py
--exclude targets_ffi.csv targets.csv --min-200s 0 -o targets_ffi2.csv`).
As counted when the lists were built, only 41 stars pass the cuts of the
first full-frame list (single TOI, Tmag < 12, at most 2 sectors of 2-min
data, at least three 200-s FFI sectors); 25 were searched before, the other
16 are the first 16 stars here (see Limitations for a miscount that affects
seven of them).
The last 9 drop the 200-s requirement (at least 3 FFI sectors of any
cadence) and rank first the stars with no 2-min data and the most FFI
sectors: two have 25 sectors, one 15, one 10.

## Pipeline and validation

Unchanged from the first full-frame list: see
[`REPORT_FFI.md`](REPORT_FFI.md) and
[`results/validation/VALIDATION_FFI.md`](results/validation/VALIDATION_FFI.md).
New in this batch:

- `scripts/10_cutout_lc.py`, `scripts/11_duo_period.py` and
  `scripts/11b_vet_manual_period.py` (added 2026-12-21): light curves from
  full-frame cutouts for sectors without a pipeline light curve, the test of
  every open period of a duo-transit against them, the joint fit and
  ephemeris once a period is found, and the standard vetting tests on that
  period.
- `scripts/08_followup_duo.py` for two-event candidates: joint and separate
  transit fits, the QLP light curves, the list of periods the data still
  allow, and the fit of a circular orbit with the catalogue stellar density
  for each of them.
- `scripts/07_followup_ffi.py --qlp-extra`: tests a periodic signal in QLP
  sectors that have no TESS-SPOC light curve, i.e. in data the search never
  saw.
- `scripts/04c_retry_fpp.py`: repeats only the TRICERATOPS step when MAST's
  cutout service drops a request, with fewer sectors if needed.

## Limitations

- TRICERATOPS FPPs are lower bounds (no TRILEGAL background scenarios). For
  TIC 229155120 only the apertures of sectors 2 and 3 could be used. For
  TIC 410449566 (5.737 d) the tool could not be run at all; that signal is
  rejected on other grounds.
- Fourteen of the 25 stars have 5 sectors or fewer, where anything beyond
  about 30 d has too few transits to pass. One (TIC 458331312) has two
  sectors, 54 d in total.
- **Sector counts in the target lists were off by one for some stars.**
  MAST lists TESS-SPOC multi-sector Data Validation products (sectors
  56-69) next to the light curves, and the target builder counted each as a
  200-s sector. Seven of the first 16 stars here (and three stars of the
  first full-frame list) therefore have two real 200-s sectors, not the
  three the selection asked for. Nothing was searched wrongly: the search
  used the real light curves, and the per-target table above shows the
  real counts. The builder is fixed; `targets_ffi.csv` and
  `targets_ffi2.csv` are kept as searched, so their `n_sectors` and
  `n_ffi_200s` columns are one too high for those stars. With the fix only
  31 stars, not 41, pass the original cuts.
- For TIC 5972036 (TOI-6976.01) and TIC 122629761 (TOI-6062.01) the search
  could not confirm the catalogue ephemeris in these light curves (best
  nearby fits are 7 h and 140 h off), so the catalogue values were used for
  the mask. If those are wrong, parts of the known signal stay in the
  residuals. All six vetted residual signals on these two stars fail the tests.
- The allowed periods of the duo-transit rest partly on the QLP light curves
  of sectors 81-82, flattened with the same 1.5 d filter. A real 4.8 h
  transit would survive that filter, but those two sectors were not checked
  in a second reduction.
- MAST labels one short TESS-SPOC data set from 2026 (BTJD 4056 to 4063, 7 d)
  as "s1751". It is real data and is treated as a sector; this is why sector
  1751 appears in some tables, here and in `REPORT_FFI.md`.
- The literature check is limited to ExoFOP (TOI, CTOI), SPOC TCEs, the
  NASA Exoplanet Archive, the RAVEN catalogue and a web search that returned
  nothing for these stars.

## Outcome counts

64 signals on 20 targets (61 periodic TLS peaks with SDE > 9, 3 single dips with S/N >= 7).

| kind | outcome | signals |
|---|---|---|
| periodic | below candidate threshold | 36 |
| periodic | false positive / not credible | 23 |
| periodic | survives automated vetting with warnings | 2 |
| single | false positive / not credible | 1 |
| single | survives automated vetting | 2 |

Tests that failed or warned, counted over all vetted signals (a signal can appear under several): systematics 18, depth_snr 15, sectors 6, shape 4, secondary 3, triceratops 3, centroid_moments 2, sap 1, sector_noise 1, crossmatch 1.

## Search summary per target

| TIC | known | P_known (d) | sectors | span (d) | search-cadence scatter (ppm) | TLS peaks SDE>9 | above threshold | single dips S/N>=7 | brightenings S/N>=7 |
|---|---|---|---|---|---|---|---|---|---|
| 400972123 | TOI-4550.01 | 1.8869 | 6 (2/2/2) | 1524 | 438 | 0 | 0 | 0 | 0 |
| 269341832 | TOI-6098.01 | 2.7297 | 6 (2/2/2) | 1522 | 247 | 3 | 0 | 0 | 0 |
| 294497466 | TOI-6259.01 | 3.2376 | 6 (2/2/2) | 1497 | 535 | 2 | 0 | 0 | 0 |
| 302201081 | TOI-6199.01 | 3.8312 | 6 (1/2/3) | 1846 | 1065 | 5 | 3 | 0 | 1 |
| 95079513 | TOI-5504.01 | 13.2433 | 6 (0/3/3) | 1563 | 724 | 2 | 1 | 0 | 0 |
| 397522142 | TOI-4973.01 | 7.9485 | 5 (1/2/2) | 1523 | 858 | 5 | 3 | 0 | 0 |
| 454248975 | TOI-3023.01 | 3.9015 | 5 (2/1/2) | 1524 | 999 | 1 | 0 | 0 | 0 |
| 5972036 | TOI-6976.01 | 1.7346 | 5 (1/2/2) | 1496 | 486 | 1 | 1 | 0 | 0 |
| 56655478 | TOI-5066.01 | 1.3454 | 5 (0/2/3) | 1588 | 537 | 0 | 0 | 0 | 0 |
| 268143410 | TOI-5536.01 | 3.1481 | 5 (0/2/3) | 1588 | 655 | 0 | 0 | 0 | 0 |
| 87873211 | TOI-5077.01 | 5.8880 | 5 (0/2/3) | 1562 | 375 | 1 | 0 | 0 | 0 |
| 58723861 | TOI-5120.01 | 24.9162 | 5 (0/2/3) | 1562 | 533 | 0 | 0 | 0 | 0 |
| 122629761 | TOI-6062.01 | 8.2125 | 4 (1/0/3) | 1847 | 613 | 9 | 5 | 0 | 0 |
| 144006874 | TOI-6058.01 | 2.3674 | 4 (1/0/3) | 1847 | 451 | 8 | 5 | 0 | 0 |
| 26693519 | TOI-5114.01 | 6.1537 | 3 (0/0/3) | 827 | 489 | 0 | 0 | 0 | 0 |
| 458331312 | TOI-4882.01 | 4.4342 | 2 (0/0/2) | 54 | 3270 | 0 | 0 | 1 | 0 |
| 279475441 | TOI-7871.01 | 2.6812 | 25 (13/11/1) | 1689 | 962 | 1 | 1 | 0 | 0 |
| 177037840 | TOI-7900.01 | 11.2431 | 25 (12/13/0) | 1064 | 973 | 1 | 0 | 0 | 0 |
| 410449566 | TOI-7546.01 | 9.6413 | 15 (7/8/0) | 1035 | 1237 | 6 | 3 | 0 | 0 |
| 264193444 | TOI-7430.01 | 21.4933 | 10 (6/2/2) | 1685 | 1029 | 5 | 0 | 0 | 0 |
| 395745531 | TOI-7844.01 | 20.2549 | 6 (2/2/2) | 1525 | 706 | 5 | 2 | 0 | 1 |
| 346792281 | TOI-7927.01 | 1.7154 | 6 (2/2/2) | 1523 | 505 | 1 | 0 | 0 | 0 |
| 229155120 | TOI-7874.01 | 29.5385 | 5 (2/2/1) | 1852 | 842 | 2 | 1 | 0 | 0 |
| 443607377 | TOI-6954.01 | 4.0207 | 5 (1/3/1) | 1741 | 1013 | 2 | 0 | 0 | 0 |
| 269130683 | TOI-7263.01 | 49.2166 | 5 (2/3/0) | 1141 | 795 | 1 | 0 | 2 | 0 |

Sectors: total (30-min / 10-min / 200-s full-frame sectors).

## Periodic signals above threshold: vetting table

`pass` / `warn` / **FAIL** per test; `-` = not applicable or not run (pixel files and TRICERATOPS are only used for signals that fail none of the light-curve tests).

| TIC | signal | P (d) | depth (ppm) | Rp (Re) | N tr | SDE | S/N | known alias | depth snr | odd even | secondary | shape | sectors | systematics | centroid moments | crossmatch | inverted control | difference image | triceratops | FPP | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5972036 | [periodic_it1_short_P1.522d](results/5972036/periodic_it1_short_P1.522d/) | 1.5216 | 186+-36 | 2.2 | 61 | 9.2 | 12.2 | pass | warn | pass | - | **FAIL** | warn | pass | pass | pass | - | - | - | - | false positive / not credible |
| 95079513 | [periodic_it1_long_P32.439d](results/95079513/periodic_it1_long_P32.439d/) | 32.4384 | 452+-72 | 2.8 | 5 | 21.9 | 7.6 | pass | warn | - | pass | pass | pass | **FAIL** | - | pass | - | - | - | - | false positive / not credible |
| 122629761 | [periodic_it3_short_P4.807d](results/122629761/periodic_it3_short_P4.807d/) | 4.8073 | 650+-234 | 2.8 | 10 | 9.0 | 10.9 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 122629761 | [periodic_it2_short_P6.387d](results/122629761/periodic_it2_short_P6.387d/) | 6.3859 | 2061+-935 | 5.0 | 6 | 9.6 | 22.9 | pass | **FAIL** | - | pass | warn | **FAIL** | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 122629761 | [periodic_it4_short_P7.458d](results/122629761/periodic_it4_short_P7.458d/) | 7.4575 | 720+-373 | 2.9 | 6 | 9.1 | 8.8 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 122629761 | [periodic_it4_long_P11.459d](results/122629761/periodic_it4_long_P11.459d/) | 11.4617 | 1118+-496 | 3.7 | 5 | 9.3 | 9.6 | pass | **FAIL** | pass | **FAIL** | warn | **FAIL** | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 122629761 | [periodic_it1_long_P18.310d](results/122629761/periodic_it1_long_P18.310d/) | 18.3148 | 5392+-2896 | 8.0 | 3 | 10.2 | 23.5 | pass | **FAIL** | - | **FAIL** | warn | **FAIL** | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 144006874 | [periodic_it4_short_P7.317d](results/144006874/periodic_it4_short_P7.317d/) | 7.3158 | 489+-207 | 1.7 | 5 | 9.1 | 11.4 | pass | **FAIL** | - | pass | warn | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 144006874 | [periodic_it6_short_P7.679d](results/144006874/periodic_it6_short_P7.679d/) | 7.6793 | 455+-152 | 1.7 | 5 | 11.9 | 8.0 | pass | **FAIL** | pass | pass | warn | **FAIL** | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 144006874 | [periodic_it5_long_P10.546d](results/144006874/periodic_it5_long_P10.546d/) | 10.5459 | 605+-305 | 1.9 | 3 | 13.0 | 11.4 | pass | **FAIL** | - | pass | warn | pass | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 144006874 | [periodic_it6_long_P12.553d](results/144006874/periodic_it6_long_P12.553d/) | 12.5533 | 674+-245 | 2.0 | 5 | 9.8 | 7.6 | pass | **FAIL** | pass | pass | warn | pass | **FAIL** | **FAIL** | pass | - | - | - | - | false positive / not credible |
| 144006874 | [periodic_it2_long_P23.029d](results/144006874/periodic_it2_long_P23.029d/) | 23.0345 | 1040+-57 | 2.5 | 1 | 12.3 | 15.1 | pass | pass | - | pass | warn | warn | **FAIL** | **FAIL** | pass | - | - | - | - | false positive / not credible |
| 229155120 | [periodic_it1_short_P7.735d](results/229155120/periodic_it1_short_P7.735d/) | 7.7349 | 550+-74 | 3.1 | 12 | 19.3 | 7.9 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | warn | 0.029 | survives automated vetting with warnings |
| 279475441 | [periodic_it1_short_P3.290d](results/279475441/periodic_it1_short_P3.290d/) | 3.2899 | 217+-29 | 3.6 | 151 | 19.1 | 9.4 | pass | pass | pass | - | **FAIL** | warn | pass | pass | pass | - | - | - | - | false positive / not credible |
| 302201081 | [periodic_it4_short_P10.543d](results/302201081/periodic_it4_short_P10.543d/) | 10.5434 | 803+-609 | 2.8 | 7 | 10.3 | 7.7 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 302201081 | [periodic_it2_short_P12.366d](results/302201081/periodic_it2_short_P12.366d/) | 12.3662 | 629+-324 | 2.5 | 10 | 9.4 | 8.0 | pass | **FAIL** | pass | pass | **FAIL** | warn | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 302201081 | [periodic_it1_long_P13.927d](results/302201081/periodic_it1_long_P13.927d/) | 13.9275 | 1710+-297 | 4.1 | 4 | 19.0 | 13.2 | pass | warn | - | pass | warn | pass | **FAIL** | pass | pass | - | - | - | - | false positive / not credible |
| 395745531 | [periodic_it1_short_P0.682d](results/395745531/periodic_it1_short_P0.682d/) | 0.6825 | 314+-19 | 1.7 | 190 | 23.5 | 15.2 | pass | pass | pass | - | warn | warn | pass | pass | **FAIL** | - | - | - | - | false positive / not credible |
| 395745531 | [periodic_it2_long_P25.709d](results/395745531/periodic_it2_long_P25.709d/) | 25.7094 | 839+-123 | 2.7 | 4 | 11.7 | 7.1 | pass | warn | - | pass | pass | pass | pass | pass | pass | pass | warn | **FAIL** | 0.310 | false positive / not credible |
| 397522142 | [periodic_it5_short_P7.431d](results/397522142/periodic_it5_short_P7.431d/) | 7.4301 | 1061+-276 | 3.3 | 10 | 9.1 | 9.2 | pass | **FAIL** | pass | pass | warn | warn | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 397522142 | [periodic_it4_long_P15.247d](results/397522142/periodic_it4_long_P15.247d/) | 15.2471 | 2051+-607 | 4.6 | 3 | 11.9 | 12.5 | pass | **FAIL** | - | pass | warn | **FAIL** | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 397522142 | [periodic_it3_long_P24.540d](results/397522142/periodic_it3_long_P24.540d/) | 24.5397 | 2139+-1069 | 4.7 | 4 | 13.4 | 15.6 | pass | **FAIL** | - | **FAIL** | warn | warn | **FAIL** | pass | warn | - | - | - | - | false positive / not credible |
| 410449566 | [periodic_it2_short_P2.868d](results/410449566/periodic_it2_short_P2.868d/) | 2.8679 | 953+-197 | 3.0 | 48 | 12.9 | 13.2 | pass | **FAIL** | - | - | warn | warn | pass | pass | pass | - | - | - | - | false positive / not credible |
| 410449566 | [periodic_it1_short_P5.736d](results/410449566/periodic_it1_short_P5.736d/) | 5.7367 | 2186+-258 | 4.5 | 49 | 16.0 | 34.3 | pass | pass | pass | pass | warn | warn | pass | pass | pass | pass | pass | error | - | survives automated vetting with warnings |
| 410449566 | [periodic_it2_long_P60.236d](results/410449566/periodic_it2_long_P60.236d/) | 60.2155 | 6192+-706 | 7.6 | 3 | 12.5 | 12.3 | pass | pass | - | pass | warn | pass | pass | pass | pass | pass | - | **FAIL** | 1.000 | false positive / not credible |

## Single dips (S/N >= 7): vetting table

| TIC | event | sector | t_mid (BTJD) | dur (h) | depth (ppm) | S/N | periodic overlap | known alias | systematics | coverage | sap | background | centroid moments | common mode | sector noise | duration | difference image | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 269130683 | [single_s015_t1728.14](results/269130683/single_s015_t1728.14/) | 15 | 1728.138 | 3.0 | 3349 | - | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | survives automated vetting |
| 269130683 | [single_s054_t2787.16](results/269130683/single_s054_t2787.16/) | 54 | 2787.159 | 3.0 | 3261 | - | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | survives automated vetting |
| 458331312 | [single_s064_t3067.43](results/458331312/single_s064_t3067.43/) | 64 | 3067.425 | 1.0 | 7975 | - | pass | pass | **FAIL** | pass | **FAIL** | pass | pass | pass | **FAIL** | pass | - | false positive / not credible |

## Signals listed but not vetted

| TIC | signal | P (d) | depth (ppm) | SDE | S/N | transits | why |
|---|---|---|---|---|---|---|---|
| 269341832 | periodic_it1_short_P2.526d | 2.5257 | 153 | 10.4 | 5.6 | 37 | below candidate threshold: SDE>9 but S/N=5.6, 37 transits with data |
| 269341832 | periodic_it2_short_P5.087d | 5.0873 | 139 | 9.2 | 4.6 | 23 | below candidate threshold: SDE>9 but S/N=4.6, 23 transits with data |
| 269341832 | periodic_it3_short_P3.242d | 3.2419 | 140 | 9.2 | 4.9 | 32 | below candidate threshold: SDE>9 but S/N=4.9, 32 transits with data |
| 294497466 | periodic_it1_short_P1.242d | 1.2419 | 122 | 9.1 | 6.1 | 88 | below candidate threshold: SDE>9 but S/N=6.1, 88 transits with data |
| 294497466 | periodic_it2_short_P2.238d | 2.2378 | 287 | 9.0 | 5.9 | 30 | below candidate threshold: SDE>9 but S/N=5.9, 30 transits with data |
| 302201081 | periodic_it2_long_P57.238d | 57.2380 | 1543 | 12.1 | 11.5 | 2 | below candidate threshold: SDE>9 but S/N=11.5, 2 transits with data |
| 302201081 | periodic_it3_short_P12.222d | 12.2217 | 671 | 9.7 | 6.7 | 5 | below candidate threshold: SDE>9 but S/N=6.7, 5 transits with data |
| 95079513 | periodic_it2_short_P5.281d | 5.2814 | 507 | 9.2 | 6.3 | 18 | below candidate threshold: SDE>9 but S/N=6.3, 18 transits with data |
| 397522142 | periodic_it1_long_P37.375d | 37.3748 | 1490 | 12.1 | 25.1 | 2 | below candidate threshold: SDE>9 but S/N=25.1, 2 transits with data |
| 397522142 | periodic_it2_long_P32.257d | 32.2570 | 900 | 10.3 | 16.0 | 2 | below candidate threshold: SDE>9 but S/N=16.0, 2 transits with data |
| 454248975 | periodic_it1_short_P11.702d | 11.7015 | 527 | 9.0 | 5.3 | 9 | below candidate threshold: SDE>9 but S/N=5.3, 9 transits with data |
| 87873211 | periodic_it1_short_P2.174d | 2.1744 | 198 | 12.3 | 6.0 | 35 | below candidate threshold: SDE>9 but S/N=6.0, 35 transits with data |
| 122629761 | periodic_it2_long_P14.902d | 14.9023 | 734 | 11.2 | 17.2 | 2 | below candidate threshold: SDE>9 but S/N=17.2, 2 transits with data |
| 122629761 | periodic_it3_long_P11.217d | 11.2170 | 776 | 11.8 | 11.4 | 2 | below candidate threshold: SDE>9 but S/N=11.4, 2 transits with data |
| 122629761 | periodic_it5_long_P12.208d | 12.2080 | 326 | 11.3 | 3.5 | 4 | below candidate threshold: SDE>9 but S/N=3.5, 4 transits with data |
| 122629761 | periodic_it5_short_P3.939d | 3.9391 | 323 | 10.6 | 4.4 | 4 | below candidate threshold: SDE>9 but S/N=4.4, 4 transits with data |
| 144006874 | periodic_it1_long_P55.746d | 55.7462 | 1436 | 14.7 | 19.5 | 2 | below candidate threshold: SDE>9 but S/N=19.5, 2 transits with data |
| 144006874 | periodic_it3_long_P66.346d | 66.3457 | 749 | 10.8 | 11.2 | 2 | below candidate threshold: SDE>9 but S/N=11.2, 2 transits with data |
| 144006874 | periodic_it4_long_P17.518d | 17.5180 | 575 | 11.8 | 12.7 | 2 | below candidate threshold: SDE>9 but S/N=12.7, 2 transits with data |
| 177037840 | periodic_it1_long_P62.763d | 62.7632 | 642 | 12.0 | 5.5 | 7 | below candidate threshold: SDE>9 but S/N=5.5, 7 transits with data |
| 410449566 | periodic_it3_long_P50.808d | 50.8084 | 2731 | 9.9 | 13.9 | 1 | below candidate threshold: SDE>9 but S/N=13.9, 1 transits with data |
| 410449566 | periodic_it4_long_P105.312d | 105.3124 | 992 | 10.6 | 6.7 | 3 | below candidate threshold: SDE>9 but S/N=6.7, 3 transits with data |
| 410449566 | periodic_it4_short_P31.426d | 31.4259 | 902 | 10.3 | 6.2 | 2 | below candidate threshold: SDE>9 but S/N=6.2, 2 transits with data |
| 264193444 | periodic_it1_long_P99.405d | 99.4050 | 1272 | 13.4 | 9.1 | 2 | below candidate threshold: SDE>9 but S/N=9.1, 2 transits with data |
| 264193444 | periodic_it2_long_P112.569d | 112.5690 | 821 | 9.4 | 4.6 | 2 | below candidate threshold: SDE>9 but S/N=4.6, 2 transits with data |
| 264193444 | periodic_it2_short_P12.922d | 12.9217 | 522 | 9.0 | 5.9 | 7 | below candidate threshold: SDE>9 but S/N=5.9, 7 transits with data |
| 264193444 | periodic_it3_short_P0.800d | 0.8003 | 343 | 10.2 | 5.5 | 95 | below candidate threshold: SDE>9 but S/N=5.5, 95 transits with data |
| 264193444 | periodic_it3_long_P27.857d | 27.8567 | 589 | 9.2 | 5.2 | 7 | below candidate threshold: SDE>9 but S/N=5.2, 7 transits with data |
| 395745531 | periodic_it2_short_P10.092d | 10.0920 | 416 | 14.4 | 5.4 | 9 | below candidate threshold: SDE>9 but S/N=5.4, 9 transits with data |
| 395745531 | periodic_it3_short_P0.684d | 0.6844 | 192 | 14.5 | 3.9 | 49 | below candidate threshold: SDE>9 but S/N=3.9, 49 transits with data |
| 395745531 | periodic_it3_long_P23.734d | 23.7345 | 685 | 10.0 | 1.8 | 7 | below candidate threshold: SDE>9 but S/N=1.8, 7 transits with data |
| 346792281 | periodic_it1_short_P7.062d | 7.0622 | 381 | 9.7 | 4.7 | 20 | below candidate threshold: SDE>9 but S/N=4.7, 20 transits with data |
| 229155120 | periodic_it2_long_P17.570d | 17.5705 | 740 | 9.3 | 3.5 | 6 | below candidate threshold: SDE>9 but S/N=3.5, 6 transits with data |
| 443607377 | periodic_it1_long_P24.781d | 24.7810 | 1553 | 9.5 | 5.9 | 4 | below candidate threshold: SDE>9 but S/N=5.9, 4 transits with data |
| 443607377 | periodic_it1_short_P9.942d | 9.9417 | 983 | 9.3 | 6.2 | 9 | below candidate threshold: SDE>9 but S/N=6.2, 9 transits with data |
| 269130683 | periodic_it1_long_P50.429d | 50.4291 | 3116 | 17.0 | 19.8 | 2 | below candidate threshold: SDE>9 but S/N=19.8, 2 transits with data |

## Signal by signal

### TIC 5972036 - periodic_it1_short_P1.522d

P = 1.52161 d, T0 = 1545.9633 BTJD, duration 4.4 h, depth 186 +- 36 ppm, 61 transits, SDE 9.2, TLS S/N 12.2; host of TOI-6976.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.8772: not a low-order alias
- `depth_snr`: warn - depth from 61 individual transits 186+-36 ppm (error includes transit-to-transit scatter, chi2_red=6.3): 5.1 sigma; TLS S/N 12.2
- `odd_even`: pass - odd 158+-53 ppm, even 216+-50 ppm (0.8 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.10) preferred by dchi2=16.6; no fit with stellar density within x2 of TIC (0.44 rho_sun) is acceptable (dchi2=38.6; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=17.0)
- `systematics`: pass - 4% of signal near dumps, 18% near gap edges (unweighted share of epochs near either: 20%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.068+-0.028, dy=+0.003+-0.036 mpx (2.4 sigma); implied source offset 8+-5 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed shape
- `triceratops`: - - not run: failed shape

Plots and parameters: `results/5972036/periodic_it1_short_P1.522d/`

### TIC 95079513 - periodic_it1_long_P32.439d

P = 32.43841 d, T0 = 2504.0127 BTJD, duration 10.5 h, depth 452 +- 72 ppm, 5 transits, SDE 21.9, TLS S/N 7.6; host of TOI-5504.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 2.4494: not a low-order alias
- `depth_snr`: warn - depth from 5 individual transits 452+-72 ppm (error includes transit-to-transit scatter, chi2_red=2.2): 6.2 sigma; TLS S/N 7.6
- `odd_even`: - - too few transits for odd/even (1 odd, 4 even)
- `secondary`: pass - phase 0.5: 26 ppm (+0.3 sigma); deepest other dip 243 ppm at phase -0.25 (2.8 sigma, expected max from noise ~2.9)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.027) is as good as any (dchi2=0.0); duration consistent with the TIC stellar density (0.66 rho_sun; fit with rho=0.93, b=0.00 within dchi2=0.0 of the best)
- `sectors`: pass - 5/5 sectors show a dip; chi2_red=2.24; max sector share 28%; S/N 9.3 -> 7.4 without the strongest sector
- `systematics`: **FAIL** - 67% of the signal comes from transits next to momentum dumps (17%) or gap edges (50%)
- `centroid_moments`: - - in-transit centroid shift dx=+0.343+-0.453, dy=+0.122+-1.013 mpx (0.8 sigma); implied source offset 17+-52 arcsec -- consistent with no shift but not constraining (cannot exclude a source 2 px away)
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed systematics
- `triceratops`: - - not run: failed systematics

Plots and parameters: `results/95079513/periodic_it1_long_P32.439d/`

### TIC 122629761 - periodic_it3_short_P4.807d

P = 4.80732 d, T0 = 1819.2028 BTJD, duration 6.3 h, depth 650 +- 234 ppm, 10 transits, SDE 9.0, TLS S/N 10.9; host of TOI-6062.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.5854: not a low-order alias
- `depth_snr`: **FAIL** - depth from 10 individual transits 650+-234 ppm (error includes transit-to-transit scatter, chi2_red=41.8): 2.8 sigma; TLS S/N 10.9 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 621+-165 ppm, even 668+-352 ppm (0.1 sigma)
- `secondary`: pass - phase 0.5: -151 ppm (-0.4 sigma); deepest other dip 1718 ppm at phase +0.36 (4.2 sigma, expected max from noise ~2.2)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.042) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.08 rho_sun) is acceptable (dchi2=1701.7; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=115.6)
- `systematics`: **FAIL** - 72% of the signal comes from transits next to momentum dumps (0%) or gap edges (72%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.339+-0.258, dy=-1.505+-0.709 mpx (2.5 sigma); implied source offset 50+-24 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX ZTF J050848.41+362423.3 P=0.4955742 at 99.6 arcsec, Gaia-DR3-EB 185715279235013632 P=0.4955820375914958 at 99.6 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/122629761/periodic_it3_short_P4.807d/`

### TIC 122629761 - periodic_it2_short_P6.387d

P = 6.38585 d, T0 = 1820.3351 BTJD, duration 12.5 h, depth 2061 +- 935 ppm, 6 transits, SDE 9.6, TLS S/N 22.9; host of TOI-6062.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.7776: not a low-order alias
- `depth_snr`: **FAIL** - depth from 6 individual transits 2061+-935 ppm (error includes transit-to-transit scatter, chi2_red=414.9): 2.2 sigma; TLS S/N 22.9 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 5 even)
- `secondary`: pass - phase 0.5: -2 ppm (-0.0 sigma); deepest other dip 1097 ppm at phase +0.25 (2.8 sigma, expected max from noise ~2.1)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.057) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.08 rho_sun) is acceptable (dchi2=5842.0; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 59 carries 51% of the signal; per-sector depths inconsistent (chi2_red=507.5)
- `systematics`: **FAIL** - 89% of the signal comes from transits next to momentum dumps (0%) or gap edges (89%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.043+-0.188, dy=+0.638+-0.405 mpx (1.6 sigma); implied source offset 7+-5 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX ZTF J050848.41+362423.3 P=0.4955742 at 99.6 arcsec, Gaia-DR3-EB 185715279235013632 P=0.4955820375914958 at 99.6 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, sectors, systematics

Plots and parameters: `results/122629761/periodic_it2_short_P6.387d/`

### TIC 122629761 - periodic_it4_short_P7.458d

P = 7.45752 d, T0 = 1817.7112 BTJD, duration 13.0 h, depth 720 +- 373 ppm, 6 transits, SDE 9.1, TLS S/N 8.8; host of TOI-6062.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.9081: not a low-order alias
- `depth_snr`: **FAIL** - depth from 6 individual transits 720+-373 ppm (error includes transit-to-transit scatter, chi2_red=89.6): 1.9 sigma; TLS S/N 8.8 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 1118+-583 ppm, even 355+-463 ppm (1.0 sigma)
- `secondary`: pass - phase 0.5: 244 ppm (+0.6 sigma); deepest other dip 1332 ppm at phase +0.39 (3.3 sigma, expected max from noise ~2.0)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.036) is as good as any (dchi2=7.6); no fit with stellar density within x2 of TIC (1.08 rho_sun) is acceptable (dchi2=320.0; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=109.5)
- `systematics`: **FAIL** - 52% of the signal comes from transits next to momentum dumps (0%) or gap edges (52%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.649+-0.269, dy=+0.607+-0.486 mpx (2.7 sigma); implied source offset 26+-16 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX ZTF J050848.41+362423.3 P=0.4955742 at 99.6 arcsec, Gaia-DR3-EB 185715279235013632 P=0.4955820375914958 at 99.6 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/122629761/periodic_it4_short_P7.458d/`

### TIC 122629761 - periodic_it4_long_P11.459d

P = 11.46168 d, T0 = 1825.1658 BTJD, duration 14.1 h, depth 1118 +- 496 ppm, 5 transits, SDE 9.3, TLS S/N 9.6; host of TOI-6062.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.3956: not a low-order alias
- `depth_snr`: **FAIL** - depth from 5 individual transits 1118+-496 ppm (error includes transit-to-transit scatter, chi2_red=132.5): 2.3 sigma; TLS S/N 9.6 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 1032+-634 ppm, even 1335+-1170 ppm (0.2 sigma)
- `secondary`: **FAIL** - phase 0.5: -203 ppm (-0.4 sigma); deepest other dip 3211 ppm at phase +0.37 (5.8 sigma, expected max from noise ~2.3)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.044) is as good as any (dchi2=14.7); no fit with stellar density within x2 of TIC (1.08 rho_sun) is acceptable (dchi2=660.6; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 86 carries 51% of the signal
- `systematics`: **FAIL** - 58% of the signal comes from transits next to momentum dumps (0%) or gap edges (58%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.079+-0.222, dy=+0.419+-0.269 mpx (1.6 sigma); implied source offset 8+-7 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX ZTF J050848.41+362423.3 P=0.4955742 at 99.6 arcsec, Gaia-DR3-EB 185715279235013632 P=0.4955820375914958 at 99.6 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, secondary, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, secondary, sectors, systematics

Plots and parameters: `results/122629761/periodic_it4_long_P11.459d/`

### TIC 122629761 - periodic_it1_long_P18.310d

P = 18.31484 d, T0 = 1830.8275 BTJD, duration 16.8 h, depth 5392 +- 2896 ppm, 3 transits, SDE 10.2, TLS S/N 23.5; host of TOI-6062.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 2.2301: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 5392+-2896 ppm (error includes transit-to-transit scatter, chi2_red=1163.4): 1.9 sigma; TLS S/N 23.5 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 2 even)
- `secondary`: **FAIL** - phase 0.5: -78 ppm (-0.2 sigma); deepest other dip 3199 ppm at phase -0.31 (10.0 sigma, expected max from noise ~2.4)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.58, Rp/Rs=0.083) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.08 rho_sun) is acceptable (dchi2=8712.1; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 73 carries 71% of the signal; S/N drops from 63.5 to 23.1 without sector 73; one transit (t=3296.01) carries 71% of the signal
- `systematics`: **FAIL** - 83% of the signal comes from transits next to momentum dumps (0%) or gap edges (83%); period is close to 2/3 x sector (27.4 d)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.186+-0.470, dy=+0.187+-0.424 mpx (0.6 sigma); implied source offset 1+-2 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX ZTF J050848.41+362423.3 P=0.4955742 at 99.6 arcsec, Gaia-DR3-EB 185715279235013632 P=0.4955820375914958 at 99.6 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, secondary, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, secondary, sectors, systematics

Plots and parameters: `results/122629761/periodic_it1_long_P18.310d/`

### TIC 144006874 - periodic_it4_short_P7.317d

P = 7.31577 d, T0 = 1820.0378 BTJD, duration 6.6 h, depth 489 +- 207 ppm, 5 transits, SDE 9.1, TLS S/N 11.4; host of TOI-6058.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 3.0902: not a low-order alias
- `depth_snr`: **FAIL** - depth from 5 individual transits 489+-207 ppm (error includes transit-to-transit scatter, chi2_red=25.8): 2.4 sigma; TLS S/N 11.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (0 odd, 5 even)
- `secondary`: pass - phase 0.5: 176 ppm (+1.5 sigma); deepest other dip 199 ppm at phase -0.08 (1.7 sigma, expected max from noise ~2.5)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.30, Rp/Rs=0.023) is as good as any (dchi2=8.0); no fit with stellar density within x2 of TIC (1.93 rho_sun) is acceptable (dchi2=184.5; non-grazing fit wants 0.02): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=33.9)
- `systematics`: **FAIL** - 62% of the signal comes from transits next to momentum dumps (0%) or gap edges (62%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.219+-0.377, dy=+1.051+-0.805 mpx (1.4 sigma); implied source offset 46+-38 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/144006874/periodic_it4_short_P7.317d/`

### TIC 144006874 - periodic_it6_short_P7.679d

P = 7.67930 d, T0 = 1824.7787 BTJD, duration 9.4 h, depth 455 +- 152 ppm, 5 transits, SDE 11.9, TLS S/N 8.0; host of TOI-6058.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 3.2438: not a low-order alias
- `depth_snr`: **FAIL** - depth from 5 individual transits 455+-152 ppm (error includes transit-to-transit scatter, chi2_red=16.3): 3.0 sigma; TLS S/N 8.0 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 496+-225 ppm, even 398+-272 ppm (0.3 sigma)
- `secondary`: pass - phase 0.5: -35 ppm (-0.4 sigma); deepest other dip 295 ppm at phase -0.24 (2.9 sigma, expected max from noise ~2.3)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.51, Rp/Rs=0.018) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.93 rho_sun) is acceptable (dchi2=60.2; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - sector 86 carries 61% of the signal
- `systematics`: **FAIL** - 98% of the signal comes from transits next to momentum dumps (0%) or gap edges (98%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.289+-0.140, dy=-0.872+-0.441 mpx (2.9 sigma); implied source offset 42+-21 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, sectors, systematics

Plots and parameters: `results/144006874/periodic_it6_short_P7.679d/`

### TIC 144006874 - periodic_it5_long_P10.546d

P = 10.54588 d, T0 = 1827.1631 BTJD, duration 8.0 h, depth 605 +- 305 ppm, 3 transits, SDE 13.0, TLS S/N 11.4; host of TOI-6058.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 4.4547: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 605+-305 ppm (error includes transit-to-transit scatter, chi2_red=46.2): 2.0 sigma; TLS S/N 11.4 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (2 odd, 1 even)
- `secondary`: pass - phase 0.5: -103 ppm (-0.7 sigma); deepest other dip 344 ppm at phase +0.40 (2.2 sigma, expected max from noise ~2.6)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.23, Rp/Rs=0.021) is as good as any (dchi2=0.4); no fit with stellar density within x2 of TIC (1.93 rho_sun) is acceptable (dchi2=92.3; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=46.19; max sector share 37%; S/N 13.5 -> 10.7 without the strongest sector
- `systematics`: **FAIL** - 74% of the signal comes from transits next to momentum dumps (0%) or gap edges (74%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.078+-0.253, dy=-0.805+-0.742 mpx (1.1 sigma); implied source offset 28+-27 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/144006874/periodic_it5_long_P10.546d/`

### TIC 144006874 - periodic_it6_long_P12.553d

P = 12.55326 d, T0 = 1824.6431 BTJD, duration 15.5 h, depth 674 +- 245 ppm, 5 transits, SDE 9.8, TLS S/N 7.6; host of TOI-6058.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 5.3026: not a low-order alias
- `depth_snr`: **FAIL** - depth from 5 individual transits 674+-245 ppm (error includes transit-to-transit scatter, chi2_red=71.0): 2.8 sigma; TLS S/N 7.6 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 936+-635 ppm, even 508+-181 ppm (0.6 sigma)
- `secondary`: pass - phase 0.5: 145 ppm (+0.9 sigma); deepest other dip 185 ppm at phase +0.47 (1.2 sigma, expected max from noise ~2.3)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.31, Rp/Rs=0.020) is as good as any (dchi2=89.8); no fit with stellar density within x2 of TIC (1.93 rho_sun) is acceptable (dchi2=334.8; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=85.16; max sector share 42%; S/N 23.2 -> 15.0 without the strongest sector
- `systematics`: **FAIL** - 87% of the signal comes from transits next to momentum dumps (0%) or gap edges (87%)
- `centroid_moments`: **FAIL** - in-transit centroid shift dx=+0.478+-0.234, dy=-0.285+-0.104 mpx (3.4 sigma); implied source offset 17+-8 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics, centroid_moments
- `triceratops`: - - not run: failed depth_snr, systematics, centroid_moments

Plots and parameters: `results/144006874/periodic_it6_long_P12.553d/`

### TIC 144006874 - periodic_it2_long_P23.029d

P = 23.03450 d, T0 = 1816.4967 BTJD, duration 19.1 h, depth 1040 +- 57 ppm, 1 transits, SDE 12.3, TLS S/N 15.1; host of TOI-6058.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 9.7300: not a low-order alias
- `depth_snr`: pass - depth from 1 individual transits 1040+-57 ppm (error includes transit-to-transit scatter, chi2_red=nan): 18.4 sigma; TLS S/N 15.1
- `odd_even`: - - too few transits for odd/even (0 odd, 1 even)
- `secondary`: pass - phase 0.5: -72 ppm (-0.5 sigma); deepest other dip 452 ppm at phase +0.29 (3.2 sigma, expected max from noise ~2.4)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.045) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.93 rho_sun) is acceptable (dchi2=2156.1; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - signal only observable in one sector
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `centroid_moments`: **FAIL** - in-transit centroid shift dx=-0.520+-0.106, dy=+1.192+-0.132 mpx (10.3 sigma); implied source offset 26+-3 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 1 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed systematics, centroid_moments
- `triceratops`: - - not run: failed systematics, centroid_moments

Plots and parameters: `results/144006874/periodic_it2_long_P23.029d/`

### TIC 229155120 - periodic_it1_short_P7.735d

P = 7.73493 d, T0 = 1362.2068 BTJD, duration 3.7 h, depth 550 +- 74 ppm, 12 transits, SDE 19.3, TLS S/N 7.9; host of TOI-7874.01.

**Verdict:** **Credible candidate, at the weak end (7 sigma, 5 sectors).**

Ephemeris: P = 7.73493 +- 0.00074 d, T0 = BJD 2458362.2068 (BTJD 1362.2068), duration 3.66 h, depth 550 +- 74 ppm (7.4 sigma from 12 individual transits; TLS SDE 19.3). Star: G dwarf, 1.19 R_Sun, 5676 K, Tmag 11.4, about 305 pc. If on the target: 3.1 R_Earth, a = 0.077 au, about 225 times Earth's insolation. The known candidate TOI-7874.01 orbits at 29.54 d (period ratio 3.82, not a resonance or alias).

What is solid:

- **All 5 sectors show a dip**, consistent with one depth (chi2_red = 1.2): 30-min sectors 2-3 give 449 +- 74 ppm, 10-min sectors 29-30 give 636 +- 92 ppm, the 200-s sector 69 gives 556 +- 145 ppm.
- **Prediction test.** A fit to sectors 2-30 only (531 +- 72 ppm, 10 transits) predicts the two transits of sector 69, three years later, to about 1.6 h; they give 623 +- 153 ppm (4.1 sigma), the deepest phase in that sector is at the predicted time, and 0.4 % of phases are as deep.
- **Data the search never used.** Sector 96 has no TESS-SPOC light curve yet. The QLP light curve of that sector covers one predicted transit: 374 +- 171 ppm (2.2 sigma). Right sign and size, not significant alone.
- **Not made by one reduction.** SAP flux: 520 +- 73 ppm. Detrending windows 0.5 to 3 d: 564 to 639 ppm. QLP light curves, same five sectors: 424 +- 83 ppm (5.1 sigma).
- **On target as far as TESS can tell.** Centroid offset 4 +- 4 arcsec. Difference images (4 sectors, 6.2 sigma): source 11 arcsec from the target, 1-sigma radius 9 arcsec. The nearest star bright enough to matter is TIC 229155122 at 22 arcsec (Tmag 16.1, would need 4.3 % eclipses).
- **Shape and controls.** Not V-shaped, duration consistent with the star's density (b = 0.77), no secondary (74 +- 66 ppm at phase 0.5), nothing comparable in the inverted light curve (best SDE 8.5 against 19.3), 372 other trial periods reach at most 4.6 sigma against 7.9.
- TRICERATOPS: FPP 0.029, NFPP 0.0056 (lower bounds, apertures of sectors 2 and 3 only because MAST's cutout service kept dropping sector 29); 80 % planet on the target, 20 % planet on an unresolved companion, 0.5 % eclipsing binary on a neighbour.
- Not in the ExoFOP TOI or CTOI tables (2026-12-17 and 2026-12-21), MAST has no Data Validation products for this star (neither SPOC 2-min nor TESS-SPOC full-frame), not in the RAVEN catalogue (which searched sectors 1-55 of the same light curves for periods up to 16 d), nothing in a web search.

What is open:

- **Significance.** 7.4 sigma from 12 transits. The fold S/N drops from 8.5 to 6.7 without the strongest sector. Odd/even is uninformative (3 odd transits against 9 even).
- **NFPP 0.006 is above the 0.001 level** TRICERATOPS uses for "likely planet": a neighbour eclipsing binary is unlikely but not excluded.
- Only 5 sectors exist. The star is observed again in sector 96; the TESS-SPOC light curve of that sector, once at MAST, is the cheapest decisive test.
- Unresolved stars within about 10 arcsec cannot be tested with TESS.

Follow-up numbers: `results/229155120/periodic_it1_short_P7.735d/followup.json`, produced by `scripts/07_followup_ffi.py --qlp-extra 96`.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `known_alias`: pass - period ratio to the known planet 0.2619: not a low-order alias
- `depth_snr`: pass - depth from 12 individual transits 550+-74 ppm (error includes transit-to-transit scatter, chi2_red=1.3): 7.4 sigma; TLS S/N 7.9
- `odd_even`: pass - odd 491+-221 ppm, even 573+-76 ppm (0.3 sigma)
- `secondary`: pass - phase 0.5: 74 ppm (+1.1 sigma); deepest other dip 171 ppm at phase -0.37 (2.6 sigma, expected max from noise ~2.8)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.77, Rp/Rs=0.027) is as good as any (dchi2=0.1); duration consistent with the TIC stellar density (0.60 rho_sun; fit with rho=0.44, b=0.77 within dchi2=0.1 of the best)
- `sectors`: pass - 5/5 sectors show a dip; chi2_red=1.18; max sector share 32%; S/N 8.5 -> 6.7 without the strongest sector
- `systematics`: pass - 1% of signal near dumps, 23% near gap edges (unweighted share of epochs near either: 33%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.106+-0.076, dy=-0.025+-0.085 mpx (1.4 sigma); implied source offset 4+-4 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: pass - strongest fake 'transit' in the inverted light curve (short-period regime): P=10.77 d, SDE 8.5, S/N 4.9, 9 events; this signal: SDE 19.3, S/N 7.9 -> stronger than the noise peaks of this light curve
- `difference_image`: pass - difference images (4 sectors, 11 dump-free transits, 6.2 sigma): best source position 11 arcsec from target (1-sigma radius ~9 arcsec); target position dchi2=2.7 (off-target threshold 11.8); depth at target 593+-99 ppm (correlated-noise inflation x1.0); leave-one-sector-out scatter of the position 16 arcsec; consistent with the target, all capable neighbours excluded at 3 sigma
- `triceratops`: warn - FPP=0.0289+-0.002, NFPP=0.00557 -> inconclusive [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound] [apertures of sectors [2, 3] only: the cutouts of the others could not be fetched]

Plots and parameters: `results/229155120/periodic_it1_short_P7.735d/`

### TIC 269130683 - single_s015_t1728.14

Single dip at 1728.138 BTJD (sector 15), duration 3.0 h, depth 3349 ppm, S/N -; host of TOI-7263.01.

**Verdict:** **Credible candidate with a period: P = 81.4637 d, from three full transits and one partial one. What it is (giant planet or eclipsing binary) is open.** Found as two single dips; the period was added on 2026-12-21 from full-frame cutouts of sectors the search could not use (see "Period" below). This entry and the other single dip on this star are the same object; see `results/269130683/duo_t1728.14_t2787.16/`.

Events: BTJD 1728.127 (sector 15, 30-min exposures) and BTJD 2787.140 (sector 54, 10-min exposures), 1059.013 d apart. Joint fit with one shape: depth 3490 ppm, duration 4.8 h, Rp/Rs = 0.059, impact parameter about 0.8. Star: F dwarf, 1.55 R_Sun, 6657 K, Tmag 10.8, about 380 pc. If on the target: 10 R_Earth (0.9 R_Jup). The known candidate TOI-7263.01 (49.21 d, 3100 to 3700 ppm) is a different signal: its transits are at BTJD 1698.30, 2436.55 and 2781.07.

What is solid:

- **Two events, one shape.** Fitted separately the dips are 4490 and 4060 ppm deep and 5.5 and 5.2 h long; one shared shape fits both as well as two separate ones (chi2 worse by 2.1 for 3 fewer parameters; chi2 = 231 for 230 points).
- **In both reductions.** QLP light curves (other aperture, background and detrending): 2770 +- 230 ppm and 2820 +- 240 ppm at the same times. SAP flux agrees (3050 and 2880 ppm).
- **Clean events.** Neither is near a momentum dump or a gap (nearest gap 2.6 and 3.1 d away), background and centroid do not move, 0 of 9 and 0 of 7 other stars of this project dim at those times, and each sector has no other dip or brightening of comparable size.
- **On target as far as TESS can tell.** Difference images of each event separately: 8.7 and 7.0 sigma, source 7 and 6 arcsec from the target (1-sigma radius 9 and 10 arcsec), all neighbours bright enough to matter excluded at 3 sigma. The nearest such star is 25 arcsec away (TIC 269130622, Tmag 14.0, would need 6.6 % eclipses); the star 5 arcsec away is too faint (Tmag 18.0).
- **Not the known candidate.** The dips are 19.4 d before and 6.1 d after transits of TOI-7263.01, so they are not its secondary eclipse, and no single period fits its three transits together with these two.
- Not in the ExoFOP TOI or CTOI tables (2026-12-17 and 2026-12-21), MAST has no Data Validation products for this star (neither SPOC 2-min nor TESS-SPOC full-frame), not in the RAVEN catalogue (periods up to 16 d only), nothing in a web search. The star has no Kepler Input Catalog entry.

Period (added 2026-12-21; `period.json`, `period.png`, `scripts/10_cutout_lc.py`, `scripts/11_duo_period.py`):

- TESS observed the star in sectors 74, 75, 81 and 82 as well. No TESS-SPOC light curve exists for them (QLP only for 81-82), so light curves were cut from the full-frame images (3x3 pixel aperture, sky from the faint pixels of a 15x15 cutout). The same photometry recovers the two known dips (2915 +- 420 and 2465 +- 445 ppm against 2868 +- 345 and 2775 +- 377 ppm in the TESS-SPOC light curves) and the known candidate's transit in sector 74.
- **Third transit, sector 75, BTJD 3357.406**: 2699 +- 377 ppm (7.2 sigma) in a 4.76 h box, 0.7 h from the time predicted by spacing/13. Same depth in 2x2, 3x3 and 5x5 pixel apertures (2534, 2699, 2793 ppm); the sky level is the same inside and around the window (58.0 and 58.3 % of the star's flux); the dimming sits on the star's pixels (about 6 sigma in each of the three core pixels, centroid of the dimming 0.1 pixel from the star's); no other star in the cutout dims; the deepest other box in that sector, known transits aside, is 1755 ppm.
- **Fourth transit, sector 81, BTJD 3520.33, partial**: the data resume after a gap at mid-transit and show the egress at the predicted time: 2255 +- 391 ppm in the cutout (55 % of the window covered), 1741 +- 356 ppm in QLP (22 % covered). Supporting only: flux ramps right after gaps are a known artefact.
- **No transit at the two other predicted times**: BTJD 3316.646 in sector 74 (153 +- 269 ppm), which excludes 58.83, 88.25, 132.38, 176.50, 264.75 and 529.51 d, and BTJD 3351.947 in sector 75 (437 +- 377 ppm), which excludes 70.60 d. 117.67, 211.80, 353.00 and 1059.01 d predict no transit in the new data, but none of them predicts the sector 75 or 81 events either. Multiples of N = 13 (40.7 d and shorter) were already excluded.
- **Ephemeris from the three full transits (epochs 0, 13, 20): P = 81.4637 +- 0.0005 d, T0 = BTJD 3357.3985 +- 0.0060** (BJD 2460357.3985). Mid-times 1728.1280, 2787.1426, 3357.4059 (each +- 0.007 d); residuals from a linear ephemeris +0.09, -0.24, +0.18 h, about 1.9 sigma in total, so no significant timing variation, and no evidence against one. Next transits: 2027-01-10 22:14, 2027-04-02 09:22, 2027-06-22 20:29, 2027-09-12 07:37 UT (+- 15 min).
- Joint fit of the three transits: depth 4030 ppm, Rp/Rs = 0.064, 5.1 h, b = 0.89 with a stellar density of 0.74 rho_Sun; with the TIC density (0.38) b = 0.94 and Rp/Rs = 0.069 fit almost as well (chi2 worse by 2.2). So 10.7 to 11.7 R_Earth (about 1 R_Jup) on a high-impact-parameter chord, a = 0.41 au, about 25 times Earth's insolation.
- Period ratio to TOI-7263.01 (49.2166 d): 1.6552, within 0.7 % of 5:3. Two Jupiter-mass planets on these orbits are 4.3 mutual Hill radii apart (stable). A pair this close to 5:3 should show transit-timing variations if both are massive.

What is open:

- **Planet or eclipsing binary.** TRICERATOPS on the two transits in the TESS-SPOC light curves: FPP 0.50 +- 0.21 (0.21, 0.62, 0.67 in three runs), NFPP 0.13, both lower bounds (no TRILEGAL). The weight is on eclipsing-binary scenarios on the target itself (EB at twice the period 23 %, EB on a bound companion 16 %), planet scenarios together 36 %, and 10.5 % on the neighbour TIC 269130622, which the difference images exclude at 3 sigma. A 0.4 % deep, short, high-impact-parameter dip of a Jupiter-size object is what a grazing or low-mass stellar companion also looks like; TESS photometry cannot tell them apart. Odd and even epochs have the same depth within about 500 ppm (epochs 0 and 20 against epoch 13), which does not exclude an equal-mass binary at twice the period. A few radial velocities would decide: the star is bright (Tmag 10.8, about V = 11).
- **Significance per event.** Earlier versions of this report quoted about 13 sigma per event from the point scatter. Measured against the scatter of the same box placed all over each sector (red noise included), the events are 8.3, 7.4 and 7.2 sigma. Three of them at times fixed by one period is still secure.
- The pipeline vetting on the 81.46 d period (`results/269130683/periodic_manual_P81.464d/`, two TESS-SPOC transits only): no secondary at phase 0.5 (-173 ppm, 0.7 sigma), not V-shaped, duration consistent with the TIC density, centroid shift 1 +- 2 arcsec, difference images 8.7 sigma on the target within 10 arcsec.
- Two transit-like signals of the same depth and duration on one star (49.2 and 81.5 d) argue for a planetary system rather than two unrelated false positives, but both could sit on an unresolved companion, and the short durations of both would then be explained by a smaller star. That is an argument, not a test.
- The sector 15 baseline is about 1000 ppm higher after the dip than before it, in both reductions; the depth of that event depends on how the trend is drawn (3350 to 4490 ppm).
- Unresolved stars within about 10 arcsec cannot be tested with TESS. The cutout photometry is my own and simple; it was not checked against a second reduction for sectors 74-75 because none exists.

Earlier follow-up (two events only): `followup.json`, `followup.png`, produced by `scripts/08_followup_duo.py`.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=50.43 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: pass - data coverage in/left/right = 1.17/1.00/1.00
- `sap`: pass - SAP depth 3045 ppm vs PDCSAP 3349 ppm
- `background`: pass - background changes by +12.4 e-/s during the event (+2.0 sigma)
- `centroid_moments`: pass - centroid shift col +0.39 mpx (+0.4 sigma), row -0.03 mpx (-0.1 sigma)
- `common_mode`: pass - 0/9 other targets show a >3 sigma dip at the same time (max 1.6 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 2 d (longer if grazing)
- `difference_image`: pass - difference images (1 sectors, 1 dump-free transits, 8.7 sigma): best source position 7 arcsec from target (1-sigma radius ~9 arcsec); target position dchi2=0.8 (off-target threshold 11.8); depth at target 3877+-450 ppm (correlated-noise inflation x1.0); consistent with the target, all capable neighbours excluded at 3 sigma
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/269130683/single_s015_t1728.14/`

### TIC 269130683 - single_s054_t2787.16

Single dip at 2787.159 BTJD (sector 54), duration 3.0 h, depth 3261 ppm, S/N -; host of TOI-7263.01.

**Verdict:** Second event of the candidate described under `single_s015_t1728.14` above (epoch 13 of P = 81.4637 d). Same verdict.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `periodic_overlap`: pass - not part of a multi-event periodic signal; the periodic search reported this dip as part of a 2-event peak at P=50.43 d
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `coverage`: pass - data coverage in/left/right = 0.94/1.00/1.00
- `sap`: pass - SAP depth 2879 ppm vs PDCSAP 3261 ppm
- `background`: pass - background changes by +283.4 e-/s during the event (+2.1 sigma)
- `centroid_moments`: pass - centroid shift col -0.12 mpx (-0.4 sigma), row -0.25 mpx (-1.0 sigma)
- `common_mode`: pass - 0/7 other targets show a >3 sigma dip at the same time (max 0.5 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: pass - same sector has 0 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 2 d (longer if grazing)
- `difference_image`: pass - difference images (1 sectors, 1 dump-free transits, 7.0 sigma): best source position 6 arcsec from target (1-sigma radius ~10 arcsec); target position dchi2=0.4 (off-target threshold 11.8); depth at target 3128+-447 ppm (correlated-noise inflation x1.5); consistent with the target, all capable neighbours excluded at 3 sigma
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/269130683/single_s054_t2787.16/`

### TIC 279475441 - periodic_it1_short_P3.290d

P = 3.28989 d, T0 = 1327.2162 BTJD, duration 9.2 h, depth 217 +- 29 ppm, 151 transits, SDE 19.1, TLS S/N 9.4; host of TOI-7871.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.2270: not a low-order alias
- `depth_snr`: pass - depth from 151 individual transits 217+-29 ppm (error includes transit-to-transit scatter, chi2_red=3.9): 7.4 sigma; TLS S/N 9.4
- `odd_even`: pass - odd 213+-40 ppm, even 223+-43 ppm (0.2 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: **FAIL** - V-shaped: grazing fit (b=1.11) preferred by dchi2=15.1; no fit with stellar density within x2 of TIC (0.13 rho_sun) is acceptable (dchi2=61.0; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=4.2)
- `systematics`: pass - 7% of signal near dumps, 14% near gap edges (unweighted share of epochs near either: 21%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.248+-0.231, dy=-0.083+-0.075 mpx (1.6 sigma); implied source offset 25+-23 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed shape
- `triceratops`: - - not run: failed shape

Plots and parameters: `results/279475441/periodic_it1_short_P3.290d/`

### TIC 302201081 - periodic_it4_short_P10.543d

P = 10.54341 d, T0 = 1765.6991 BTJD, duration 9.7 h, depth 803 +- 609 ppm, 7 transits, SDE 10.3, TLS S/N 7.7; host of TOI-6199.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 2.7520: not a low-order alias
- `depth_snr`: **FAIL** - depth from 7 individual transits 803+-609 ppm (error includes transit-to-transit scatter, chi2_red=83.5): 1.3 sigma; TLS S/N 7.7 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 537+-159 ppm, even 1706+-2893 ppm (0.4 sigma)
- `secondary`: pass - phase 0.5: 141 ppm (+1.8 sigma); deepest other dip 184 ppm at phase +0.10 (2.4 sigma, expected max from noise ~2.5)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.29, Rp/Rs=0.023) is as good as any (dchi2=3.0); no fit with stellar density within x2 of TIC (1.27 rho_sun) is acceptable (dchi2=55.4; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=124.0)
- `systematics`: **FAIL** - 71% of the signal comes from transits next to momentum dumps (15%) or gap edges (56%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.061+-0.172, dy=-0.145+-0.132 mpx (1.2 sigma); implied source offset 4+-6 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/302201081/periodic_it4_short_P10.543d/`

### TIC 302201081 - periodic_it2_short_P12.366d

P = 12.36620 d, T0 = 1770.8522 BTJD, duration 11.6 h, depth 629 +- 324 ppm, 10 transits, SDE 9.4, TLS S/N 8.0; host of TOI-6199.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 3.2278: not a low-order alias
- `depth_snr`: **FAIL** - depth from 10 individual transits 629+-324 ppm (error includes transit-to-transit scatter, chi2_red=41.0): 1.9 sigma; TLS S/N 8.0 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 853+-518 ppm, even 304+-251 ppm (1.0 sigma)
- `secondary`: pass - phase 0.5: 155 ppm (+1.2 sigma); deepest other dip 245 ppm at phase -0.09 (2.0 sigma, expected max from noise ~2.5)
- `shape`: **FAIL** - V-shaped: grazing fit (b=0.98) preferred by dchi2=18.9; no fit with stellar density within x2 of TIC (1.27 rho_sun) is acceptable (dchi2=108.9; non-grazing fit wants 0.01): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=29.6)
- `systematics`: **FAIL** - 58% of the signal comes from transits next to momentum dumps (0%) or gap edges (58%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.135+-0.090, dy=-0.054+-0.222 mpx (1.5 sigma); implied source offset 5+-8 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, shape, systematics
- `triceratops`: - - not run: failed depth_snr, shape, systematics

Plots and parameters: `results/302201081/periodic_it2_short_P12.366d/`

### TIC 302201081 - periodic_it1_long_P13.927d

P = 13.92751 d, T0 = 1774.5965 BTJD, duration 3.7 h, depth 1710 +- 297 ppm, 4 transits, SDE 19.0, TLS S/N 13.2; host of TOI-6199.01.

**Verdict:** **Artefact of the full-frame light curve.** Rejected automatically because 88 % of the signal sits next to data gaps. Checked further because it is deep (1710 ppm): the dips are not in the SPOC 2-min light curves of the same sectors (37 +- 181 ppm in sectors 70 and 84, against 1701 +- 163 ppm in the full-frame light curves), SAP flux gives 459 +- 134 ppm, QLP 413 +- 181 ppm, and the depth changes from 1070 to 2440 ppm with the detrending window. A star brighter than the target (TIC 302201083, Tmag 9.6) is 38 arcsec away. Numbers: `results/302201081/periodic_it1_long_P13.927d/followup.json`.

- `known_alias`: pass - period ratio to the known planet 3.6353: not a low-order alias
- `depth_snr`: warn - depth from 4 individual transits 1710+-297 ppm (error includes transit-to-transit scatter, chi2_red=3.9): 5.8 sigma; TLS S/N 13.2
- `odd_even`: - - too few transits for odd/even (1 odd, 3 even)
- `secondary`: pass - phase 0.5: 223 ppm (+1.3 sigma); deepest other dip 410 ppm at phase +0.42 (2.3 sigma, expected max from noise ~2.9)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.043) is as good as any (dchi2=1.5); no fit with stellar density within x2 of TIC (1.27 rho_sun) is acceptable (dchi2=22.1; non-grazing fit wants 0.05): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=2.11; max sector share 36%; S/N 11.3 -> 8.8 without the strongest sector
- `systematics`: **FAIL** - 88% of the signal comes from transits next to momentum dumps (0%) or gap edges (88%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.066+-0.070, dy=-0.536+-0.284 mpx (2.1 sigma); implied source offset 7+-4 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 0 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed systematics
- `triceratops`: - - not run: failed systematics

Plots and parameters: `results/302201081/periodic_it1_long_P13.927d/`

### TIC 395745531 - periodic_it1_short_P0.682d

P = 0.68249 d, T0 = 1599.9188 BTJD, duration 2.0 h, depth 314 +- 19 ppm, 190 transits, SDE 23.5, TLS S/N 15.2; host of TOI-7844.01.

**Verdict:** Not a planet: the period matches the RR Lyrae star Gaia DR3 5786533747698479104 (VSX, RRAB, P = 0.68311 d) 93 arcsec away, whose light leaks into the aperture.

- `known_alias`: pass - period ratio to the known planet 0.0337: not a low-order alias
- `depth_snr`: pass - depth from 190 individual transits 314+-19 ppm (error includes transit-to-transit scatter, chi2_red=1.1): 16.3 sigma; TLS S/N 15.2
- `odd_even`: pass - odd 328+-27 ppm, even 300+-28 ppm (0.7 sigma)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.021) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.45 rho_sun) is acceptable (dchi2=300.9; non-grazing fit wants 0.03): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=3.7)
- `systematics`: pass - 4% of signal near dumps, 27% near gap edges (unweighted share of epochs near either: 35%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.056+-0.027, dy=-0.079+-0.065 mpx (2.4 sigma); implied source offset 7+-5 arcsec
- `crossmatch`: **FAIL** - period matches a catalogued variable/EB: VSX Gaia DR3 5786533747698479104 (RRAB, P=0.68311, 93.2 arcsec)
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed crossmatch
- `triceratops`: - - not run: failed crossmatch

Plots and parameters: `results/395745531/periodic_it1_short_P0.682d/`

### TIC 395745531 - periodic_it2_long_P25.709d

P = 25.70936 d, T0 = 1607.5118 BTJD, duration 4.3 h, depth 839 +- 123 ppm, 4 transits, SDE 11.7, TLS S/N 7.1; host of TOI-7844.01.

**Verdict:** **Probably a real periodic dimming, but it cannot be tied to the target. Not a candidate as it stands.**

P = 25.7094 +- 0.0025 d, T0 = BTJD 1607.5118, 4.3 h, 839 +- 123 ppm (6.8 sigma from 4 transits, one each in sectors 12, 38, 39 and 65). If on the target (K dwarf, 0.86 R_Sun, Tmag 10.7): 2.7 R_Earth, outside the 20.26 d candidate TOI-7844.01 (period ratio 1.269).

For it: SAP flux and all detrending windows agree (about 670 ppm); the QLP light curves show it (508 +- 89 ppm, 5.7 sigma); and the QLP light curve of sector 93, which the search never used, dims by 639 +- 176 ppm (3.6 sigma) at the predicted time.

Against it:

- **TRICERATOPS: NFPP 0.29, FPP 0.31** (lower bounds): 58 % planet on the target, about 16 % eclipsing binary on one of three neighbours. The difference images (4 transits, 4.7 sigma) are consistent with the target but cannot exclude TIC 395745533 at 13 arcsec (Tmag 15.3, would need 5.8 % eclipses) and two fainter stars.
- **The light curve is noisy at this time scale.** The same box at 372 other periods reaches up to 11.0 sigma (99th percentile 8.1) against 9.3 for the signal, so the fold significance means little here.
- The prediction test is uninformative: three early events with a 2-year gap do not fix the period (the early-only fit picks 25.797 d).

This would need the neighbours resolved (ground-based photometry of a predicted transit) before it is worth reporting. Follow-up numbers: `results/395745531/periodic_it2_long_P25.709d/followup.json`.

- `known_alias`: pass - period ratio to the known planet 1.2693: not a low-order alias
- `depth_snr`: warn - depth from 4 individual transits 839+-123 ppm (error includes transit-to-transit scatter, chi2_red=2.0): 6.8 sigma; TLS S/N 7.1
- `odd_even`: - - too few transits for odd/even (3 odd, 1 even)
- `secondary`: pass - phase 0.5: -10 ppm (-0.1 sigma); deepest other dip 397 ppm at phase +0.35 (3.3 sigma, expected max from noise ~3.1)
- `shape`: pass - not V-shaped: a non-grazing fit (b=0.75, Rp/Rs=0.031) is as good as any (dchi2=6.8); duration consistent with the TIC stellar density (1.45 rho_sun; fit with rho=0.72, b=0.01 within dchi2=4.0 of the best)
- `sectors`: pass - 4/4 sectors show a dip; chi2_red=2.02; max sector share 37%; S/N 9.7 -> 7.1 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 26% near gap edges (unweighted share of epochs near either: 25%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.037+-0.090, dy=-0.025+-0.104 mpx (0.5 sigma); implied source offset 1+-3 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 5 catalogued variable(s) in the cone
- `inverted_control`: pass - no brightening 'signal' with SDE > 9 in the long-period regime of the inverted light curve
- `difference_image`: warn - difference images (4 sectors, 4 dump-free transits, 4.7 sigma): best source position 9 arcsec from target (1-sigma radius ~12 arcsec); target position dchi2=0.5 (off-target threshold 11.8); depth at target 653+-142 ppm (correlated-noise inflation x1.0); leave-one-sector-out scatter of the position 19 arcsec; on target within 3 sigma but 3 neighbour(s) bright enough to cause the signal cannot be excluded (nearest at 12 arcsec)
- `triceratops`: **FAIL** - FPP=0.31+-0.0069, NFPP=0.288 -> likely nearby false positive (NFPP>0.1) [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/395745531/periodic_it2_long_P25.709d/`

### TIC 397522142 - periodic_it5_short_P7.431d

P = 7.43009 d, T0 = 1573.3485 BTJD, duration 11.4 h, depth 1061 +- 276 ppm, 10 transits, SDE 9.1, TLS S/N 9.2; host of TOI-4973.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 0.9348: not a low-order alias
- `depth_snr`: **FAIL** - depth from 10 individual transits 1061+-276 ppm (error includes transit-to-transit scatter, chi2_red=46.6): 3.8 sigma; TLS S/N 9.2 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: pass - odd 819+-304 ppm, even 1259+-432 ppm (0.8 sigma)
- `secondary`: pass - phase 0.5: 26 ppm (+0.1 sigma); deepest other dip 402 ppm at phase +0.18 (1.8 sigma, expected max from noise ~2.2)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.034) is as good as any (dchi2=7.1); no fit with stellar density within x2 of TIC (1.28 rho_sun) is acceptable (dchi2=637.9; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=75.3)
- `systematics`: **FAIL** - 57% of the signal comes from transits next to momentum dumps (0%) or gap edges (57%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.086+-0.058, dy=+0.005+-0.087 mpx (1.5 sigma); implied source offset 2+-2 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX QS Car P=9.3208 at 141.5 arcsec, Gaia-DR3-EB 5230545455230982144 P=4.66046624646288 at 142.0 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, systematics
- `triceratops`: - - not run: failed depth_snr, systematics

Plots and parameters: `results/397522142/periodic_it5_short_P7.431d/`

### TIC 397522142 - periodic_it4_long_P15.247d

P = 15.24713 d, T0 = 1581.2071 BTJD, duration 14.5 h, depth 2051 +- 607 ppm, 3 transits, SDE 11.9, TLS S/N 12.5; host of TOI-4973.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 1.9182: not a low-order alias
- `depth_snr`: **FAIL** - depth from 3 individual transits 2051+-607 ppm (error includes transit-to-transit scatter, chi2_red=85.2): 3.4 sigma; TLS S/N 12.5 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (2 odd, 1 even)
- `secondary`: pass - phase 0.5: -61 ppm (-0.2 sigma); deepest other dip 590 ppm at phase -0.30 (2.1 sigma, expected max from noise ~2.5)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.21, Rp/Rs=0.045) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.28 rho_sun) is acceptable (dchi2=1491.6; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: **FAIL** - S/N drops from 31.2 to 7.7 without sector 64
- `systematics`: **FAIL** - 85% of the signal comes from transits next to momentum dumps (0%) or gap edges (85%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.032+-0.146, dy=+0.082+-0.160 mpx (0.6 sigma); implied source offset 1+-2 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX QS Car P=9.3208 at 141.5 arcsec, Gaia-DR3-EB 5230545455230982144 P=4.66046624646288 at 142.0 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, sectors, systematics
- `triceratops`: - - not run: failed depth_snr, sectors, systematics

Plots and parameters: `results/397522142/periodic_it4_long_P15.247d/`

### TIC 397522142 - periodic_it3_long_P24.540d

P = 24.53972 d, T0 = 1592.6549 BTJD, duration 19.3 h, depth 2139 +- 1069 ppm, 4 transits, SDE 13.4, TLS S/N 15.6; host of TOI-4973.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `known_alias`: pass - period ratio to the known planet 3.0873: not a low-order alias
- `depth_snr`: **FAIL** - depth from 4 individual transits 2139+-1069 ppm (error includes transit-to-transit scatter, chi2_red=463.6): 2.0 sigma; TLS S/N 15.6 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (1 odd, 3 even)
- `secondary`: **FAIL** - phase 0.5: -217 ppm (-0.8 sigma); deepest other dip 1528 ppm at phase -0.33 (5.9 sigma, expected max from noise ~2.5)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.052) is as good as any (dchi2=19.3); no fit with stellar density within x2 of TIC (1.28 rho_sun) is acceptable (dchi2=1708.4; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=463.6)
- `systematics`: **FAIL** - 58% of the signal comes from transits next to momentum dumps (58%) or gap edges (0%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.060+-0.065, dy=+0.266+-0.437 mpx (1.1 sigma); implied source offset 3+-4 arcsec
- `crossmatch`: warn - 2 catalogued EB(s) within 3 arcmin (period does not match): VSX QS Car P=9.3208 at 141.5 arcsec, Gaia-DR3-EB 5230545455230982144 P=4.66046624646288 at 142.0 arcsec
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr, secondary, systematics
- `triceratops`: - - not run: failed depth_snr, secondary, systematics

Plots and parameters: `results/397522142/periodic_it3_long_P24.540d/`

### TIC 410449566 - periodic_it2_short_P2.868d

P = 2.86793 d, T0 = 1326.2813 BTJD, duration 8.3 h, depth 953 +- 197 ppm, 48 transits, SDE 12.9, TLS S/N 13.2; host of TOI-7546.01.

**Verdict:** Half the period of the 5.736 d variability signal on this star; not significant once the scatter between events is counted (see `periodic_it1_short_P5.736d`).

- `known_alias`: pass - period ratio to the known planet 0.2975: not a low-order alias
- `depth_snr`: **FAIL** - depth from 48 individual transits 953+-197 ppm (error includes transit-to-transit scatter, chi2_red=18.9): 4.8 sigma; TLS S/N 13.2 -> not a significant dimming once the scatter between transits is accounted for
- `odd_even`: - - too few transits for odd/even (0 odd, 48 even)
- `secondary`: - - too few phase bins for a secondary search
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.00, Rp/Rs=0.025) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.60 rho_sun) is acceptable (dchi2=401.6; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=17.5)
- `systematics`: pass - 9% of signal near dumps, 33% near gap edges (unweighted share of epochs near either: 33%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.057+-0.203, dy=+0.048+-0.056 mpx (0.9 sigma); implied source offset 2+-5 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 4 catalogued variable(s) in the cone
- `inverted_control`: - - not run
- `difference_image`: - - not run: failed depth_snr
- `triceratops`: - - not run: failed depth_snr

Plots and parameters: `results/410449566/periodic_it2_short_P2.868d/`

### TIC 410449566 - periodic_it1_short_P5.736d

P = 5.73670 d, T0 = 1329.0417 BTJD, duration 11.4 h, depth 2186 +- 258 ppm, 49 transits, SDE 16.0, TLS S/N 34.3; host of TOI-7546.01.

**Verdict:** **Not credible: stellar variability.** The automated tests let it through with warnings, but: the "transit" lasts 11.4 h, 3.9 times the longest possible for a 5.7 d orbit around this star (0.88 R_Sun); the individual events scatter far more than their errors (chi2_red = 36, per sector 90); and the inverted light curve has an equally strong brightening signal at the same period (SDE 15.7 against 16.0). That is a 5.7 d modulation of the star (rotation or pulsation), not a transit. The signals at 2.868 d (half this period) and 60.2 d (19.8 h, chi2_red = 30, NFPP 0.67) on the same star are the same variability. TRICERATOPS could not be run (MAST cutout requests failed); it would not change the verdict.

SPOC's own multi-sector searches (0 runs, 0 threshold-crossing events) did not flag this period.

TESS-SPOC full-frame Data Validation products at MAST for this star: none (the full-frame pipeline search of sectors 56-69 did not include this star or found nothing on it).

- `known_alias`: pass - period ratio to the known planet 0.5950: not a low-order alias
- `depth_snr`: pass - depth from 49 individual transits 2186+-258 ppm (error includes transit-to-transit scatter, chi2_red=36.0): 8.5 sigma; TLS S/N 34.3
- `odd_even`: pass - odd 2252+-348 ppm, even 2115+-389 ppm (0.3 sigma)
- `secondary`: pass - phase 0.5: -506 ppm (-1.6 sigma); deepest other dip 1237 ppm at phase -0.17 (4.0 sigma, expected max from noise ~2.0)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.36, Rp/Rs=0.054) is as good as any (dchi2=0.0); no fit with stellar density within x2 of TIC (1.60 rho_sun) is acceptable (dchi2=5274.4; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: warn - per-sector depths inconsistent (chi2_red=89.9)
- `systematics`: pass - 6% of signal near dumps, 26% near gap edges (unweighted share of epochs near either: 27%)
- `centroid_moments`: pass - in-transit centroid shift dx=+0.071+-0.091, dy=-0.208+-0.127 mpx (1.8 sigma); implied source offset 2+-1 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 4 catalogued variable(s) in the cone
- `inverted_control`: pass - strongest fake 'transit' in the inverted light curve (short-period regime): P=5.74 d, SDE 15.7, S/N 26.9, 50 events; this signal: SDE 16.0, S/N 34.3 -> stronger than the noise peaks of this light curve
- `difference_image`: pass - difference images (10 sectors, 20 dump-free transits, 10.9 sigma): best source position 9 arcsec from target (1-sigma radius ~5 arcsec); target position dchi2=9.8 (off-target threshold 11.8); depth at target 2526+-243 ppm (correlated-noise inflation x3.0); leave-one-sector-out scatter of the position 31 arcsec; consistent with the target, all capable neighbours excluded at 3 sigma
- `triceratops`: error - TRICERATOPS failed: IndexError('list index out of range')

Plots and parameters: `results/410449566/periodic_it1_short_P5.736d/`

### TIC 410449566 - periodic_it2_long_P60.236d

P = 60.21553 d, T0 = 1378.1217 BTJD, duration 19.8 h, depth 6192 +- 706 ppm, 3 transits, SDE 12.5, TLS S/N 12.3; host of TOI-7546.01.

**Verdict:** Not credible: three 19.8 h dips of very unequal depth (chi2_red = 30) on a star with a 5.7 d variability signal; TRICERATOPS gives NFPP 0.67. Variability, not a transit.

- `known_alias`: pass - period ratio to the known planet 6.2456: not a low-order alias
- `depth_snr`: pass - depth from 3 individual transits 6192+-706 ppm (error includes transit-to-transit scatter, chi2_red=29.8): 8.8 sigma; TLS S/N 12.3
- `odd_even`: - - too few transits for odd/even (0 odd, 3 even)
- `secondary`: pass - phase 0.5: -27 ppm (-0.0 sigma); deepest other dip 1924 ppm at phase -0.44 (2.8 sigma, expected max from noise ~2.8)
- `shape`: warn - not V-shaped: a non-grazing fit (b=0.80, Rp/Rs=0.076) is as good as any (dchi2=64.3); no fit with stellar density within x2 of TIC (1.60 rho_sun) is acceptable (dchi2=2904.1; non-grazing fit wants 0.00): large eccentricity, or the transit is on a different star
- `sectors`: pass - 3/3 sectors show a dip; chi2_red=29.83; max sector share 45%; S/N 47.9 -> 36.4 without the strongest sector
- `systematics`: pass - 0% of signal near dumps, 0% near gap edges (unweighted share of epochs near either: 0%)
- `centroid_moments`: pass - in-transit centroid shift dx=-0.015+-0.197, dy=-0.665+-0.446 mpx (1.5 sigma); implied source offset 2+-2 arcsec
- `crossmatch`: pass - no ExoFOP TOI/CTOI and no catalogued variable (VSX, TESS-EB, Gaia DR3 EB) with a matching period within 3 arcmin; 0 other ExoFOP object(s) and 4 catalogued variable(s) in the cone
- `inverted_control`: pass - no brightening 'signal' with SDE > 9 in the long-period regime of the inverted light curve
- `difference_image`: - - no usable difference images
- `triceratops`: **FAIL** - FPP=1+-0, NFPP=0.667 -> likely nearby false positive (NFPP>0.1) [TRILEGAL unreachable: background-star scenarios (DTP/DEB/BTP/BEB) NOT included, so FPP is a lower bound]

Plots and parameters: `results/410449566/periodic_it2_long_P60.236d/`

### TIC 458331312 - single_s064_t3067.43

Single dip at 3067.425 BTJD (sector 64), duration 1.0 h, depth 7975 ppm, S/N -; host of TOI-4882.01.

**Verdict:** Automatic outcome: false positive / not credible.

- `periodic_overlap`: pass - not part of a multi-event periodic signal
- `known_alias`: pass - not at a half-period epoch of the known planet
- `systematics`: **FAIL** - event lies next to a momentum dump or gap edge
- `coverage`: pass - data coverage in/left/right = 1.17/1.00/1.00
- `sap`: **FAIL** - SAP depth 1355 ppm vs PDCSAP 7975 ppm (dip absent before PDC: likely a PDC artefact)
- `background`: pass - background changes by -2.1 e-/s during the event (-0.2 sigma)
- `centroid_moments`: pass - centroid shift col -0.29 mpx (-0.8 sigma), row +1.09 mpx (+2.2 sigma)
- `common_mode`: pass - 0/22 other targets show a >3 sigma dip at the same time (max 2.8 sigma; 0 with any >3 sigma excursion)
- `sector_noise`: **FAIL** - same sector has 1 brightening(s) of comparable significance and 0 other dip(s) with S/N >= 6
- `duration`: pass - a central transit of this duration on a circular orbit implies P ~ 0 d (longer if grazing)
- `difference_image`: - - not run: systematics, sap, sector_noise
- `triceratops`: - - not applicable: no period for a single event

Plots and parameters: `results/458331312/single_s064_t3067.43/`

