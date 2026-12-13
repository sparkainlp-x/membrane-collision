# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Hits-to-failure + repair helpers v0.4.0 — longer races, pinning dose.

Builds on collision.py / fatigue.py (unchanged). The collision
integrator here is the same model and the same RNG draw order as
collision.run_collision, with the force rewritten via trig
identities (sin(x-y) = sin x cos y - cos x sin y, sin 2t = 2 sin t
cos t) so each step needs one sin/cos pair instead of three-plus
sin arrays. Equivalence to collision.run_collision is unit-tested
(max phase difference ~1e-13 on a small case); the speedup is
what makes 50-hit races at n=8 affordable. Determinism is within
this module: same seed -> same summaries byte-for-byte.

Repair between hits is uncoupled evolution of the cold phases
(no hot, no noise) with two independently dosed terms:
  - code-blind pinning dose: double-well -a_pin * sin(2 theta),
    a_pin = A_PIN reproduces fatigue.rest; larger a_pin is a
    stronger crystallizing dose (it cannot know the code);
  - code-directed recalibration: -a_code * sin(theta - code*pi),
    a single well at the code phase (it uses the code).
v0.3.0 showed rest (time alone, a_pin = A_PIN) does not heal;
v0.4.0 asks whether a dose does, and whether the dose must
carry code information.

Classical toy only. "Fatigue", "repair", "dose", "failure" are
metaphors for accumulated phase flips, uncoupled relaxation with
modified pinning, pinning amplitude, and a readout crossing a
frozen threshold. No claims about particle physics, real
colliders, thermodynamics, DNA, brains, or living systems.
"""

import numpy as np

import collision as mc


def run_collision_fast(rng, trials, cold_codes, eta, cold_phases=None):
    """One collision, same model/RNG order as mc.run_collision
    (g=G_BASE, T_coll, T_settle, blocky-style codes list).
    Returns (theta, summary)."""
    codes = mc._broadcast_codes(cold_codes, trials)
    n_cold = len(codes)
    th = np.empty((trials, 1 + n_cold, mc.N))
    th[:, 0, :] = rng.uniform(0, 2 * np.pi, (trials, mc.N))
    for i, c in enumerate(codes):
        if cold_phases is not None:
            th[:, 1 + i, :] = cold_phases[i]
        else:
            th[:, 1 + i, :] = (c * np.pi
                               + rng.normal(0, mc.SIGMA_COLD,
                                            (trials, mc.N)))

    def step(th, coupling, eta_hot):
        s = np.sin(th)
        c = np.cos(th)
        force = (mc.KAPPA * ((np.roll(s, 1, axis=2) * c
                              - np.roll(c, 1, axis=2) * s)
                             + (np.roll(s, -1, axis=2) * c
                                - np.roll(c, -1, axis=2) * s))
                 - mc.A_PIN * 2 * s * c)
        if coupling:
            d = mc.G_BASE * (s[:, 1:, :] * c[:, 0:1, :]
                             - c[:, 1:, :] * s[:, 0:1, :])
            force[:, 0, :] += d.sum(axis=1)
            force[:, 1:, :] -= d
        th = th + mc.DT * force
        if eta_hot > 0:
            th[:, 0, :] += (eta_hot * np.sqrt(mc.DT)
                            * rng.normal(0, 1, (trials, mc.N)))
        return th

    for _ in range(int(round(mc.T_COLL / mc.DT))):
        th = step(th, True, eta)
    for _ in range(int(round(mc.T_SETTLE / mc.DT))):
        th = step(th, False, 0.0)
    return th, mc.summarize(th, codes)


def repair(phases, t_rep, a_pin=mc.A_PIN, a_code=0.0, code=None):
    """Uncoupled repair evolution of cold phases for t_rep.

    Force per site: ring coupling (kappa, as in rest)
    - a_pin * sin(2 theta)            [code-blind double well]
    - a_code * sin(theta - code*pi)   [code-directed, if a_code>0]
    phases: list of (trials, N) arrays; inputs not modified.
    t_rep=0 is the identity. a_pin=A_PIN, a_code=0 reproduces
    fatigue.rest up to trig-identity rounding."""
    if a_code > 0 and code is None:
        raise ValueError("a_code > 0 requires the code")
    sign = None
    if a_code > 0:
        # sin(theta - code*pi) = sin(theta) * (1 - 2*code)
        sign = 1.0 - 2.0 * np.asarray(code, dtype=float)
    th = [np.array(p, dtype=float) for p in phases]
    for _ in range(int(round(t_rep / mc.DT))):
        out = []
        for p in th:
            s = np.sin(p)
            c = np.cos(p)
            force = (mc.KAPPA * ((np.roll(s, 1, axis=1) * c
                                  - np.roll(c, 1, axis=1) * s)
                                 + (np.roll(s, -1, axis=1) * c
                                    - np.roll(c, -1, axis=1) * s))
                     - a_pin * 2 * s * c)
            if a_code > 0:
                force = force - a_code * s * sign
            out.append(p + mc.DT * force)
        th = out
    return th


def repeated_hits_repair(rng, trials, n_cold, eta, hits=50,
                         repair_kwargs=None, code=None):
    """hits successive collisions (fresh hot each hit, cold phases
    carried over), optional repair between hits. Measurement after
    each hit's settle, BEFORE the repair that follows it — same
    protocol as fatigue.repeated_hits with rest.

    repair_kwargs: dict for repair() (t_rep, a_pin, a_code) or
    None for no repair. Returns (summaries, final_phases)."""
    if code is None:
        code = mc.blocky_code()
    phases = None
    summaries = []
    for h in range(hits):
        th, summary = run_collision_fast(rng, trials, [code] * n_cold,
                                         eta, cold_phases=phases)
        summaries.append(summary)
        phases = [th[:, 1 + i, :] for i in range(n_cold)]
        if repair_kwargs is not None and h < hits - 1:
            phases = repair(phases, code=code, **repair_kwargs)
    return summaries, phases


def first_below(curve, threshold):
    """First hit index (1-based) with curve value < threshold,
    or len(curve)+1 if never (right-censored at the race length)."""
    for i, v in enumerate(curve, start=1):
        if v < threshold:
            return i
    return len(curve) + 1


def erosion_rate(fid_curve):
    """Mean fidelity loss per hit over the race:
    (fid[hit1] - fid[hit_last]) / (hits - 1)."""
    return float((fid_curve[0] - fid_curve[-1]) / (len(fid_curve) - 1))


def fit_predict(ns_fit, rates_fit, n_pred, form):
    """Fit erosion-rate scaling on (ns_fit, rates_fit), predict at
    n_pred. Forms: 'exp' log(rate) linear in n; 'power' log(rate)
    linear in log(n); 'linear' rate linear in n (floored at 0).
    Least squares on the stated transform; rates must be > 0 for
    the log forms."""
    ns = np.asarray(ns_fit, dtype=float)
    rs = np.asarray(rates_fit, dtype=float)
    if form == "exp":
        x, y, xp = ns, np.log(rs), float(n_pred)
        slope, intercept = np.polyfit(x, y, 1)
        return float(np.exp(intercept + slope * xp))
    if form == "power":
        x, y, xp = np.log(ns), np.log(rs), np.log(float(n_pred))
        slope, intercept = np.polyfit(x, y, 1)
        return float(np.exp(intercept + slope * xp))
    if form == "linear":
        slope, intercept = np.polyfit(ns, rs, 1)
        return float(max(0.0, intercept + slope * float(n_pred)))
    raise ValueError(f"unknown form {form!r}")
