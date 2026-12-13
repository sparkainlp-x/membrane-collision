# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for membrane-collision v0.2.0 (three-or-more cold scaling).

collision.py is unchanged from v0.1.0 (run_collision already takes
any number of cold membranes); these tests cover the n_cold
scaling paths and the v0.2.0 readout helpers in run_v020.py.
"""

import numpy as np

import collision as mc
import run_v020


def test_n_cold_shapes():
    rng = np.random.default_rng(11)
    for n in (1, 3, 8):
        res = mc.run_collision(rng, 20, [mc.blocky_code()] * n,
                               eta=1.5, t_coll=2.0)
        assert res["theta"].shape == (20, 1 + n, 48)
        s = res["summary"]
        for i in range(1, n + 1):
            assert f"cold{i}_viable" in s
            assert 0.0 <= s[f"cold{i}_viable"] <= 1.0


def test_damage_centroid():
    # Damage concentrated at eta=1.0 -> centroid near 1.0;
    # uniform damage -> centroid at grid mean weighted equally.
    sweep = {e: {"cold_fidelity_pooled": 1.0} for e in run_v020.ETA_GRID}
    sweep[1.0] = {"cold_fidelity_pooled": 0.5}
    assert abs(run_v020.damage_centroid(sweep) - 1.0) < 1e-12
    sweep = {e: {"cold_fidelity_pooled": 0.9} for e in run_v020.ETA_GRID}
    expect = float(np.mean(run_v020.ETA_GRID))
    assert abs(run_v020.damage_centroid(sweep) - expect) < 1e-12


def test_no_collision_n4_mini():
    rng = np.random.default_rng(12)
    res = mc.run_collision(rng, 80, [mc.blocky_code()] * 4,
                           eta=1.5, g=0.0)
    s = res["summary"]
    assert s["cold_viable_pooled"] >= 0.98
    assert 0.40 <= s["hot_imprint_fidelity"] <= 0.60


def test_dissenter_readout_mini():
    # Majority/dissenter per-membrane readouts exist and are sane;
    # no-collision version: everyone keeps their own code.
    rng = np.random.default_rng(13)
    diss = mc.random_codes(rng, 60)
    res = mc.run_collision(rng, 60,
                           [mc.blocky_code()] * 3 + [diss],
                           eta=1.5, g=0.0)
    s = res["summary"]
    majority = np.mean([s[f"cold{i}_viable"] for i in (1, 2, 3)])
    assert majority >= 0.98
    assert s["cold4_viable"] >= 0.98  # dissenter vs its own code


def test_determinism_n4():
    def once():
        rng = np.random.default_rng(43)
        res = mc.run_collision(rng, 40, [mc.blocky_code()] * 4,
                               eta=2.0, t_coll=4.0)
        return res["summary"]
    assert once() == once()
