# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for collision.py (hot/cold membrane collision v0.1.0)."""

import numpy as np

import collision as mc


def test_blocky_walls():
    code = mc.blocky_code()
    assert code.shape == (48,)
    assert int(np.sum(mc.wall_adjacent_mask(code))) == 4  # 2 walls x 2 sites


def test_stripes_walls():
    code = mc.stripes_code(8)
    # 6 boundaries, 2 wall-adjacent sites each
    assert int(np.sum(mc.wall_adjacent_mask(code))) == 12


def test_decode():
    theta = np.array([[0.0, 0.4, np.pi, np.pi + 0.4, -0.4, 2 * np.pi - 0.4]])
    assert list(mc.decode(theta)[0]) == [0, 0, 1, 1, 0, 0]


def test_crystallinity_perfect_code():
    code = mc.blocky_code()
    theta = np.tile(code * np.pi, (10, 1)).astype(float)
    assert abs(mc.crystallinity(theta) - 1.0) < 1e-12
    assert abs(mc.overlap_d(theta, code) - 1.0) < 1e-12


def test_no_collision_control_mini():
    rng = np.random.default_rng(7)
    res = mc.run_collision(rng, 80, [mc.blocky_code(), mc.blocky_code()],
                           eta=1.5, g=0.0)
    s = res["summary"]
    assert s["cold_viable_pooled"] >= 0.98
    assert 0.40 <= s["hot_imprint_fidelity"] <= 0.60


def test_zero_temperature_imprint_mini():
    rng = np.random.default_rng(8)
    res = mc.run_collision(rng, 80, [mc.blocky_code(), mc.blocky_code()],
                           eta=0.0, g=1.0)
    s = res["summary"]
    assert s["hot_imprint_fidelity"] >= 0.95
    assert s["cold_viable_pooled"] >= 0.98


def test_determinism():
    def once():
        rng = np.random.default_rng(42)
        res = mc.run_collision(rng, 40, [mc.blocky_code(), mc.blocky_code()],
                               eta=1.5, t_coll=4.0)
        return res["summary"]
    assert once() == once()


def test_one_cold_and_patch_shapes():
    rng = np.random.default_rng(9)
    patch = np.zeros(mc.N)
    patch[:12] = 1.0
    res = mc.run_collision(rng, 30, [mc.blocky_code()], eta=1.5,
                           t_coll=2.0, patch_mask=patch)
    assert res["theta"].shape == (30, 2, 48)
    fr = mc.flip_rates([res["theta"][:, 1, :]], res["codes"],
                       patch.astype(bool))
    assert 0.0 <= fr["flip_rate_in"] <= 1.0
    assert 0.0 <= fr["flip_rate_out"] <= 1.0
