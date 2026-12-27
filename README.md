# Amateur Exoplanet Search

This repo used Claude to conduct an amateur exoplanet search.

## Findings (27 December 2026)

A planet that passes in front of its star dims the star slightly at regular intervals. Public data
from NASA's TESS space telescope were searched for such transits around 125 stars that already have
one known planet or planet candidate, to look for a second one.

**No new planet has been confirmed.** Nine signals passed enough checks to be reported: six planet
candidates (PC) and three ambiguous planet candidates (APC).

| Star | Known planet or TOI | Period (days) | Radius (Earth radii) | Disposition |
|---|---|---|---|---|
| TIC 459189798 | TOI-5777 b (6.92 d) | 2.92 | 2.1 ± 0.3 | PC |
| TIC 141524447 | TOI-7526.01 (33.02 d) | 9.16 | 2.3 ± 0.2 | PC |
| TIC 229155120 | TOI-7874.01 (29.54 d) | 7.73 | 2.9 ± 0.2 | PC |
| TIC 198206613 | TOI-1741.01 (10.94 d) | 198.3 | 1.5 ± 0.2 | PC |
| TIC 468350765 | TOI-7155 b (3.89 d) | 9.13 | 2.2 ± 0.2 | PC |
| TIC 172463434 | TOI-7570.01 (11.81 d) | 5.20 | 3.3 ± 0.3 | PC |
| TIC 269130683 | TOI-7263.01 (49.21 d) | 81.46 | 12.6 +2.5/−1.2 | APC |
| TIC 395745531 | TOI-7844.01 (20.26 d) | 51.42 | 2.6 ± 0.2 | APC |
| TIC 260004324 | TOI-704 b (3.81 d) | 2.47 | 0.47 ± 0.04 | APC |

![Folded transits of the nine signals](results/candidates.png)

*Brightness of each star around the transit, averaged over all transits (blue), and the fitted model
(orange).*

- Six signals were not found in any public list that was checked. TIC 198206613 had already been
  flagged by the TESS mission's software (SPOC), and TIC 468350765 and TIC 172463434 are in the
  RAVEN catalogue ([Lafarga et al. 2026](https://doi.org/10.1093/mnras/stag512)).
- TIC 269130683 is the strongest of the six new signals. The object may be a giant planet or a small
  star.
- The transits of TIC 269130683, TIC 468350765, TIC 229155120 and TIC 172463434 also appear in data
  that were not used in the search.
- The transits of TIC 459189798 are deeper in the latest data, which is not expected for a planet.
- Most of the signals are close to the detection limit, and some will probably turn out to be noise
  or eclipsing binary stars. TESS is the only source of data. Nothing has been reviewed by an expert
  or submitted to a catalogue.

[SUMMARY.md](SUMMARY.md) lists the parameters and vetting results of the nine signals.
[REPORT.md](REPORT.md) describes the method, its validation and all results.

## Contents

| Path | Content |
|---|---|
| `SUMMARY.md` | Candidate parameters and vetting results |
| `REPORT.md` | Methods, validation, results, limitations, references |
| `targets.csv` | The 125 stars that were searched |
| `dispositions.csv` | Dispositions of the signals that were reviewed individually |
| `results/` | Tables and diagnostic plots ([description](results/README.md)) |
| `pipeline/`, `scripts/` | Library and command-line scripts |
| `tests/` | Tests |

## Usage

The code was tested with Python 3.11 on Linux.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests
```

`requirements-lock.txt` lists the complete environment that was used for the results.

To search other stars, run:

```bash
python scripts/01_select_targets.py --sample ffi -n 25 --exclude targets.csv -o my_targets.csv
python scripts/03_search.py --targets my_targets.csv
python scripts/04_vet.py --targets my_targets.csv
```

`--sample 2min` selects stars with SPOC 2-min light curves and `--sample ffi` stars with TESS-SPOC
full-frame-image light curves. Any table with the columns `tic`, `toi`, `period_d`, `epoch_btjd`,
`duration_h`, `depth_ppm` and `lc_source` (`SPOC` or `TESS-SPOC`) can be used instead of the first
step.

To fit signals and compare them with other data, add them to `dispositions.csv` as PC or APC and run
(the last step replaces the tables in `results/`):

```bash
python scripts/05_fit.py
python scripts/06_independent_data.py
python scripts/07_tables_and_figures.py --targets my_targets.csv
```

- `scripts/duotransit_period.py` tests the possible periods of two single transits.
- `scripts/02_validate.py` repeats the injection-recovery tests.
- Downloads and intermediate products are stored in `data/` and are reused. The 125 stars need about
  15 GB.
- The search takes about 12 min per star with 40 or more sectors of 2-min data, and typically less
  than 1 min per star with full-frame-image data (4 cores).
- The cross-match with RAVEN needs the tables from [Zenodo](https://zenodo.org/records/19661443) in
  `data/catalogs/raven/`.
- TRICERATOPS uses star counts from the TRILEGAL web service. If the query fails, save the counts as
  `data/triceratops/<TIC>/<TIC>_TRILEGAL.csv`; without them, background-star scenarios are left out.
- The scripts only download data. Nothing is submitted to ExoFOP or any other service.

## Acknowledgements

This work uses data from the TESS mission, MAST, ExoFOP and the NASA Exoplanet Archive. The full
acknowledgements and references are in [REPORT.md](REPORT.md#acknowledgements).

## License

The code and results are released under the [MIT license](LICENSE).
