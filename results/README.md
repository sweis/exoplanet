# Results

| Path | Content |
|---|---|
| `candidates.csv` | Parameters of the nine candidates, one row each |
| `candidates.png` | Folded transits of the nine candidates with the fitted models |
| `tce_table.csv` | All threshold-crossing events (TCEs) with the result of every vetting test |
| `<TIC>/parameters.json` | Fitted and derived parameters with asymmetric uncertainties, stellar parameters |
| `<TIC>/vetting.json` | Vetting tests, individual transit times and depths, detections by other pipelines, tests with other data |
| `<TIC>/lightcurve.png` | Normalised, detrended and masked light curve |
| `<TIC>/vetting.png` | Folded transit, odd and even transits, full orbit, periodogram, depth per sector, depth in subsets and other data, difference image |
| `269130683/period_aliases.csv`, `transits.csv` | Periods allowed by the separation of the two transits found in the search; depth at every predicted transit time |
| `198206613/neighbour.json`, `neighbour.png` | Test of a bright neighbouring star as the source of the signal |
| `validation/` | Injection-recovery tests and tests of the vetting procedure |

Times are BJD (TDB); BTJD = BJD - 2457000.

## candidates.csv

Parameter names and units follow the ExoFOP planet-parameter template. Values are
posterior medians, uncertainties half the 68 % interval.

| Column | Unit | Meaning |
|---|---|---|
| `tic`, `toi_of_known_planet` | | Target, and the TOI that was known before this search |
| `disp` | | Disposition: PC planet candidate, APC ambiguous planet candidate |
| `period`, `epoch` | d, BJD | Period and mid-transit time near the middle of the data |
| `depth` | ppm | Depth of the fitted model at mid-transit |
| `duration` | h | First to fourth contact |
| `inc`, `imp` | deg, | Inclination, impact parameter |
| `r_planet`, `ar_star` | | Rp/Rs, a/Rs |
| `radius` | Earth radii | Planet radius |
| `temp`, `insol` | K, Earth | Equilibrium temperature (zero albedo, full heat redistribution), insolation |
| `sma` | au | Semi-major axis |
| `*_unc`, `*_err` | | Uncertainty of the preceding quantity |
| `st_tmag`, `st_teff`, `st_rad`, `st_mass` | mag, K, solar | Stellar parameters from the TIC |
| `n_transits`, `sectors` | | Transits and sectors used in the fit |
| `sde`, `snr_tls` | | Signal detection efficiency and S/N of the TLS search |
| `snr` | | S/N of the mean depth of all transits in the searched data, including time-correlated noise |
| `fpp`, `nfpp` | | False-positive probability and nearby false-positive probability from TRICERATOPS |
| `depth_new_data`, `sectors_new_data` | ppm | Mean depth in sectors that were not searched |
| `other_detections` | | SPOC or RAVEN detections of the same signal |

## tce_table.csv

| Column | Unit | Meaning |
|---|---|---|
| `tic`, `toi`, `sample`, `tce` | | Target, its TOI, sample (`2min` or `ffi`), number of the TCE; `1+2` is a signal made up of two single transits |
| `kind` | | `periodic` or `single` (single transit) |
| `period_d`, `t0_btjd`, `duration_h` | d, d, h | Period, mid-transit time, duration of the box |
| `depth_ppm` | ppm | Mean depth inside the box (smaller than the fitted mid-transit depth in `candidates.csv`) |
| `sde`, `snr`, `n_transits` | | Signal detection efficiency and S/N of the search, number of transits |
| `disposition` | | PC, APC, FP astrophysical false positive, FA false alarm (noise, systematics, stellar variability), TOI the known TOI again |
| `flags` | | NT not transit-like, SS stellar eclipse, CO centroid offset, EC ephemeris match (as in the Kepler KOI tables) |
| `fpp`, `nfpp` | | TRICERATOPS, calculated if no light-curve or pixel test failed |
| `period_alias` ... `periodic_overlap` | | Test results: pass, warn, fail or n/a; the tests are described in [REPORT.md](../REPORT.md#4-vetting) |
| `comment` | | Reason for the disposition |

## validation/

| File | Content |
|---|---|
| `known_planets.csv` | Recovery of known TOIs that were not masked |
| `injections_periodic.csv` | Injected periodic transits: expected S/N and result of the search |
| `injections_single.csv` | Injected single transits |
| `vetting_tests.csv` | Simulated planets and eclipsing binaries passed through the light-curve tests |
| `difference_images.csv` | Signals injected into the pixel data on and off the target |
| `toi_depths.csv` | Depths of the known TOIs of the FFI sample up to and after sector 60 |
| `detection_efficiency.png` | Recovery against expected S/N (periodic) and depth (single transits) |
