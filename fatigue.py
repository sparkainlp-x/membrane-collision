# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Fatigue vs shielding helpers v0.3.0 — repeated collisions, rest,
dissenter dose.

Builds on collision.py (unchanged): a repeated-collision sequence
is successive run_collision calls with a fresh hot membrane each
hit and cold phases carried over (v0.1.0 Arm H protocol). A rest
period between hits is uncoupled evolution of the cold phases
(pinning + ring coupling, no noise, no hot membrane) — the
"recalibration settle" carried from v0.1.0's next list, here
without any pinning-dose change.

Classical toy only. "Fatigue", "shielding", "rest", "dissenter"
are metaphors for accumulated phase flips, collective protection,
uncoupled relaxation, and code disagreement. No claims about
particle physics, real colliders, thermodynamics, DNA, brains, or
living systems.
"""

import numpy as np

import collision as mc


def rest(phases, t_rest):
    """Evolve cold phases uncoupled for t_rest (pinning + ring
    coupling, no noise). phases: list of (trials, N) arrays.
    Returns a new list; inputs are not modified. t_rest=0 is the
    identity."""
    th = [np.array(p, dtype=float) for p in phases]
    for _ in range(int(round(t_rest / mc.DT))):
        th = [p + mc.DT * (mc.KAPPA * (np.sin(np.roll(p, 1, axis=1) - p)
                                       + np.sin(np.roll(p, -1, axis=1) - p))
                           - mc.A_PIN * np.sin(2 * p)) for p in th]
    return th


def repeated_hits(rng, trials, n_cold, eta, hits=10, t_rest=0.0,
                  code=None):
    """hits successive collisions, fresh hot each hit, cold phases
    carried over, optional rest between hits. All colds carry the
    same code (blocky default). Measurement after each hit's
    standard settle, BEFORE the rest that follows it.

    Returns (summaries, final_phases): per-hit summary dicts from
    collision.summarize and the cold phases after the last hit.
    """
    if code is None:
        code = mc.blocky_code()
    phases = None
    summaries = []
    for h in range(hits):
        res = mc.run_collision(rng, trials, [code] * n_cold, eta,
                               cold_phases=phases)
        summaries.append(res["summary"])
        phases = [res["theta"][:, 1 + i, :] for i in range(n_cold)]
        if t_rest > 0 and h < hits - 1:
            phases = rest(phases, t_rest)
    return summaries, phases


def curve(summaries, key):
    """Per-hit values of one summary key, as a list of floats."""
    return [float(s[key]) for s in summaries]


def majority_dissenter(summary, n_majority, n_dissenter):
    """Mean viable of the first n_majority membranes (shared code)
    and of the following n_dissenter membranes (own codes)."""
    maj = float(np.mean([summary[f"cold{i}_viable"]
                         for i in range(1, n_majority + 1)]))
    dis = float(np.mean([summary[f"cold{i}_viable"]
                         for i in range(n_majority + 1,
                                        n_majority + n_dissenter + 1)]))
    return maj, dis
