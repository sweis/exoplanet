# TESS residual planet search, full-frame targets: report

Search of 25 single-TOI host stars that have been searched much less than the
first list: at most 2 sectors of 2-min data (11 have none), but 3 to 35
sectors of TESS-SPOC full-frame-image (FFI) light curves (median 7 sectors,
baselines 2.1 to 7.2 years, Tmag 8.6 to 11.9). Known planet masked, residuals
searched for periodic signals and single dips. Data public on 2026-12-17.
Nothing was submitted, uploaded or sent anywhere.

The first list (25 heavily observed stars, 2-min data) is in
[`REPORT.md`](REPORT.md).

## Bottom line

**Two signals are credible planet candidates that I could not find in any
public list. Both are worth considering as CTOIs. Everything else is a false
positive, noise, or a re-detection of something already known.**

Note added 2026-12-21: ExoFOP accepts a CTOI only for a candidate published in
the refereed literature; see "Submitting a CTOI" in
[`REPORT_FFI2.md`](REPORT_FFI2.md), which also reports a second batch of 25
full-frame stars.

Two further notes from 2026-12-21. (1) MAST also holds TESS-SPOC full-frame
Data Validation products (a pipeline transit search of sectors 56-69) for
some stars. Neither candidate star has one; TIC 430930679 does, and its
events were not parsed. (2) The target builder counted such a product as a
200-s sector, so three stars of this list (TIC 288769849, 410399327,
453677947) have two real 200-s sectors, not the three the selection asked
for. The search used the real light curves; no result changes.

| signal | what it is | my call |
|---|---|---|
| **TIC 459189798** (TOI-5777), **P = 2.9221 d**, 611 +- 73 ppm, 60 transits | A strictly periodic 1.2 h dip on the target (within about 8 arcsec), inside the orbit of the validated 6.92 d planet TOI-5777 b. If on the target: a 1.8 R_Earth planet. | **Credible candidate.** One caveat: the dip is twice as deep in the last two sectors as before. |
| **TIC 141524447** (TOI-7526 host), **P = 9.160 d**, 290 +- 41 ppm, 23 transits | A strictly periodic 3.2 h dip on the target (within about 11 arcsec), inside the orbit of the 33.0 d candidate TOI-7526.01. If on the target: a 2.3 R_Earth planet. | **Credible candidate, weaker** (7 sigma). |
| TIC 430930679 (TOI-7030 host), P = 18.65 d, 400 +- 71 ppm | Seven 14 h dips of very unequal depth on a star flagged as a crowded visual binary. | Not credible: variability or systematics. |

Why I believe the two candidates are real signals and not products of this
pipeline (details in [Signal by signal](#signal-by-signal)):

- **Prediction test.** For each, the period and epoch were refitted using
  only the early sectors; the later sectors then dim at the predicted times
  (TIC 459189798: 6.7 sigma in sectors 73-74 from a fit to sectors 19-60;
  TIC 141524447: 6.1 sigma in sectors 59-86 from a fit to sectors 19-53), and
  the deepest dip in the later data is within 0.2 h of the predicted phase. A chance alignment of noise does not keep its phase for
  years.
- **Other reductions of the same images.** The dips are in SAP flux (no
  systematics correction), are unchanged for detrending windows from 0.5 to
  3 d, and are in the MIT QLP light curves, which use a different aperture,
  background and detrending (5.3 and 5.2 sigma).
- **On target.** Centroid shifts are zero within 3 and 5 arcsec, the
  difference images put the source on the target, and no TIC star within
  30 arcsec is bright enough to cause either signal.
- **Not already listed.** Neither is in the ExoFOP TOI or CTOI tables
  (downloaded 2026-12-17), in SPOC's threshold-crossing events (MAST has no
  SPOC Data Validation products for either star), or in the RAVEN catalogue
  (Lafarga et al. 2026), which searched the same FFI light curves for sectors
  1 to 55, validated TOI-5777 b, and lists only the 6.92 d planet on that
  star.

What limits them:

1. **TESS is the only data.** Every check above uses the same exposures. A
   real eclipse on an unresolved star within about 10 arcsec cannot be
   excluded here; that takes high-resolution imaging or spectroscopy.
2. **The TRICERATOPS false-positive probabilities are lower bounds** (0.15
   and 0.03). The TRILEGAL service needed for background-star scenarios was
   unreachable, so those scenarios are missing. In both cases most of the
   quoted FPP is "planet on an unresolved companion star", not an eclipsing
   binary.
3. **TIC 459189798: depth not constant.** 480 +- 84 ppm in sectors 19-60,
   1065 +- 159 ppm in sectors 73-74 (3.3 sigma apart; the test over all ten
   sectors gives p = 0.05). A planet has a constant depth. This may be noise;
   it is the first thing a reviewer would ask about.
4. **TIC 141524447 is a 7-sigma detection** (7.1 from individual transits,
   7.6 from the fold). It passes everything, but it is close to the level
   where the first list produced signals I rejected.

Other findings about the known TOIs, not new candidates:

- **TOI-5122.01** (TIC 116668723): the search finds a second dip at exactly
  the TOI's period, 458 +- 53 ppm, at phase 0.55. The TOI's own ExoFOP comment
  already says "possible secondary not at half phase; possible eccentric
  NEB/BEB". This confirms that note: the system looks like an eccentric
  eclipsing binary, not a planet.
- **TOI-3128.01** (TIC 453677947): strong signals at 1.1595 and 1.1578 d,
  half the TOI period, with matching epochs and a 3.3 h width (the catalogue
  transit lasts 0.65 h). The star varies at half the TOI period; the TOI
  itself may be part of that variability.

## What was searched

Targets (`targets_ffi.csv`): stars hosting exactly one TOI, Tmag < 12, at most
2 sectors of SPOC 2-min data and at least 3 sectors of TESS-SPOC FFI light
curves. Most are faint-star QLP TOIs. SPOC runs its transit search on 2-min
targets, so these stars have had far fewer independent searches than the
first list; that is the reason to look here.

## Pipeline

The same pipeline as the first list (see `REPORT.md`), with these differences
for FFI light curves:

1. **Mixed cadence.** TESS-SPOC light curves are 30 min in sectors 1-26,
   10 min in 27-55 and 200 s from 56 on. 200-s data are binned to 10 min;
   10- and 30-min points are searched as they are, each weighted by its own
   error. The native cadence of each sector is used wherever a test counts
   points or models a transit (the model is integrated over the exposure).
2. **Gap handling.** PDCSAP flux is missing wherever scattered light is
   flagged, and ramps by about 0.5 % next to those gaps. Gaps longer than
   0.2 d split the light curve, 0.5 d is cut next to each, segments shorter
   than 1.5 d are dropped. This costs about 13 % of the data.
3. **Few-event peaks.** A long-period peak with one or two events cannot
   reach the 3-transit cut. Only its individually significant events are
   masked, the pass does not count (up to 3 extra passes), and those dips go
   to the single-event search.
4. **Pixel tests** use the TESS-SPOC target pixel files.

Candidate threshold, vetting tests and their pass/fail rules are unchanged.

## Validation of the full-frame mode

Full results: [`results/validation/VALIDATION_FFI.md`](results/validation/VALIDATION_FFI.md).

- **Known planets, blind:** 4 of 4 TOIs of this list recovered at the
  catalogue period as the strongest peak (SDE 19 to 102).
- **Injections** (transits integrated over each exposure, 21 cases on two
  stars): 18 of 18 recovered where the expected S/N is 12 or more; 0 of 3
  below that (one found below threshold).
- **Same star, FFI instead of 2-min data** (TIC 198206613): the known planet
  is recovered. The 198.31 d candidate of the first report is **not**: the
  FFI light curve has no data at one of its four complete events, and the
  remaining three give SDE 7.8 at P = 198.314 d, under the threshold of 9.
  The event depths agree with the 2-min data. So this mode is weak for
  long-period signals with three events near S/N 7 to 10.
- 2-min results are unchanged by the code changes (identical search series
  and vetting output on two stars of the first list).

## Limitations

- TRICERATOPS FPPs are lower bounds (no TRILEGAL background scenarios).
- TESS pixels are 21 arcsec. Nothing here can separate the target from a
  star closer than about 10 arcsec.
- Transits shorter than about an hour are smeared in 30-min sectors; the
  search loses sensitivity to them there.
- Long-period, few-event signals: see the validation note above. Ten of the
  25 stars have 5 sectors or fewer, where anything beyond about 30 d has too
  few transits to pass.
- The literature check is limited to ExoFOP (TOI, CTOI), SPOC TCEs, the
  NASA Exoplanet Archive, the RAVEN catalogue and a web search. One recent
  preprint with K/M-dwarf candidates (arXiv:2612.26493) could only be read
  in part; the TIC IDs of both candidates were not found in it.
