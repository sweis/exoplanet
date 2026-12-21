# TESS residual planet search: report

Search of 25 single-TOI host stars in the TESS continuous viewing zones for
additional transiting planets (known planet masked, residuals searched) and
for single transit-like dips. Data: every SPOC 2-min sector public on
2026-12-17 (41 to 45 sectors per star, baselines of 5.4 to 7.4 years,
Tmag 8.2 to 11.7).
Nothing was submitted, uploaded or sent anywhere.

A second list of 25 less-searched stars, searched in full-frame data, is in
[`REPORT_FFI.md`](REPORT_FFI.md); it has two further candidates.

## Bottom line

**One signal is worth your attention as a possible CTOI. Everything else is a
false positive, noise, or too weak to call.**

Note added 2026-12-21: ExoFOP accepts a CTOI only for a candidate published in
the refereed literature; see "Submitting a CTOI" in
[`REPORT_FFI2.md`](REPORT_FFI2.md).

| signal | what it is | my call |
|---|---|---|
| **TIC 198206613** (TOI-1741 host), **P = 198.31 d**, 548 +- 49 ppm, 5 events | A real, strictly periodic dimming on or within about 20 arcsec of the target. Already flagged by SPOC as a threshold-crossing event (never made a TOI or CTOI). If on the target: a 1.6 R_Earth planet receiving about a third of Earth's insolation. | **Credible candidate with open questions.** Read the verdict before deciding. |
| TIC 260004324 (LHS 1815, TOI-704 host), P = 2.4734 d, 65 +- 12 ppm | A 5.7-sigma dip that passes the shape tests but not the significance bar; SPOC does not see it. | Marginal. Not CTOI grade. |
| TIC 198360694 (TOI-2071 host), P = 36.99 d, 256 +- 48 ppm | 5.3 sigma; the *inverted* light curve produces a stronger fake signal. | Noise. |
| TIC 141770198 (TOI-4555 host), P = 247.0 d, 149 +- 27 ppm | Three broad dips of unequal depth near 2/3 of a year. | Stellar variability / chance alignment. |

The verdicts are in [Signal by signal](#signal-by-signal); the four above are
the only signals that failed no test outright.

Two things to keep in mind when reading the rest:

1. **The TRICERATOPS false-positive probabilities in this report are lower
   bounds.** The TRILEGAL service it needs for background-star scenarios was
   unreachable from this environment, so those scenarios are missing. An FPP
   quoted here cannot validate anything.
2. **The 198.31 d signal is not an unseen signal.** SPOC's multi-sector runs
   list it as TCE 2 of this star (MES 7.6 to 9.0). What this work adds is the
   check that the bright variable star SPOC's centroid points at is not the
   source, and a vetting record. ExoFOP's TOI and CTOI lists (downloaded
   2026-12-17) do not contain it.

## What was searched

Targets (`targets.csv`): stars hosting exactly one TOI (disposition CP, KP or
PC) and no CTOI, Tmag < 12, at least 3 sectors of SPOC 2-min data, ranked by
number of sectors; the top 25 are all in or near the continuous viewing
zones. This is the best-observed and therefore the most-searched sample
there is, which is the main reason the yield is low.

## Pipeline

1. **Light curves.** SPOC PDCSAP, default quality mask, normalised per
   sector, stitched.
2. **Detrending.** wotan biweight with a 1.5 d window per continuous segment
   (three times the longest duration searched); 0.25 d removed at every gap
   longer than 0.5 d; the known planet masked over 1.5 x its duration using
   both the catalogue ephemeris and one refined on the data; upward 4-sigma
   clipping; binned to 10 minutes for the search.
3. **Periodic search.** Transit Least Squares from 0.5 d to half the
   baseline, stellar parameters from the TIC. In each pass the strongest peak
   is taken separately below and above the period at which a signal has about
   8 transits in the data, because few-transit chance alignments at long
   period otherwise outrank real many-transit signals. Harmonics of the
   stronger peak are not reported twice. Every peak with SDE > 9 is masked and
   the search repeated, up to 3 passes.
4. **Single events.** Box matched filter, 1 to 12 h, noise taken from the
   filter output in the same sector; dips with S/N >= 7 are vetted (at most
   10 per star). The filter runs on all data except the transits of periodic
   detections with 3 or more events, so the one- and two-event peaks that the
   periodic search reports (and that can never pass the 3-transit cut) are
   vetted here as single dips.
5. **Candidate threshold.** SDE > 9, TLS S/N > 7 and at least 3 transits
   with data; weaker peaks are listed, not vetted.

## Vetting tests

Periodic signals:

| test | question | fails when |
|---|---|---|
| known alias | Is it the known planet again? | period commensurate with the known planet's *and* the epochs coincide |
| depth S/N | Is the dimming significant when measured transit by transit on the 2-min data, with the error inflated by the scatter between transits? | < 5 sigma fails, 5 to 7 warns |
| odd/even | Do alternate transits differ (eclipsing binary at twice the period)? | > 3 sigma |
| secondary | Is there an eclipse at phase 0.5, or any other dip as deep as the noise does not explain? | > 3 sigma at phase 0.5 |
| shape | V-shaped? Is the duration compatible with the TIC stellar density within a factor 2? | only grazing fits work, or no density-compatible fit |
| sectors | Does the signal come from one sector or one transit? | one sector or transit carries > 50 % of the S/N^2, or the depths are inconsistent |
| systematics | Do the transits sit on momentum dumps or gap edges? Is the period a spacecraft or yearly period? | > 50 % of the S/N^2 near dumps or edges |
| centroid moments | Does the SPOC flux-weighted centroid move in transit? | > 3 sigma shift implying an off-target source |
| crossmatch | ExoFOP TOI/CTOI, VSX, TESS-EB, Gaia DR3 eclipsing binaries within 3 arcmin | a catalogued object with a matching period |
| inverted control | Does the same search on the flipped light curve (brightenings cannot be transits) find something as strong? | warns only |
| difference image | Pixel-level localisation from the target pixel files, common depth across sectors, thresholds calibrated on control epochs | source localised away from the target |
| TRICERATOPS | FPP and NFPP (lower bounds, see above) | FPP > 0.5 or NFPP > 0.1 |

Single dips: overlap with a periodic signal or the known planet, momentum
dumps and gap edges, coverage, presence in SAP flux, background flux,
centroid, common mode (do the other 24 stars of this project dim at the same
time), sector noise, duration, difference image.

Pixel files and TRICERATOPS are only used for signals that fail none of the
light-curve tests.

## Validation (Phase 2)

Full tables and plots: [`results/validation/VALIDATION.md`](results/validation/VALIDATION.md).

- **Known planets, searched blind (no mask): 4 of 4 recovered** at the
  catalogue period (TOI-1437.01, TOI-486.01, TOI-705.01, TOI-1221.01; SDE 91
  to 142, period errors below 2e-5).
- **Periodic injections** (60 cells: 3 stars x 5 periods from 1.7 to 212 d x
  4 depths; injected before detrending):

  | expected S/N (white noise) | recovered above threshold |
  |---|---|
  | >= 12 | 28 / 28 |
  | 7 to 12 | 3 / 10 |
  | < 7 | 1 / 22 (11 of these not run: far below the floor) |

  TLS returns about 75 to 80 % of the white-noise S/N, so the practical
  floor is an expected S/N of 9 to 12. Long-period signals with 3 or 4
  transits are the weakest regime.
- **Single-transit injections** (432): a 1200 ppm, 3 to 8 h transit is
  recovered essentially always at Tmag 8.7 and 9.4; at Tmag 11.5 about
  2500 ppm is needed.
- **Vetting self-test**: a synthetic planet passes; synthetic eclipsing
  binaries (unequal eclipses, secondary, V shape) are each failed by the
  intended test.
- **Pixel self-test**: nothing injected, 0 of 8 false detections; on-target
  injections never called off-target (4 pass, 4 undecided); a source 41
  arcsec away flagged 8 of 8 times, 21 arcsec away 12 of 16 times.

## Limitations

- TRICERATOPS FPPs are lower bounds (no TRILEGAL background scenarios).
- A long-period signal with 3 to 5 events cannot be tested for odd/even
  differences and is only weakly constrained at pixel level.
- The inverted-light-curve control compares the single strongest brightening
  peak per regime; it does not distinguish a one-event spike from a
  multi-event signal, so it warns conservatively.
- TESS pixels are 21 arcsec. Nothing here can separate the target from a
  star closer than about 10 to 15 arcsec; that needs ground-based imaging.
- A bug in the vetting was found and fixed during this phase: cadences of
  *other* peaks on the same star were removed before a signal was vetted, so
  a weak peak sharing one event with a strong signal deleted that event (35
  signals on 15 stars were affected and re-vetted; it is how the 198.31 d
  signal went from three to four complete events). The search itself was not
  affected.
- Up to 10 single dips per star were vetted; 8 further dips on one noisy
  star (TIC 177308364) are listed but not vetted.
- Corrected after the first version of this report: the single-dip filter
  originally ran only on data left unmasked by the periodic search, which
  hid the dips that TLS had reported as one- or two-event peaks (42 peaks,
  S/N up to 62) from single-event vetting. The filter was rerun on the
  full residuals (`scripts/03b_refresh_singles.py`): 26 more dips were
  vetted and all fail at least two tests (gap edges, absence from SAP flux,
  or other stars dimming at the same time). No conclusion changed.
