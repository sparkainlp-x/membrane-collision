<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.3.0 — Fatigue vs shielding race

Date: 2026-12-13. Frozen BEFORE the scored run. Follow-on to
v0.1.0 (12/13 PASS, seed 101: repeated hits fatigue the n=2 cold
pair, viability 0.934 -> 0.178 over five hits at eta=1.5) and
v0.2.0 (13/13 PASS, seed 303: per-hit shielding saturates at
n=3 for survival — eta=1.5 viable 0.074/0.894/1.000 for
n=1/2/3; imprint keeps rising to n=8; melt band shifts hotter
~+0.37 eta per doubling; coherence is a majority property, one
dissenter in four sacrificed, majority viable 1.000). Sharpest
open race: does complete per-hit shielding also STOP fatigue,
or does sub-threshold damage still accumulate hit after hit?
Plus the two carried follow-ons: rest/recovery between hits,
and dissenter dose at n=6.

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "shielding", "fatigue", "rest", "dissenter" are
metaphors for noise level, a coupling window, collective
protection, accumulated phase flips, uncoupled relaxation, and
code disagreement. No claims about particle physics, real
colliders, thermodynamics, DNA, brains, or living systems.
Order parameters are geometric overlaps, not consciousness.

## Model (unchanged from v0.1.0/v0.2.0)

Rings of N=48 Kuramoto phase oscillators, double-well pinning
a=0.25, ring coupling kappa=0.1, dt=0.05. Cold membranes:
blocky code (half 0, half 1; 2 walls) + jitter 0.1, no noise.
Hot membrane: uniform-random + ongoing noise eta during the
window. Collision: site-to-site coupling g=1 from hot to EACH
cold, T_coll=10, settle T=2, measure. Colds never couple to
each other; they meet only through the hot. Viable = decoded
fidelity >= 0.90, pooled over cold membranes unless a claim
names a subset (majority / dissenter). Imprint = hot decoded
bits vs the shared blocky code.

Repeated hits (v0.1.0 Arm H protocol): fresh hot membrane each
hit, cold phases carry over, standard settle after each hit,
measure after the settle. Rest between hits = uncoupled
evolution of the cold phases (pinning + ring coupling, no
noise, no hot) for T_rest, applied AFTER that hit's
measurement. No pinning-dose change (the v0.1.0 "recalibration
dose" question stays open; this version tests time alone).

Pilot (seed 98, 300 trials/point, grid-ranging only, never used
to move a bar): eta=1.5 viability hit1->hit10 by n=2/3/4/6 =
0.910->0.037 / 1.000->0.940 / 1.000->1.000 / 1.000->1.000;
fidelity 0.953->0.735 / 0.994->0.959 / 0.999->0.992 /
1.000->1.000. eta=2.0 viability 0.830->0.010 / 0.997->0.410 /
1.000->0.947 / 1.000->1.000; fidelity 0.943->0.690 /
0.982->0.878 / 0.994->0.963 / 1.000->0.997. Rest barely helps:
n=3 eta=2.0 rest=50 viability hit10 0.443 vs 0.410 no-rest,
fidelity 0.890 vs 0.878; rest=10 nearly identical to rest=50.
n=2 eta=1.5 rest=50 viability hit10 0.063. Dissenter dose
n=6: majority viable 1.000 at 5+1 and 4+2 (both eta), 0.980
(eta=1.5) / 0.883 (eta=2.0) at 3+3; dissenter viable 0.000
everywhere; imprint 3+3 eta=1.5 = 0.973.

## Design

500 trials per point. Scored seed 505 (FRESH); robustness
re-run seed 606, kept out of the package, values cited in the
write-up only. Power: viable is a proportion, SE <=
sqrt(0.25/500) = 0.022 per membrane set (pooled membranes in a
trial are correlated through the shared hot membrane, so
effective SE is larger; fidelity is a mean over 48 sites x
membranes x trials, SE ~0.001-0.004). Every bar below has
margin >= ~4x nominal SE against the pilot value except C3
and C10, deliberately risky claims on small fidelity effects.

Falsification criteria, stated in advance:
- "Shielding stops fatigue" (n>=3 flat) is FALSIFIED if
  fidelity at n=3, eta=1.5 falls by more than 0.02 over 10
  hits (C2), or viability at n=3, eta=2.0 falls below 0.60
  by hit 10 (C4). Pilot says both happen: shielding delays
  fatigue, it does not stop it.
- "Fatigue accumulates at every n" is FALSIFIED if n=6
  viability or fidelity falls below 0.99 by hit 10 at either
  eta (C6) — pilot says n=6 is flat, so accumulation has a
  size limit inside 10 hits.
- "Rest heals" is FALSIFIED as a rescue if rest=50 leaves
  n=3 eta=2.0 viability <= 0.65 at hit 10 (C9) — pilot 0.443.
  A small partial healing (C10) is compatible with that.
- "Majority protection is a fraction property" is FALSIFIED
  if 4+2 (majority fraction 2/3, as in v0.2.0's wounded 2+1)
  leaves the majority untouched >= 0.98 (C15) — pilot 1.000,
  so protection tracks majority SIZE, not fraction.

### Arm A — fatigue curves (blocky, same code, 10 hits, no rest)
n_cold in {2,3,4,6}, eta in {1.5, 2.0}. Viability and fidelity
per hit. t90 = first hit index (1-based) with pooled viability
< 0.90, or 11 if never within 10 hits. Hit 1 doubles as a
single-hit replication against v0.2.0 Arm A.
- C1 (n=2 collapse replicates and extends, eta=1.5): viable
  hit10 <= 0.15 AND fidelity hit10 <= fidelity hit1 - 0.10.
  Pilot: 0.037; fidelity drop 0.218.
- C2 (sub-threshold accumulation at n=3, eta=1.5): fidelity
  hit10 <= fidelity hit1 - 0.02 AND viable hit10 >= 0.85.
  Pilot: fidelity drop 0.035, viable 0.940. Viability holds
  while fidelity erodes — damage accumulating under the
  viable threshold, invisible to the headline readout.
- C3 (n=4 eta=1.5 viability flat, fidelity erodes, RISKY):
  viable hit10 >= 0.98 AND fidelity hit10 <= fidelity hit1
  - 0.003. Pilot: viable 1.000, fidelity drop 0.007. The
  fidelity margin is ~2x pilot-to-bar; FAIL would say n=4
  at eta=1.5 is truly flat, not just threshold-flat.
- C4 (n=3 band-centre collapse, eta=2.0): viable hit10
  <= 0.60 AND viable hit1 - viable hit10 >= 0.30. Pilot:
  0.410, drop 0.587. The n that saturates per-hit survival
  (v0.2.0) still fatigues to collapse at band centre.
- C5 (n=4 eta=2.0 wounded but standing): viable hit10 in
  [0.85, 0.99] AND fidelity hit1 - fidelity hit10 >= 0.02.
  Pilot: 0.947, fidelity drop 0.031.
- C6 (n=6 flat): viable hit10 >= 0.99 AND fidelity hit10
  >= 0.99 at BOTH eta. Pilot: 1.000/1.000 (eta=1.5),
  1.000/0.997 (eta=2.0). Six agreeing membranes stop
  measurable fatigue inside 10 hits at both temperatures.
- C7 (shielding buys hits, eta=2.0): t90(n=2) < t90(n=3)
  < t90(n=4) AND t90(n=6) >= t90(n=4). Pilot t90:
  1 / 3 / 11 / 11.
- C8 (erosion rate falls with n, eta=2.0): fidelity drop
  hit1->hit10 strictly decreasing over n=2,3,4,6. Pilot
  drops: 0.253 / 0.104 / 0.031 / 0.003.

### Arm B — recovery (rest between hits)
n=3, eta=2.0 (fatigue present with headroom), T_rest in
{10, 50}, 10 hits; plus n=2, eta=1.5, T_rest=50. No-rest
comparisons read from Arm A (different rng stream position;
stated, margins sized for it).
- C9 (rest does not reverse fatigue): n=3 eta=2.0 rest=50
  viable hit10 <= 0.65 AND fidelity hit10 <= fidelity hit1
  - 0.05. Pilot: 0.443; fidelity drop 0.090.
- C10 (rest heals a little, RISKY): n=3 eta=2.0 fidelity
  hit10 rest=50 >= fidelity hit10 no-rest (Arm A) + 0.005.
  Pilot: 0.890 vs 0.878 (+0.012, cross-stream). FAIL would
  say rest heals nothing measurable — flips crystallized in
  the wrong well are held by pinning, not annealed by time.
- C11 (rest saturates fast): n=3 eta=2.0 |fidelity hit10
  rest=50 - fidelity hit10 rest=10| <= 0.02 AND viable
  hit10 <= 0.65 at both rests. Pilot fidelity 0.890/0.890,
  viable 0.443/0.457. Five times the rest buys nothing.
- C12 (rest does not rescue n=2): n=2 eta=1.5 rest=50 viable
  hit10 <= 0.20 AND fidelity hit1 - fidelity hit10 >= 0.10.
  Pilot: 0.063; fidelity drop 0.192.

### Arm C — dissenter dose at n=6 (single hit)
5+1, 4+2, 3+3 (majority blocky + independent random-code
dissenters, one fresh code per dissenter per trial), eta in
{1.5, 2.0}. Majority viable = mean viable of blocky membranes;
dissenter viable = mean over dissenters vs their own codes.
- C13 (majority untouched until parity): majority viable
  >= 0.98 at 5+1 AND 4+2, both eta; dissenter viable
  <= 0.05 at every dose, both eta. Pilot majority 1.000
  everywhere, dissenter 0.000.
- C14 (parity wounds the majority): majority viable 3+3
  eta=2.0 <= 0.95 AND majority viable 3+3 eta=1.5 >= 0.93
  AND majority(3+3, eta=2.0) <= majority(4+2, eta=2.0)
  - 0.05. Pilot: 0.883 / 0.980 / gap 0.117. Protection
  breaks at parity, not before.
- C15 (majority size, not fraction): majority viable 4+2
  eta=1.5 >= 0.98 AND pooled viable 4+2 eta=1.5 in
  [0.60, 0.73]. Pilot: 1.000; pooled 0.667 = 4/6. Contrast
  v0.2.0 Arm C: 2+1 (same majority fraction 2/3, majority
  size 2) wounded the majority to 0.848. Cross-version
  comparison, stated as such; the pooled window checks the
  dissenters contribute ~0 viable, as in v0.2.0's 3/4.
- C16 (hot imprints majority even at parity): imprint 3+3
  eta=1.5 >= 0.90. Pilot 0.973. At parity the majority is
  wounded but still wins the hot membrane.

Arms not added, by value: pinning-dose recalibration between
hits (rest-with-stronger-pinning is its own version if C9-C12
show time alone does nothing), dissenter dose under repeated
hits (compounds two races; single-hit dose map first),
n=8 fatigue (n=6 already flat in pilot; longer hit counts at
n=4/6 are the sharper follow-on if C6 passes).

## Scoring

16 claims C1-C16. A claim passes only if every bar in it holds
on the scored seed. Robustness seed reported alongside; bars
never moved after measuring. Deterministic re-run must
reproduce results_v0.3.0.json byte-for-byte.
