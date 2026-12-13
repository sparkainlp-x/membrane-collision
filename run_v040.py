# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.4.0 — hits-to-failure law + pinning-dose repair.

Executes arms A-B exactly as frozen in prereg_v0.4.0.md and
evaluates claims C1-C14. Each arm has its own RNG stream
default_rng([seed, arm_index]) in the fixed arm order below,
so results are identical serial or parallel (--workers).
Usage:
  python run_v040.py [--seed 707] [--out results_v0.4.0.json]
Robustness: --seed 808 --out /tmp/results_robust_v040.json
(kept out of the package).
"""

import argparse
import json
import math
from multiprocessing import Pool

import numpy as np

import collision as mc
import fatigue as ft
import hits as ht

HITS_A = 50
HITS_B = 20

# Fixed arm order (arm_index = position): Arm A races, then
# Arm B repair. (name, n_cold, eta, hits, repair_kwargs)
ARMS = (
    [(f"A_eta{eta}_n{n}", n, eta, HITS_A, None)
     for eta in (1.5, 2.0) for n in (3, 4, 6, 8)]
    + [("B_none", 3, 2.0, HITS_B, None),
       ("B_rest", 3, 2.0, HITS_B, dict(t_rep=10.0)),
       ("B_pin2", 3, 2.0, HITS_B, dict(t_rep=10.0, a_pin=2.0)),
       ("B_pin4", 3, 2.0, HITS_B, dict(t_rep=10.0, a_pin=4.0)),
       ("B_code025", 3, 2.0, HITS_B,
        dict(t_rep=10.0, a_code=0.25)),
       ("B_code1", 3, 2.0, HITS_B, dict(t_rep=10.0, a_code=1.0)),
       ("B_code025T2", 3, 2.0, HITS_B,
        dict(t_rep=2.0, a_code=0.25))]
)


def run_arm(job):
    idx, seed, trials = job
    name, n, eta, hits, rk = ARMS[idx]
    rng = np.random.default_rng([seed, idx])
    summaries, _ = ht.repeated_hits_repair(
        rng, trials, n, eta, hits=hits, repair_kwargs=rk)
    via = ft.curve(summaries, "cold_viable_pooled")
    fid = ft.curve(summaries, "cold_fidelity_pooled")
    entry = {
        "n_cold": n, "eta": eta, "hits": hits,
        "repair": rk,
        "summaries": summaries,
        "viable_curve": via,
        "fidelity_curve": fid,
        "imprint_curve": ft.curve(summaries,
                                  "hot_imprint_fidelity"),
        "t_via50": ht.first_below(via, 0.50),
        "t_fid95": ht.first_below(fid, 0.95),
        "erosion_rate": ht.erosion_rate(fid),
    }
    return name, entry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=707)
    ap.add_argument("--out", default="results_v0.4.0.json")
    ap.add_argument("--trials", type=int, default=200)
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()
    T = args.trials
    jobs = [(i, args.seed, T) for i in range(len(ARMS))]
    if args.workers > 1:
        with Pool(args.workers) as pool:
            results = pool.map(run_arm, jobs)
    else:
        results = [run_arm(j) for j in jobs]
    R = {"seed": args.seed, "trials": T, "arms": {}}
    A, B = {}, {}
    for name, entry in results:
        R["arms"][name] = entry
        if name.startswith("A_"):
            A[(entry["eta"], entry["n_cold"])] = entry
        else:
            B[name[2:]] = entry
        print(f"{name:<14} t_via50={entry['t_via50']:>2} "
              f"t_fid95={entry['t_fid95']:>2} "
              f"rate={entry['erosion_rate']:.5f} "
              f"via_last={entry['viable_curve'][-1]:.3f} "
              f"fid_last={entry['fidelity_curve'][-1]:.3f}",
              flush=True)

    # Scaling fits (eta=2.0, fit n=3,4,6, predict held-out n=8)
    ns_fit = [3, 4, 6]
    rates_fit = [A[(2.0, n)]["erosion_rate"] for n in ns_fit]
    obs8 = A[(2.0, 8)]["erosion_rate"]
    obs8_eff = max(obs8, 1.0 / (T * 8 * mc.N * (HITS_A - 1)))
    scaling = {"ns_fit": ns_fit, "rates_fit": rates_fit,
               "rate_n8_observed": obs8,
               "rate_n8_observed_eff": obs8_eff}
    for form in ("exp", "power", "linear"):
        pred = ht.fit_predict(ns_fit, rates_fit, 8, form)
        scaling[f"pred_n8_{form}"] = pred
        scaling[f"logerr_n8_{form}"] = (
            abs(math.log(pred / obs8_eff)) if pred > 0 else None)
    R["scaling_eta2"] = scaling
    print("scaling eta=2.0 rates fit", rates_fit,
          "obs8", obs8, "pred exp/power/linear",
          scaling["pred_n8_exp"], scaling["pred_n8_power"],
          scaling["pred_n8_linear"], flush=True)

    # ---- Claims (prereg_v0.4.0.md) ----
    via = lambda e, h: e["viable_curve"][h - 1]
    fid = lambda e, h: e["fidelity_curve"][h - 1]
    rate = lambda eta, n: A[(eta, n)]["erosion_rate"]
    claims = {}
    claims["C1"] = bool(A[(2.0, 3)]["t_via50"] <= 10
                        and A[(2.0, 3)]["t_fid95"] <= 6)
    claims["C2"] = bool(10 <= A[(2.0, 4)]["t_fid95"] <= 30
                        and via(A[(2.0, 4)], 50) >= 0.45)
    claims["C3"] = bool(A[(2.0, 6)]["t_fid95"] == 51
                        and A[(2.0, 8)]["t_fid95"] == 51
                        and fid(A[(2.0, 6)], 50) >= 0.98
                        and fid(A[(2.0, 8)], 50) >= 0.995)
    claims["C4"] = bool(20 <= A[(1.5, 3)]["t_via50"] <= 45
                        and A[(1.5, 4)]["t_fid95"] == 51
                        and fid(A[(1.5, 4)], 50) >= 0.95
                        and fid(A[(1.5, 6)], 50) >= 0.995
                        and fid(A[(1.5, 8)], 50) >= 0.995)
    claims["C5"] = bool(rate(2.0, 3) > rate(2.0, 4)
                        > rate(2.0, 6) > rate(2.0, 8)
                        and rate(1.5, 3) > rate(1.5, 4)
                        > rate(1.5, 6)
                        and rate(1.5, 8)
                        <= rate(1.5, 6) + 0.00002)
    claims["C6"] = bool(
        0.25 <= scaling["pred_n8_exp"] / obs8_eff <= 4.0
        and scaling["logerr_n8_exp"]
        < scaling["logerr_n8_power"])
    claims["C7"] = bool(rate(2.0, 3) / rate(2.0, 4) >= 2.5
                        and rate(2.0, 4) / rate(2.0, 6) >= 5)
    claims["C8"] = bool(rate(2.0, 3) >= 2 * rate(1.5, 3)
                        and rate(2.0, 4) >= 2 * rate(1.5, 4))
    claims["C9"] = bool(via(B["pin2"], 20) <= 0.25
                        and via(B["pin4"], 20) <= 0.25
                        and fid(B["pin2"], 20)
                        <= fid(B["rest"], 20) - 0.01)
    claims["C10"] = bool(via(B["pin2"], 20)
                         <= via(B["none"], 20) + 0.08
                         and B["pin2"]["t_via50"]
                         <= B["none"]["t_via50"] + 3)
    claims["C11"] = bool(via(B["code025"], 20) >= 0.40
                         and fid(B["code025"], 20) >= 0.88)
    claims["C12"] = bool(via(B["code1"], 20) >= 0.90
                         and fid(B["code1"], 20) >= 0.96
                         and B["code1"]["t_via50"] == 21)
    claims["C13"] = bool(via(B["code1"], 20)
                         > via(B["code025"], 20)
                         > via(B["code025T2"], 20))
    claims["C14"] = bool(via(B["code025"], 20)
                         >= via(B["pin4"], 20) + 0.25)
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
