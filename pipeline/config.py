"""Central configuration: paths and tunable thresholds."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CATALOGS = DATA / "catalogs"
LC_CACHE = DATA / "lightcurves"
TPF_CACHE = DATA / "tpf"
PRODUCTS = DATA / "products"      # intermediate per-target search products
RESULTS = ROOT / "results"

for _p in (CATALOGS, LC_CACHE, TPF_CACHE, PRODUCTS, RESULTS):
    _p.mkdir(parents=True, exist_ok=True)

# ---- Phase 1: target selection -------------------------------------------
TMAG_MAX = 12.0
MIN_SECTORS = 3
N_TARGETS = 25
# TFOPWG dispositions accepted for the "known planet" (false positives excluded)
GOOD_DISPOSITIONS = ("CP", "KP", "PC")

# ---- MAST politeness ------------------------------------------------------
MAST_SLEEP_S = 1.0        # pause between consecutive MAST requests
MAST_BATCH = 100          # target names per CAOM query

# ---- Phase 2: search ------------------------------------------------------
KNOWN_MASK_PAD = 1.5      # mask known planet over 1.5 x duration
SDE_MIN = 9.0
SNR_MIN = 7.0
MIN_TRANSITS = 3
MAX_SIGNALS = 3
SINGLE_SNR_MIN = 6.0     # single-event search threshold
# full-frame light curves: search passes whose long-period peak is a one- or two-event
# dip do not count towards MAX_SIGNALS, up to this many times per target
FFI_EXTRA_PASSES = 3
PERIOD_MIN = 0.5
SINGLE_DURATIONS_H = (1, 1.5, 2, 3, 4, 6, 8, 10, 12)


def list_tag(targets_path) -> str:
    """Suffix for per-list output files: '' for targets.csv, '_ffi' for
    targets_ffi.csv, '_<stem>' for any other target list."""
    stem = Path(targets_path).stem
    if stem == "targets":
        return ""
    return "_" + (stem[len("targets_"):] if stem.startswith("targets_") else stem)
