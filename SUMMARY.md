# Candidate summary

27 December 2026

Nine transit signals found in TESS light curves of 125 stars with exactly one known planet or
TOI, in addition to that planet or TOI. None of them is listed as a TOI or community TOI (CTOI)
on ExoFOP. The search and the vetting tests are described in [REPORT.md](REPORT.md).

- TESS photometry is the only source of data. No signal is validated or confirmed.
- The work was done by an AI model (Claude) directed by a non-astronomer. It has not been
  reviewed by an expert.

Dispositions follow TFOPWG usage: PC planet candidate, APC ambiguous planet candidate.
All values are also in [results/candidates.csv](results/candidates.csv).

## Transit and planet parameters

| TIC | Disp. | P (d) | T0 (BTJD) | T14 (h) | Depth (ppm) | Rp/Rs | b | Rp (R⊕) | S (S⊕) | Teq (K) |
|---|---|---|---|---|---|---|---|---|---|---|
| 459189798 | PC | 2.922085 ± 0.000013 | 2701.9534 ± 0.0022 | 1.08 ± 0.14 | 735 ± 95 | 0.0289 ± 0.0028 | 0.87 +0.04/−0.07 | 2.10 ± 0.28 | 105 ± 25 | 892 ± 53 |
| 141524447 | PC | 9.16013 ± 0.00012 | 2800.1151 ± 0.0063 | 3.91 ± 0.36 | 317 ± 41 | 0.0168 ± 0.0012 | 0.49 +0.15/−0.25 | 2.29 ± 0.20 | 251 ± 38 | 1108 ± 42 |
| 229155120 | PC | 7.73487 ± 0.00009 | 2174.3777 ± 0.0063 | 4.06 ± 0.25 | 570 ± 60 | 0.0222 ± 0.0013 | 0.32 ± 0.19 | 2.88 ± 0.22 | 225 ± 37 | 1079 ± 44 |
| 198206613 | PC | 198.315 ± 0.004 | 2658.5254 ± 0.0098 | 7.73 ± 0.43 | 621 ± 72 | 0.0226 ± 0.0014 | 0.22 ± 0.16 | 1.51 ± 0.16 | 0.34 ± 0.08 | 213 ± 12 |
| 468350765 | PC | 9.12996 ± 0.00011 | 2223.2964 ± 0.0045 | 2.89 ± 0.18 | 1077 ± 115 | 0.0300 ± 0.0017 | 0.22 ± 0.16 | 2.19 ± 0.20 | 33 ± 7 | 668 ± 36 |
| 172463434 | PC | 5.19523 ± 0.00004 | 1948.3198 ± 0.0029 | 1.84 ± 0.15 | 832 ± 91 | 0.0300 ± 0.0021 | 0.85 ± 0.04 | 3.29 ± 0.29 | 267 ± 42 | 1125 ± 45 |
| 269130683 | APC | 81.4635 ± 0.0005 | 2868.6167 ± 0.0048 | 5.68 ± 0.28 | 3963 ± 307 | 0.0753 +0.0237/−0.0086 | 0.95 +0.04/−0.02 | 12.7 +4.0/−1.5 | 25 ± 4 | 623 ± 25 |
| 395745531 | APC | 51.4171 ± 0.0008 | 2558.747 ± 0.012 | 5.70 ± 0.46 | 892 ± 101 | 0.0277 ± 0.0018 | 0.34 ± 0.21 | 2.60 ± 0.22 | 8 ± 1 | 468 ± 20 |
| 260004324 | APC | 2.473409 ± 0.000004 | 2559.9829 ± 0.0016 | 1.39 ± 0.09 | 83 ± 10 | 0.0086 ± 0.0006 | 0.47 +0.09/−0.15 | 0.47 ± 0.04 | 47 ± 9 | 730 ± 34 |

T0 is BJD (TDB) − 2457000 near the middle of the data. The depth is the mid-transit depth of the
fitted model. Orbits are assumed to be circular; Teq is for zero albedo and full heat redistribution.

![Folded transits](results/candidates.png)

*Folded and binned light curves (blue) and fitted models (orange).*

## Host stars, detection and false-positive probabilities

| TIC | Host | Known planet or TOI | Tmag | Rs (R☉) | Teff (K) | Transits / sectors | SDE | S/N | FPP | NFPP | Depth in sectors not searched (ppm) | Other detections |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 459189798 | TOI-5777 | b, 6.92 d | 11.9 | 0.67 | 4208 | 60 / 10 | 15.6 | 8.3 | 0.16 | 0.0091 | – | – |
| 141524447 | TOI-7526 | .01, 33.02 d | 11.0 | 1.25 | 6185 | 23 / 13 | 14.3 | 7.2 | 0.035 | 0.00056 | – | – |
| 229155120 | TOI-7874 | .01, 29.54 d | 11.4 | 1.19 | 5676 | 12 / 5 | 19.3 | 8.1 | 0.027 | 0.0063 | 357 ± 73 | – |
| 198206613 | TOI-1741 | .01, 10.94 d | 10.6 | 0.61 | 4324 | 4 / 4 | 23.5 | 7.0 | 0.055 | 0.00091 | – | SPOC |
| 468350765 | TOI-7155 | b, 3.89 d | 11.8 | 0.67 | 4718 | 12 / 5 | 21.3 | 7.1 | 0.027 | 0.0037 | 938 ± 123 | RAVEN |
| 172463434 | TOI-7570 | .01, 11.81 d | 11.2 | 1.01 | 5629 | 13 / 3 | 16.3 | 7.5 | 0.13 | 0.044 | 369 ± 107 | RAVEN |
| 269130683 | TOI-7263 | .01, 49.21 d | 10.8 | 1.55 | 6657 | 3 / 3 | – | 10.8 | 0.42 | 0.088 | 2880 ± 377 | – |
| 395745531 | TOI-7844 | .01, 20.26 d | 10.7 | 0.86 | 5364 | 3 / 3 | 11.7 | 5.2 | 0.10 | 0.073 | 743 ± 294 | – |
| 260004324 | TOI-704 | b, 3.81 d | 10.1 | 0.50 | 3596 | 351 / 42 | 14.3 | 6.0 | 0.13 | 0.014 | – | – |

Stellar parameters are from the TIC. SDE is the signal detection efficiency of the TLS search
(TIC 269130683 was found as two single transits). S/N is that of the mean transit depth, including
time-correlated noise. FPP and NFPP were calculated with TRICERATOPS.

## Vetting tests

| TIC | Significance | Odd–even | Secondary | Shape | Sectors | Systematics | Centroid | Ephemeris match | Inversion | Difference image | TRICERATOPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 459189798 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | warn |
| 141524447 | pass | pass | pass | pass | pass | warn | pass | pass | pass | pass | warn |
| 229155120 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | warn |
| 198206613 | pass | – | pass | pass | pass | pass | pass | warn | warn | – | warn |
| 468350765 | warn | pass | pass | pass | pass | warn | pass | pass | pass | warn | warn |
| 172463434 | pass | pass | pass | pass | pass | pass | pass | pass | pass | pass | warn |
| 269130683 | pass | – | pass | pass | pass | warn | pass | warn | – | pass | warn |
| 395745531 | warn | – | pass | pass | pass | pass | pass | pass | pass | warn | warn |
| 260004324 | warn | pass | pass | pass | pass | pass | pass | pass | pass | – | warn |

The criteria are listed in [Section 4 of the report](REPORT.md#4-vetting). A dash means that the
test does not apply or that the signal is too weak for it. Diagnostic plots are in `results/<TIC>/vetting.png`.

## Notes

**Planet candidates without a previous detection**

- **TIC 459189798.** The depth increases from 528 ± 80 ppm (sectors 19 to 60) to 1119 ± 215 ppm
  (sectors 73 and 74; 2.6σ), which is not expected for a planet. The source is at the
  position of the target in both parts.
- **TIC 141524447.** Also deeper in the later sectors (505 ± 89 against 254 ± 50 ppm), but not
  significantly in the difference images. The CTOI listed for this star is the 33.02 d signal.
- **TIC 229155120.** Detected at 4.9σ in five sectors that were not searched.

**Planet candidates detected before, but not listed as TOI or CTOI**

- **TIC 198206613.** SPOC TCE (MES 7.6 to 9.0) with a centroid offset towards the red giant
  TIC 198206610 at 93″. The pixel data exclude the giant as the source.
- **TIC 468350765.** RAVEN detection that was not vetted. Detected at 7.6σ in seven sectors that
  were not searched. A star of Tmag 18.3 at 3″ is not excluded.
- **TIC 172463434.** RAVEN vetted candidate. The TLS S/N of 6.96 is just below the threshold of 7. Detected at
  3.5σ in five sectors that were not searched.

**Ambiguous planet candidates**

- **TIC 269130683.** Two single transits (sectors 15 and 54) and a third in an FFI cutout of sector 75, which
  fixes the period. Grazing: Rp = 12.7 +4.0/−1.5 R⊕, so a brown dwarf or low-mass star is possible. Radial
  velocities would distinguish between a planet and a binary. Next transits: 2027-01-10 22:08,
  2027-04-02 09:16, 2027-06-22 20:23 UT (±0.3 h).
- **TIC 395745531.** Three transits, and one in a sector that was not searched. The TLS period of 25.71 d is
  disfavoured at 3.1σ because the intermediate transits are missing. Three nearby stars are not
  excluded, among them TIC 395745533 (Tmag 15.3, 13″ away).
- **TIC 260004324.** Low significance. Not detected in the difference images or by the SPOC multi-sector
  searches.
