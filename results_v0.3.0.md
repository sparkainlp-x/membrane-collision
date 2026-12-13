<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.3.0 — Fatigue vs shielding race

Date: 2026-12-13. Code: `collision.py` (unchanged) +
`fatigue.py`, run `run_v030.py`, tests `test_collision.py` +
`test_collision_v020.py` + `test_collision_v030.py` (20
passed). Preregistration: `prereg_v0.3.0.md` (frozen BEFORE
measuring). Public on GitHub.

**Score: 16/16 claims PASS** (scored seed 505, 500
trials/point). Robustness seed 606: 15/16 — C10 (rest heals a
little, the deliberately risky claim) FAILS there; see Arm B.
Deterministic re-run reproduces `results_v0.3.0.json`
byte-for-byte (md5 e2bbe6a088f90320222ffa0ed3331957).

Model recap: rings of N=48, a=0.25, kappa=0.1, per-cold g=1,
T_coll=10, T_settle=2, cold blocky code + jitter 0.1, hot
uniform + noise eta during the window. Repeated hits: fresh
hot each hit, cold phases carry over, measure after each
settle. Viable = fidelity >= 0.90, pooled over cold membranes
unless stated. Question: does complete per-hit shielding
(v0.2.0: viable saturates at n=3) also stop fatigue
(v0.1.0: n=2 viability 0.934 -> 0.178 over five hits), or
does sub-threshold damage still accumulate?

## Arm A — fatigue curves (10 hits, no rest)

Viability hit1 -> hit5 -> hit10 (fidelity hit1 -> hit10):

| eta | n=2 | n=3 | n=4 | n=6 |
|-----|-----|-----|-----|-----|
| 1.5 via | 0.912 -> 0.150 -> 0.028 | 1.000 -> 0.992 -> 0.932 | 1.000 -> 1.000 -> 1.000 | 1.000 flat |
| 1.5 fid | 0.954 -> 0.742 | 0.994 -> 0.958 | 1.000 -> 0.993 | 1.000 -> 1.000 |
| 2.0 via | 0.840 -> 0.088 -> 0.002 | 0.996 -> 0.676 -> 0.350 | 1.000 -> 0.996 -> 0.956 | 1.000 flat |
| 2.0 fid | 0.942 -> 0.687 | 0.981 -> 0.873 | 0.995 -> 0.963 | 1.000 -> 0.997 |

Shielding does NOT stop fatigue — it buys hits. The n=3
majority that saturates per-hit survival (v0.2.0) collapses
at band centre under repetition (viable 0.996 -> 0.350 by hit
10, eta=2.0), and at eta=1.5 its viability holds (0.932)
while fidelity erodes steadily (0.994 -> 0.958): damage
accumulating under the viable threshold, invisible to the
headline readout. Even n=4 at eta=1.5, viability perfectly
flat at 1.000 for all ten hits, loses fidelity 1.000 ->
0.993. Only n=6 is flat in both readouts at both
temperatures. t90 (first hit with viability < 0.90) at
eta=2.0: n=2 hit 1, n=3 hit 4, n=4/n=6 never within 10.
Fidelity erosion hit1->hit10 at eta=2.0 falls with n:
0.255 / 0.108 / 0.032 / 0.003 for n=2/3/4/6 — each added
membrane cuts the per-hit damage rate, roughly threefold per
step here, but only n=6 brings it to ~zero inside 10 hits.
Hit-1 values replicate v0.2.0 Arm A (eta=1.5 viable
0.912/1.000/1.000/1.000 vs 0.894/1.000/1.000/1.000 at n=2/3/
4/6; eta=2.0 0.840/0.996/1.000/1.000 vs 0.820/0.992/1.000/
1.000).

- C1 PASS: n=2 eta=1.5 viable hit10 0.028 <= 0.15; fidelity
  drop 0.212 >= 0.10.
- C2 PASS: n=3 eta=1.5 fidelity drop 0.036 >= 0.02 while
  viable hit10 0.932 >= 0.85. Sub-threshold accumulation
  confirmed; "shielding stops fatigue" falsified as frozen.
- C3 PASS (risky): n=4 eta=1.5 viable hit10 1.000 >= 0.98;
  fidelity drop 0.007 >= 0.003. Threshold-flat is not flat.
- C4 PASS: n=3 eta=2.0 viable hit10 0.350 <= 0.60; drop
  0.646 >= 0.30.
- C5 PASS: n=4 eta=2.0 viable hit10 0.956 in [0.85, 0.99];
  fidelity drop 0.032 >= 0.02.
- C6 PASS: n=6 viable and fidelity hit10 >= 0.99 at both
  eta (1.000/1.000 and 1.000/0.997). Accumulation has a size
  limit inside 10 hits.
- C7 PASS: t90 eta=2.0 = 1 < 4 < 11, t90(n=6)=11 >= 11.
- C8 PASS: fidelity drops 0.255 > 0.108 > 0.032 > 0.003.

## Arm B — recovery (rest between hits)

| arm | via hit10 | fid hit1 -> hit10 |
|-----|-----------|-------------------|
| n=3 eta=2.0 no rest (Arm A) | 0.350 | 0.981 -> 0.873 |
| n=3 eta=2.0 rest=10 | 0.448 | 0.982 -> 0.888 |
| n=3 eta=2.0 rest=50 | 0.438 | 0.981 -> 0.888 |
| n=2 eta=1.5 no rest (Arm A) | 0.028 | 0.954 -> 0.742 |
| n=2 eta=1.5 rest=50 | 0.028 | 0.956 -> 0.753 |

Rest does not reverse fatigue. Fifty time units of uncoupled
relaxation between hits leaves n=3 at band centre collapsed
(viable 0.438) and n=2 exactly where no-rest leaves it
(0.028). Rest=10 and rest=50 are indistinguishable
(fidelity hit10 0.888 both): whatever relaxation happens is
done within 10 time units, and it is small — flips
crystallized in the wrong well are held by pinning, not
annealed by time. The one soft spot: C10's small healing
effect (fidelity +0.015 vs no-rest on the scored seed)
shrinks to +0.002 on the robustness seed and FAILS its
frozen +0.005 bar there. Honest reading: rest healing, if
real, is at most ~0.01 fidelity over 10 hits and not robust
at this trial count; it does not change any viability
outcome. (Cross-stream comparison, as stated in the prereg;
a paired same-stream rest design would be needed to resolve
an effect this small.)

- C9 PASS: rest=50 n=3 eta=2.0 viable hit10 0.438 <= 0.65;
  fidelity drop 0.093 >= 0.05. "Rest heals" falsified as a
  rescue, as frozen.
- C10 PASS scored / FAIL robustness (risky): fidelity hit10
  rest=50 minus no-rest = +0.015 (seed 505, bar +0.005);
  +0.002 (seed 606). Not a robust effect.
- C11 PASS: |fidelity rest=50 - rest=10| = 0.000 <= 0.02;
  viable hit10 0.438/0.448 <= 0.65. Rest saturates fast.
- C12 PASS: n=2 rest=50 viable hit10 0.028 <= 0.20;
  fidelity drop 0.203 >= 0.10.

## Arm C — dissenter dose at n=6 (single hit)

| dose | eta | pooled via | majority via | dissenter via | imprint |
|------|-----|------------|--------------|---------------|---------|
| 5+1 | 1.5 | 0.833 | 1.000 | 0.000 | 0.998 |
| 4+2 | 1.5 | 0.667 | 1.000 | 0.000 | 0.995 |
| 3+3 | 1.5 | 0.493 | 0.986 | 0.000 | 0.972 |
| 5+1 | 2.0 | 0.833 | 1.000 | 0.000 | 0.974 |
| 4+2 | 2.0 | 0.667 | 1.000 | 0.000 | 0.965 |
| 3+3 | 2.0 | 0.454 | 0.908 | 0.000 | 0.929 |

Majority protection breaks at parity, not before. At 5+1 and
4+2 the majority is untouched (viable 1.000, both eta) and
pooled viable is exactly the majority fraction (0.833,
0.667) — dissenters contribute zero. At 3+3 the majority is
wounded (0.986 at eta=1.5, 0.908 at band centre) but still
wins the hot membrane (imprint 0.972). The discriminating
comparison: 4+2 has majority fraction 2/3, the same fraction
as v0.2.0's 2+1, which wounded its majority to 0.848 — here
the majority of four is untouched. Protection tracks
majority SIZE, not fraction (cross-version comparison, as
stated in the prereg). Dissenters are sacrificed at every
dose (viable 0.000 vs their own codes).

- C13 PASS: majority viable 1.000 >= 0.98 at 5+1/4+2 both
  eta; dissenter viable 0.000 <= 0.05 everywhere.
- C14 PASS: majority 3+3 eta=2.0 0.908 <= 0.95; eta=1.5
  0.986 >= 0.93; gap to 4+2 = 0.092 >= 0.05.
- C15 PASS: majority 4+2 eta=1.5 1.000 >= 0.98; pooled
  0.667 in [0.60, 0.73]. Size, not fraction.
- C16 PASS: imprint 3+3 eta=1.5 0.972 >= 0.90.

## Robustness (seed 606, kept out of package)

15/16. Every claim replicates except C10 (rest healing
+0.002 vs frozen bar +0.005 — see Arm B). Key values:
eta=2.0 viable hit10 by n=2/3/4/6 = 0.014/0.376/0.956/
1.000; eta=1.5 = 0.030/0.954/1.000/1.000; n=3 eta=2.0
rest=50 viable hit10 0.410; majority 3+3 = 0.976 (eta=1.5),
0.905 (eta=2.0); majority 5+1/4+2 = 1.000 both eta;
dissenter 0.000 everywhere.

## Reading

- Shielding buys hits, it does not stop fatigue. Per-hit
  survival saturates at n=3 (v0.2.0); ten-hit survival needs
  n=6. Between them, damage accumulates under the viable
  threshold — fidelity erodes at n=3/4 while viability still
  reads 0.93-1.00. The thresholded readout is the last thing
  to know.
- Erosion rate is the real shielding curve: fidelity loss
  per 10 hits at band centre falls 0.255 -> 0.108 -> 0.032
  -> 0.003 as n goes 2 -> 3 -> 4 -> 6. "How many cold
  membranes" now has three answers: 3 to survive a hit, 6 to
  survive ten, and imprint still rising at 8 (v0.2.0).
- Time does not heal. Rest saturates within 10 time units
  and rescues nothing; crystallized flips are held by
  pinning. If repair exists in this toy, it needs a dose
  change (pinning/recalibration), not a wait.
- Majority protection is a size property with a parity
  cliff: untouched at 5+1 and 4+2, wounded at 3+3,
  dissenters always sacrificed, hot membrane still imprints
  the majority code at parity.

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "shielding", "fatigue", "rest", "dissenter" are
metaphors for noise level, a coupling window, collective
protection, accumulated phase flips, uncoupled relaxation,
and code disagreement. No claims about particle physics,
real colliders, thermodynamics, DNA, brains, or living
systems. Values are specific to N=48, a=0.25, kappa=0.1,
per-cold g=1, T_coll=10, sigma_cold=0.1, blocky code, 10
hits. Rest comparisons are cross-stream (Arm B vs Arm A rng
positions differ); C10's effect is at that noise floor.
Pooled viable over membranes in a trial is correlated
through the shared hot membrane; margins are large against
that except C3/C10, flagged risky in the prereg.

## Next (by value)

1. **Longer races**: 25-50 hits at n=4/6, eta=2.0 — does n=6
   eventually fatigue (erosion 0.003/10 hits extrapolates
   to viability loss around hit ~100), and where is n=4's
   t90? Turns "buys hits" into a hits-to-failure law vs n.
2. **Pinning-dose repair**: rest with stronger pinning (or a
   recalibration pulse toward the code) between hits — the
   dose question C9-C12 now motivate, since time alone does
   nothing.
3. **Dissenter dose under repetition**: 4+2 and 3+3 over 10
   hits — does the parity-wounded majority fatigue faster
   than an agreeing n=6, and do dissenters ever recover?
4. **Band-edge law** (carried from v0.2.0): centroid shift
   ~0.37 eta per doubling — matched-pull sweep to separate
   n from n*g.
