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
