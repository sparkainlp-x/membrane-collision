# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Hot/cold membrane collision v0.1.0 — 1 hot vs 2 cold, collider-style.

Jean's brief (2026-12-11): "Membrane explore. Make 1 hot 2 cold
collision in Cern simulation. + add more."

Model (prereg_v0.1.0.md, frozen before measuring): rings of N=48
Kuramoto phase oscillators with double-well pinning -a*sin(2*theta),
as in dna-fecundity-membrane. Cold membranes carry a binary code
(phases 0/pi) plus small jitter; the hot membrane starts
uniform-random with ongoing phase noise eta ("temperature") during
the collision window. Collision = site-to-site inter-membrane
coupling g switched on for T_coll, then off; settle; measure
fidelity / viable (F >= 0.90) / imprint / crystallinity / flips.

Classical toy only. "Hot", "cold", "collision", "CERN" are
metaphors for noise level and a coupling window. No claims about
particle physics, real colliders, thermodynamics, DNA, brains, or
living systems.
"""

import numpy as np

N = 48
DT = 0.05
A_PIN = 0.25
KAPPA = 0.1
SIGMA_COLD = 0.1
VIABLE = 0.90
G_BASE = 1.0
T_COLL = 10.0
T_SETTLE = 2.0
TRIALS = 500


def blocky_code(n=N):
    """Half 0, half 1: 2 domain walls on the ring."""
    bits = np.zeros(n, dtype=int)
    bits[n // 2:] = 1
    return bits


def stripes_code(width=8, n=N):
    """Alternating stripes: n/width domain walls."""
    return (np.arange(n) // width) % 2


def random_codes(rng, trials, n=N):
    return rng.integers(0, 2, (trials, n))


def wall_adjacent_mask(code):
    """Sites with at least one ring neighbour carrying the opposite bit."""
    left = np.roll(code, 1)
    right = np.roll(code, -1)
    return (left != code) | (right != code)


def decode(theta):
    """Nearest of 0 / pi -> bit 0 / 1."""
    x = theta % (2 * np.pi)
    return (np.abs(x - np.pi) < np.minimum(x, 2 * np.pi - x)).astype(int)


def crystallinity(theta):
    """Mean cos(2 theta): 1 = aligned to the 0/pi axis, ~0 = melted."""
    return float(np.mean(np.cos(2 * theta)))


def overlap_d(theta, code):
    """D = mean cos(theta - code*pi), per trial then averaged."""
    return float(np.mean(np.cos(theta - code * np.pi)))


def _broadcast_codes(codes, trials):
    out = []
    for c in codes:
        c = np.asarray(c, dtype=int)
        if c.ndim == 1:
            c = np.tile(c, (trials, 1))
        out.append(c)
    return out


def run_collision(rng, trials, cold_codes, eta, g=G_BASE, t_coll=T_COLL,
                  t_settle=T_SETTLE, patch_mask=None, hot_code=None,
                  cold_phases=None):
    """One collision: 1 hot membrane vs len(cold_codes) cold membranes.

    cold_codes: list of (N,) or (trials, N) bit arrays.
    eta: hot-membrane noise strength during the window (0 = cold slot).
    hot_code: if given, the hot slot is prepared as a cold membrane
        carrying this code (cold-cold control); else uniform-random.
    cold_phases: optional list of (trials, N) phase arrays to start
        the colds from (repeated collisions); else code + jitter.
    patch_mask: optional (N,) 0/1 mask of coupled sites (glancing).

    Returns dict with final and window-end phases and aggregates.
    """
    codes = _broadcast_codes(cold_codes, trials)
    n_cold = len(codes)
    mask = np.ones(N) if patch_mask is None else np.asarray(patch_mask, float)

    th = np.empty((trials, 1 + n_cold, N))
    if hot_code is not None:
        hc = np.asarray(hot_code, dtype=int)
        if hc.ndim == 1:
            hc = np.tile(hc, (trials, 1))
        th[:, 0, :] = hc * np.pi + rng.normal(0, SIGMA_COLD, (trials, N))
    else:
        th[:, 0, :] = rng.uniform(0, 2 * np.pi, (trials, N))
    for i, c in enumerate(codes):
        if cold_phases is not None:
            th[:, 1 + i, :] = cold_phases[i]
        else:
            th[:, 1 + i, :] = c * np.pi + rng.normal(0, SIGMA_COLD, (trials, N))

    def step(th, coupling, eta_hot):
        force = (KAPPA * (np.sin(np.roll(th, 1, axis=2) - th)
                          + np.sin(np.roll(th, -1, axis=2) - th))
                 - A_PIN * np.sin(2 * th))
        if coupling and g != 0.0:
            for i in range(n_cold):
                d = g * mask * np.sin(th[:, 1 + i, :] - th[:, 0, :])
                force[:, 0, :] += d
                force[:, 1 + i, :] -= d
        th = th + DT * force
        if eta_hot > 0:
            th[:, 0, :] += eta_hot * np.sqrt(DT) * rng.normal(0, 1, (trials, N))
        return th

    for _ in range(int(round(t_coll / DT))):
        th = step(th, True, eta)
    th_window = th.copy()
    for _ in range(int(round(t_settle / DT))):
        th = step(th, False, 0.0)

    return {
        "theta": th,
        "theta_window": th_window,
        "codes": codes,
        "summary": summarize(th, codes),
        "summary_window": summarize(th_window, codes),
    }


def summarize(th, codes):
    """Aggregate readouts for phases th (trials, 1+n_cold, N)."""
    out = {}
    dec_hot = decode(th[:, 0, :])
    imp = np.mean(dec_hot == codes[0], axis=1)
    out["hot_imprint_fidelity"] = float(np.mean(imp))
    out["hot_imprint_viable"] = float(np.mean(imp >= VIABLE))
    out["hot_crystallinity"] = crystallinity(th[:, 0, :])
    out["hot_d_vs_cold1"] = overlap_d(th[:, 0, :], codes[0])
    fids = []
    for i, c in enumerate(codes):
        fid = np.mean(decode(th[:, 1 + i, :]) == c, axis=1)
        fids.append(fid)
        out[f"cold{i + 1}_fidelity"] = float(np.mean(fid))
        out[f"cold{i + 1}_viable"] = float(np.mean(fid >= VIABLE))
        out[f"cold{i + 1}_d"] = overlap_d(th[:, 1 + i, :], c)
        out[f"cold{i + 1}_crystallinity"] = crystallinity(th[:, 1 + i, :])
    pooled = np.concatenate(fids)
    out["cold_fidelity_pooled"] = float(np.mean(pooled))
    out["cold_viable_pooled"] = float(np.mean(pooled >= VIABLE))
    return out


def flip_rates(theta_colds, codes, site_mask):
    """Flip rate inside vs outside a site mask, pooled over colds/trials.

    theta_colds: list of (trials, N) phase arrays; codes likewise.
    site_mask: (N,) boolean.
    """
    flips_in = flips_out = n_in = n_out = 0
    for th, c in zip(theta_colds, codes):
        flips = decode(th) != c
        flips_in += int(np.sum(flips[:, site_mask]))
        flips_out += int(np.sum(flips[:, ~site_mask]))
        n_in += flips[:, site_mask].size
        n_out += flips[:, ~site_mask].size
    return {
        "flip_rate_in": flips_in / n_in if n_in else float("nan"),
        "flip_rate_out": flips_out / n_out if n_out else float("nan"),
        "flips_in": flips_in,
        "flips_out": flips_out,
    }
