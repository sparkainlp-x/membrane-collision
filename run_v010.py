# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.1.0 — hot/cold membrane collision.

Executes arms A-H exactly as frozen in prereg_v0.1.0.md and
evaluates claims C1-C13. Usage:
  python run_v010.py [--seed 101] [--out results_v0.1.0.json]
Robustness: --seed 202 --out /tmp/results_robust.json (kept out of
the package).
"""

import argparse
import json

import numpy as np

import collision as mc

ETA_GRID = [0.0, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--out", default="results_v0.1.0.json")
    ap.add_argument("--trials", type=int, default=mc.TRIALS)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    T = args.trials
    blocky = mc.blocky_code()
    stripes = mc.stripes_code(8)
    R = {"seed": args.seed, "trials": T, "arms": {}}

    def record(name, res, extra=None):
        entry = {"summary": res["summary"], "summary_window": res["summary_window"]}
        if extra:
            entry.update(extra)
        R["arms"][name] = entry
        s = res["summary"]
        print(f"{name:<28} cold_fid={s['cold_fidelity_pooled']:.3f} "
              f"cold_via={s['cold_viable_pooled']:.3f} "
              f"imprint={s['hot_imprint_fidelity']:.3f} "
              f"hotC={s['hot_crystallinity']:.3f}")
        return res

    # Arm A: temperature sweep, 2 cold blocky same code
    print("== A: eta sweep, 2 cold blocky ==")
    sweep = {}
    for eta in ETA_GRID:
        res = mc.run_collision(rng, T, [blocky, blocky], eta)
        record(f"A_eta{eta}", res)
        sweep[eta] = res["summary"]
    R["eta_sweep"] = {str(e): sweep[e] for e in ETA_GRID}

    # Arm C: collective shielding at eta=1.5
    print("== C: collective, eta=1.5 ==")
    res_1c = record("C_1cold_g1", mc.run_collision(rng, T, [blocky], 1.5, g=1.0))
    res_1c2g = record("C_1cold_g2", mc.run_collision(rng, T, [blocky], 1.5, g=2.0))
    diff_codes = mc.random_codes(rng, T)
    res_diff = record("C_2cold_diff", mc.run_collision(rng, T, [blocky, diff_codes], 1.5))
    s_2c = sweep[1.5]

    # Arm D: pattern dependence at eta=1.5
    print("== D: pattern, eta=1.5 ==")
    res_stripes = mc.run_collision(rng, T, [stripes, stripes], 1.5)
    wall_mask = mc.wall_adjacent_mask(stripes)
    fr = mc.flip_rates([res_stripes["theta"][:, 1, :], res_stripes["theta"][:, 2, :]],
                       res_stripes["codes"], wall_mask)
    record("D_stripes", res_stripes, {"wall_flip_rates": fr,
                                      "wall_sites": int(np.sum(wall_mask))})
    print(f"   stripes wall flip in={fr['flip_rate_in']:.4f} out={fr['flip_rate_out']:.4f}")
    rand_codes = mc.random_codes(rng, T)
    res_rand = record("D_random", mc.run_collision(rng, T, [rand_codes, rand_codes], 1.5))

    # Arm E: controls
    print("== E: controls ==")
    res_nc_b = record("E_nocoll_blocky", mc.run_collision(rng, T, [blocky, blocky], 1.5, g=0.0))
    rand_codes2 = mc.random_codes(rng, T)
    res_nc_r = record("E_nocoll_random", mc.run_collision(rng, T, [rand_codes2, rand_codes2], 1.5, g=0.0))
    res_cc = record("E_coldcold", mc.run_collision(rng, T, [blocky, blocky], 0.0, hot_code=blocky))

    # Arm F: luminosity, matched g*T = 10, eta=1.5
    print("== F: luminosity ==")
    res_lum_lo = record("F_g0.5_T20", mc.run_collision(rng, T, [blocky, blocky], 1.5, g=0.5, t_coll=20.0))
    res_lum_hi = record("F_g2_T5", mc.run_collision(rng, T, [blocky, blocky], 1.5, g=2.0, t_coll=5.0))

    # Arm G: glancing, patch of 12 sites, eta=1.5
    print("== G: glancing ==")
    patch = np.zeros(mc.N)
    patch[:12] = 1.0
    res_gl = mc.run_collision(rng, T, [blocky, blocky], 1.5, patch_mask=patch)
    fr_gl = mc.flip_rates([res_gl["theta"][:, 1, :], res_gl["theta"][:, 2, :]],
                          res_gl["codes"], patch.astype(bool))
    record("G_glancing", res_gl, {"patch_flip_rates": fr_gl})
    print(f"   glancing flip in={fr_gl['flip_rate_in']:.4f} out={fr_gl['flip_rate_out']:.4f}")

    # Arm H: repeated collisions, fresh hot each round, eta=1.5
    print("== H: repeated x5 ==")
    rounds = []
    cold_phases = None
    for r in range(5):
        res = mc.run_collision(rng, T, [blocky, blocky], 1.5, cold_phases=cold_phases)
        cold_phases = [res["theta"][:, 1, :], res["theta"][:, 2, :]]
        rounds.append(res["summary"])
        print(f"   round {r + 1}: cold_fid={res['summary']['cold_fidelity_pooled']:.3f} "
              f"cold_via={res['summary']['cold_viable_pooled']:.3f} "
              f"imprint={res['summary']['hot_imprint_fidelity']:.3f}")
    R["repeated_rounds"] = rounds

    # ---- Claims (prereg_v0.1.0.md) ----
    via = lambda s: s["cold_viable_pooled"]
    fid = lambda s: s["cold_fidelity_pooled"]
    imp = lambda s: s["hot_imprint_fidelity"]
    band_min = min(via(sweep[e]) for e in ETA_GRID if 1.0 <= e <= 2.5)
    claims = {}
    claims["C1"] = bool(band_min <= 0.92
                        and via(sweep[4.0]) >= band_min + 0.08
                        and via(sweep[0.5]) >= 0.98)
    claims["C2"] = bool(imp(sweep[0.5]) >= 0.95 and imp(sweep[3.0]) <= 0.75
                        and imp(sweep[0.5]) - imp(sweep[3.0]) >= 0.25)
    claims["C3"] = bool(via(sweep[1.0]) >= 0.95 and imp(sweep[1.0]) >= 0.90
                        and sweep[1.0]["hot_d_vs_cold1"] >= 0.75)
    claims["C4"] = bool(via(s_2c) - via(res_1c["summary"]) >= 0.40)
    claims["C5"] = bool(fid(res_1c["summary"]) - fid(res_1c2g["summary"]) >= 0.08
                        and via(s_2c) - via(res_1c2g["summary"]) >= 0.50)
    claims["C6"] = bool(via(s_2c) - via(res_diff["summary"]) >= 0.30)
    claims["C7"] = bool(via(s_2c) - via(res_rand["summary"]) >= 0.40
                        and via(res_stripes["summary"]) - via(res_rand["summary"]) >= 0.30
                        and via(s_2c) - via(res_stripes["summary"]) >= 0.02)
    claims["C8"] = bool(fr["flip_rate_out"] > 0
                        and fr["flip_rate_in"] >= 1.5 * fr["flip_rate_out"])
    claims["C9"] = bool(via(res_nc_b["summary"]) >= 0.98
                        and via(res_nc_r["summary"]) >= 0.98
                        and 0.45 <= imp(res_nc_b["summary"]) <= 0.55)
    claims["C10"] = bool(via(res_cc["summary"]) >= 0.98
                         and imp(res_cc["summary"]) >= 0.98)
    claims["C11"] = bool(via(res_lum_lo["summary"]) >= via(res_lum_hi["summary"]) + 0.08)
    # Frozen bar is flip_in >= 3 * flip_out; flip_out = 0 satisfies it
    # (perfect localization). No positivity guard in the prereg.
    claims["C12"] = bool(fr_gl["flip_rate_in"] >= 3.0 * fr_gl["flip_rate_out"]
                         and via(res_gl["summary"]) >= via(s_2c) + 0.05)
    claims["C13"] = bool(fid(rounds[4]) <= fid(rounds[0]) - 0.03)
    R["claims"] = claims
    R["score"] = f"{sum(claims.values())}/{len(claims)}"
    R["band_min_viable"] = band_min
    print("== claims ==")
    for k, v in claims.items():
        print(f"  {k}: {'PASS' if v else 'FAIL'}")
    print(f"score {R['score']} (seed {args.seed})")

    with open(args.out, "w") as f:
        json.dump(R, f, indent=2, sort_keys=True)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
