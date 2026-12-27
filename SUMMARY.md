# Candidate summary

27 December 2026

Nine transit signals found in TESS light curves of 125 stars with exactly one known planet or TOI,
in addition to that planet or TOI. None of them is listed as a TOI or community TOI (CTOI) on
ExoFOP. The search and the vetting tests are described in [REPORT.md](REPORT.md).

- TESS photometry is the only source of data. No signal is validated or confirmed.
- The work was done by an AI model (Claude) directed by a non-astronomer. It has not been reviewed
  by an expert.

All values are also in [results/candidates.csv](results/candidates.csv).

## Candidates

| TIC | Known planet or TOI | Disp. | P (d) | Rp (R⊕) | Teq (K) | Tmag | Teff (K) | Rs (R☉) |
|---|---|---|---|---|---|---|---|---|
| 459189798 | TOI-5777 b, 6.92 d | PC | 2.922 | 2.10 ± 0.28 | 892 | 11.9 | 4208 | 0.67 |
| 141524447 | TOI-7526.01, 33.02 d | PC | 9.160 | 2.29 ± 0.20 | 1108 | 11.0 | 6185 | 1.25 |
| 229155120 | TOI-7874.01, 29.54 d | PC | 7.735 | 2.88 ± 0.22 | 1079 | 11.4 | 5676 | 1.19 |
| 198206613 | TOI-1741.01, 10.94 d | PC | 198.3 | 1.51 ± 0.16 | 213 | 10.6 | 4324 | 0.61 |
| 468350765 | TOI-7155 b, 3.89 d | PC | 9.130 | 2.19 ± 0.20 | 668 | 11.8 | 4718 | 0.67 |
| 172463434 | TOI-7570.01, 11.81 d | PC | 5.195 | 3.29 ± 0.29 | 1125 | 11.2 | 5629 | 1.01 |
| 269130683 | TOI-7263.01, 49.21 d | APC | 81.46 | 12.6 +2.5/−1.2 | 623 | 10.8 | 6657 | 1.55 |
| 395745531 | TOI-7844.01, 20.26 d | APC | 51.42 | 2.60 ± 0.22 | 468 | 10.7 | 5364 | 0.86 |
| 260004324 | TOI-704 b, 3.81 d | APC | 2.473 | 0.47 ± 0.04 | 730 | 10.1 | 3596 | 0.50 |

Dispositions follow TFOPWG usage: PC planet candidate, APC ambiguous planet candidate. Stellar
parameters are from the TIC. Orbits are assumed to be circular; Teq is for zero albedo and full heat
redistribution.

![Folded transits](results/candidates.png)

*Folded and binned light curves (blue) and fitted models (orange).*

## Transit parameters

| TIC | P (d) | T0 (BTJD) | T14 (h) | Depth (ppm) | Rp/Rs | b |
|---|---|---|---|---|---|---|
| 459189798 | 2.922085 ± 0.000013 | 2701.9534 ± 0.0022 | 1.08 ± 0.14 | 735 ± 95 | 0.0289 ± 0.0028 | 0.87 +0.04/−0.07 |
| 141524447 | 9.16013 ± 0.00012 | 2800.1151 ± 0.0063 | 3.91 ± 0.36 | 317 ± 41 | 0.0168 ± 0.0012 | 0.49 +0.15/−0.25 |
| 229155120 | 7.73487 ± 0.00009 | 2174.3777 ± 0.0063 | 4.06 ± 0.25 | 570 ± 60 | 0.0222 ± 0.0013 | 0.32 ± 0.19 |
| 198206613 | 198.315 ± 0.004 | 2658.5254 ± 0.0098 | 7.73 ± 0.43 | 621 ± 72 | 0.0226 ± 0.0014 | 0.22 ± 0.16 |
| 468350765 | 9.12996 ± 0.00011 | 2223.2964 ± 0.0045 | 2.89 ± 0.18 | 1077 ± 115 | 0.0300 ± 0.0017 | 0.22 ± 0.16 |
| 172463434 | 5.19523 ± 0.00004 | 1948.3198 ± 0.0029 | 1.84 ± 0.15 | 832 ± 91 | 0.0300 ± 0.0021 | 0.85 ± 0.04 |
| 269130683 | 81.4630 ± 0.0004 | 3031.5374 ± 0.0040 | 5.84 ± 0.25 | 4139 ± 283 | 0.0745 +0.0150/−0.0063 | 0.94 ± 0.02 |
| 395745531 | 51.4171 ± 0.0008 | 2558.747 ± 0.012 | 5.70 ± 0.46 | 892 ± 101 | 0.0277 ± 0.0018 | 0.34 ± 0.21 |
| 260004324 | 2.473409 ± 0.000004 | 2559.9829 ± 0.0016 | 1.39 ± 0.09 | 83 ± 10 | 0.0086 ± 0.0006 | 0.47 +0.09/−0.15 |

T0 is BJD (TDB) − 2457000 near the middle of the data. The depth is the mid-transit depth of the
fitted model.

## Detection and false-positive probabilities

| TIC | Transits / sectors | SDE | Mean depth (ppm) | S/N | Mean depth in other sectors (ppm) | FPP | NFPP | Other detections |
|---|---|---|---|---|---|---|---|---|
| 459189798 | 60 / 10 | 15.6 | 613 ± 74 | 8.3 | – | 0.16 | 0.0091 | – |
| 141524447 | 23 / 13 | 14.3 | 314 ± 44 | 7.2 | – | 0.035 | 0.00056 | – |
| 229155120 | 12 / 5 | 19.3 | 560 ± 69 | 8.1 | 357 ± 73 | 0.027 | 0.0063 | – |
| 198206613 | 4 / 4 | 23.5 | 533 ± 76 | 7.0 | – | 0.055 | 0.00091 | SPOC |
| 468350765 | 12 / 5 | 21.3 | 889 ± 125 | 7.1 | 951 ± 121 | 0.027 | 0.0037 | RAVEN |
| 172463434 | 13 / 3 | 16.3 | 605 ± 81 | 7.5 | 369 ± 107 | 0.13 | 0.044 | RAVEN |
| 269130683 | 2 / 2 | – | 2808 ± 258 | 10.9 | 3375 ± 325 | 0.42 | 0.088 | – |
| 395745531 | 3 / 3 | 11.7 | 887 ± 170 | 5.2 | 743 ± 294 | 0.10 | 0.073 | – |
| 260004324 | 351 / 42 | 14.3 | 70 ± 12 | 6.0 | – | 0.13 | 0.014 | – |

SDE is the signal detection efficiency of the TLS search (TIC 269130683 was found as two single
transits). The mean depth is averaged over the transit duration, so it is smaller than the
mid-transit depth. Its error includes time-correlated noise; S/N is the ratio of the two. "Other
sectors" were not searched. FPP and NFPP were calculated with TRICERATOPS. No candidate meets the
thresholds for validation (FPP < 0.015 and NFPP < 0.001).

## Vetting tests

All nine signals pass the tests for transits of the known TOI, a secondary eclipse, transit shape,
consistency between sectors and centroid shifts. The results of the other tests are:

| TIC | Significance | Odd–even | Systematics | Ephemeris match | Inversion | Difference image |
|---|---|---|---|---|---|---|
| 459189798 | pass | pass | pass | pass | pass | pass |
| 141524447 | pass | pass | warn | pass | pass | pass |
| 229155120 | pass | pass | pass | pass | pass | pass |
| 198206613 | pass | – | pass | warn | warn | – |
| 468350765 | warn | pass | warn | pass | pass | warn |
| 172463434 | pass | pass | pass | pass | pass | pass |
| 269130683 | pass | – | warn | warn | – | pass |
| 395745531 | warn | – | pass | pass | pass | warn |
| 260004324 | warn | pass | pass | pass | pass | – |

A dash means that there are too few transits for the test or that the signal is too weak for it. The
warnings mean:

- Significance: the mean depth is between 5σ and 7σ if the scatter between transits is included.
- Systematics: the period is close to a third or three times the length of a TESS sector (27.4 d).
- Ephemeris match: there is an eclipsing binary with another period within 3′.
- Inversion: the inverted light curve has a stronger peak.
- Difference image: a neighbouring star that could produce the depth is not excluded.

All criteria are listed in [Section 4 of the report](REPORT.md#4-vetting). Diagnostic plots are in
`results/<TIC>/vetting.png`.

## Notes

**Planet candidates without a previous detection**

- **TIC 459189798.** The depth increases from 528 ± 80 ppm (sectors 19 to 60) to 1119 ± 215 ppm
  (sectors 73 and 74; 2.6σ), which is not expected for a planet. The source is at the position of
  the target in both parts.
- **TIC 141524447.** Also deeper in the later sectors (505 ± 89 against 254 ± 50 ppm), but not
  significantly in the difference images. The period is close to a third of the sector length, but
  the transits fall at different phases of the spacecraft orbit. The CTOI listed for this star is
  the 33.02 d signal.
- **TIC 229155120.** Detected at 4.9σ in five sectors that were not searched.

**Planet candidates detected before, but not listed as TOI or CTOI**

- **TIC 198206613.** SPOC TCE (MES 7.6 to 9.0) with a centroid offset towards the red giant TIC
  198206610 at 93″. The pixel data exclude the giant as the source. The eclipsing binary TIC
  198206622 (P = 202.7 d, 126″ away) is not in eclipse at the transit times. The inverted light
  curve has a peak of higher S/N, but lower SDE, at P = 809 d.
- **TIC 468350765.** RAVEN detection that was not vetted. Detected at 7.9σ in seven sectors that
  were not searched. The period is close to a third of the sector length, but the transits fall at
  different phases of the spacecraft orbit. A star of Tmag 18.3 at 3″ is not excluded.
- **TIC 172463434.** RAVEN vetted candidate. The TLS S/N of 6.96 is just below the threshold of 7.
  Detected at 3.5σ in five sectors that were not searched.

**Ambiguous planet candidates**

- **TIC 269130683.** Two single transits in the searched data (sectors 15 and 54) and two in sectors
  that were not searched (75 and 81) fix the period. It is three times the mean spacing of the
  sectors, but the alias of 27.15 d, which would be expected for a systematic effect, is excluded.
  The transit is grazing, so a brown dwarf or low-mass star is possible. Radial velocities would
  distinguish between a planet and a binary. Next transits: 2027-01-10 21:52, 2027-04-02 08:57,
  2027-06-22 19:59 UT (±0.2 h). The two eclipsing binaries at 141″ and 151″ have periods of 0.30 and
  4.07 d.
- **TIC 395745531.** Three transits, and one in a sector that was not searched. The TLS period of
  25.71 d is disfavoured at 3.1σ because the intermediate transits are missing. Three nearby stars
  are not excluded, among them TIC 395745533 (Tmag 15.3, 13″ away).
- **TIC 260004324.** Low significance. Not detected in the difference images or by the SPOC
  multi-sector searches.
