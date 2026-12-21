# TESS residual planet search, full-frame targets, second batch: report

Search of 25 more single-TOI host stars with little 2-min data: 16 with two
sectors of 2-min data and at least three 200-s full-frame sectors (the rest
of the pool the first full-frame list was drawn from), and 9 with no 2-min
data at all. 2 to 25 sectors of TESS-SPOC full-frame-image (FFI) light curves
each (median 5, baselines 54 d to 5.1 years, Tmag 8.8 to 11.7). Known planet
masked, residuals searched for periodic signals and single dips. ExoFOP
tables of 2026-12-17, light curves downloaded 2026-12-21. Nothing was
submitted, uploaded or sent anywhere.

Earlier lists: [`REPORT.md`](REPORT.md) (25 heavily observed stars, 2-min
data) and [`REPORT_FFI.md`](REPORT_FFI.md) (first 25 full-frame stars).

## Bottom line

**Two new candidates: a Jupiter-size object on an 81.46-day orbit (found as
two single dips; period added on 2026-12-21, see the update below), and a
weak 7.7-day signal. One further signal is probably real but cannot be tied
to the target star. Everything else is noise, stellar variability or a
light-curve artefact.**

**Update 2026-12-21, TIC 269130683.** The period is no longer open. Light
curves cut from the full-frame images of sectors 74, 75 and 81 (no pipeline
light curve exists for 74-75) show a third full transit at the time
predicted by spacing/13 (BTJD 3357.406, 2699 +- 377 ppm, 7.2 sigma), the
egress of a fourth right after a data gap (BTJD 3520.33), and no transit at
the two other predicted times, which removes seven of the other eleven
periods. **P = 81.4637 +- 0.0005 d, T0 = BTJD 3357.3985 +- 0.0060**, about
1 R_Jup on a high-impact-parameter chord, period ratio 1.655 (near 5:3) to
the known 49.2 d candidate. With a period TRICERATOPS can be run: **FPP
0.50, NFPP 0.13** (lower bounds), most of it eclipsing-binary scenarios on
the target itself. So: a secure periodic signal that is either a giant
planet or a grazing or low-mass stellar companion; radial velocities would
decide. The per-event significance quoted below (13 sigma) used the point
scatter; against the red noise of each sector the three events are 8.3, 7.4
and 7.2 sigma. Details in the verdict under
[Signal by signal](#signal-by-signal); the text below this paragraph is
kept as written before the period was found, except where marked.

| signal | what it is | my call |
|---|---|---|
| **TIC 269130683** (TOI-7263 host), **two dips** at BTJD 1728.127 and 2787.140, 3490 ppm, 4.8 h | Two dips of the same shape 1059 d apart, in both the TESS-SPOC and the QLP light curves, on the target within about 10 arcsec, and not transits of the known 49.2 d candidate. If on the target: 10 R_Earth. Period = 1059.013 d / 13 = 81.46 d (update above). | **Credible candidate.** The detection is secure; the period is now known (81.4637 d, see the update above); what it is, is open (FPP 0.50). |
| **TIC 229155120** (TOI-7874 host), **P = 7.7349 d**, 550 +- 74 ppm, 12 transits | A periodic 3.7 h dip in all 5 sectors, inside the orbit of the 29.5 d candidate TOI-7874.01. If on the target: 3.1 R_Earth. | **Credible candidate, weak** (7.4 sigma). Weaker than both candidates of the first full-frame list. |
| TIC 395745531 (TOI-7844 host), P = 25.709 d, 839 +- 123 ppm, 4 transits | Seen in both reductions and, at 3.6 sigma, in a QLP sector the search never used. But TRICERATOPS gives a 29 % chance that it is an eclipsing binary on a neighbour, and the light curve produces dips this strong at other periods. | Not a candidate as it stands. Needs the neighbours resolved. |
| TIC 410449566 (TOI-7546 host), P = 5.737 d, 2186 ppm | Passed the automated tests with warnings. 11 h "transits" of very unequal depth, and an equally strong brightening signal at the same period. | Not credible: stellar variability. |

Why the two candidates are believed (details in
[Signal by signal](#signal-by-signal)):

- **Two reductions of the same images.** Both are in the MIT QLP light
  curves (different aperture, background, detrending) and in SAP flux.
- **On target as far as TESS can tell.** Difference images put both sources
  within about 10 arcsec of the target; no star within 22 arcsec is bright
  enough to cause either.
- **Duo-transit:** the two dips have one shape, each is far from data gaps
  and momentum dumps, no other star dims at those times, and the known
  candidate's ephemeris does not predict them.
- **7.7 d signal:** a fit to sectors 2-30 predicts the sector 69 transits
  three years later (4.1 sigma, deepest phase at the predicted time), and the
  one transit in QLP sector 96, never used in the search, has the right sign
  and size (2.2 sigma).
- **Not already listed** in the ExoFOP TOI or CTOI tables (2026-12-17 and
  2026-12-21), SPOC's threshold-crossing events (MAST has no Data
  Validation products for these stars, neither from the 2-min search nor
  from the TESS-SPOC full-frame search of sectors 56-69), the RAVEN
  catalogue (Lafarga et al. 2026), or a web search.

What limits them:

1. **Duo-transit: no period, so no false-positive probability and no
   ephemeris to follow up.** The 4.8 h duration is short for this star at
   every allowed period, which means a high impact parameter, a smaller star
   than catalogued, or a grazing eclipsing binary. A grazing binary is a
   common outcome for signals like this.
2. **7.7 d signal: 7.4 sigma from 12 transits in 5 sectors.** TRICERATOPS:
   FPP 0.029, NFPP 0.006. Both are lower bounds (the TRILEGAL service for
   background-star scenarios was unreachable), and the NFPP is above the
   0.001 level the tool uses for "likely planet".
3. **TESS is the only data.** Nothing here can separate the target from a
   star closer than about 10 arcsec.

Cheapest next data: for TIC 269130683 the sectors 74-75 named here before
have now been used (update above); what is left is spectroscopy. For
TIC 229155120, the TESS-SPOC light curve of sector 96 once it exists.

## Submitting a CTOI: what ExoFOP requires

Read on 2026-12-21 from ExoFOP's help page, its "Guidelines for Submitting
Published Planet Candidates" and the bulk-upload template. The dedicated
CTOI help page returned no content, and the upload-request form is behind a
login, so its fields were not seen.

- **Only published candidates are accepted.** "ExoFOP will only allow upload
  of Community Candidates accepted and published in the refereed literature.
  The URL link to the paper must be provided." The only stated exception is
  a Research Note of the AAS, and only if the detection and vetting method
  was itself published in a peer-reviewed journal and is cited. The page
  adds that RNAAS no longer takes notes that only apply standard open tools
  to open data. **None of the candidates in these three reports can be
  uploaded as they stand.**
- An ExoFOP account is needed, and then a separate "Published Candidate
  Upload Request" has to be approved. TFOP membership is not required.
- Before uploading: cross-check against existing TOIs, CTOIs and confirmed
  planets (duplicates are removed; repeated duplicates can suspend the
  account), and upload supporting material (for example the light curve with
  the fitted transit) to the host star's page under the same tag.
- A candidate needs at least two of period, epoch and depth; the TOI working
  group considers a CTOI only with all four of period, epoch, depth and
  duration. A duo-transit without a period does not qualify for that;
  TIC 269130683 now has all four.
- Upload is a web form on the target page ("Add new" next to Planet
  Parameters) or a pipe-delimited file `params_planet_YYYYMMDD_nnn.txt` with
  46 columns: target `TIC<id>.01`, flag `newctoi`, disposition `PC`, period
  (d), epoch (BJD), depth (ppm), duration (h), optional fit parameters, a
  tag `YYYYMMDD_username_description_nnnnn`, proprietary period 0, the paper
  URL and a note of at most 120 characters. The bulk upload has a verify
  option.
- New CTOIs are public at once; the initial parameters cannot be edited
  afterwards, only added to. ExoFOP staff review uploads and can remove
  them. The pages describe no route for an unpublished candidate other than
  asking ExoFOP staff before uploading.

## What was searched

Targets (`targets_ffi2.csv`, built by `scripts/01b_build_targets_ffi.py
--exclude targets_ffi.csv targets.csv --min-200s 0 -o targets_ffi2.csv`).
As counted when the lists were built, only 41 stars pass the cuts of the
first full-frame list (single TOI, Tmag < 12, at most 2 sectors of 2-min
data, at least three 200-s FFI sectors); 25 were searched before, the other
16 are the first 16 stars here (see Limitations for a miscount that affects
seven of them).
The last 9 drop the 200-s requirement (at least 3 FFI sectors of any
cadence) and rank first the stars with no 2-min data and the most FFI
sectors: two have 25 sectors, one 15, one 10.

## Pipeline and validation

Unchanged from the first full-frame list: see
[`REPORT_FFI.md`](REPORT_FFI.md) and
[`results/validation/VALIDATION_FFI.md`](results/validation/VALIDATION_FFI.md).
New in this batch:

- `scripts/10_cutout_lc.py`, `scripts/11_duo_period.py` and
  `scripts/11b_vet_manual_period.py` (added 2026-12-21): light curves from
  full-frame cutouts for sectors without a pipeline light curve, the test of
  every open period of a duo-transit against them, the joint fit and
  ephemeris once a period is found, and the standard vetting tests on that
  period.
- `scripts/08_followup_duo.py` for two-event candidates: joint and separate
  transit fits, the QLP light curves, the list of periods the data still
  allow, and the fit of a circular orbit with the catalogue stellar density
  for each of them.
- `scripts/07_followup_ffi.py --qlp-extra`: tests a periodic signal in QLP
  sectors that have no TESS-SPOC light curve, i.e. in data the search never
  saw.
- `scripts/04c_retry_fpp.py`: repeats only the TRICERATOPS step when MAST's
  cutout service drops a request, with fewer sectors if needed.

## Limitations

- TRICERATOPS FPPs are lower bounds (no TRILEGAL background scenarios). For
  TIC 229155120 only the apertures of sectors 2 and 3 could be used. For
  TIC 410449566 (5.737 d) the tool could not be run at all; that signal is
  rejected on other grounds.
- Fourteen of the 25 stars have 5 sectors or fewer, where anything beyond
  about 30 d has too few transits to pass. One (TIC 458331312) has two
  sectors, 54 d in total.
- **Sector counts in the target lists were off by one for some stars.**
  MAST lists TESS-SPOC multi-sector Data Validation products (sectors
  56-69) next to the light curves, and the target builder counted each as a
  200-s sector. Seven of the first 16 stars here (and three stars of the
  first full-frame list) therefore have two real 200-s sectors, not the
  three the selection asked for. Nothing was searched wrongly: the search
  used the real light curves, and the per-target table above shows the
  real counts. The builder is fixed; `targets_ffi.csv` and
  `targets_ffi2.csv` are kept as searched, so their `n_sectors` and
  `n_ffi_200s` columns are one too high for those stars. With the fix only
  31 stars, not 41, pass the original cuts.
- For TIC 5972036 (TOI-6976.01) and TIC 122629761 (TOI-6062.01) the search
  could not confirm the catalogue ephemeris in these light curves (best
  nearby fits are 7 h and 140 h off), so the catalogue values were used for
  the mask. If those are wrong, parts of the known signal stay in the
  residuals. All six vetted residual signals on these two stars fail the tests.
- The allowed periods of the duo-transit rest partly on the QLP light curves
  of sectors 81-82, flattened with the same 1.5 d filter. A real 4.8 h
  transit would survive that filter, but those two sectors were not checked
  in a second reduction.
- MAST labels one short TESS-SPOC data set from 2026 (BTJD 4056 to 4063, 7 d)
  as "s1751". It is real data and is treated as a sector; this is why sector
  1751 appears in some tables, here and in `REPORT_FFI.md`.
- The literature check is limited to ExoFOP (TOI, CTOI), SPOC TCEs, the
  NASA Exoplanet Archive, the RAVEN catalogue and a web search that returned
  nothing for these stars.
