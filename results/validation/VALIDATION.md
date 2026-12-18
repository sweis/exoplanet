# Phase 2 validation

## Blind recovery of the known planets (no mask)

| target | catalog P (d) | TLS P (d) | dP/P | T0 offset (min) | SDE | S/N | depth cat / TLS (ppm) | duration cat / TLS (h) | transits | recovered |
|---|---|---|---|---|---|---|---|---|---|---|
| TIC 198356533 (TOI-1437, Tmag 8.7) | 18.840891 | 18.841151 | +1.4e-05 | -20 | 130 | 41.1 | 331 / 286 | 5.76 / 5.81 | 43 | yes |
| TIC 260708537 (TOI-486, Tmag 9.4) | 1.744698 | 1.744695 | -2.1e-06 | +4 | 142 | 24.3 | 160 / 152 | 1.09 / 1.24 | 551 | yes |
| TIC 391904697 (TOI-705, Tmag 11.5) | 47.019637 | 47.019851 | +4.5e-06 | -12 | 91 | 22.4 | 1252 / 1066 | 5.87 / 7.26 | 24 | yes |
| TIC 349095149 (TOI-1221, Tmag 10.1) | 91.682783 | 91.682304 | -5.2e-06 | -13 | 122 | 24.7 | 713 / 574 | 9.75 / 9.02 | 10 | yes |

## Periodic injection-recovery

Transits (batman, b = 0.3, circular, TIC stellar density, TESS limb darkening) were injected into the stitched PDCSAP flux *before* detrending and the full pipeline was run with the known planet masked. *Recovered* = TLS period within 1 % of the injected period, epoch within one duration, SDE > 9, S/N > 7 and >= 3 transits, found in the first or second TLS iteration. *Expected S/N* is the white-noise S/N of the injected depth from the 10-min scatter and the number of in-transit points. Cells with expected S/N < 3 were not run and are counted as missed. The injection phase is fixed per (target, period), so depths are compared like for like.

![grid](injection_periodic_grid.png)

![vs snr](injection_periodic_vs_snr.png)


**TIC 198356533 (TOI-1437, Tmag 8.7)** - 10-min scatter 245 ppm

| P (d) | depth (ppm) | transits | expected S/N | result | rec. P (d) | SDE | S/N | rec. depth (ppm) | depth surviving detrend (ppm) |
|---|---|---|---|---|---|---|---|---|---|
| 1.7 | 40 | 512 | 13.9 | recovered | 1.7000 | 19.2 | 8.4 | 33 | 37 |
| 1.7 | 100 | 512 | 34.9 | recovered | 1.7000 | 124.8 | 27.6 | 91 | 100 |
| 1.7 | 250 | 512 | 87.5 | recovered | 1.7000 | 152.5 | 76.0 | 251 | 260 |
| 1.7 | 600 | 512 | 211.0 | recovered | 1.7000 | 164.9 | 190.9 | 631 | 640 |
| 7.3 | 40 | 131 | 9.0 | found, below threshold | 7.3000 | 11.7 | 6.9 | 36 | 36 |
| 7.3 | 100 | 131 | 22.5 | recovered | 7.3000 | 83.2 | 18.1 | 96 | 97 |
| 7.3 | 250 | 131 | 56.5 | recovered | 7.3000 | 140.8 | 46.9 | 251 | 250 |
| 7.3 | 600 | 131 | 136.2 | recovered | 7.3000 | 143.7 | 116.1 | 620 | 615 |
| 31.1 | 40 | 32 | 5.5 | missed | - | - | - | - | 54 |
| 31.1 | 100 | 32 | 13.9 | recovered | 31.0992 | 37.6 | 11.9 | 107 | 111 |
| 31.1 | 250 | 32 | 34.9 | recovered | 31.0992 | 117.1 | 28.7 | 251 | 252 |
| 31.1 | 600 | 32 | 84.1 | recovered | 31.1007 | 127.5 | 65.5 | 565 | 594 |
| 97.3 | 40 | 9 | 3.5 | missed | - | - | - | - | 61 |
| 97.3 | 100 | 9 | 8.9 | recovered | 97.3044 | 9.4 | 7.1 | 105 | 112 |
| 97.3 | 250 | 9 | 22.3 | recovered | 97.2976 | 58.7 | 16.3 | 216 | 239 |
| 97.3 | 600 | 9 | 53.6 | recovered | 97.2976 | 101.7 | 40.1 | 528 | 547 |
| 211.7 | 40 | 4 | 2.8 | not run (missed) | - | - | - | - | 38 |
| 211.7 | 100 | 4 | 7.0 | missed | - | - | - | - | 82 |
| 211.7 | 250 | 4 | 17.5 | recovered | 211.6961 | 24.1 | 10.8 | 182 | 199 |
| 211.7 | 600 | 4 | 42.1 | recovered | 211.6961 | 61.5 | 28.1 | 457 | 477 |

**TIC 260708537 (TOI-486, Tmag 9.4)** - 10-min scatter 352 ppm

| P (d) | depth (ppm) | transits | expected S/N | result | rec. P (d) | SDE | S/N | rec. depth (ppm) | depth surviving detrend (ppm) |
|---|---|---|---|---|---|---|---|---|---|
| 1.7 | 40 | 560 | 7.0 | missed | - | - | - | - | 26 |
| 1.7 | 100 | 560 | 17.7 | recovered | 1.7000 | 53.1 | 13.4 | 85 | 90 |
| 1.7 | 250 | 560 | 44.3 | recovered | 1.7000 | 230.4 | 38.9 | 249 | 252 |
| 1.7 | 600 | 560 | 107.0 | recovered | 1.7000 | 265.5 | 98.5 | 630 | 632 |
| 7.3 | 40 | 135 | 4.4 | missed | - | - | - | - | 35 |
| 7.3 | 100 | 135 | 10.9 | recovered | 7.3000 | 22.8 | 8.8 | 103 | 98 |
| 7.3 | 250 | 135 | 27.4 | recovered | 7.3000 | 143.6 | 24.0 | 262 | 259 |
| 7.3 | 600 | 135 | 66.1 | recovered | 7.3000 | 232.8 | 59.0 | 610 | 637 |
| 31.1 | 40 | 34 | 2.7 | not run (missed) | - | - | - | - | 69 |
| 31.1 | 100 | 34 | 6.9 | recovered | 31.0998 | 16.8 | 7.7 | 139 | 130 |
| 31.1 | 250 | 34 | 17.3 | recovered | 31.1002 | 82.4 | 16.5 | 278 | 286 |
| 31.1 | 600 | 34 | 41.7 | recovered | 31.1002 | 195.5 | 38.2 | 645 | 651 |
| 97.3 | 40 | 8 | 1.5 | not run (missed) | - | - | - | - | 3 |
| 97.3 | 100 | 8 | 3.7 | missed | - | - | - | - | 61 |
| 97.3 | 250 | 8 | 9.3 | found, below threshold | 97.3021 | 10.5 | 6.4 | 209 | 211 |
| 97.3 | 600 | 8 | 22.5 | recovered | 97.3012 | 84.6 | 16.4 | 523 | 559 |
| 211.7 | 40 | 4 | 1.3 | not run (missed) | - | - | - | - | 39 |
| 211.7 | 100 | 4 | 3.2 | missed | - | - | - | - | 95 |
| 211.7 | 250 | 4 | 8.1 | missed | - | - | - | - | 241 |
| 211.7 | 600 | 4 | 19.6 | recovered | 211.6988 | 57.4 | 15.6 | 566 | 566 |

**TIC 391904697 (TOI-705, Tmag 11.5)** - 10-min scatter 1028 ppm

| P (d) | depth (ppm) | transits | expected S/N | result | rec. P (d) | SDE | S/N | rec. depth (ppm) | depth surviving detrend (ppm) |
|---|---|---|---|---|---|---|---|---|---|
| 1.7 | 40 | 537 | 3.0 | missed | - | - | - | - | 72 |
| 1.7 | 100 | 537 | 7.5 | missed | - | - | - | - | 138 |
| 1.7 | 250 | 537 | 18.9 | recovered | 1.7000 | 44.9 | 17.3 | 264 | 304 |
| 1.7 | 600 | 537 | 45.6 | recovered | 1.7000 | 168.4 | 42.6 | 647 | 690 |
| 7.3 | 40 | 125 | 1.9 | not run (missed) | - | - | - | - | 75 |
| 7.3 | 100 | 125 | 4.6 | missed | - | - | - | - | 138 |
| 7.3 | 250 | 125 | 11.7 | recovered | 7.3000 | 14.0 | 9.9 | 260 | 298 |
| 7.3 | 600 | 125 | 28.1 | recovered | 7.3000 | 87.0 | 24.3 | 596 | 669 |
| 31.1 | 40 | 33 | 1.2 | not run (missed) | - | - | - | - | -22 |
| 31.1 | 100 | 33 | 3.0 | not run (missed) | - | - | - | - | 35 |
| 31.1 | 250 | 33 | 7.5 | missed | - | - | - | - | 193 |
| 31.1 | 600 | 33 | 18.0 | recovered | 31.1006 | 34.7 | 15.2 | 647 | 557 |
| 97.3 | 40 | 10 | 0.8 | not run (missed) | - | - | - | - | 34 |
| 97.3 | 100 | 10 | 2.0 | not run (missed) | - | - | - | - | 90 |
| 97.3 | 250 | 10 | 5.1 | missed | - | - | - | - | 234 |
| 97.3 | 600 | 10 | 12.3 | recovered | 97.2975 | 15.9 | 8.8 | 555 | 573 |
| 211.7 | 40 | 5 | 0.7 | not run (missed) | - | - | - | - | 62 |
| 211.7 | 100 | 5 | 1.6 | not run (missed) | - | - | - | - | 98 |
| 211.7 | 250 | 5 | 4.1 | missed | - | - | - | - | 238 |
| 211.7 | 600 | 5 | 9.9 | missed | - | - | - | - | 527 |

**Summary:** 32/60 injections recovered (53 %). Expected S/N >= 12: 28/28; 7-12: 3/10; < 7: 1/22 (of which 11 not run).

## Single-transit injection-recovery

12 single transits per cell were injected at random epochs (anywhere with data, including next to gaps) and searched with the box matched filter (durations 1-12 h). *Recovered* = a dip with S/N >= 7 within half a duration of the injected mid-time.

![single](injection_single_grid.png)

Events injected within 0.75 d of a data gap are recovered less often (87 % vs 96 % at the deepest injected depth), because 0.25 d next to each gap is cut and the biweight is poorly constrained at edges.

## Vetting self-test (synthetic signals in real data)

Signals injected into TIC 260708537 at P = 5.3172 d and passed through the light-curve tests (`scripts/02c_vetting_selftest.py`).

| injected signal | odd/even | secondary | shape/density | sectors | systematics | as expected |
|---|---|---|---|---|---|---|
| planet, 400 ppm, b = 0.3 | pass | pass | pass | pass | pass | yes |
| EB, alternating 400 / 150 ppm | fail | pass | pass | pass | pass | yes |
| grazing EB (b = 1.1) with secondary | pass | fail | fail | pass | pass | yes |
| transit 3x too long for the star | pass | pass | warn | pass | pass | yes |

## Difference-image localisation self-test (pixel-level injections)

The known planet's transits were masked and the test was run at control epochs (the known ephemeris shifted by 0.2, 0.37, 0.63 and 0.8 in phase), with nothing injected or with a PRF-shaped dimming of the known planet's depth added to the pixel data at a given sky offset (`scripts/02d_pixel_selftest.py`). `n/a` = not detected at pixel level, no verdict.

| case | n | pass (on target) | fail (off target) | n/a |
|---|---|---|---|---|
| real transits of the known planet | 2 | 1 | 0 | 1 |
| nothing injected | 8 | 0 | 0 | 8 |
| on target | 8 | 4 | 0 | 4 |
| 21 arcsec off target | 16 | 3 | 12 | 1 |
| 41 arcsec off target | 8 | 0 | 8 | 0 |

Targets: TIC 198356533 (TOI-1437, Tmag 8.7) (331 ppm), TIC 391904697 (TOI-705, Tmag 11.5) (1252 ppm). Reading: no false detection when nothing is there, no on-target signal called off-target, sources two pixels away always flagged, sources one pixel (21 arcsec) away flagged most but not all of the time. Events whose stacking window contains a momentum dump are not used, and cadences absent from the PDCSAP light curve (scattered light) are dropped; before those two rules the control epochs produced spurious off-target detections of up to 150 sigma.

