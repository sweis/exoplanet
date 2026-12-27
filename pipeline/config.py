"""Paths, selection cuts and search thresholds."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"                # download cache and intermediate products (not tracked by git)
CATALOGS = DATA / "catalogs"
LC_CACHE = DATA / "lightcurves"
TPF_CACHE = DATA / "tpf"
PRODUCTS = DATA / "products"        # search products, one directory per target
VETTING = DATA / "vetting"          # vetting reports, one directory per target
RESULTS = ROOT / "results"
TARGETS = ROOT / "targets.csv"
DISPOSITIONS = ROOT / "dispositions.csv"

for _p in (CATALOGS, LC_CACHE, TPF_CACHE, PRODUCTS, VETTING, RESULTS):
    _p.mkdir(parents=True, exist_ok=True)

# target selection
TMAG_MAX = 12.0
MIN_SECTORS = 3
N_TARGETS = 25
GOOD_DISPOSITIONS = ("CP", "KP", "PC")      # TFOPWG dispositions accepted for the known TOI

# MAST requests
MAST_SLEEP_S = 1.0          # pause between consecutive requests
MAST_BATCH = 100            # target names per CAOM query
USER_AGENT = {"User-Agent": "tess-planet-search/1.0 (python-requests)"}

# transit search
KNOWN_MASK_PAD = 1.5        # known transits are masked over this many durations
SDE_MIN = 9.0
SNR_MIN = 7.0
MIN_TRANSITS = 3
MAX_ITERATIONS = 3          # TLS iterations per target
FFI_EXTRA_ITERATIONS = 3    # additional iterations for FFI light curves, see search.iterative_search
PERIOD_MIN = 0.5            # days; the maximum is half the time baseline
SINGLE_DURATIONS_H = (1, 1.5, 2, 3, 4, 6, 8, 10, 12)
SINGLE_SNR_LIST = 6.0       # single-transit events are recorded from this S/N ...
SINGLE_SNR_MIN = 7.0        # ... and vetted from this one
MAX_SINGLES = 10            # single-transit events vetted per target, highest S/N first
