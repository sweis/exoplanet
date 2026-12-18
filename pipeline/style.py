"""Shared matplotlib style: one palette, thin marks, recessive axes."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"   # categorical slots 1-3
TEXT, TEXT2, GRID = "#191919", "#666666", "#e4e4e4"
POINTS = "#b9c3cf"                                     # unbinned photometry (context)
GOOD, WARN, BAD, NA = "#0aac23", "#fbb315", "#dc3c3d", "#9c9c9c"
SEQ = LinearSegmentedColormap.from_list(
    "seq_blue", ["#f4f8fe", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
DIV = LinearSegmentedColormap.from_list("div", ["#1b64be", "#84b9f3", "#efefef", "#f09a9a", "#dc3c3d"])


def apply():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
        "figure.facecolor": "white", "axes.facecolor": "white",
        "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
        "axes.edgecolor": "#b0b0b0", "axes.linewidth": 0.6,
        "axes.labelcolor": TEXT, "text.color": TEXT,
        "xtick.color": TEXT2, "ytick.color": TEXT2,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "lines.linewidth": 1.6, "legend.frameon": False, "legend.fontsize": 8,
        "axes.titlelocation": "left",
    })
    return plt
