# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for membrane-collision v0.5.0 (majority repair).

collision.py / fatigue.py / hits.py unchanged; these tests
cover majority.py: wound pool shapes, coupling repair
(g=0 identity vs rest, healthy partners repair a flipped
specimen, dissenter partners imprint the wrong code, batch
equals single-arm, no input mutation), mutual wounded
repair, and recovery summaries.
"""

import numpy as np

import collision as mc
import fatigue as ft
import majority as mj


def test_wound_pool_shapes_and_determinism():
    def once():
        rng = np.random.default_rng(31)
        spec, phases, summaries = mj.wound_pool(rng, 20, hits=3)
        return spec, phases, summaries
    s1, p1, sum1 = once()
    s2, p2, sum2 = once()
    assert s1.shape == (60, mc.N)
    assert len(p1) == 3 and len(sum1) == 3
    assert np.array_equal(s1, s2)
    assert sum1 == sum2


def test_couple_g0_equals_rest_plus_settle():
    rng = np.random.default_rng(32)
    code = mc.blocky_code()
    spec = code * np.pi + rng.normal(0, 0.4, (30, mc.N))
    partners = mj.fresh_partners(rng, 2, 30, code)
    out, parts = mj.couple_repair(spec, partners, g=0.0, tau=10.0)
    expected = ft.rest([spec], 12.0)[0]
    assert np.max(np.abs(out - expected)) < 1e-9
    # partners evolve uncoupled too
    exp_parts = ft.rest([partners[0], partners[1]], 12.0)
    assert np.max(np.abs(parts[0] - exp_parts[0])) < 1e-9


def test_healthy_majority_repairs_flipped_specimen():
    # Specimen crystallized in the WRONG well everywhere:
    # blind pinning cannot fix it (v0.4.0); coupling to two
    # healthy partners at strong g must pull it back.
    rng = np.random.default_rng(33)
    code = mc.blocky_code()
    spec = (1 - code) * np.pi + rng.normal(0, 0.05, (40, mc.N))
    partners = mj.fresh_partners(rng, 2, 40, code)
    out, parts = mj.couple_repair(spec, partners, g=1.0, tau=10.0)
    fid = np.mean(mj.membrane_fidelity(out, code))
    pfid = np.mean(mj.membrane_fidelity(parts, code))
    assert fid > 0.90
    assert pfid > 0.90


def test_dissenter_partners_imprint_wrong_code():
    rng = np.random.default_rng(34)
    code = mc.blocky_code()
    spec = code * np.pi + rng.normal(0, 0.05, (40, mc.N))
    partners = mj.fresh_partners(rng, 2, 40, 1 - code)
    out, _ = mj.couple_repair(spec, partners, g=1.0, tau=10.0)
    assert np.mean(mj.membrane_fidelity(out, code)) < 0.10
    assert np.mean(mj.membrane_fidelity(out, 1 - code)) > 0.90


def test_batch_equals_single_and_no_mutation():
    rng = np.random.default_rng(35)
    code = mc.blocky_code()
    spec = code * np.pi + rng.normal(0, 0.5, (25, mc.N))
    p2 = mj.fresh_partners(rng, 2, 25, code)
    p1 = mj.fresh_partners(rng, 1, 25, code)
    spec0, p20 = spec.copy(), p2.copy()
    arms = [dict(partners=p2, g=0.5, tau=10.0),
            dict(partners=p1, g=1.0, tau=5.0),
            dict(partners=None, g=0.0, tau=10.0)]
    batch = mj.couple_repair_batch(spec, arms)
    for arm, (sp, parts) in zip(arms, batch):
        sp1, parts1 = mj.couple_repair(spec, arm["partners"],
                                       arm["g"], arm["tau"])
        assert np.max(np.abs(sp - sp1)) < 1e-12
        assert parts.shape == parts1.shape
        if parts.shape[0]:
            assert np.max(np.abs(parts - parts1)) < 1e-12
    assert np.array_equal(spec, spec0)
    assert np.array_equal(p2, p20)


def test_mutual_repair_g0_and_agreement():
    rng = np.random.default_rng(36)
    code = mc.blocky_code()
    # two healthy, one flipped: mutual coupling g=1 repairs
    # the flipped one (majority of 2 vs 1, no external code)
    phases = [code * np.pi + rng.normal(0, 0.05, (40, mc.N)),
              code * np.pi + rng.normal(0, 0.05, (40, mc.N)),
              (1 - code) * np.pi + rng.normal(0, 0.05, (40, mc.N))]
    out0 = mj.mutual_repair(phases, g=0.0, tau=10.0)
    assert np.mean(mj.membrane_fidelity(out0[2], code)) < 0.10
    out = mj.mutual_repair(phases, g=1.0, tau=10.0)
    assert np.mean(mj.membrane_fidelity(out[2], code)) > 0.90
    assert np.mean(mj.membrane_fidelity(out[0], code)) > 0.90


def test_summarize_repair_keys():
    code = mc.blocky_code()
    spec = np.tile(code * np.pi, (10, 1)).astype(float)
    partners = np.tile(code * np.pi, (2, 10, 1)).astype(float)
    s = mj.summarize_repair(spec, partners, code)
    assert s == {"viable": 1.0, "fidelity": 1.0,
                 "partner_viable": 1.0, "partner_fidelity": 1.0}
    s2 = mj.summarize_repair(spec, None, code)
    assert set(s2) == {"viable", "fidelity"}
