# A search for additional transiting planets in 125 TESS systems

27 December 2026. Candidate parameters and vetting results are tabulated in
[SUMMARY.md](SUMMARY.md); machine-readable tables are in [results/](results/README.md).

**Abstract.** Public light curves from TESS (Ricker et al. 2015) of 125 stars that host exactly one
TESS Object of Interest (TOI; Guerrero et al. 2021) were searched for additional transit signals.
The transits of the known TOI were masked, and the remaining light curve was searched with transit
least squares and with a matched filter for single transits. The search produced 177
threshold-crossing events (TCEs). After vetting, six planet candidates (PC) and three ambiguous
planet candidates (APC) remain, with periods of 2.5 to 198 d. Three of the nine have been detected
before by SPOC or RAVEN; none is a TOI or community TOI. All results rest on TESS photometry alone.
No candidate is statistically validated or confirmed.

The search, the vetting and this text were produced by an AI model (Claude) directed by a
non-astronomer. They have not been reviewed by an expert. Nothing has been submitted to ExoFOP or to
any other catalogue.

## 1. Targets

Targets were selected from the ExoFOP TOI table of 2026-12-17 (8183 TOIs of 7841 stars):

| Criterion | Stars |
|---|---|
| Exactly one TOI | 7577 |
| TFOPWG disposition CP, KP or PC | 5647 |
| Tmag < 12 | 2488 |
| Period, epoch, duration and depth of the TOI available | 2426 |
| No more than one confirmed planet in the NASA Exoplanet Archive (Christiansen et al. 2025) | 2324 |
| No community TOI (CTOI) at another period | 2305 |
| TOI observed in at least three sectors | 1595 |

Two samples were drawn from this list. They are given in [targets.csv](targets.csv).

- **2-min sample (25 stars).** The stars with the most sectors of SPOC 2-min data: 41 to 45 sectors,
  median Tmag 10.0.
- **FFI sample (100 stars).** Stars with at most two sectors of 2-min data and with full-frame-image
  (FFI) light curves from TESS-SPOC: 2 to 35 sectors (median 5), median Tmag 10.7.

## 2. Light curves

The search used PDCSAP flux from SPOC (2-min cadence; Jenkins et al. 2016) or TESS-SPOC (FFI
cadence; Caldwell et al. 2020), obtained from MAST. Cadences flagged by the default Lightkurve
quality mask were removed and every sector was divided by its median. Known transits were masked
over 1.5 times their duration. Stellar variability and residual systematics were removed with a
biweight filter with a 1.5 d window (Wōtan; Hippke et al. 2019), applied separately to every
continuous segment. The first and last 0.25 d of each segment (0.5 d for FFI data) were discarded,
and upward outliers were clipped at 4σ. The light curves were binned to 10 min; FFI data with 30-min
cadence were used unbinned.

Three further data sets were used to test the signals: light curves from the Quick-Look Pipeline
(QLP; Huang et al. 2020a, b), 2-min light curves of the FFI sample, and aperture photometry on FFI
cutouts (TESScut) for sectors without a light curve from any pipeline.

## 3. Transit search

**Periodic signals.** Transit least squares (TLS; Hippke & Heller 2019) was run with the stellar
radius, mass and limb darkening from the TESS Input Catalog (TIC; Stassun et al. 2019), for periods
from 0.5 d to half of the time baseline. A TCE requires a signal detection efficiency SDE > 9, S/N >
7 and at least three transits. The strongest peak was recorded separately in two period ranges,
divided at the period for which about eight transits fall on data, because long-period peaks built
from two to four unrelated events can otherwise hide a weaker signal with many transits. Peaks were
masked and the search was repeated up to three times (up to six times for FFI data, if a peak
contained only one or two transits). Signals with S/N < 7 were kept if the RAVEN catalogue (Lafarga
et al. 2026) lists them; this applies to one star.

**Single transits.** The detrended light curves were searched with box-shaped matched filters of 1
to 12 h. The noise was measured from the scatter of the same statistic over the sector. Events with
S/N ≥ 7 are TCEs. At most ten per star were vetted.

## 4. Vetting

| Test | Fail | Warn |
|---|---|---|
| Known TOI (`period_alias`) | Period is a low-order ratio of the TOI period and the epochs coincide | |
| Significance (`transit_snr`) | Mean depth of the individual transits < 5σ | < 7σ |
| Odd–even (`odd_even`) | Depths differ by > 3σ | |
| Secondary eclipse (`secondary`) | > 3σ at phase 0.5, or 2.5σ above the noise expectation (at least 4.5σ) at any other phase | |
| Shape (`shape`) | Grazing (V-shaped) fit preferred by Δχ² > 9, or Rp/Rs > 0.25 | Stellar density from the transit more than a factor of 2 from the TIC value (Δχ² > 9) |
| Sector consistency (`sector_consistency`) | One sector or one transit contributes > 50 % of the signal | Depths inconsistent between sectors, or only one sector |
| Systematics (`systematics`) | > 50 % of the signal within 0.1 d of momentum dumps or 0.5 d of segment edges | Period near a multiple or simple fraction of the spacecraft orbit, the sector length, 1 d or 1 yr |
| Centroid (`centroid`) | In-transit shift of the flux-weighted centroid > 3σ and larger than for a source on the target | |
| Ephemeris match (`ephemeris_match`) | Same period as a TOI, CTOI or variable star within 3′ (ExoFOP; VSX, Watson et al. 2006; Prša et al. 2022; Mowlavi et al. 2023) | Eclipsing binary at another period within 3′ |
| Inversion (`inversion`; Thompson et al. 2018) | | Not stronger than the strongest peak in the inverted light curve |
| Difference image (`difference_image`) | Source more than 3σ from the target | Neighbour that could produce the depth not excluded at 3σ |
| TRICERATOPS (`triceratops`) | FPP > 0.5 or NFPP > 0.1 | FPP ≥ 0.015 or NFPP ≥ 0.001 |

Single transits were tested in the same way where possible, and also for complete data coverage,
presence in SAP flux, changes of the sky background, events at the same time in other targets, and
events of similar strength in the same sector.

**Difference images.** Out-of-transit minus in-transit images from the target pixel files of up to
ten sectors were fitted jointly with a point source. Uncertainties come from control images made at
times without a transit. The position is evaluated only if the source is detected at 4σ.

**False-positive probabilities.** FPP and nearby FPP (NFPP) were calculated with TRICERATOPS
(Giacalone et al. 2021) for signals that failed no other test, with the photometric apertures of up
to three sectors and TRILEGAL star counts (Girardi et al. 2005). The values are the mean and scatter
of five runs of 10⁶ draws (10⁵ for some of the rejected signals).

**Review.** Signals without a failed test, and those worth a comment for another reason, were
examined individually; the outcome is in [dispositions.csv](dispositions.csv). Dispositions follow
TFOPWG usage: PC, APC, FP (astrophysical false positive) and FA (false alarm: noise, systematics or
stellar variability). TOI marks a detection of the known TOI itself.

**Transit fits.** Candidates were fitted with a limb-darkened transit model (batman; Kreidberg 2015)
on a circular orbit with emcee (Foreman-Mackey et al. 2013), with a prior on the stellar density
from the TIC and Gaussian priors (σ = 0.1) on the limb-darkening coefficients. Photometric errors
were scaled for time-correlated noise (Pont et al. 2006). For TIC 269130683 the QLP light curves of
sectors 75 and 81 were added, and only 0.25 d were discarded at the ends of the segments, because
the transit in sector 81 begins 0.3 d after a gap. The candidate tables give the mid-transit depths
of these fits. The depths quoted in the text of Section 6 are means over the transit duration, which
are smaller; their errors include time-correlated noise.

## 5. Validation of the pipeline

| Test | Result |
|---|---|
| Recovery of eight known TOIs that were not masked (four per sample) | 8 of 8, SDE 19 to 142 |
| Injected periodic transits, expected S/N ≥ 12 | 46 of 46 recovered |
| Injected periodic transits, expected S/N 7 to 12 | 3 of 13 recovered |
| Injected periodic transits, expected S/N < 7 | 1 of 22 recovered |
| Simulated planet and eclipsing binaries through the light-curve tests | 9 of 9 expected results |
| Difference images, source injected 41″ from the target | Rejected in 8 of 8 cases |
| Difference images, source injected 21″ from the target | Rejected in 12 of 16 cases; 3 passed, 1 not detected |
| Difference images, source injected on the target | Never rejected; detected in 4 of 8 cases |
| Difference images, no source injected | No detection in 8 cases |
| Depth of known TOIs after sector 60 relative to earlier sectors (FFI sample) | 0.99 ± 0.01 (68 TOIs) |

![Detection efficiency](results/validation/detection_efficiency.png)

All injected signals with S/N ≥ 12 were recovered; most signals between the threshold and S/N 12 are
missed. In 432 injections of single transits, the smallest depth recovered in more than half of the
cases was 600 ppm at Tmag 8.7 and 9.4 and 2500 ppm at Tmag 11.5. The difference images do not
reliably separate the target from a source one TESS pixel (21″) away.

## 6. Results

### 6.1 Threshold-crossing events

The search gave 114 periodic and 63 single-transit TCEs in 65 of the 125 stars
([tce_table.csv](results/tce_table.csv)). 155 failed at least one test. Most failures are due to low
significance once the scatter between transits is included, to transits next to momentum dumps or
data gaps, and to stellar variability. Eight single events of TIC 177308364, a variable star with
more than ten events, were not vetted.

| Disposition | Periodic | Single |
|---|---|---|
| PC | 6 | 0 |
| APC | 2 | 2 |
| FP | 36 | 12 |
| FA | 65 | 31 |
| Known TOI | 5 | 10 |
| Not vetted | 0 | 8 |

### 6.2 Candidates

#### Planet candidates without a previous detection

**TIC 459189798, 2.922 d (TOI-5777; planet b at 6.917 d).** 60 transits in ten sectors, 613 ± 74
ppm. The ephemeris from sectors 19 to 60 predicts the transits in sectors 73 and 74 to within 0.2 h.
The depth is 528 ± 80 ppm in sectors 19 to 60 and 1119 ± 215 ppm in sectors 73 and 74 (938 ± 180 ppm
in the 2-min light curves). This increase (2.6σ) is not expected for a planet, and the known TOIs do
not show it (Section 5). It is also present in the difference images (496 ± 97 and 1045 ± 220 ppm),
with the source at the position of the target in both parts. RAVEN, which validated planet b with
data up to sector 55, does not list the signal.

**TIC 141524447, 9.160 d (TOI-7526; TOI-7526.01 at 33.02 d).** 23 transits in 13 sectors, 314 ± 44
ppm, and 294 ± 59 ppm in QLP light curves. The ephemeris from sectors 19 to 60 predicts the transits
in sectors 73 to 86. Here, too, the depth is larger in the later sectors (505 ± 89 against 254 ± 50
ppm, 2.5σ), but not significantly in the difference images (385 ± 128 against 298 ± 66 ppm). The
period is close to a third of the sector length (27.4 d), but the transits fall at different phases
of the spacecraft orbit.

**TIC 229155120, 7.735 d (TOI-7874; TOI-7874.01 at 29.54 d).** 12 transits in five sectors, 560 ± 69
ppm. Ten transits in five sectors that were not searched (96, 97, 104, 105 and 106) have a mean
depth of 357 ± 73 ppm (4.9σ), 2.0σ below the depth in the searched sectors.

#### Planet candidates detected before, but not listed as TOI or CTOI

**TIC 198206613, 198.3 d (TOI-1741; TOI-1741.01 at 10.94 d).** Four complete transits in sectors 20,
49, 57 and 78, 533 ± 76 ppm, and one partial transit in sector 86. The SPOC multi-sector searches
list the same signal as TCE 2 (sectors 14–60, 14–78 and 14–86; MES 9.0, 8.4 and 7.6), with centroid
offsets of 37 ± 3″ to 80 ± 26″ towards the red giant TIC 198206610 (Tmag 9.9, 93″ away). The
variability of the giant (about 0.1 %) can explain these offsets. The giant shows no repeated
decrease at the transit times, and its light changes the measured depth by less than 30 ppm. A fit
to the pixel data that includes its variability places the source 3″ to 6″ from the target and
excludes the giant (Δχ² > 30; [neighbours.json](results/198206613/neighbours.json)). The eclipsing
binary TIC 198206622 (Tmag 12.1, 126″ away) has a similar period of 202.7 d, but its light curve
shows no eclipse at the transit times. The star TIC 198206614 (Tmag 17.1, 7″ away) is not excluded;
it would need eclipses of 22 %. The inverted light curve has a peak at P = 809 d with a higher S/N
than the signal (16.0 against 10.3 in the TLS search), but a lower SDE (16.9 against 23.5). The
insolation is 0.34 times that of Earth.

**TIC 468350765, 9.130 d (TOI-7155; planet b at 3.895 d).** 12 transits in five sectors, 889 ± 125
ppm. 13 transits in seven sectors that were not searched have a mean depth of 951 ± 121 ppm (7.9σ).
RAVEN lists the signal as a detection (candidate 2) that was not vetted. The period is close to a
third of the sector length, but the transits fall at different phases of the spacecraft orbit. A
star of Tmag 18.3 at 3″ cannot be separated from the target; it would need eclipses of 34 %.

**TIC 172463434, 5.195 d (TOI-7570; TOI-7570.01 at 11.81 d).** 13 transits in three sectors, 605 ±
81 ppm. The TLS S/N of 6.96 is below the threshold; the signal was included because RAVEN lists it
as a vetted candidate. 17 transits in five sectors that were not searched have a mean depth of 369 ±
107 ppm (3.5σ), 1.8σ below the depth in the searched sectors.

#### Ambiguous planet candidates

**TIC 269130683, 81.46 d (TOI-7263; TOI-7263.01 at 49.21 d).** The search found two single transits
with a mean depth of 2808 ± 258 ppm, in sectors 15 and 54, separated by 1059.015 d. Of the 105
period aliases longer than 10 d, 102 are excluded because no transit is present at a predicted time.
Of the remaining three (81.46, 212 and 1059 d), only the shortest predicts transits in sectors that
were not searched, 75 and 81, and the QLP light curves show both (3375 ± 325 ppm). The transit in
sector 75 falls near a maximum of the scattered light, but the one in sector 81 does not. The period
is three times the mean spacing of the sectors, so all transits fall at about the same time within a
sector; the alias of 27.15 d, which would be expected for a systematic effect, is excluded. The
transit is grazing (b = 0.94 ± 0.02), so the radius is poorly constrained, Rp = 12.6 +2.5/−1.2 R⊕,
and a brown dwarf or low-mass star is possible. TRICERATOPS gives FPP = 0.42 ± 0.03, mainly for
eclipsing binaries at twice the period or with an unresolved companion. NFPP = 0.09 ± 0.01 comes
from TIC 269130622, which the difference images exclude. Radial velocities would distinguish between
a planet and a binary. The next transits are centred on 2027-01-10 21:52, 2027-04-02 08:57 and
2027-06-22 19:59 UT (±0.2 h).

**TIC 395745531, 51.42 d (TOI-7844; TOI-7844.01 at 20.26 d).** Three transits in sectors 12, 38 and
65, 887 ± 170 ppm, and one in sector 93, which was not searched (743 ± 294 ppm). TLS gave half of
this period (25.71 d). The longer period is adopted because the intermediate transits are missing:
the mean QLP depth is 955 ± 189 ppm at the transit times and 203 ± 148 ppm halfway between them, a
difference of 3.1σ. Three stars that could produce the depth are not excluded, among them TIC
395745533 (Tmag 15.3, 13″ away), which would need eclipses of 6 %.

**TIC 260004324, 2.473 d (LHS 1815, TOI-704; planet b at 3.814 d, Gan et al. 2020).** 351 transits
in 42 sectors, 70 ± 12 ppm. The source is not detected in the difference images (2.7σ), and ten SPOC
multi-sector searches do not list the signal. The radius would be 0.47 ± 0.04 R⊕.

### 6.3 Rejected signals that passed the automated tests

| TIC | P (d) | Depth (ppm) | Reason |
|---|---|---|---|
| 141770198 | 247.0 | 149 ± 27 | Three events of unequal depth; stronger peak in the inverted light curve |
| 198360694 | 36.99 | 256 ± 48 | Stronger peak in the inverted light curve |
| 380671216 | 5.576 | 321 ± 55 | S/N 7.1, but up to 7.5 for boxes at other periods |
| 6785559 | single | 985 ± 137 | Not present in QLP (194 ± 176 ppm) or cutout photometry (408 ± 178 ppm) |

The reasons for all other reviewed signals are given in `dispositions.csv`.

### 6.4 Known TOIs

Four TCEs concern the known TOI and suggest that it may be a false positive:

| TOI | TIC | Observation |
|---|---|---|
| 5122.01 | 116668723 | Secondary eclipse of 458 ± 53 ppm at phase 0.55 |
| 3128.01 | 453677947 | Variability at half the TOI period |
| 7733.01 | 296882354 | Variability at 1.188 d, close to the TOI period of 1.184 d |
| 7050.01 | 50592053 | Variability at half the TOI period, as expected for ellipsoidal variation |

## 7. Limitations

- TESS is the only source of data. There is no ground-based photometry, high-resolution imaging or
  spectroscopy. Sources within about 10″ of the target cannot be separated from it.
- Eight of the nine signals have S/N between 5 and 9, close to the detection threshold.
- The FPP of every candidate is above the validation threshold of 0.015.
- Stellar parameters are those of the TIC.
- Novelty was checked against the ExoFOP TOI and CTOI tables (2026-12-27), the NASA Exoplanet
  Archive, the SPOC and TESS-SPOC Data Validation reports at MAST and the RAVEN catalogue, but not
  against unpublished work.

## 8. Reproducing the results

The installation and a search of other stars are described in [README.md](README.md#usage). The
results in this repository were produced with:

```bash
python scripts/03_search.py
python scripts/04_vet.py
python scripts/duotransit_period.py --tic 269130683 --events 1728.128 2787.143 --duration 4.76 --cutouts 74 75 81 82
python scripts/04_vet.py --tics 269130683 --tce 1+2 --period 81.4637 --t0 1728.128 --duration 4.76
python scripts/04_vet.py --tics 395745531 --tce 2 --period 51.4187 --t0 1633.22 --duration 4.3
python scripts/05_fit.py
python scripts/05_fit.py --tics 269130683 --qlp 75 81 --edge-cut 0.25
python scripts/06_independent_data.py
python scripts/06_independent_data.py --tics 269130683 --edge-cut 0.25
python scripts/neighbour_198206613.py
python scripts/07_tables_and_figures.py
python scripts/02_validate.py all
```

Downloads and intermediate products are stored in `data/`, which is not part of the repository. The
target list was made with `01_select_targets.py`. The counting of sectors in this script was
corrected after the search; it now returns 20 of the 25 stars of the 2-min sample and 92 of the 100
stars of the FFI sample.

## Acknowledgements

This paper includes data collected with the TESS mission, obtained from the MAST data archive at the
Space Telescope Science Institute (STScI). Funding for US Institutions for the TESS mission is
provided by the NASA Explorer Program. STScI is operated by the Association of Universities for
Research in Astronomy, Inc., under NASA contract NAS5–26555.

This research has made use of the Exoplanet Follow-up Observation Program (ExoFOP; DOI:
[10.26134/ExoFOP5](https://doi.org/10.26134/ExoFOP5)) website, which is operated by the California
Institute of Technology, under contract with the National Aeronautics and Space Administration under
the Exoplanet Exploration Program.

This research has made use of the NASA Exoplanet Archive, which is operated by the California
Institute of Technology, under contract with the National Aeronautics and Space Administration under
the Exoplanet Exploration Program.

We acknowledge the use of TESS High Level Science Products (HLSP) produced by the Quick-Look
Pipeline (QLP; DOI: [10.17909/t9-r086-e880](https://doi.org/10.17909/t9-r086-e880)) at the TESS
Science Office at MIT and by TESS-SPOC (DOI:
[10.17909/t9-wpz1-8s54](https://doi.org/10.17909/t9-wpz1-8s54)), which are publicly available from
the Mikulski Archive for Space Telescopes (MAST).

Software: Astrocut (Brasseur et al. 2019), Astropy (Astropy Collaboration et al. 2022), Astroquery
(Ginsburg et al. 2019), batman (Kreidberg 2015), emcee (Foreman-Mackey et al. 2013), Lightkurve
(Lightkurve Collaboration et al. 2018), Matplotlib (Hunter 2007), NumPy (Harris et al. 2020),
pandas, SciPy (Virtanen et al. 2020), Transit Least Squares (Hippke & Heller 2019), TRICERATOPS
(Giacalone et al. 2021), Wōtan (Hippke et al. 2019).

## References

- Astropy Collaboration et al. 2022, ApJ, 935, 167,
  [doi:10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Brasseur, C. E., et al. 2019, Astrocut, Astrophysics Source Code Library,
  [ascl:1905.007](https://ascl.net/1905.007)
- Caldwell, D. A., et al. 2020, RNAAS, 4, 201,
  [doi:10.3847/2515-5172/abc9b3](https://doi.org/10.3847/2515-5172/abc9b3)
- Christiansen, J. L., et al. 2025, PSJ, 6, 186,
  [doi:10.3847/PSJ/ade3c2](https://doi.org/10.3847/PSJ/ade3c2)
- Foreman-Mackey, D., et al. 2013, PASP, 125, 306,
  [doi:10.1086/670067](https://doi.org/10.1086/670067)
- Gan, T., et al. 2020, AJ, 159, 160,
  [doi:10.3847/1538-3881/ab775a](https://doi.org/10.3847/1538-3881/ab775a)
- Giacalone, S., et al. 2021, AJ, 161, 24,
  [doi:10.3847/1538-3881/abc6af](https://doi.org/10.3847/1538-3881/abc6af)
- Ginsburg, A., et al. 2019, AJ, 157, 98,
  [doi:10.3847/1538-3881/aafc33](https://doi.org/10.3847/1538-3881/aafc33)
- Girardi, L., et al. 2005, A&A, 436, 895,
  [doi:10.1051/0004-6361:20042352](https://doi.org/10.1051/0004-6361:20042352)
- Guerrero, N. M., et al. 2021, ApJS, 254, 39,
  [doi:10.3847/1538-4365/abefe1](https://doi.org/10.3847/1538-4365/abefe1)
- Harris, C. R., et al. 2020, Nature, 585, 357,
  [doi:10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2)
- Hippke, M., & Heller, R. 2019, A&A, 623, A39,
  [doi:10.1051/0004-6361/201834672](https://doi.org/10.1051/0004-6361/201834672)
- Hippke, M., et al. 2019, AJ, 158, 143,
  [doi:10.3847/1538-3881/ab3984](https://doi.org/10.3847/1538-3881/ab3984)
- Huang, C. X., et al. 2020a, RNAAS, 4, 204,
  [doi:10.3847/2515-5172/abca2e](https://doi.org/10.3847/2515-5172/abca2e)
- Huang, C. X., et al. 2020b, RNAAS, 4, 206,
  [doi:10.3847/2515-5172/abca2d](https://doi.org/10.3847/2515-5172/abca2d)
- Hunter, J. D. 2007, Comput. Sci. Eng., 9, 90,
  [doi:10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55)
- Jenkins, J. M., et al. 2016, Proc. SPIE, 9913, 99133E,
  [doi:10.1117/12.2233418](https://doi.org/10.1117/12.2233418)
- Kreidberg, L. 2015, PASP, 127, 1161, [doi:10.1086/683602](https://doi.org/10.1086/683602)
- Lafarga, M., et al. 2026, MNRAS,
  [doi:10.1093/mnras/stag512](https://doi.org/10.1093/mnras/stag512)
- Lightkurve Collaboration et al. 2018, Astrophysics Source Code Library,
  [ascl:1812.013](https://ascl.net/1812.013)
- Mowlavi, N., et al. 2023, A&A, 674, A16,
  [doi:10.1051/0004-6361/202245330](https://doi.org/10.1051/0004-6361/202245330)
- Pont, F., et al. 2006, MNRAS, 373, 231,
  [doi:10.1111/j.1365-2966.2006.11012.x](https://doi.org/10.1111/j.1365-2966.2006.11012.x)
- Prša, A., et al. 2022, ApJS, 258, 16,
  [doi:10.3847/1538-4365/ac324a](https://doi.org/10.3847/1538-4365/ac324a)
- Ricker, G. R., et al. 2015, JATIS, 1, 014003,
  [doi:10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003)
- Stassun, K. G., et al. 2019, AJ, 158, 138,
  [doi:10.3847/1538-3881/ab3467](https://doi.org/10.3847/1538-3881/ab3467)
- Thompson, S. E., et al. 2018, ApJS, 235, 38,
  [doi:10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
- Virtanen, P., et al. 2020, Nature Methods, 17, 261,
  [doi:10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2)
- Watson, C. L., Henden, A. A., & Price, A. 2006, Society for Astronomical Sciences Annual
  Symposium, 25, 47
