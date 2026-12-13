# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for membrane-collision v0.4.0 (hits-to-failure + repair).

collision.py / fatigue.py unchanged; these tests cover hits.py:
fast-integrator equivalence to collision.run_collision, repair
identity / code-blind vs code-directed behaviour, failure-time
and erosion-rate readouts, scaling-fit prediction.
"""

import numpy as np
import pytest

import collision as mc
import fatigue as ft
import hits as ht


def test_fast_integrator_matches_collision():
    code = mc.blocky_code()
    rng1 = np.random.default_rng(7)
    res = mc.run_collision(rng1, 40, [code] * 3, eta=2.0)
    rng2 = np.random.default_rng(7)
    th, summary = ht.run_collision_fast(rng2, 40, [code] * 3, eta=2.0)
    assert np.max(np.abs(res["theta"] - th)) < 1e-9
    for k, v in summary.items():
        assert abs(res["summary"][k] - v) < 1e-9


def test_fast_integrator_carryover_matches():
    code = mc.blocky_code()
    rng0 = np.random.default_rng(8)
    phases = [code * np.pi + rng0.normal(0, 0.3, (30, mc.N))
              for _ in range(2)]
    rng1 = np.random.default_rng(9)
    res = mc.run_collision(rng1, 30, [code] * 2, eta=1.5,
                           cold_phases=[p.copy() for p in phases])
    rng2 = np.random.default_rng(9)
    th, _ = ht.run_collision_fast(rng2, 30, [code] * 2, eta=1.5,
                                  cold_phases=phases)
    assert np.max(np.abs(res["theta"] - th)) < 1e-9


def test_repair_zero_time_identity_and_no_mutation():
    rng = np.random.default_rng(21)
    phases = [rng.normal(0, 0.5, (10, mc.N))]
    before = [p.copy() for p in phases]
    out = ht.repair(phases, 0.0, a_pin=4.0)
    assert np.array_equal(phases[0], before[0])
    assert np.array_equal(out[0], before[0])


def test_repair_default_reproduces_rest():
    rng = np.random.default_rng(22)
    code = mc.blocky_code()
    phases = [code * np.pi + rng.normal(0, 0.4, (40, mc.N))]
    a = ft.rest(phases, 10.0)[0]
    b = ht.repair(phases, 10.0)[0]
    assert np.max(np.abs(a - b)) < 1e-9


def test_code_directed_repair_restores_flips():
    # Phases crystallized in the WRONG well: code-blind pinning
    # (any dose) keeps them wrong; code-directed dose restores.
    code = mc.blocky_code()
    rng = np.random.default_rng(23)
    flipped = [(1 - code) * np.pi + rng.normal(0, 0.05, (40, mc.N))]
    blind = ht.repair(flipped, 10.0, a_pin=4.0, code=code)[0]
    # pure recalibration (double well off): with a_pin=A_PIN left
    # on, the wrong well still traps most sites at this dose
    directed = ht.repair(flipped, 10.0, a_pin=0.0, a_code=1.0,
                         code=code)[0]
    fid_blind = np.mean(mc.decode(blind) == code)
    fid_dir = np.mean(mc.decode(directed) == code)
    assert fid_blind < 0.05
    assert fid_dir > 0.95


def test_code_directed_requires_code():
    phases = [np.zeros((5, mc.N))]
    with pytest.raises(ValueError):
        ht.repair(phases, 1.0, a_code=1.0)


def test_first_below_and_censoring():
    assert ht.first_below([0.99, 0.96, 0.94], 0.95) == 3
    assert ht.first_below([0.99, 0.95], 0.95) == 3  # equal: not below
    assert ht.first_below([1.0] * 50, 0.5) == 51


def test_erosion_rate():
    assert abs(ht.erosion_rate([1.0, 0.99, 0.98]) - 0.01) < 1e-12
    assert ht.erosion_rate([0.95] * 10) == 0.0


def test_fit_predict_recovers_exponential():
    ns = [3, 4, 6]
    rates = [0.1 * 0.5 ** (n - 3) for n in ns]
    pred = ht.fit_predict(ns, rates, 8, "exp")
    assert abs(pred - 0.1 * 0.5 ** 5) < 1e-12
    pred_pow = ht.fit_predict([2, 4], [0.4, 0.1], 8, "power")
    assert abs(pred_pow - 0.025) < 1e-12
    assert ht.fit_predict([3, 4], [0.03, 0.01], 8, "linear") == 0.0
    with pytest.raises(ValueError):
        ht.fit_predict(ns, rates, 8, "quadratic")


def test_repeated_hits_repair_shapes_determinism():
    def once():
        rng = np.random.default_rng(44)
        summaries, phases = ht.repeated_hits_repair(
            rng, 25, 3, eta=2.0, hits=4,
            repair_kwargs=dict(t_rep=5.0, a_pin=2.0))
        return summaries, phases
    s1, p1 = once()
    s2, p2 = once()
    assert s1 == s2
    assert len(s1) == 4 and len(p1) == 3
    assert all(p.shape == (25, mc.N) for p in p1)
