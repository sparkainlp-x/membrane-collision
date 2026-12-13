# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.2.0 — three-or-more cold scaling.

Executes arms A-E exactly as frozen in prereg_v0.2.0.md and
evaluates claims C1-C13. Usage:
  python run_v020.py [--seed 303] [--out results_v0.2.0.json]
Robustness: --seed 404 --out /tmp/results_robust_v020.json (kept
out of the package).
"""

import argparse
import json

import numpy as np

import collision as mc

ETA_GRID = [0.5, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 3.0, 4.0]


def damage_centroid(sweep):
    """sum(eta*(1-fidelity))/sum(1-fidelity) over the eta grid."""
    num = sum(e * (1.0 - sweep[e]["cold_fidelity_pooled"]) for e in ETA_GRID)
    den = sum(1.0 - sweep[e]["cold_fidelity_pooled"] for e in ETA_GRID)
    return num / den


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=303)
    ap.add_argument("--out", default="results_v0.2.0.json")
    ap.add_argument("--trials", type=int, default=mc.TRIALS)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    T = args.trials
    blocky = mc.blocky_code()
    R = {"seed": args.seed, "trials": T, "arms": {}}

    def record(name, res, extra=None):
        entry = {"summary": res["summary"],
                 "summary_window": res["summary_window"]}
        if extra:
            entry.update(extra)
        R["arms"][name] = entry
        s = res["summary"]
        print(f"{name:<28} cold_fid={s['cold_fidelity_pooled']:.3f} "
              f"cold_via={s['cold_viable_pooled']:.3f} "
              f"imprint={s['hot_imprint_fidelity']:.3f} "
              f"impvia={s['hot_imprint_viable']:.3f} "
              f"hotC={s['hot_crystallinity']:.3f}")
        return res

    # Arm B: melt-band sweep, n in {1,2,4} (Arm A cells n=1,2,4
    # at eta 1.5/2.0 are read from here)
    sweeps = {}
    for n in (1, 2, 4):
        print(f"== B: eta sweep, n={n} ==")
        sweeps[n] = {}
        for eta in ETA_GRID:
            res = mc.run_collision(rng, T, [blocky] * n, eta)
            record(f"B_n{n}_eta{eta}", res)
            sweeps[n][eta] = res["summary"]
    R["eta_sweeps"] = {str(n): {str(e): sweeps[n][e] for e in ETA_GRID}
                       for n in sweeps}

    # Arm A extra: shielding curve n in {3,6,8} at eta 1.5/2.0
    print("== A: shielding curve n=3,6,8 ==")
    curve = {1.5: {}, 2.0: {}}
    for eta in (1.5, 2.0):
        for n in (1, 2, 4):
            curve[eta][n] = sweeps[n][eta]
        for n in (3, 6, 8):
            res = mc.run_collision(rng, T, [blocky] * n, eta)
            record(f"A_eta{eta}_n{n}", res)
            curve[eta][n] = res["summary"]
    R["shielding_curve"] = {str(e): {str(n): curve[e][n]
                                     for n in (1, 2, 3, 4, 6, 8)}
                            for e in curve}

    # Arm D extra: n=8 at high eta (imprint melt)
    print("== D: n=8 high eta ==")
    n8_hi = {}
    for eta in (2.5, 3.0, 4.0):
        res = mc.run_collision(rng, T, [blocky] * 8, eta)
        record(f"D_n8_eta{eta}", res)
        n8_hi[eta] = res["summary"]

    # Arm C: coherence gate at scale
    print("== C: dissenter / all-different ==")
    diss = {}
    for eta in (1.5, 2.0):
        res = mc.run_collision(
            rng, T, [blocky, blocky, blocky, mc.random_codes(rng, T)], eta)
        s = res["summary"]
        extra = {"majority_viable": float(np.mean(
                     [s[f"cold{i}_viable"] for i in (1, 2, 3)])),
                 "dissenter_viable": s["cold4_viable"]}
        record(f"C_eta{eta}_3plus1", res, extra)
        diss[(eta, "3+1")] = (s, extra)
        print(f"   majority_via={extra['majority_viable']:.3f} "
              f"dissenter_via={extra['dissenter_viable']:.3f}")
        res = mc.run_collision(
            rng, T, [blocky, blocky, mc.random_codes(rng, T)], eta)
        s = res["summary"]
        extra = {"majority_viable": float(np.mean(
                     [s[f"cold{i}_viable"] for i in (1, 2)])),
                 "dissenter_viable": s["cold3_viable"]}
        record(f"C_eta{eta}_2plus1", res, extra)
        diss[(eta, "2+1")] = (s, extra)
        print(f"   majority_via={extra['majority_viable']:.3f} "
              f"dissenter_via={extra['dissenter_viable']:.3f}")
        codes4 = [mc.random_codes(rng, T) for _ in range(4)]
        res = mc.run_collision(rng, T, codes4, eta)
        record(f"C_eta{eta}_alldiff4", res)
        diss[(eta, "alldiff")] = (res["summary"], {})

    # Arm E: controls
    print("== E: controls ==")
    res_2cg2 = record("E_2cold_g2ea_eta1.5",
                      mc.run_collision(rng, T, [blocky, blocky], 1.5, g=2.0))
    res_1cg4 = record("E_1cold_g4_eta1.5",
                      mc.run_collision(rng, T, [blocky], 1.5, g=4.0))
    res_nc = record("E_nocoll_n4",
                    mc.run_collision(rng, T, [blocky] * 4, 1.5, g=0.0))

    # ---- Claims (prereg_v0.2.0.md) ----
    via = lambda s: s["cold_viable_pooled"]
    fid = lambda s: s["cold_fidelity_pooled"]
    imp = lambda s: s["hot_imprint_fidelity"]
    band_min = {n: min(via(sweeps[n][e]) for e in ETA_GRID if 1.0 <= e <= 2.5)
                for n in (1, 2, 4)}
    centroid = {n: damage_centroid(sweeps[n]) for n in (1, 2, 4)}
    R["band_min_viable"] = {str(n): band_min[n] for n in band_min}
    R["damage_centroid"] = {str(n): centroid[n] for n in centroid}
    print(f"band_min viable: {band_min}")
    print(f"damage centroid: {centroid}")

    claims = {}
    g12 = via(curve[1.5][2]) - via(curve[1.5][1])
    g24 = via(curve[1.5][4]) - via(curve[1.5][2])
    claims["C1"] = bool(via(curve[1.5][3]) >= 0.98
                        and via(curve[1.5][8]) - via(curve[1.5][3]) <= 0.02
                        and g12 >= 0.50 and g24 <= 0.25 * g12)
    g12 = via(curve[2.0][2]) - via(curve[2.0][1])
    g24 = via(curve[2.0][4]) - via(curve[2.0][2])
    claims["C2"] = bool(via(curve[2.0][3]) >= 0.95
                        and via(curve[2.0][8]) - via(curve[2.0][4]) <= 0.02
                        and g24 <= 0.50 * g12)
    claims["C3"] = bool(fid(curve[2.0][4]) - fid(curve[2.0][2]) >= 0.02
                        and fid(curve[2.0][8]) >= fid(curve[2.0][4]))
    claims["C4"] = bool(imp(curve[2.0][4]) - imp(curve[2.0][2]) >= 0.08
                        and imp(curve[2.0][8]) - imp(curve[2.0][2]) >= 0.15)
    claims["C5"] = bool(band_min[4] >= band_min[2] + 0.10
                        and band_min[2] >= band_min[1] + 0.30)
    claims["C6"] = bool(centroid[4] >= centroid[1] + 0.30
                        and centroid[2] >= centroid[1])
    claims["C7"] = bool(diss[(1.5, "3+1")][1]["majority_viable"] >= 0.95
                        and diss[(1.5, "3+1")][1]["dissenter_viable"] <= 0.20
                        and diss[(2.0, "3+1")][1]["majority_viable"] >= 0.90)
    claims["C8"] = bool(via(diss[(1.5, "2+1")][0])
                        <= via(diss[(1.5, "3+1")][0]) - 0.05)
    claims["C9"] = bool(via(diss[(1.5, "alldiff")][0]) <= 0.05
                        and via(curve[1.5][4])
                        - via(diss[(1.5, "alldiff")][0]) >= 0.90)
    claims["C10"] = bool(imp(sweeps[4][3.0]) >= imp(sweeps[2][3.0]) + 0.05
                         and imp(n8_hi[3.0]) >= 0.80
                         and imp(n8_hi[3.0]) >= imp(sweeps[2][2.0]))
    claims["C11"] = bool(curve[2.0][4]["hot_imprint_viable"] >= 0.40
                         and curve[2.0][2]["hot_imprint_viable"] <= 0.05)
    claims["C12"] = bool(via(curve[1.5][4]) - via(res_2cg2["summary"]) >= 0.15
                         and via(res_1cg4["summary"]) <= 0.05
                         and fid(res_2cg2["summary"])
                         >= fid(res_1cg4["summary"]) + 0.10)
    claims["C13"] = bool(via(res_nc["summary"]) >= 0.98
                         and 0.45 <= imp(res_nc["summary"]) <= 0.55)
    R["claims"] = claims
    R["score"] = f"{sum(claims.values())}/{len(claims)}"
    print("== claims ==")
    for k, v in claims.items():
        print(f"  {k}: {'PASS' if v else 'FAIL'}")
    print(f"score {R['score']} (seed {args.seed})")

    with open(args.out, "w") as f:
        json.dump(R, f, indent=2, sort_keys=True)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
