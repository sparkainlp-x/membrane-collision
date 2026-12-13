# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.3.0 — fatigue vs shielding race.

Executes arms A-C exactly as frozen in prereg_v0.3.0.md and
evaluates claims C1-C16. Usage:
  python run_v030.py [--seed 505] [--out results_v0.3.0.json]
Robustness: --seed 606 --out /tmp/results_robust_v030.json (kept
out of the package).
"""

import argparse
import json

import numpy as np

import collision as mc
import fatigue as ft

HITS = 10


def t90(summaries):
    """First hit index (1-based) with pooled viability < 0.90,
    or HITS+1 if never."""
    for i, s in enumerate(summaries, start=1):
        if s["cold_viable_pooled"] < 0.90:
            return i
    return HITS + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=505)
    ap.add_argument("--out", default="results_v0.3.0.json")
    ap.add_argument("--trials", type=int, default=mc.TRIALS)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    T = args.trials
    blocky = mc.blocky_code()
    R = {"seed": args.seed, "trials": T, "hits": HITS, "arms": {}}

    def record_curve(name, summaries):
        entry = {
            "summaries": summaries,
            "viable_curve": ft.curve(summaries, "cold_viable_pooled"),
            "fidelity_curve": ft.curve(summaries, "cold_fidelity_pooled"),
            "imprint_curve": ft.curve(summaries, "hot_imprint_fidelity"),
            "t90": t90(summaries),
        }
        R["arms"][name] = entry
        print(f"{name:<24} via "
              + " ".join(f"{v:.3f}" for v in entry["viable_curve"]))
        print(f"{'':<24} fid "
              + " ".join(f"{v:.3f}" for v in entry["fidelity_curve"])
              + f"  t90={entry['t90']}")
        return entry

    # Arm A: fatigue curves, n in {2,3,4,6}, eta in {1.5, 2.0}
    A = {}
    for eta in (1.5, 2.0):
        for n in (2, 3, 4, 6):
            print(f"== A: eta={eta} n={n} x{HITS} hits ==")
            summaries, _ = ft.repeated_hits(rng, T, n, eta, hits=HITS)
            A[(eta, n)] = record_curve(f"A_eta{eta}_n{n}", summaries)

    # Arm B: recovery — rest between hits
    B = {}
    for (n, eta, t_rest) in ((3, 2.0, 10.0), (3, 2.0, 50.0),
                             (2, 1.5, 50.0)):
        print(f"== B: eta={eta} n={n} rest={t_rest} x{HITS} hits ==")
        summaries, _ = ft.repeated_hits(rng, T, n, eta, hits=HITS,
                                        t_rest=t_rest)
        B[(n, eta, t_rest)] = record_curve(
            f"B_eta{eta}_n{n}_rest{int(t_rest)}", summaries)

    # Arm C: dissenter dose at n=6, single hit
    C = {}
    for eta in (1.5, 2.0):
        for k in (1, 2, 3):
            print(f"== C: eta={eta} {6 - k}+{k} ==")
            codes = [blocky] * (6 - k) + [mc.random_codes(rng, T)
                                          for _ in range(k)]
            res = mc.run_collision(rng, T, codes, eta)
            s = res["summary"]
            maj, dis = ft.majority_dissenter(s, 6 - k, k)
            entry = {"summary": s,
                     "summary_window": res["summary_window"],
                     "majority_viable": maj,
                     "dissenter_viable": dis}
            R["arms"][f"C_eta{eta}_{6 - k}plus{k}"] = entry
            C[(eta, k)] = entry
            print(f"   pooled_via={s['cold_viable_pooled']:.3f} "
                  f"maj_via={maj:.3f} diss_via={dis:.3f} "
                  f"imprint={s['hot_imprint_fidelity']:.3f}")

    # ---- Claims (prereg_v0.3.0.md) ----
    via = lambda e, h: e["viable_curve"][h - 1]
    fid = lambda e, h: e["fidelity_curve"][h - 1]
    claims = {}
    claims["C1"] = bool(via(A[(1.5, 2)], 10) <= 0.15
                        and fid(A[(1.5, 2)], 10)
                        <= fid(A[(1.5, 2)], 1) - 0.10)
    claims["C2"] = bool(fid(A[(1.5, 3)], 10)
                        <= fid(A[(1.5, 3)], 1) - 0.02
                        and via(A[(1.5, 3)], 10) >= 0.85)
    claims["C3"] = bool(via(A[(1.5, 4)], 10) >= 0.98
                        and fid(A[(1.5, 4)], 10)
                        <= fid(A[(1.5, 4)], 1) - 0.003)
    claims["C4"] = bool(via(A[(2.0, 3)], 10) <= 0.60
                        and via(A[(2.0, 3)], 1)
                        - via(A[(2.0, 3)], 10) >= 0.30)
    claims["C5"] = bool(0.85 <= via(A[(2.0, 4)], 10) <= 0.99
                        and fid(A[(2.0, 4)], 1)
                        - fid(A[(2.0, 4)], 10) >= 0.02)
    claims["C6"] = bool(all(via(A[(eta, 6)], 10) >= 0.99
                            and fid(A[(eta, 6)], 10) >= 0.99
                            for eta in (1.5, 2.0)))
    claims["C7"] = bool(A[(2.0, 2)]["t90"] < A[(2.0, 3)]["t90"]
                        < A[(2.0, 4)]["t90"]
                        and A[(2.0, 6)]["t90"] >= A[(2.0, 4)]["t90"])
    drops = [fid(A[(2.0, n)], 1) - fid(A[(2.0, n)], 10)
             for n in (2, 3, 4, 6)]
    claims["C8"] = bool(drops[0] > drops[1] > drops[2] > drops[3])
    b3r50 = B[(3, 2.0, 50.0)]
    b3r10 = B[(3, 2.0, 10.0)]
    b2r50 = B[(2, 1.5, 50.0)]
    claims["C9"] = bool(via(b3r50, 10) <= 0.65
                        and fid(b3r50, 10) <= fid(b3r50, 1) - 0.05)
    claims["C10"] = bool(fid(b3r50, 10)
                         >= fid(A[(2.0, 3)], 10) + 0.005)
    claims["C11"] = bool(abs(fid(b3r50, 10) - fid(b3r10, 10)) <= 0.02
                         and via(b3r50, 10) <= 0.65
                         and via(b3r10, 10) <= 0.65)
    claims["C12"] = bool(via(b2r50, 10) <= 0.20
                         and fid(b2r50, 1) - fid(b2r50, 10) >= 0.10)
    claims["C13"] = bool(
        all(C[(eta, k)]["majority_viable"] >= 0.98
            for eta in (1.5, 2.0) for k in (1, 2))
        and all(C[(eta, k)]["dissenter_viable"] <= 0.05
                for eta in (1.5, 2.0) for k in (1, 2, 3)))
    claims["C14"] = bool(C[(2.0, 3)]["majority_viable"] <= 0.95
                         and C[(1.5, 3)]["majority_viable"] >= 0.93
                         and C[(2.0, 3)]["majority_viable"]
                         <= C[(2.0, 2)]["majority_viable"] - 0.05)
    claims["C15"] = bool(C[(1.5, 2)]["majority_viable"] >= 0.98
                         and 0.60 <= C[(1.5, 2)]["summary"]
                         ["cold_viable_pooled"] <= 0.73)
    claims["C16"] = bool(C[(1.5, 3)]["summary"]
                         ["hot_imprint_fidelity"] >= 0.90)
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
