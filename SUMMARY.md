# Summary for reviewers

Status 2026-12-21. One page; the long reports are linked at the end.

**What this is.** A residual transit search in public TESS light curves of
125 single-TOI host stars (Tmag < 12): the known signal is masked and the
residuals are searched for further periodic transits (TLS) and single dips.
25 stars have many sectors of SPOC 2-min data; 100 have little or no 2-min
data and were searched in TESS-SPOC full-frame (FFI) light curves. The work
was done by an AI model (Claude) directed by a non-astronomer. **No expert
has checked it, nothing is validated, nothing has been submitted anywhere.**

**Read these caveats first.**

- TESS is the only data. Nothing here separates the target from a star
  closer than about 10 arcsec.
- All TRICERATOPS numbers are **lower bounds**: the TRILEGAL service was
  unreachable, so background-star scenarios (DTP, DEB, BTP, BEB) are missing.
- Most signals are weak (7 to 8 sigma). The strongest are TIC 269130683
  (three events of 7 to 8 sigma each) and TIC 198206613 (11 sigma).
- Novelty was checked against the ExoFOP TOI and CTOI tables (2026-12-17 and
  2026-12-21), SPOC and TESS-SPOC Data Validation products at MAST, the NASA
  Exoplanet Archive, the RAVEN catalogue (Lafarga et al. 2026) and a web
  search. Not against unpublished TFOP material.

**Inclusion criteria for this page.** A signal is listed in A or B if it (1)
fails none of the automated light-curve and pixel tests (odd/even,
secondary, shape and stellar density, per-sector consistency, momentum
dumps and gap edges, centroid, difference image with every neighbour able
to cause it excluded or none within the error circle, catalogue
cross-match, inverted-light-curve control); (2) is at least 7 sigma,
counting out-of-sample data where they exist; (3) is seen at more than 5
sigma in a second reduction of the same images (QLP, or 2-min against FFI);
(4) is not a harmonic of the known signal. The TRICERATOPS result is not a
criterion; it is given for each (one signal in A has FPP 0.50). Table C
lists signals that miss one criterion but are not explained away. Of 365
flagged peaks and dips, nine signals are on this page. The latest batch of
25 stars added none: its two survivors of the automated tests were rejected
by hand (see the end of section C).

Epochs are BTJD = BJD - 2457000. Depth errors include the transit-to-transit
scatter. N = transits with data / sectors.

## A. Candidates not found in any list checked

| Host (known signal) | P (d) | T0 (BTJD) | T14 (h) | Depth (ppm) | Rp (R_Earth) | N | S/N | FPP / NFPP | Star: Tmag, R_Sun, Teff |
|---|---|---|---|---|---|---|---|---|---|
| **TIC 269130683**, TOI-7263 (.01 PC, 49.22 d) | 81.4637 +- 0.0005 | 3357.3985 +- 0.0060 | 5.1 | 4030 (box 2700-2900) | 10.7 (b = 0.89) | 3 + 1 partial / 9 | 8.3, 7.4, 7.2 per event | 0.50 / 0.13 | 10.8, 1.55, 6657 K |
| **TIC 459189798**, TOI-5777 (b validated, 6.917 d) | 2.92207 +- 0.00016 | 1819.4865 | 1.18 | 611 +- 73 | 1.8 | 60 / 10 | 8.4 | 0.15 / 0.010 | 11.9, 0.67, 4208 K |
| **TIC 141524447**, TOI-7526 (.01 PC, 33.02 d) | 9.1600 +- 0.0011 | 1819.9882 | 3.25 | 290 +- 41 | 2.3 | 23 / 13 | 7.1 | 0.033 / 0.0006 | 11.0, 1.25, 6185 K |
| **TIC 229155120**, TOI-7874 (.01 PC, 29.54 d) | 7.73493 +- 0.00074 | 1362.2068 | 3.66 | 550 +- 74 | 3.1 | 12 / 5 | 7.4 | 0.029 / 0.006 | 11.4, 1.19, 5676 K |

- **TIC 269130683.** Found as two single dips 1059.013 d apart (sectors 15
  and 54, TESS-SPOC and QLP). Light curves cut from the FFIs of sectors 74,
  75 and 81 (no pipeline light curve for 74-75) show a third full transit
  0.7 h from the spacing/13 prediction, the egress of a fourth right after a
  gap, and flat light curves at the two other predicted times, which
  excludes the competing aliases that the data cover. Timing residuals of the
  three full transits +0.09, -0.24, +0.18 h. Difference images on target
  within 10 arcsec; nearest star able to cause it is 25 arcsec away and
  excluded at 3 sigma. Period ratio to TOI-7263.01 is 1.655 (5:3 within
  0.7 %). **TRICERATOPS puts most weight on eclipsing-binary scenarios on
  the target** (EB at 2P 23 %, EB on a bound companion 16 %, planet
  scenarios 36 %): a 0.4 %, short, high-b dip of a Jupiter-size object is
  equally a grazing or low-mass stellar companion. Reconnaissance
  spectroscopy would decide. Next transits (UT): 2027-04-02 09:22,
  2027-06-22 20:29, 2027-09-12 07:37 (+- 15 min); on 2027-01-10 22:14 the
  star is badly placed.
- **TIC 459189798.** Fit to sectors 19-60 predicts the sector 73-74 transits
  (6.7 sigma, 0.1 h from prediction). QLP 5.3 sigma; SPOC 2-min data of
  sectors 73-74 agree with the FFI data. Source within 8 arcsec. **Caveat:
  480 +- 84 ppm in sectors 19-60 against 1065 +- 159 ppm in sectors 73-74**
  (p = 0.05 for a constant depth over ten sectors). FPP is mostly "planet on
  an unresolved bound companion" (29 %).
- **TIC 141524447.** Fit to sectors 19-53 predicts sectors 59-86 (6.1 sigma,
  0.2 h from prediction). QLP 5.2 sigma. All 13 sectors consistent with one
  depth. Source within 11 arcsec. The existing CTOI on this star is the 33 d
  signal.
- **TIC 229155120.** Fit to sectors 2-30 predicts sector 69 (4.1 sigma). QLP
  5.1 sigma; one transit in QLP sector 96, not used in the search, 2.2
  sigma. Source 11 arcsec from target (1 sigma 9 arcsec). TRICERATOPS used
  two sectors only. The weakest of the four.

## B. Real signals that are already known elsewhere, but are not TOIs or CTOIs

| Host (known signal) | P (d) | T0 (BTJD) | T14 (h) | Depth (ppm) | Rp (R_Earth) | N | S/N | FPP / NFPP | Known from |
|---|---|---|---|---|---|---|---|---|---|
| **TIC 198206613**, TOI-1741 (.01, 10.94 d) | 198.311 +- 0.036 | 1865.2679 | 8.25 | 548 +- 49 | 1.6 | 4 + 1 partial / 5 (2-min) | 11.1 | 0.041 / 0.0005 | SPOC threshold-crossing event (TCE 2, MES 7.6-9.0) |
| **TIC 468350765**, TOI-7155 (b validated, 3.895 d) | 9.12999 +- 0.00013 | 2917.182 +- 0.009 | 2.5-3.1 | 1060 +- 86 | 2.4 | 20 / 9 (5 TESS-SPOC, 4 QLP) | 9 (TESS-SPOC), 7.4 (QLP, out of sample) | 0.026 / 0.004 | RAVEN detection table, candidate 2; not vetted there |
| **TIC 172463434**, TOI-7570 (.01 PC, 11.81 d) | 5.19519 (RAVEN 5.19523) | 1470.3607 | 2.07 | 621 +- 78 | 2.7 | 13 / 3 | 8.0 | 0.14 / 0.044 | RAVEN vetted candidate |

- **TIC 198206613.** SPOC's own difference-image centroid points 37-80
  arcsec away, towards a brighter red giant (TIC 198206610). This work
  finds the giant is not the source (details in `REPORT.md`); the signal is
  on or within about 20 arcsec of the target. 0.3 times Earth's insolation
  if on the K dwarf.
- **TIC 468350765.** What this work adds to RAVEN's listing: confirmation in
  QLP sectors 58, 59, 73, 85 that neither search used, a source position
  (within 8 arcsec; a Tmag 18.3 star at 3.4 arcsec is not excluded), an FPP
  and a five-year ephemeris.
- **TIC 172463434.** This search had it at S/N 6.96, under its own cut of
  7; it was vetted only after the RAVEN cross-match and then passed every
  light-curve and pixel test.

## C. Marginal or unresolved: listed for completeness

| Host | P (d) | Depth (ppm) | S/N | Why it is not in A |
|---|---|---|---|---|
| TIC 395745531, TOI-7844 | 25.709 | 839 +- 123 | 6.8 (4 transits) | NFPP 0.29: a star 13 arcsec away (Tmag 15.3) is not excluded. Seen in QLP (5.7 sigma) and at 3.6 sigma in an unsearched QLP sector, so probably a real dimming somewhere in the aperture. |
| TIC 260004324, LHS 1815 / TOI-704 | 2.4734 | 65 +- 12 | 5.7 (351 transits) | Below 7 sigma, depth shrinks with time, not recovered in the second half of the data alone, SPOC does not flag it. 0.44 R_Earth if real. |

Rejected by hand in the fourth FFI batch, for the record: TIC 380671216
(TOI-5495 host), 5.576 d, 321 +- 55 ppm: control periods reach 7.5 sigma
against 7.1 for the signal, and sectors 22-49 predict only 2.7 sigma in
sector 72. TIC 6785559 (TOI-5085 host), single 985 ppm dip at BTJD 2527.508
in TESS-SPOC: 194 +- 176 ppm in QLP and 408 +- 178 ppm in cutout photometry.

## D. Notes on known TOIs (by-products, not candidates)

- **TOI-5122.01** (TIC 116668723): a second dip of 458 +- 53 ppm at phase
  0.55 of the TOI period. Looks like an eccentric eclipsing binary, as the
  TOI's own ExoFOP comment already suspects.
- **TOI-3128.01** (TIC 453677947): the star varies at half the TOI period
  with matching epochs; the TOI may be part of that variability.
- **TOI-7733.01** (TIC 296882354): a 300-400 ppm modulation at 1.18 d,
  within 0.4 % of the 1.184 d TOI period, drifting in phase. No secondary,
  no odd/even difference. A hint of a stellar companion, no more.
- **TOI-7050.01** (TIC 50592053, 1.418 d, V-shaped): out of transit the
  star varies at half the TOI period, 290-350 ppm semi-amplitude, minimum
  at transit phase in all four sectors. Read as ellipsoidal variation this
  needs a companion of very roughly 25 Jupiter masses or more (TIC stellar
  parameters, no dilution): a grazing eclipsing binary or a brown-dwarf or
  low-mass-star companion rather than a planet. No secondary (97 +- 41 ppm).
- **Pulsators.** TOI-4492 (TIC 298297931): modes at 25.27, 27.51 and 28.74
  cycles/day, 900-2100 ppm semi-amplitude (ExoFOP notes "underlying
  variability"; host or visual companion not separated). TOI-6283 host
  (TIC 361218772, 7100 K): 14.02 cycles/day, 620-940 ppm. Around both, the
  residual search is blind to shallow transits.

## Method in six lines

1. PDCSAP flux; biweight detrending (1.5 d window) per segment; known signal
   masked at 1.5 times its duration; 10-min bins.
2. TLS in two period regimes, up to three passes; candidate threshold SDE > 9,
   S/N > 7, at least 3 transits. Single dips by a box matched filter, S/N >= 7.
3. Validation: blind recovery of the known planets and injection-recovery
   on 2-min and FFI light curves (`results/validation/`).
4. Vetting tests as listed under the inclusion criteria; TRICERATOPS on
   survivors.
5. Follow-up of survivors by hand: SAP flux, other detrending windows, QLP
   light curves, QLP sectors the search never used, early-sectors-predict-
   late-sectors test, control periods; single dips also against photometry
   on FFI cutouts; a fast-variability periodogram for very strong peaks.
6. Cross-match with ExoFOP, MAST Data Validation products, NEA, RAVEN.

## Where the details are

[`REPORT.md`](REPORT.md) (2-min list), [`REPORT_FFI.md`](REPORT_FFI.md),
[`REPORT_FFI2.md`](REPORT_FFI2.md), [`REPORT_FFI3.md`](REPORT_FFI3.md),
[`REPORT_FFI4.md`](REPORT_FFI4.md) (FFI lists): every signal with pass/fail per test and a verdict. Plots and JSON
per signal under `results/<TIC>/<signal>/`. For TIC 269130683:
`results/269130683/duo_t1728.14_t2787.16/period.png`.
