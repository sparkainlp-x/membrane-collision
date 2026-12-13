<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.2.0 — Three-or-more cold scaling

Date: 2026-12-12. Frozen BEFORE the scored run. Follow-on to
v0.1.0 (12/13 PASS, seed 101): two cold membranes shield each
other collectively and coherence-gated (eta=1.5 viable: 2 cold
same code 0.910, 1 cold 0.062, 1 cold double coupling 0.000,
2 cold different codes 0.019), and cold damage vs temperature
is a melt BAND (minimum viable 0.815 at eta=2.0, recovery to
1.000 by eta=3.0). Sharpest open curve: does shielding saturate
at two cold membranes or keep rising with n_cold, and where
does the melt band move as n_cold grows?

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "shielding", "dissenter" are metaphors for noise level,
a coupling window, and code agreement. No claims about particle
physics, real colliders, thermodynamics, DNA, brains, or living
systems. Order parameters are geometric overlaps, not
consciousness.

## Model (unchanged from v0.1.0)

Rings of N=48 Kuramoto phase oscillators, double-well pinning
a=0.25, ring coupling kappa=0.1, dt=0.05. Cold membranes:
blocky code (half 0, half 1; 2 walls) + jitter 0.1, no noise.
Hot membrane: uniform-random + ongoing noise eta during the
window. Collision: site-to-site coupling g=1 from hot to EACH
cold (per-cold g fixed as n_cold grows, so total pull on the
hot membrane is n_cold*g), T_coll=10, settle T=2, measure.
Colds never couple to each other; they meet only through the
hot. Viable = decoded fidelity >= 0.90, pooled over cold
membranes unless a claim names a subset (majority / dissenter).
Imprint = hot decoded bits vs the shared blocky code.

Pilot (seed 99, 300 trials/point, grid-ranging only, never used
to move a bar): viable at eta=1.5 by n=1,2,3,4,6,8 =
0.060/0.935/1.000/1.000/1.000/1.000; at eta=2.0 =
0.277/0.813/1.000/1.000/1.000/1.000. Imprint at eta=2.0 keeps
rising after viable saturates: 0.602/0.736/0.848/0.913/0.975/
0.992. Band minimum viable: n=1 0.063 at eta=1.5, n=4 1.000
across the grid with a shallow fidelity dip (min 0.992 at
eta=2.25-2.5). One dissenter in n=4: pooled viable 0.750 at
eta=1.5 (= 3/4, suggesting majority intact, dissenter lost —
per-membrane readout in the scored run decides). All-different
n=4: viable 0.000. Total-coupling controls at eta=1.5:
1 cold g=4 viable 0.000; 2 cold g=2 each viable 0.673 vs
4 cold g=1 viable 1.000.

## Design

500 trials per point. Scored seed 303 (FRESH); robustness
re-run seed 404, kept out of the package, values cited in the
write-up only. Power: viable is a proportion, SE <=
sqrt(0.25/500) = 0.022 per membrane set (pooled membranes in a
trial are correlated through the shared hot membrane, so
effective SE is larger; every bar below has margin >= ~4x the
nominal SE against the pilot value except C6, a deliberately
risky claim on a shallow fidelity dip).

### Arm A — shielding curve (blocky, same code)
eta in {1.5, 2.0} (2.0 = v0.1.0 band centre, where n=2 still
has headroom), n_cold in {1,2,3,4,6,8}. Cells n in {1,2,4}
are read from Arm B's sweep (same run, same seed stream
design as v0.1.0's reuse); n in {3,6,8} measured here.
- C1 (saturation at eta=1.5): viable(n=3) >= 0.98 AND
  viable(n=8) - viable(n=3) <= 0.02 AND gain(1->2) >= 0.50
  AND gain(2->4) <= 0.25 * gain(1->2), gains in viable.
  Saturation reading: the collective jump is 1->2->3; beyond
  three, viable has nowhere left to go.
- C2 (saturation at band centre, eta=2.0): viable(n=3) >= 0.95
  AND viable(n=8) - viable(n=4) <= 0.02 AND
  gain(2->4) <= 0.50 * gain(1->2).
- C3 (fidelity rises after viable saturates, eta=2.0):
  fidelity(n=4) - fidelity(n=2) >= 0.02 AND
  fidelity(n=8) >= fidelity(n=4). Viable is a thresholded
  readout; the underlying code quality keeps improving.
- C4 (imprint keeps rising, eta=2.0): imprint(n=4) -
  imprint(n=2) >= 0.08 AND imprint(n=8) - imprint(n=2) >= 0.15.
  Ordering the hot membrane does NOT saturate where cold
  survival does.

### Arm B — melt band vs n_cold
eta in {0.5, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 3.0, 4.0},
n_cold in {1,2,4}, blocky same code. Plus n=8 at eta in
{2.5, 3.0, 4.0} for the imprint-melt comparison (Arm D).
Band depth = minimum viable over eta in [1.0, 2.5]. Band
centre = damage centroid: sum(eta * (1-fidelity)) /
sum(1-fidelity) over the full eta grid (fidelity, not viable,
because at n=4 viable never leaves 1.000 and only the fidelity
dip locates the band).
- C5 (band shallows with n): band-min viable(n=4) >=
  band-min viable(n=2) + 0.10 AND band-min viable(n=2) >=
  band-min viable(n=1) + 0.30.
- C6 (band centre shifts hotter, RISKY): damage centroid(n=4)
  >= centroid(n=1) + 0.30 AND centroid(n=2) >= centroid(n=1).
  Pilot fidelity minima sit at eta=1.5 (n=1), 2.0 (n=2),
  2.25-2.5 (n=4), but the n=4 dip is shallow (0.992), so the
  centroid could be dragged by grid noise. FAIL is informative:
  it would say the band shallows in place rather than moving.

### Arm C — coherence gate at scale (eta in {1.5, 2.0})
n=4 with 3 blocky + 1 dissenter (independent random code per
trial); n=3 with 2 blocky + 1 dissenter; n=4 all-different
(four independent random codes). Majority viable = mean viable
of the blocky membranes; dissenter viable = the dissenter
membrane's own viable vs its own code.
- C7 (one dissenter does not break the majority): at eta=1.5,
  majority viable(3+1) >= 0.95 AND dissenter viable <= 0.20;
  at eta=2.0, majority viable(3+1) >= 0.90. Contrast v0.1.0
  C6: at n=2 total disagreement destroyed shielding for both.
  Prediction: at n=4 the majority shields itself and the
  dissenter is sacrificed — coherence is a majority property.
- C8 (dissenter cost is diluted by majority size): pooled
  viable(n=3, 2+1) <= pooled viable(n=4, 3+1) - 0.05 at
  eta=1.5.
- C9 (all-different still collapses): viable(n=4 all-diff)
  <= 0.05 at eta=1.5 AND viable(n=4 all-agree) -
  viable(n=4 all-diff) >= 0.90.

### Arm D — imprint direction (from Arms A/B + n=8 points)
- C10 (imprint melt shifts hotter with n): imprint(n=4,
  eta=3.0) >= imprint(n=2, eta=3.0) + 0.05 AND imprint(n=8,
  eta=3.0) >= 0.80 AND imprint(n=8, eta=3.0) >= imprint(n=2,
  eta=2.0). Eight colds at eta=3 order the hot membrane better
  than two colds at eta=2.
- C11 (imprint-viable threshold, RISKY): at eta=2.0, hot
  imprint-viable fraction (imprint fidelity >= 0.90) is
  >= 0.40 at n=4 AND <= 0.05 at n=2. Pilot: 0.610 vs 0.000.
  A sharp collective threshold in the crystallization
  direction, mirroring the cold-survival jump at 1->2.

### Arm E — controls
- C12 (total coupling is not the mechanism, at scale): at
  eta=1.5, viable(4 cold, g=1) - viable(2 cold, g=2 each)
  >= 0.15 AND viable(1 cold, g=4) <= 0.05 AND fidelity(2 cold,
  g=2 each) >= fidelity(1 cold, g=4) + 0.10. All three arms
  have total pull 4g on the hot membrane; only the split
  across membranes differs. Extends v0.1.0 C5 from n=2 to n=4.
- C13 (no collision, n=4, g=0, eta=1.5): cold viable >= 0.98
  AND imprint in [0.45, 0.55].

Arms not added, by value: pattern dependence at scale (v0.1.0
C7 already orders survival by wall count; n-scaling of the
random code is a separate question), repeated hits at n=4
(fatigue vs shielding race — sharp, but it is its own version),
glancing at scale (damage localization already perfect at n=2).

## Scoring

13 claims C1-C13. A claim passes only if every bar in it holds
on the scored seed. Robustness seed reported alongside; bars
never moved after measuring. Deterministic re-run must
reproduce results_v0.2.0.json byte-for-byte.
