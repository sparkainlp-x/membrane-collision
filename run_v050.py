# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Scored run v0.5.0 — repair by coupling to the majority.

Executes the arms frozen in prereg_v0.5.0.md and evaluates
claims C1-C16. Paired design: one wound pool (n=3, eta=2.0,
10 hits, no repair), every arm acts on copies of the same
600 specimens (200 trials x 3). Partner jitter shared per
partner count/type. Streams: default_rng(seed) wound,
[seed, 1] partners, [seed, 7]/[seed, 8] independent
wounded partner pools. Usage:
  python run_v050.py [--seed 909] [--out results_v0.5.0.json]
Robustness: --seed 1010 --out /tmp/results_robust_v050.json
(kept out of the package).
"""

import argparse
import json

import numpy as np

import collision as mc
import hits as ht
import majority as mj


def slot_fidelities(partner_phases, slot_codes):
    """Mean fidelity per partner slot vs that slot's code."""
    return [float(np.mean(mj.membrane_fidelity(partner_phases[i],
                                               slot_codes[i])))
            for i in range(partner_phases.shape[0])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=909)
    ap.add_argument("--out", default="results_v0.5.0.json")
    ap.add_argument("--trials", type=int, default=200)
    args = ap.parse_args()
    seed, T = args.seed, args.trials
    code = mc.blocky_code()
    stripes = mc.stripes_code()

    spec, phases, wound_summaries = mj.wound_pool(
        np.random.default_rng(seed), T)
    S = len(spec)
    dec = [mc.decode(p) for p in phases]
    agreement = [float(np.mean(dec[i] == dec[j]))
                 for i, j in ((0, 1), (0, 2), (1, 2))]
    rngp = np.random.default_rng([seed, 1])
    P = {m: mj.fresh_partners(rngp, m, S, code) for m in (1, 2, 3)}
    Pd2 = mj.fresh_partners(rngp, 2, S, 1 - code)
    Ps2 = mj.fresh_partners(rngp, 2, S, stripes)
    Pd1 = mj.fresh_partners(rngp, 1, S, 1 - code)
    indepA, _, _ = mj.wound_pool(np.random.default_rng([seed, 7]), T)
    indepB, _, _ = mj.wound_pool(np.random.default_rng([seed, 8]), T)

    R = {"seed": seed, "trials": T, "specimens": S,
         "wound_viable_curve": [s["cold_viable_pooled"]
                                for s in wound_summaries],
         "wound_fidelity_curve": [s["cold_fidelity_pooled"]
                                  for s in wound_summaries],
         "trio_decode_agreement": agreement,
         "arms": {}}
    A = R["arms"]
    A["pre"] = mj.summarize_repair(spec, None, code)

    # Coupling arms, tau=10 batch then tau-dose batch.
    # (name, partners, g, tau, partner_code, slot_codes)
    batch10 = [
        ("none", None, 0.0, 10.0, None, None),
        ("maj_m1_g025", P[1], 0.25, 10.0, code, [code]),
        ("maj_m1_g05", P[1], 0.5, 10.0, code, [code]),
        ("maj_m1_g1", P[1], 1.0, 10.0, code, [code]),
        ("maj_m2_g01", P[2], 0.1, 10.0, code, [code] * 2),
        ("maj_m2_g025", P[2], 0.25, 10.0, code, [code] * 2),
        ("maj_m2_g05", P[2], 0.5, 10.0, code, [code] * 2),
        ("maj_m3_g025", P[3], 0.25, 10.0, code, [code] * 3),
        ("diss_compl_m2_g05", Pd2, 0.5, 10.0, 1 - code,
         [1 - code] * 2),
        ("diss_stripes_m2_g1", Ps2, 1.0, 10.0, stripes,
         [stripes] * 2),
        ("diss_compl_m1_g1", Pd1, 1.0, 10.0, 1 - code, [1 - code]),
        ("indep_wounded_m2_g05", np.stack([indepA, indepB]),
         0.5, 10.0, code, [code] * 2),
        ("indep_wounded_m1_g05", indepA[None], 0.5, 10.0, code,
         [code]),
        ("mix_1H1D_g05", np.concatenate([P[1], Pd1]), 0.5, 10.0,
         None, [code, 1 - code]),
        ("mix_2H1D_g05", np.concatenate([P[2], Pd1]), 0.5, 10.0,
         None, [code, code, 1 - code]),
    ]
    batch_tau = [
        ("maj_m2_g05_tau1", P[2], 0.5, 1.0, code, [code] * 2),
        ("maj_m2_g05_tau2", P[2], 0.5, 2.0, code, [code] * 2),
        ("maj_m2_g05_tau5", P[2], 0.5, 5.0, code, [code] * 2),
        ("maj_m2_g1_tau1", P[2], 1.0, 1.0, code, [code] * 2),
        ("maj_m2_g1_tau2", P[2], 1.0, 2.0, code, [code] * 2),
    ]
    for batch in (batch10, batch_tau):
        arms = [dict(partners=p, g=g, tau=tau)
                for _, p, g, tau, _, _ in batch]
        results = mj.couple_repair_batch(spec, arms)
        for (name, _, g, tau, pcode, slots), (sp, parts) in zip(
                batch, results):
            entry = mj.summarize_repair(sp, parts, code, pcode)
            entry["g"] = g
            entry["tau"] = tau
            if slots is not None:
                entry["partner_slot_fidelity"] = slot_fidelities(
                    parts, slots)
            if name.startswith("diss_compl"):
                entry["fidelity_to_dissenter"] = float(np.mean(
                    mj.membrane_fidelity(sp, 1 - code)))
            if name.startswith("diss_stripes"):
                entry["fidelity_to_dissenter"] = float(np.mean(
                    mj.membrane_fidelity(sp, stripes)))
            A[name] = entry
            print(f"{name:<24} via={entry['viable']:.3f} "
                  f"fid={entry['fidelity']:.3f}", flush=True)

    # Pinning arms (v0.4.0 doses, tau=10 + settle 2).
    for name, kw in [("blind_pin4", dict(t_rep=10.0, a_pin=4.0)),
                     ("code025", dict(t_rep=10.0, a_code=0.25)),
                     ("code1", dict(t_rep=10.0, a_code=1.0))]:
        out = ht.repair([spec], code=code, **kw)[0]
        out, _ = mj.couple_repair(out, None, 0.0, 0.0)
        A[name] = mj.summarize_repair(out, None, code)
        print(f"{name:<24} via={A[name]['viable']:.3f} "
              f"fid={A[name]['fidelity']:.3f}", flush=True)

    # Wounded trio mutual coupling (common-mode majority).
    for name, g in [("trio_mutual_g05", 0.5),
                    ("trio_mutual_g2", 2.0)]:
        out = mj.mutual_repair(phases, g=g, tau=10.0)
        A[name] = mj.summarize_repair(
            np.concatenate(out, axis=0), None, code)
        print(f"{name:<24} via={A[name]['viable']:.3f} "
              f"fid={A[name]['fidelity']:.3f}", flush=True)

    # ---- Claims (prereg_v0.5.0.md) ----
    via = lambda n: A[n]["viable"]
    fid = lambda n: A[n]["fidelity"]
    claims = {}
    claims["C1"] = bool(0.25 <= via("pre") <= 0.60
                        and 0.83 <= fid("pre") <= 0.92
                        and min(agreement) >= 0.99)
    claims["C2"] = bool(via("none") <= via("pre") + 0.05
                        and via("blind_pin4") <= via("pre") + 0.05
                        and fid("blind_pin4") <= fid("pre") + 0.01)
    claims["C3"] = bool(via("maj_m2_g05") >= 0.95
                        and fid("maj_m2_g05") >= 0.98)
    claims["C4"] = bool(via("maj_m2_g05") >= via("code1") - 0.03
                        and fid("maj_m2_g05") >= fid("code1") - 0.01
                        and via("maj_m2_g05")
                        >= via("code025") + 0.25)
    claims["C5"] = bool(via("maj_m1_g05") >= 0.85
                        and via("maj_m1_g025") <= 0.70)
    claims["C6"] = bool(via("maj_m3_g025") >= 0.90
                        and via("maj_m2_g025")
                        >= via("maj_m1_g025") + 0.15
                        and via("maj_m2_g01") <= 0.70)
    claims["C7"] = bool(via("maj_m2_g05_tau1")
                        < via("maj_m2_g05_tau2")
                        < via("maj_m2_g05_tau5")
                        and via("maj_m2_g05_tau5") >= 0.90
                        and via("maj_m2_g05_tau1") <= 0.70
                        and via("maj_m2_g1_tau2") >= 0.90)
    claims["C8"] = bool(A["maj_m2_g05"]["partner_viable"] >= 0.99
                        and A["maj_m2_g05"]["partner_fidelity"]
                        >= 0.995)
    claims["C9"] = bool(A["maj_m1_g1"]["partner_fidelity"] <= 0.995
                        and A["maj_m1_g1"]["partner_fidelity"]
                        <= A["maj_m2_g05"]["partner_fidelity"]
                        - 0.005)
    claims["C10"] = bool(fid("diss_compl_m2_g05") <= 0.05
                         and A["diss_compl_m2_g05"]
                         ["fidelity_to_dissenter"] >= 0.95
                         and A["diss_compl_m2_g05"]
                         ["partner_viable"] >= 0.99)
    claims["C11"] = bool(via("diss_stripes_m2_g1") <= 0.05
                         and A["diss_stripes_m2_g1"]
                         ["fidelity_to_dissenter"] >= 0.95)
    claims["C12"] = bool(0.05 <= fid("diss_compl_m1_g1") <= 0.45
                         and A["diss_compl_m1_g1"]
                         ["partner_viable"] <= 0.35)
    claims["C13"] = bool(via("trio_mutual_g05") <= via("pre") + 0.03
                         and via("trio_mutual_g2")
                         <= via("pre") + 0.03)
    claims["C14"] = bool(via("indep_wounded_m2_g05") >= 0.75
                         and via("indep_wounded_m2_g05")
                         >= via("pre") + 0.25
                         and A["indep_wounded_m2_g05"]
                         ["partner_viable"] >= 0.65
                         and via("indep_wounded_m2_g05")
                         > via("indep_wounded_m1_g05"))
    claims["C15"] = bool(via("mix_1H1D_g05") <= via("pre") + 0.12
                         and fid("mix_1H1D_g05") <= 0.93)
    slots = A["mix_2H1D_g05"]["partner_slot_fidelity"]
    claims["C16"] = bool(via("mix_2H1D_g05") >= 0.95
                         and fid("mix_2H1D_g05") >= 0.96
                         and min(slots[:2]) >= 0.99
                         and slots[2] <= 0.40)
    R["claims"] = claims
    R["score"] = f"{sum(claims.values())}/{len(claims)}"
    print("== claims ==")
    for k, v in claims.items():
        print(f"  {k}: {'PASS' if v else 'FAIL'}")
    print(f"score {R['score']} (seed {seed})")

    with open(args.out, "w") as f:
        json.dump(R, f, indent=2, sort_keys=True)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
