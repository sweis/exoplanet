# Phase 2 validation

## Blind recovery of the known planets (no mask)

| target | catalog P (d) | TLS P (d) | dP/P | T0 offset (min) | SDE | S/N | depth cat / TLS (ppm) | duration cat / TLS (h) | transits | recovered |
|---|---|---|---|---|---|---|---|---|---|---|
| TIC 198356533 (TOI-1437, Tmag 8.7) | 18.840891 | 18.841151 | +1.4e-05 | -17 | 130 | 41.3 | 331 / 287 | 5.76 / 5.81 | 43 | yes |
| TIC 260708537 (TOI-486, Tmag 9.4) | 1.744698 | 1.744695 | -2.1e-06 | +4 | 142 | 24.4 | 160 / 152 | 1.09 / 1.24 | 551 | yes |
| TIC 391904697 (TOI-705, Tmag 11.5) | 47.019637 | 47.019851 | +4.5e-06 | -7 | 91 | 22.6 | 1252 / 1068 | 5.87 / 7.26 | 24 | yes |
| TIC 349095149 (TOI-1221, Tmag 10.1) | 91.682783 | 91.682304 | -5.2e-06 | -10 | 122 | 24.7 | 713 / 574 | 9.75 / 9.02 | 10 | yes |

## Periodic injection-recovery

Transits (batman, b = 0.3, circular, TIC stellar density, TESS limb darkening) were injected into the stitched PDCSAP flux *before* detrending and the full pipeline was run with the known planet masked. *Recovered* = TLS period within 1 % of the injected period, epoch within one duration, SDE > 9, S/N > 7 and >= 3 transits, found in the first or second TLS iteration.

![grid](injection_periodic_grid.png)

![vs snr](injection_periodic_vs_snr.png)


**TIC 198356533 (TOI-1437, Tmag 8.7)** - 10-min scatter 245 ppm

| P (d) | depth (ppm) | transits | expected S/N | result | rec. P (d) | SDE | S/N | rec. depth (ppm) | depth surviving detrend (ppm) |
|---|---|---|---|---|---|---|---|---|---|
| 1.7 | 40 | 514 | 13.9 | recovered | 1.7000 | 26.1 | 9.9 | 33 | 41 |
| 1.7 | 100 | 514 | 34.9 | recovered | 1.7000 | 124.6 | 29.3 | 96 | 105 |
| 1.7 | 250 | 514 | 87.5 | recovered | 1.7000 | 150.5 | 77.7 | 256 | 265 |
| 1.7 | 600 | 514 | 211.1 | recovered | 1.7000 | 164.2 | 192.7 | 637 | 645 |
| 7.3 | 40 | 110 | 8.3 | missed | 186.5776 | 19.9 | 8.7 | 254 | 47 |
| 7.3 | 100 | 110 | 20.8 | recovered | 7.3000 | 69.1 | 17.0 | 95 | 108 |

**Summary:** 5/6 injections recovered (83 %). Expected S/N >= 12: 5/5; 7-12: 0/1; < 7: 0/0.

## Single-transit injection-recovery

12 single transits per cell were injected at random epochs (anywhere with data, including next to gaps) and searched with the box matched filter (durations 1-12 h). *Recovered* = a dip with S/N >= 7 within half a duration of the injected mid-time.

![single](injection_single_grid.png)

Events injected within 0.75 d of a data gap are recovered less often (87 % vs 96 % at the deepest injected depth), because 0.25 d next to each gap is cut and the biweight is poorly constrained at edges.

