# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for membrane-collision v0.3.0 (fatigue vs shielding).

collision.py is unchanged; these tests cover the fatigue.py
helpers (rest, repeated hits, majority/dissenter readout) and
the t90 readout in run_v030.py.
"""

import numpy as np

import collision as mc
import fatigue as ft
import run_v030


def test_rest_zero_is_identity_and_no_mutation():
    rng = np.random.default_rng(21)
    phases = [rng.normal(0, 0.1, (10, mc.N)),
              np.pi + rng.normal(0, 0.1, (10, mc.N))]
    before = [p.copy() for p in phases]
    out = ft.rest(phases, 0.0)
    for p, q, b in zip(phases, out, before):
        assert np.array_equal(p, b)      # input untouched
        assert np.array_equal(q, b)      # identity at t_rest=0


def test_rest_relaxes_toward_wells():
    # Phases offset from the 0/pi wells relax closer under rest;
    # a clean code stays decoded as itself.
    rng = np.random.default_rng(22)
    code = mc.blocky_code()
    phases = [code * np.pi + 0.4 + rng.normal(0, 0.05, (50, mc.N))]
    d0 = np.mean(np.abs(np.sin(phases[0] - code * np.pi)))
    out = ft.rest(phases, 20.0)
    d1 = np.mean(np.abs(np.sin(out[0] - code * np.pi)))
    assert d1 < d0
    assert np.mean(mc.decode(out[0]) == code) >= 0.98


def test_repeated_hits_shapes_and_carryover():
    rng = np.random.default_rng(23)
    summaries, phases = ft.repeated_hits(rng, 30, 3, eta=1.5, hits=4)
    assert len(summaries) == 4
    assert len(phases) == 3
    assert all(p.shape == (30, mc.N) for p in phases)
    for s in summaries:
        assert 0.0 <= s["cold_viable_pooled"] <= 1.0
        assert 0.0 <= s["cold_fidelity_pooled"] <= 1.0
    via = ft.curve(summaries, "cold_viable_pooled")
    assert via == [s["cold_viable_pooled"] for s in summaries]


def test_repeated_hits_no_collision_stays_viable():
    # eta=0 hot slot still couples, so use g-path via rest-only:
    # rest alone never damages a clean code.
    rng = np.random.default_rng(24)
    code = mc.blocky_code()
    phases = [code * np.pi + rng.normal(0, mc.SIGMA_COLD, (60, mc.N))
              for _ in range(4)]
    out = ft.rest(phases, 50.0)
    for p in out:
        fid = np.mean(mc.decode(p) == code, axis=1)
        assert np.mean(fid >= mc.VIABLE) >= 0.98


def test_majority_dissenter_readout():
    summary = {f"cold{i}_viable": v for i, v in
               enumerate([1.0, 0.9, 0.8, 0.1, 0.0, 0.2], start=1)}
    maj, dis = ft.majority_dissenter(summary, 3, 3)
    assert abs(maj - 0.9) < 1e-12
    assert abs(dis - 0.1) < 1e-12


def test_t90():
    mk = lambda v: {"cold_viable_pooled": v}
    assert run_v030.t90([mk(0.95)] * 10) == 11
    assert run_v030.t90([mk(0.85)] + [mk(0.95)] * 9) == 1
    assert run_v030.t90([mk(0.95), mk(0.92), mk(0.89)]
                        + [mk(0.5)] * 7) == 3
    # exactly 0.90 is not below threshold
    assert run_v030.t90([mk(0.90)] * 10) == 11


def test_determinism_repeated():
    def once():
        rng = np.random.default_rng(44)
        summaries, _ = ft.repeated_hits(rng, 25, 2, eta=2.0, hits=3,
                                        t_rest=5.0)
        return summaries
    assert once() == once()
