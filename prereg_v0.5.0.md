<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.5.0 — Repair by coupling to the majority

Date: 2026-12-13. Frozen BEFORE the scored run. Follow-on to
v0.4.0 (14/14 PASS both seeds: erosion rate falls
exponentially-or-steeper in n; code-blind pinning dose does
not repair, via20 ~0.11-0.14 vs 0.095 none; code-directed
dose repairs in proportion to dose x duration, a_code=1
holds via20 1.000 — repair is an information problem).
v0.4.0's sharpest next, taken here: replace the
code-directed dose with coupling to agreeing membranes —
no external code knowledge — does the collective itself
carry enough information to repair a wounded member, at
what majority size and dose, and does repair wound the
healers?

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "shielding", "fatigue", "wounded", "repair",
"majority", "dissenter", "healer" are metaphors for noise
level, a coupling window, collective protection, accumulated
phase flips, coupled relaxation toward partner membranes,
and code agreement/disagreement. No claims about particle
physics, real colliders, thermodynamics, DNA, brains, or
living systems. Order parameters are geometric overlaps,
not consciousness. The code-directed arms use the code
explicitly; they are an information-carrying upper-bound
control, not a claim that any physical system has access
to such a dose. Majority arms use no code anywhere: partners
are physical membranes carrying the pattern.

## Model and protocol

Unchanged base model: rings N=48, pinning a=0.25, ring
coupling kappa=0.1, dt=0.05, blocky code + jitter 0.1,
hot uniform + noise eta, per-cold collision coupling g=1,
T_coll=10, T_settle=2. Viable = decoded fidelity >= 0.90.

Wound protocol (standard fatigue point, v0.3.0): n=3 cold
membranes, eta=2.0, 10 hits, fresh hot each hit, phases
carried over, no repair (v0.3.0 pooled viable 0.996 ->
0.350). Every wounded cold membrane is then a repair
specimen (trials x 3 specimens, pooled; specimens from one
trial shared a hot membrane, so they are correlated —
stated, bars sized for it).

Repair arms act on copies of the SAME specimens (paired
design, common random numbers — a deliberate change from
v0.4.0's independent streams, because the repair contrast
is the object and pairing removes wound-pool variance).
Partner membranes are fresh code + jitter, generated once
per partner count/type and shared across arms using them.
Coupling repair: specimen coupled site-to-site to each of
m partners at coupling g (symmetric; partners evolve and
do not couple to each other), duration tau, then settle
T=2 uncoupled, measure. Pinning arms: v0.4.0 repair()
for tau=10 (blind a_pin=4; code a_code=0.25 / 1.0 with
a_pin=0.25), then the same settle T=2, so all arms are
measured after equal total evolution. "None" = uncoupled
evolution tau=10 + settle (time control; v0.3.0 rest).
Wounded-majority arm: the fatigued trio of each trial
coupled all-to-all at g for tau=10 + settle (majority
itself wounded, common-mode damage). Independent-wounded
arms: partners are wounded specimens from two separately
fatigued pools (same protocol, independent hot membranes
— errors uncorrelated with the specimen's).

Readouts: specimen viable / fidelity vs code; partner
viable / fidelity vs partners' own code (damage to the
healers), per partner slot where slots differ; specimen
fidelity to the dissenter code in dissenter arms; trio
pairwise decode agreement pre-repair.

Pilot (seed 99, 100 trials = 300 specimens, grid-ranging
only, never used to move a bar): wounded via/fid
0.460/0.885; trio pairwise decode agreement 1.000 (the
shielding trio is decode-synchronized; each membrane fid
0.885). None/rest 0.460/0.887; blind pin4 0.460/0.885;
code025 0.500/0.895; code1 1.000/0.996. Majority tau=10:
m=1 g=0.25/0.5/1 via 0.510/0.950/0.997 (partner fid at
g=1: 0.980); m=2 g=0.1/0.25/0.5 via 0.500/0.860/1.000
(fid 1.000, partner fid 1.000 at g=0.5); m=3 g=0.25 via
1.000; threshold near total pull m*g ~ 0.6 (m1 g0.3/0.4
via 0.567/0.740; m2 g0.3 via 0.970; m3 g0.2 via 0.937).
Tau sweep m=2 g=0.5: tau 1/2/5 via 0.510/0.623/0.997;
m=2 g=1 tau=2 via 0.993. Dissenter complement m=2 g=0.5:
specimen fid 0.001, fid-to-dissenter 0.999, partners
intact; stripes m=2 g=1: fid-to-stripes 1.000, via 0.
Single dissenter m=1 g=1: specimen fid 0.217, partner
via 0.090 (parity mutual damage). Wounded trio mutual
g=0.25-2: via 0.460 at every g (exactly no repair).
Independent wounded partners m=2 g=0.5: via 0.890, fid
0.955, partner via 0.800 (partners heal too); m=1 g=0.5
via 0.780. Mixed 1 healthy + 1 dissenter g=0.5: via
0.507 (parity, no repair); 2 healthy + 1 dissenter g=0.5:
via 1.000, fid 0.990.

## Design

200 trials (600 specimens). Scored seed 909 (FRESH);
robustness re-run seed 1010, kept out of the package,
values cited in the write-up only. RNG streams:
default_rng(seed) wound pool; [seed, 1] partner jitter;
[seed, 7] / [seed, 8] independent wounded partner pools.
All coupling arms at a given tau are integrated in one
batched array (majority.couple_repair_batch; unit-tested
equal to single-arm runs); results are deterministic and
invariant to batch composition. Power: viable is a
proportion over 600 correlated specimens (200 independent
trials; trio members decode-synchronized in pilot, so
effective n is closer to 200 than 600 — nominal SE up to
~0.035 at via=0.5); paired arms share specimens, so
contrasts have smaller SE than independent points. Bars
below carry margin >= ~3x nominal SE against pilot values
except strict orderings of large pilot gaps.

Falsification criteria, stated in advance:
- "The collective carries enough information to repair"
  is FALSIFIED if majority coupling m=2, g=0.5, tau=10
  fails to reach via >= 0.95 (C3) or falls more than
  0.03 viability below the code-directed bound a_code=1
  at equal duration (C4). Pilot: 1.000 vs 1.000.
- "Repair by majority is free for the healers" is
  FALSIFIED if partner viability at m=2, g=0.5 drops
  below 0.99 (C8). Pilot 1.000. The single-healer arm is
  expected to pay measurably (C9, pilot partner fid
  0.980 vs 1.000).
- "A wounded majority can repair itself" is FALSIFIED
  for common-mode damage if trio mutual coupling leaves
  via within 0.03 of pre-repair at g=0.5 and g=2 (C13,
  pilot exactly 0.460 = pre), and SUPPORTED for
  independent damage if independent wounded partners
  lift via by >= 0.25 (C14, pilot +0.43). The contrast
  is the claim: information lives in error independence.
- "Majority repair is code-selective" (only repairs
  toward the true code) is FALSIFIED if a dissenter
  majority imprints its code as completely as a healthy
  majority repairs (C10, pilot fid-to-dissenter 0.999):
  coupling transmits whatever pattern the majority
  carries; it does not know the code either.

### Arms (tau=10 unless stated; settle T=2 after)
Controls: pre (wounded, measured); none (rest); blind
(a_pin=4); code025; code1.
Majority: m=1 g in {0.25, 0.5, 1}; m=2 g in {0.1, 0.25,
0.5}; m=3 g=0.25.
Tau dose: m=2 g=0.5 tau in {1, 2, 5}; m=2 g=1 tau in
{1, 2}.
Dissenter: complement m=2 g=0.5; stripes m=2 g=1;
complement m=1 g=1.
Wounded partners: trio mutual g in {0.5, 2};
independent wounded m=2 g=0.5; independent wounded
m=1 g=0.5.
Mixed: 1 healthy + 1 dissenter (complement) g=0.5;
2 healthy + 1 dissenter g=0.5.

### Claims
- C1 (wound baseline): pre via in [0.25, 0.60], pre fid
  in [0.83, 0.92], trio pairwise decode agreement
  >= 0.99. Pilot 0.460 / 0.885 / 1.000.
- C2 (time and blind strength do not repair, single-shot
  replication): via(none) <= via(pre) + 0.05 AND
  via(blind) <= via(pre) + 0.05 AND fid(blind)
  <= fid(pre) + 0.01. Pilot 0.460 / 0.460 / 0.885.
- C3 (majority coupling repairs fully): via(m2 g0.5)
  >= 0.95 AND fid(m2 g0.5) >= 0.98. Pilot 1.000 / 1.000.
- C4 (reaches the code-directed bound, no code used):
  via(m2 g0.5) >= via(code1) - 0.03 AND fid(m2 g0.5)
  >= fid(code1) - 0.01 AND via(m2 g0.5)
  >= via(code025) + 0.25. Pilot 1.000 vs 1.000/0.996;
  code025 via 0.500.
- C5 (single partner: threshold in g): via(m1 g0.5)
  >= 0.85 AND via(m1 g0.25) <= 0.70. Pilot 0.950 / 0.510.
- C6 (majority count at fixed g): via(m3 g0.25) >= 0.90
  AND via(m2 g0.25) >= via(m1 g0.25) + 0.15 AND
  via(m2 g0.1) <= 0.70. Pilot 1.000; 0.860 vs 0.510;
  0.500.
- C7 (dose = g x tau): via(m2 g0.5) strictly increasing
  over tau 1 < 2 < 5, via(tau5) >= 0.90, via(tau1)
  <= 0.70, AND via(m2 g1 tau2) >= 0.90. Pilot
  0.510 < 0.623 < 0.997; 0.993.
- C8 (healers unharmed at majority size 2): partner
  via(m2 g0.5) >= 0.99 AND partner fid >= 0.995.
  Pilot 1.000 / 1.000.
- C9 (single healer pays): partner fid(m1 g1) <= 0.995
  AND <= partner fid(m2 g0.5) - 0.005. Pilot 0.980.
- C10 (dissenter majority imprints the wrong code):
  fid(dissenter complement m2 g0.5) <= 0.05 AND
  fid-to-dissenter >= 0.95 AND partner via >= 0.99.
  Pilot 0.001 / 0.999 / 1.000.
- C11 (stripes dissenter imprints too): via(stripes
  m2 g1) <= 0.05 AND fid-to-stripes >= 0.95. Pilot
  0.000 / 1.000.
- C12 (single dissenter: parity mutual damage):
  fid(dissenter m1 g1) in [0.05, 0.45] AND partner via
  <= 0.35. Pilot 0.217 / 0.090.
- C13 (common-mode wounded majority cannot self-repair):
  via(trio mutual g0.5) <= via(pre) + 0.03 AND
  via(trio mutual g2) <= via(pre) + 0.03. Pilot both
  exactly via(pre).
- C14 (independent wounded partners repair each other):
  via(indep m2 g0.5) >= 0.75 AND >= via(pre) + 0.25 AND
  partner via >= 0.65 AND via(indep m2 g0.5)
  > via(indep m1 g0.5). Pilot 0.890 / +0.43 / 0.800 /
  0.780.
- C15 (parity mixed majority does not repair):
  via(1H+1D g0.5) <= via(pre) + 0.12 AND fid <= 0.93.
  Pilot 0.507 / 0.895.
- C16 (2-to-1 majority wins, dissenter converted):
  via(2H+1D g0.5) >= 0.95 AND fid >= 0.96 AND healthy
  partner slots fid >= 0.99 AND dissenter slot fid vs
  its own code <= 0.40. Pilot 1.000 / 0.990.

Arms not added, by value: majority repair between hits
over a 20-hit race (single-shot recovery first; if C3/C4
pass, the race version is its own follow-on and directly
comparable to v0.4.0 Arm B), m=4+ majority (saturated at
m=2-3 in pilot), partner noise during repair (healthy
partners here are noiseless; a hot healer is a different
question), dissenter dose under repetition (still carried
from v0.3.0).

## Scoring

16 claims C1-C16. A claim passes only if every bar in it
holds on the scored seed. Robustness seed reported
alongside, never used to move a bar. FAILs stay in the
record with the measured values.
