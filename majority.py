# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Majority-repair helpers v0.5.0 — repair by coupling to partners.

Builds on collision.py / fatigue.py / hits.py (unchanged).
v0.4.0 showed repair between hits needs code information:
code-blind pinning locks flips in, a code-directed dose
repairs. v0.5.0 asks whether the information can come from
the collective itself, with no external code knowledge:
a wounded membrane is coupled site-to-site to partner
membranes (agreeing healthy majority, single partner,
dissenter, or wounded partners) for a duration tau at
coupling g, then settled and measured. Partners evolve
too — repair may wound the healers, and that is measured.

Protocol: wound pool = n=3 cold membranes after 10 hits at
eta=2.0, no repair (v0.3.0 fatigue point, pooled viable
~0.35). Each wounded membrane is a repair specimen; all
arms act on copies of the SAME specimens (paired design,
common random numbers), partners are fresh code + jitter
membranes shared across arms with the same partner count.

Classical toy only. "Wounded", "repair", "majority",
"dissenter", "healer" are metaphors for accumulated phase
flips, coupled relaxation toward partners, and code
agreement/disagreement. No claims about particle physics,
real colliders, thermodynamics, DNA, brains, or living
systems.
"""

import numpy as np

import collision as mc
import hits as ht


def wound_pool(rng, trials, hits=10, eta=2.0, n_cold=3, code=None):
    """Fatigue protocol: hits collisions, fresh hot each hit,
    cold phases carried over, no repair. Returns (specimens,
    phases, summaries): specimens is (trials*n_cold, N) — every
    wounded cold membrane pooled as a repair specimen (trial
    order, then membrane order); phases is the per-membrane
    list; summaries the per-hit collision summaries."""
    if code is None:
        code = mc.blocky_code()
    phases = None
    summaries = []
    for _ in range(hits):
        th, summary = ht.run_collision_fast(
            rng, trials, [code] * n_cold, eta, cold_phases=phases)
        summaries.append(summary)
        phases = [th[:, 1 + i, :] for i in range(n_cold)]
    specimens = np.concatenate(phases, axis=0)
    return specimens, phases, summaries


def fresh_partners(rng, m, specimens, code):
    """m fresh healthy partner membranes per specimen:
    code + jitter, shape (m, specimens, N)."""
    return (code * np.pi
            + rng.normal(0, mc.SIGMA_COLD, (m, specimens, mc.N)))


def _force(th):
    s = np.sin(th)
    c = np.cos(th)
    force = (mc.KAPPA * ((np.roll(s, 1, axis=2) * c
                          - np.roll(c, 1, axis=2) * s)
                         + (np.roll(s, -1, axis=2) * c
                            - np.roll(c, -1, axis=2) * s))
             - mc.A_PIN * 2 * s * c)
    return force, s, c


def couple_repair_batch(specimens, arms, settle=mc.T_SETTLE):
    """Run many coupling-repair arms on copies of the same
    specimens in one batched integration.

    specimens: (S, N) wounded phases.
    arms: list of dicts with keys
        partners: (m, S, N) partner phases, or None / m=0
        g: site-to-site coupling specimen<->each partner
           (symmetric; partners do not couple to each other)
        tau: coupling duration; then `settle` uncoupled.
    Returns list of (specimen_phases (S, N), partner_phases
    (m, S, N)) in arm order. Inputs are not modified.
    Deterministic; arm results are independent of which other
    arms share the batch (per-row g / tau / partner mask)."""
    S = specimens.shape[0]
    A = len(arms)
    m_max = max((0 if a["partners"] is None else a["partners"].shape[0])
                for a in arms)
    th = np.zeros((A * S, 1 + m_max, mc.N))
    partner_mask = np.zeros((A * S, m_max))
    g_row = np.zeros(A * S)
    tau_steps = np.zeros(A * S, dtype=int)
    for ai, a in enumerate(arms):
        rows = slice(ai * S, (ai + 1) * S)
        th[rows, 0, :] = specimens
        if a["partners"] is not None and a["partners"].shape[0]:
            m = a["partners"].shape[0]
            th[rows, 1:1 + m, :] = np.transpose(a["partners"],
                                                (1, 0, 2))
            partner_mask[rows, :m] = 1.0
        g_row[rows] = a["g"]
        tau_steps[rows] = int(round(a["tau"] / mc.DT))
    settle_steps = int(round(settle / mc.DT))
    total_steps = int(tau_steps.max()) + settle_steps
    for step in range(total_steps):
        force, s, c = _force(th)
        if m_max:
            active = (step < tau_steps).astype(float)
            coef = (g_row * active)[:, None] * partner_mask
            if np.any(coef):
                # sin(partner - specimen), per partner slot
                d = coef[:, :, None] * (s[:, 1:, :] * c[:, 0:1, :]
                                        - c[:, 1:, :] * s[:, 0:1, :])
                force[:, 0, :] += d.sum(axis=1)
                force[:, 1:, :] -= d
        # rows freeze once their own tau + settle has elapsed,
        # so an arm's result is independent of batch composition
        live = (step < tau_steps + settle_steps).astype(float)
        th = th + mc.DT * force * live[:, None, None]
    out = []
    for ai, a in enumerate(arms):
        rows = slice(ai * S, (ai + 1) * S)
        m = 0 if a["partners"] is None else a["partners"].shape[0]
        spec = th[rows, 0, :].copy()
        parts = (np.transpose(th[rows, 1:1 + m, :], (1, 0, 2)).copy()
                 if m else np.zeros((0, S, mc.N)))
        out.append((spec, parts))
    return out


def couple_repair(specimens, partners, g, tau, settle=mc.T_SETTLE):
    """Single-arm convenience wrapper around couple_repair_batch."""
    return couple_repair_batch(
        specimens, [dict(partners=partners, g=g, tau=tau)],
        settle=settle)[0]


def mutual_repair(phases, g, tau, settle=mc.T_SETTLE):
    """Wounded-majority repair: the membranes in `phases`
    (list of (trials, N), e.g. the fatigued trio from one
    trial) couple all-to-all site-to-site at coupling g for
    tau, then settle. No healthy partner, no external code.
    Returns a new list; inputs are not modified."""
    th = np.stack([np.array(p, dtype=float) for p in phases], axis=1)
    tau_steps = int(round(tau / mc.DT))
    total_steps = int(round((tau + settle) / mc.DT))
    for step in range(total_steps):
        force, s, c = _force(th)
        if step < tau_steps and g != 0.0:
            # sum_j sin(th_j - th_i); self term is 0
            force = force + g * (c * s.sum(axis=1, keepdims=True)
                                 - s * c.sum(axis=1, keepdims=True))
        th = th + mc.DT * force
    return [th[:, i, :].copy() for i in range(th.shape[1])]


def membrane_fidelity(phases, code):
    """Per-membrane decoded fidelity vs code. phases (..., N)."""
    return np.mean(mc.decode(phases) == code, axis=-1)


def summarize_repair(specimen_phases, partner_phases, code,
                     partner_code=None):
    """Recovery readouts for one arm: specimen viability /
    fidelity vs the code, and partner viability / fidelity
    vs the partners' own code (damage to the healers)."""
    fid = membrane_fidelity(specimen_phases, code)
    out = {
        "viable": float(np.mean(fid >= mc.VIABLE)),
        "fidelity": float(np.mean(fid)),
    }
    if partner_phases is not None and partner_phases.shape[0]:
        if partner_code is None:
            partner_code = code
        pfid = membrane_fidelity(partner_phases, partner_code)
        out["partner_viable"] = float(np.mean(pfid >= mc.VIABLE))
        out["partner_fidelity"] = float(np.mean(pfid))
    return out
