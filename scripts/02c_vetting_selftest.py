#!/usr/bin/env python
"""Self-test of the light-curve vetting tests on synthetic signals.

Injects four signals (one at a time) into the real light curve of one target
and checks that the tests give the expected verdicts:

  planet      400 ppm, b = 0.3, TIC density      -> everything passes
  eb_oddeven  alternating 400 / 150 ppm          -> odd/even fails
  eb_grazing  grazing (b = 1.1) + secondary      -> secondary and shape fail
  wrong_star  transit 3x too long for the star   -> density warning

Usage: python scripts/02c_vetting_selftest.py [TIC]      (default 260708537)
Writes results/validation/vetting_selftest.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import config as cfg, inject, lcio, runner, search, vet  # noqa: E402

P_INJ, DEPTH = 5.3172, 400e-6


def batman_lc(t, period, t0, rp, b, rho, u):
    return vet._batman_model((t - t0 + 0.5 * period) % period - 0.5 * period, period, rp, b, rho, u)


def main():
    tic = int(sys.argv[1]) if len(sys.argv) > 1 else 260708537
    row = pd.read_csv(cfg.ROOT / "targets.csv").set_index("tic").loc[tic]
    lc = lcio.load_stitched(tic, verbose=False)
    star = search.stellar(tic)
    rho = star.get("rho_tic") or star["M"] / star["R"] ** 3
    known = dict(period=float(row.period_d), t0=float(row.epoch_btjd), duration_d=float(row.duration_h) / 24)
    t = lc["time"]
    t0 = t[0] + 1.2345
    u = star["u"]
    cases = {}
    m = inject.transit_model(t, P_INJ, t0, DEPTH, star, b=0.3)
    cases["planet"] = (m, inject.duration_d(P_INJ, rho, np.sqrt(DEPTH), 0.3),
                       dict(odd_even="pass", secondary="pass", shape="pass"))
    odd = inject.transit_model(t, 2 * P_INJ, t0, 400e-6, star, b=0.3)
    even = inject.transit_model(t, 2 * P_INJ, t0 + P_INJ, 150e-6, star, b=0.3)
    cases["eb_oddeven"] = (odd + even - 1, inject.duration_d(P_INJ, rho, 0.02, 0.3),
                           dict(odd_even="fail"))
    # grazing eclipse of a large companion, diluted to ~400 ppm, plus a secondary half as deep
    g1 = batman_lc(t, P_INJ, t0, 0.3, 1.1, rho, u)
    g2 = batman_lc(t, P_INJ, t0 + 0.5 * P_INJ, 0.3, 1.1, rho, u)
    dil = DEPTH / (1 - g1.min())
    cases["eb_grazing"] = (1 - dil * (1 - g1) - 0.5 * dil * (1 - g2), inject.duration_d(P_INJ, rho, 0.3, 1.1),
                           dict(secondary="fail", shape="fail"))
    # same depth, but the duration of a star 27x less dense (3x longer transit)
    cases["wrong_star"] = (batman_lc(t, P_INJ, t0, np.sqrt(DEPTH), 0.3, rho / 27, u),
                           inject.duration_d(P_INJ, rho / 27, np.sqrt(DEPTH), 0.3), dict(shape="warn"))
    results, ok_all = {}, True
    for name, (model, dur, expect) in cases.items():
        lc2 = dict(lc, flux=lc["flux"] * model)
        cand = dict(period=P_INJ, t0=t0, duration_d=float(dur))
        v = vet.vet_lightcurve(lc2, [known], cand, [])
        P, tc, info = vet.refine_ephemeris(v, P_INJ, t0, dur)
        ev = vet.transit_events(v, P, tc, dur)
        depth, derr, _ = vet.wmean(ev["depth"], ev["err"])
        tests = dict(odd_even=vet.test_odd_even(ev), secondary=vet.test_secondary(v, P, tc, dur, depth),
                     shape=vet.test_shape(v, P, tc, dur, max(depth, 1e-6), star), sectors=vet.test_sectors(ev),
                     systematics=vet.test_systematics(ev, lc2, v, P, dur))
        got = {k: tests[k]["status"] for k in tests}
        ok = all(got[k] == e for k, e in expect.items())
        ok_all &= ok
        results[name] = dict(expected=expect, got=got, ok=bool(ok), depth_ppm=depth * 1e6, depth_err_ppm=derr * 1e6,
                             n_transits=int(len(ev["tc"])), notes={k: tests[k]["note"] for k in tests})
        print(f"{name:11s} {'OK  ' if ok else 'FAIL'} depth {depth * 1e6:.0f}+-{derr * 1e6:.0f} ppm  "
              + "  ".join(f"{k}={s}" for k, s in got.items()))
        for k in expect:
            print(f"     {k}: {tests[k]['note'][:230]}")
    out = cfg.RESULTS / "validation" / "vetting_selftest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dict(tic=tic, period=P_INJ, cases=results, all_ok=bool(ok_all)), indent=1, default=float))
    print("all expected verdicts reproduced" if ok_all else "MISMATCH")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
