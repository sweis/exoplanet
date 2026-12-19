# Validation of the full-frame-image (TESS-SPOC) mode

FFI light curves mix cadences: 30 min (sectors 1-26), 10 min (27-55), 200 s (56 on). The search runs on 10-min bins where the data are finer and on the native points where they are not, each point weighted by its own error.

## Same star, FFI data instead of 2-min data (TIC 198206613)

- Blind search (no mask): strongest peak P = 10.94098 d (catalogue 10.94084), SDE 40.9, S/N 15.1, depth 376 ppm -> recovered.
- Search with the known planet masked:

| P (d) | regime | pass | SDE | S/N | depth (ppm) | transits | above threshold | same signal in 2-min search (SDE, S/N, depth) |
|---|---|---|---|---|---|---|---|---|
| 221.1987 | long | 1 | 13.7 | 11.0 | 780 | 2 | no | no |
| 766.0801 | long | 2 | 14.7 | 10.9 | 858 | 1 | no | no |
| 225.0871 | long | 3 | 14.6 | 7.7 | 374 | 4 | yes | no |
| 12.3450 | short | 3 | 9.1 | 7.0 | 81 | 58 | yes | no |
| 310.9147 | long | 4 | 13.3 | 8.4 | 736 | 2 | no | no |
| 64.9173 | short | 4 | 10.5 | 4.4 | 307 | 4 | no | no |
| 344.7763 | long | 5 | 10.1 | 5.8 | 564 | 2 | no | no |
| 186.6649 | long | 6 | 9.4 | 6.8 | 392 | 4 | no | no |
| 25.0362 | short | 6 | 9.0 | 5.1 | 190 | 16 | no | no |

## What the same-star test showed, and what was changed because of it

The 2-min search of TIC 198206613 found the 198.31 d signal (4 complete
events, 548 ppm). The full-frame search of the same star does **not** find it.
Two separate reasons, measured:

1. **Fake dips in full-frame light curves (fixed).** With the 2-min gap
   handling, the long-period slot of all three passes went to one-off dips of
   2572, 1260 and 1085 ppm (sectors 74, 82, 81). At the same times the 2-min
   light curve of the same star shows -24, 556 and 82 ppm. They are PDC ramps:
   in the full-frame light curves PDCSAP is missing wherever scattered light
   is flagged, and the flux ramps by about 0.5 % over the half day next to
   such a gap, which a 1.5 d biweight cannot follow. Changes for full-frame
   data only:
   - gaps longer than 0.2 d (2-min: 0.5 d) split the light curve, 0.5 d
     (2-min: 0.25 d) is cut next to each, segments shorter than 1.5 d are
     dropped. Usable data drop from 93-97 % to 79-84 % on five test stars.
   - a long-period peak with one or two events cannot become a periodic
     candidate; only its individually significant events (S/N >= 6) are
     masked, the pass does not count (at most 3 such extra passes), and those
     dips go to the single-event search.
   Effect on the blind recovery of the known planets (SDE before -> after):
   16.0 -> 40.9 (TIC 198206613), 45.3 -> 101.7 (TIC 348899056),
   12.8 -> 33.1 (TIC 235057120); before the change a one-event artefact was
   the strongest peak in two of those three searches.
   Files `ffi_consistency_v1.jsonl` / `ffi_known_recovery_v1.jsonl` (2-min gap
   handling) and `ffi_consistency_v2.jsonl` (gap handling only) keep the
   earlier results.

2. **The signal is below threshold in the full-frame data (not fixable).**
   The full-frame light curve has no cadences at the sector-78 event, so only
   three complete events remain. Their depths agree with the 2-min data
   (full-frame vs 2-min: 575 +- 73 vs 491 +- 86, 375 +- 81 vs 442 +- 81,
   433 +- 83 vs 514 +- 94 ppm; partial sector-86 event 662 +- 165 vs
   668 +- 158 ppm). With the two largest artefacts masked, TLS has a local
   peak at P = 198.314 d with SDE 7.8 (threshold 9); the box at the 2-min
   ephemeris has S/N 7.6 and depth 385 ppm. Fewer than 0.2 % of trial periods
   above 60 d have more power, but six search passes went to other peaks
   first.

Two full-frame peaks of this star pass the detection threshold although the
2-min search does not show them (225.09 d and 12.35 d in the table above).
In a real run they would go to vetting; they were not vetted here.

So the full-frame mode is validated for signals with expected S/N >= 12
(table below) and is weak for 3-event signals near S/N 7 to 10, where the
2-min search of the same star had 4 to 5 events to work with.

## Blind recovery of the known TOIs of FFI-list targets (no mask)

| TIC | TOI | Tmag | sectors (30 / 10 / 3.3 min) | catalogue P (d) | TLS P (d) | SDE | S/N | depth cat / TLS (ppm) | duration cat / TLS (h) | recovered |
|---|---|---|---|---|---|---|---|---|---|---|
| 348899056 | 7615.01 | 11.7 | 13 / 13 / 9 | 2.16701 | 2.16701 | 101.7 | 19.9 | 702 / 678 | 1.19 / 1.22 | yes |
| 235057120 | 7552.01 | 11.1 | 9 / 6 / 5 | 13.17428 | 13.17412 | 33.1 | 10.7 | 613 / 467 | 3.07 / 4.23 | yes |
| 420191136 | 7171.01 | 9.0 | 1 / 0 / 6 | 23.53670 | 23.53667 | 19.2 | 12.4 | 443 / 338 | 5.71 / 4.65 | yes |
| 67181830 | 6912.01 | 8.6 | 1 / 0 / 3 | 7.63779 | 7.63776 | 23.0 | 9.8 | 318 / 261 | 2.25 / 3.28 | yes |

4 of 4 recovered.

## Injection-recovery (transits integrated over each exposure)

| TIC | P (d) | depth (ppm) | transits | expected S/N | result | rec. P (d) | SDE | S/N | rec. depth (ppm) |
|---|---|---|---|---|---|---|---|---|---|
| 235057120 | 1.7 | 400 | 214 | 21.5 | recovered | 1.7000 | 73.8 | 18.6 | 440 |
| 235057120 | 1.7 | 1000 | 215 | 53.1 | recovered | 1.7000 | 162.6 | 47.1 | 1120 |
| 235057120 | 1.7 | 2500 | 215 | 131.7 | recovered | 1.7000 | 200.9 | 120.4 | 2878 |
| 235057120 | 31.1 | 400 | 10 | 7.7 | missed | 737.7415 | 15.3 | 5.8 | 772 |
| 235057120 | 31.1 | 1000 | 10 | 19.0 | recovered | 31.0997 | 60.0 | 16.7 | 1093 |
| 235057120 | 31.1 | 2500 | 10 | 47.4 | recovered | 31.0997 | 113.8 | 42.1 | 2847 |
| 235057120 | 97.3 | 400 | 5 | 6.7 | missed | 737.6074 | 14.8 | 6.7 | 993 |
| 235057120 | 97.3 | 1000 | 5 | 16.8 | recovered | 97.2984 | 30.2 | 15.2 | 1364 |
| 235057120 | 97.3 | 2500 | 5 | 42.0 | recovered | 97.2984 | 67.5 | 35.4 | 3195 |
| 420191136 | 1.7 | 150 | 78 | 19.2 | recovered | 1.7000 | 63.9 | 18.6 | 159 |
| 420191136 | 1.7 | 400 | 78 | 50.3 | recovered | 1.7000 | 101.2 | 48.1 | 413 |
| 420191136 | 1.7 | 1000 | 78 | 121.0 | recovered | 1.7000 | 138.1 | 122.6 | 1053 |
| 420191136 | 1.7 | 2500 | 78 | 300.9 | recovered | 1.7000 | 229.1 | 318.0 | 2732 |
| 420191136 | 7.3 | 150 | 20 | 12.1 | recovered | 7.2999 | 30.1 | 10.9 | 158 |
| 420191136 | 7.3 | 400 | 20 | 32.2 | recovered | 7.2999 | 72.4 | 28.2 | 402 |
| 420191136 | 7.3 | 1000 | 20 | 79.6 | recovered | 7.2999 | 90.5 | 73.5 | 1047 |
| 420191136 | 7.3 | 2500 | 20 | 199.1 | recovered | 7.2999 | 151.4 | 198.3 | 2805 |
| 420191136 | 31.1 | 150 | 7 | 8.8 | found, below threshold | 31.1000 | 11.3 | 5.8 | 144 |
| 420191136 | 31.1 | 400 | 7 | 23.7 | recovered | 31.1000 | 38.1 | 14.6 | 364 |
| 420191136 | 31.1 | 1000 | 7 | 58.6 | recovered | 31.1000 | 53.1 | 38.8 | 955 |
| 420191136 | 31.1 | 2500 | 7 | 146.9 | recovered | 31.1000 | 88.4 | 123.3 | 2823 |

| expected S/N | recovered above threshold |
|---|---|
| >= 12 | 18 / 18 |
| 7 to 12 | 0 / 2 |
| 0 to 7 | 0 / 1 |

