#!/usr/bin/env python
"""Self-test of the difference-image localisation with pixel-level injections.

For a target with a known planet, the known transits are masked and the test
is run at control epochs (the known ephemeris shifted in phase), where there
is no transit:

  nothing injected            -> must NOT report a detection
  dimming injected on target  -> must not be called off-target
  dimming injected off target -> should be called off-target ("fail")

The injected dimming is a PRF-shaped flux deficit added to the pixel time
series (depth = that of the known planet, relative to the target's flux).
Also runs the test on the real transits of the known planet.

Usage: python scripts/02d_pixel_selftest.py            (default targets)
Writes results/validation/pixel_selftest.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import config as cfg, lcio, pixel, search  # noqa: E402

TARGETS = {198356533: [40, 47, 49, 54, 56, 58, 79, 81], 391904697: [1, 3, 5, 7, 8, 10, 11, 12]}
SHIFTS = (0.2, 0.37, 0.63, 0.8)
OFFSETS = (None, (0, 0), (21, 0), (-15, 15), (40, 10))


def run(tic, secs, cand, masks, star, inject=None):
    imgs = []
    for s in secs:
        r = pixel.difference_image(tic, s, cand, masks, star["ra"], star["dec"], inject=inject)
        if r is not None:
            imgs.append(r)
    return pixel.verdict(imgs, None)[0]


def main():
    T = pd.read_csv(cfg.ROOT / "targets.csv").set_index("tic")
    rows = []
    for tic, secs in TARGETS.items():
        r = T.loc[tic]
        star = search.stellar(tic)
        known = dict(period=float(r.period_d), t0=float(r.epoch_btjd), duration_d=float(r.duration_h) / 24)
        depth = float(r.depth_ppm) * 1e-6
        for s in secs:
            lcio.download_tpf(tic, s)
        summ = run(tic, secs, known, [], star)
        rows.append(dict(tic=tic, case="real transits of the known planet", shift=0.0, inject=None,
                         depth_ppm=depth * 1e6, **summ))
        print(f"TIC {tic} real transits -> {summ['status']}: {summ['note'][:200]}", flush=True)
        for sh in SHIFTS:
            fake = dict(known, t0=known["t0"] + sh * known["period"])
            for off in OFFSETS:
                inj = None if off is None else dict(east=off[0], north=off[1], depth=depth)
                summ = run(tic, secs, fake, [known], star, inj)
                case = "nothing injected" if off is None else (
                    "on target" if off == (0, 0) else f"{np.hypot(*off):.0f} arcsec off target")
                rows.append(dict(tic=tic, case=case, shift=sh, inject=off, depth_ppm=depth * 1e6, **summ))
                print(f"TIC {tic} phase+{sh} {case:24s} -> {summ['status']:4s} "
                      f"det {summ.get('detection_sigma', np.nan):.1f} sigma, best offset "
                      f"{summ.get('best_offset_arcsec', np.nan):.0f} arcsec, n_events {summ.get('n_events_used')}",
                      flush=True)
    out = cfg.RESULTS / "validation" / "pixel_selftest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)))
    d = pd.DataFrame(rows)
    print(d.groupby(["case", "status"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
