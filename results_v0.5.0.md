<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.5.0 — Repair by coupling to the majority

Date: 2026-12-13. Code: `collision.py` / `fatigue.py` /
`hits.py` (unchanged) + `majority.py` (wound pool, batched
coupling repair, mutual wounded repair, recovery
summaries), run `run_v050.py`, tests `test_collision.py` +
`test_collision_v020.py` + `test_collision_v030.py` +
`test_collision_v040.py` + `test_collision_v050.py` (37
passed). Preregistration: `prereg_v0.5.0.md` (frozen
BEFORE measuring). Local only — not pushed.

**Score: 15/16 claims PASS** (scored seed 909, 200 trials
= 600 specimens). Robustness seed 1010: **15/16**, same
single FAIL (C16, dissenter conversion — see below).
Deterministic re-run reproduces `results_v0.5.0.json`
byte-for-byte (md5 1061047b7ec28c819f79592d212d8a82).

Protocol recap: wound pool = n=3 cold membranes, eta=2.0,
10 hits, no repair; every wounded membrane is a repair
specimen, all arms act on copies of the same specimens
(paired). Coupling repair: specimen site-coupled to m
partner membranes at g for tau, settle T=2, measure
specimen and partners. Pinning arms are v0.4.0 doses at
tau=10 + the same settle. Question: v0.4.0 showed repair
needs code information — can the information come from
the collective itself, with no external code knowledge?

## Headline

Yes — completely. Two agreeing healthy partners at g=0.5,
tau=10 repair the wounded pool from viable 0.345 to
**1.000, fidelity 0.9999**, matching the code-directed
upper bound (a_code=1: via 1.000, fid 0.9968) and beating
the weak code dose by 0.555 viability — with no code used
anywhere, and the healers untouched (partner via/fid
1.000/1.000). But the mechanism is pattern transmission,
not code knowledge: a dissenter majority imprints the
wrong code just as completely (fidelity to dissenter
0.9994). And where the damage is common-mode — the
fatigued trio itself, decode-synchronized at agreement
1.000 — mutual coupling repairs exactly nothing at any g,
while independently wounded partners repair each other
(via 0.890, partners heal to 0.808). The information was
never in the majority's size alone; it is in the
independence of its errors.

## Table (tau=10 unless stated; settle T=2 after)

| arm | via | fid | partner via | partner fid |
|-----|-----|-----|-------------|-------------|
| pre (wounded) | 0.345 | 0.875 | — | — |
| none (rest) | 0.355 | 0.877 | — | — |
| blind pin4 | 0.345 | 0.876 | — | — |
| code025 | 0.445 | 0.887 | — | — |
| code1 (bound) | 1.000 | 0.997 | — | — |
| maj m=1 g=0.25 | 0.473 | 0.892 | 1.000 | 1.000 |
| maj m=1 g=0.5 | 0.942 | 0.963 | 1.000 | 0.987 |
| maj m=1 g=1 | 0.997 | 0.980 | 0.997 | 0.980 |
| maj m=2 g=0.1 | 0.427 | 0.885 | 1.000 | 1.000 |
| maj m=2 g=0.25 | 0.840 | 0.950 | 1.000 | 1.000 |
| maj m=2 g=0.5 | 1.000 | 1.000 | 1.000 | 1.000 |
| maj m=3 g=0.25 | 1.000 | 0.996 | 1.000 | 1.000 |
| maj m=2 g=0.5 tau=1 | 0.447 | 0.887 | 1.000 | 1.000 |
| maj m=2 g=0.5 tau=2 | 0.565 | 0.907 | 1.000 | 1.000 |
| maj m=2 g=0.5 tau=5 | 1.000 | 0.990 | 1.000 | 1.000 |
| maj m=2 g=1 tau=2 | 0.998 | 0.986 | 1.000 | 1.000 |
| dissenter compl. m=2 g=0.5 | 0.000 | 0.001 | 1.000 | 1.000 |
| dissenter stripes m=2 g=1 | 0.000 | 0.667 | 1.000 | 1.000 |
| dissenter compl. m=1 g=1 | 0.000 | 0.208 | 0.140 | 0.792 |
| indep. wounded m=2 g=0.5 | 0.890 | 0.952 | 0.808 | 0.938 |
| indep. wounded m=1 g=0.5 | 0.775 | 0.933 | 0.740 | 0.931 |
| 1 healthy + 1 dissenter g=0.5 | 0.425 | 0.888 | 0.432 | 0.610 |
| 2 healthy + 1 dissenter g=0.5 | 1.000 | 0.989 | 0.667 | 0.739 |
| trio mutual g=0.5 / g=2 | 0.355 | 0.877 | — | — |

Dose and threshold: recovery is a threshold in total
pull and duration, not a gradual dose-response. At
tau=10, m=1 crosses between g=0.25 (via 0.473) and g=0.5
(0.942); m=2 crosses between g=0.1 (0.427) and g=0.25
(0.840), complete at g=0.5; m=3 at g=0.25 is already
complete (1.000). Total pull m*g ~ 0.5-1.0 at tau=10 is
the repair threshold. In duration at m=2, g=0.5: tau=1
0.447, tau=2 0.565, tau=5 1.000 — and doubling g halves
the needed tau (g=1, tau=2: 0.998), so dose g x tau
orders recovery with a sharp knee near g*tau ~ 2.5-5
(per partner; total ~5-10).

Healers: at majority size 2 the partners are measurably
untouched (fid 1.000 to four decimals, both seeds). A
single healer pays: at m=1, g=1 partner fidelity falls
to 0.980, exactly the specimen's recovered fidelity —
the pair meets in the middle, both ending at the same
state. At m=1, g=0.5 the partner already pays 0.013
fidelity for the specimen's 0.942 viability. Majority
repair is free because the pull is split; single-partner
repair is a merger.

Dissenter arms: coupling transmits whatever the majority
carries. Complement dissenters at m=2 imprint fidelity
0.9994 to the wrong code, partners intact; stripes
imprint 1.000. A single dissenter at g=1 is parity:
specimen fidelity 0.208 to its own code (0.792 to the
dissenter's), partner viability collapses to 0.140 —
mutual damage, neither pattern wins cleanly. Mixed
1H+1D is also parity (via 0.425, no repair, partners
damage each other: slot fidelities 0.950 healthy /
0.730 dissenter). 2H+1D repairs fully (via 1.000, fid
0.989, healthy slots 0.995) — but see C16.

Wounded majority: the fatigued trio is decode-
synchronized — pairwise decode agreement exactly 1.000,
each membrane fidelity 0.875. The shared hot membrane
wrote the same flips into all three; there is no
disagreement left to repair from. Mutual coupling at
g=0.5 and g=2 reproduces the rest arm exactly (via
0.355 = none). Independently wounded partners — same
fidelity, uncorrelated flips — repair the specimen to
via 0.890 / fid 0.952 at m=2, g=0.5, and heal
themselves in the process (partner via 0.808, up from
the ~0.35-0.37 wound level). Saturation below 1.000 is
the price of wounded healers: sites where specimen and
both partners flipped together have no correct copy
anywhere in the group.

- C1 PASS: pre via 0.345 in [0.25, 0.60], fid 0.875 in
  [0.83, 0.92], trio agreement 1.000 >= 0.99.
- C2 PASS: none 0.355, blind 0.345, both <= pre + 0.05;
  blind fid 0.876 <= pre 0.875 + 0.01.
- C3 PASS: m2 g0.5 via 1.000 >= 0.95, fid 1.000 >= 0.98.
- C4 PASS: via 1.000 >= code1 1.000 - 0.03; fid 1.000 >=
  0.997 - 0.01; via >= code025 0.445 + 0.25.
- C5 PASS: m1 g0.5 via 0.942 >= 0.85; m1 g0.25 via
  0.473 <= 0.70.
- C6 PASS: m3 g0.25 via 1.000 >= 0.90; m2 g0.25 0.840
  >= m1 g0.25 0.473 + 0.15; m2 g0.1 via 0.427 <= 0.70.
- C7 PASS: tau 1/2/5 via 0.447 < 0.565 < 1.000;
  tau5 >= 0.90; tau1 <= 0.70; m2 g1 tau2 via 0.998.
- C8 PASS: partner via/fid at m2 g0.5 = 1.000/1.000.
- C9 PASS: partner fid m1 g1 0.980 <= 0.995 and
  <= 1.000 - 0.005.
- C10 PASS: dissenter m2 fid 0.001 <= 0.05,
  fid-to-dissenter 0.999 >= 0.95, partner via 1.000.
- C11 PASS: stripes via 0.000 <= 0.05,
  fid-to-stripes 1.000 >= 0.95.
- C12 PASS: single dissenter fid 0.208 in [0.05, 0.45],
  partner via 0.140 <= 0.35.
- C13 PASS: trio mutual via 0.355 at g=0.5 and g=2,
  both <= pre 0.345 + 0.03 (equal to none/rest).
- C14 PASS: indep. wounded m2 via 0.890 >= 0.75 and
  >= pre + 0.25; partner via 0.808 >= 0.65; m2 0.890
  > m1 0.775.
- C15 PASS: 1H+1D via 0.425 <= pre + 0.12, fid 0.888
  <= 0.93.
- C16 FAIL: 2H+1D via 1.000 >= 0.95, fid 0.989 >= 0.96,
  healthy slots 0.995/0.995 >= 0.99 — but the dissenter
  slot's fidelity to its own code is 0.772, not <= 0.40
  as frozen. The dissenter is only partially dragged
  (1.000 -> 0.772), not converted. Mechanism, stated
  plainly: partners couple only to the specimen (star
  topology), never to each other, so the dissenter feels
  one membrane's pull — the specimen's, itself being
  repaired — and parity-like partial drag is exactly
  what C12 predicts for a single coupling. Conversion
  of a dissenter would need partner-partner coupling
  (the majority acting on it directly). The bar was
  inferred from the pooled partner fidelity in pilot;
  the inference was wrong, the FAIL stands.

## Robustness (seed 1010, kept out of package)

15/16, same C16 FAIL (dissenter slot 0.769). Pre via
0.370, fid 0.873, trio agreement 1.000. Majority m2 g0.5
via/fid/partner 1.000/1.000/1.000; indep. wounded m2 via
0.905, partner via 0.798; trio mutual 0.375 = none;
single-healer partner fid 0.979. Every headline value
replicates within ~0.02.

Disclosure: the pilot's tau-sweep arms were integrated
in a batch whose longest tau extended their uncoupled
evolution (extra rest, which does ~nothing); a unit test
caught this before the scored run, rows now freeze at
their own tau + settle, and scored tau arms are exact.
Pilot tau values in the prereg are as measured then;
scored tau1/tau2 (0.447/0.565) sit below pilot
(0.510/0.623) as expected without the extra rest.

## Reading

- Repair without external code knowledge is possible and
  complete: the agreeing majority is the code, carried
  physically. Two partners at moderate coupling reach
  the code-directed bound exactly, for free. v0.4.0's
  "repair is an information problem" gets its physical
  answer: the information can live in other membranes.
- It is transmission, not knowledge: a dissenter
  majority overwrites as completely as a healthy one
  repairs. Majority coupling has no opinion about which
  pattern is correct — majority size and agreement
  decide, truth does not enter.
- The wounded collective cannot repair itself if its
  damage is common-mode. The shielding trio that
  survived together is decode-identical; coupling it to
  itself adds no information at any strength. Repair
  needs error independence: independently wounded
  partners, at the same fidelity, heal each other to
  via ~0.89. Diversity of damage is the resource.
- Parity is the failure mode everywhere it appears:
  single dissenter, 1H+1D, single healer paying half
  the merger. 2-to-1 is the smallest working majority,
  for repair (C3/C6) as for shielding (v0.2.0/v0.3.0).

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "shielding", "fatigue", "wounded", "repair",
"majority", "dissenter", "healer" are metaphors for noise
level, a coupling window, collective protection, accumulated
phase flips, coupled relaxation toward partners, and code
agreement/disagreement. No claims about particle physics,
real colliders, thermodynamics, DNA, brains, or living
systems. Values are specific to N=48, a=0.25, kappa=0.1,
per-cold g=1, T_coll=10, sigma_cold=0.1, blocky code, and
the single-shot wound protocol (10 hits, eta=2.0).
Specimens are pooled from 200 trials x 3 membranes and
trio members are decode-synchronized, so effective
independent n is ~200, not 600; paired arms share
specimens. Healthy partners are fresh and noiseless;
partner-partner coupling is absent by design (star
topology) — C16's FAIL is partly a topology statement.
The code-directed arms bound, rather than demonstrate, a
repair mechanism.

## Next (by value)

1. **Majority repair between hits**: 20-hit race at n=3,
   eta=2.0 with majority coupling (fresh or carried-over
   partners) between hits, directly against v0.4.0 Arm B
   (code1 via20 1.000, none 0.095) — does the collective
   hold the line indefinitely, and what does partner
   fatigue do over the race?
2. **Partner-partner coupling (mesh majority)**: all-to-
   all coupling among specimen + partners — does the
   dissenter convert (C16 revisited), and does mesh
   topology lower the repair threshold?
3. **Dissenter dose under repetition** (carried from
   v0.3.0): 4+2 and 3+3 over 20-50 hits.
4. **Common-mode fraction sweep**: partners wounded with
   partially shared hot membranes — recovery vs error
   correlation, the quantitative form of C13/C14.
