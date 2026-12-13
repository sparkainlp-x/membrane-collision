<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.2.0 — Three-or-more cold scaling

Date: 2026-12-12. Code: `collision.py` (unchanged from v0.1.0),
run `run_v020.py`, tests `test_collision.py` +
`test_collision_v020.py` (13 passed). Preregistration:
`prereg_v0.2.0.md` (frozen BEFORE measuring). Public on GitHub.

**Score: 13/13 claims PASS** (scored seed 303, 500 trials/point).
Robustness seed 404: also 13/13. Deterministic re-run reproduces
`results_v0.2.0.json` byte-for-byte (md5 432f4b00f1502aba7062e9695c60063a).

Model recap: rings of N=48, a=0.25, kappa=0.1, per-cold g=1,
T_coll=10, T_settle=2, cold blocky code + jitter 0.1, hot
uniform + noise eta during the window. Viable = fidelity >=
0.90, pooled over cold membranes unless stated. Question: does
shielding saturate at two cold membranes or keep rising with
n_cold, and where does the melt band move?

## Arm A — shielding curve (blocky, same code)

| n_cold | via (eta=1.5) | fid | imprint | via (eta=2.0) | fid | imprint | imp-viable (2.0) |
|--------|---------------|-----|---------|---------------|-----|---------|------------------|
| 1 | 0.074 | 0.807 | 0.660 | 0.336 | 0.879 | 0.612 | 0.000 |
| 2 | 0.894 | 0.954 | 0.863 | 0.820 | 0.938 | 0.735 | 0.008 |
| 3 | 1.000 | 0.993 | 0.960 | 0.992 | 0.980 | 0.848 | 0.158 |
| 4 | 1.000 | 0.999 | 0.988 | 1.000 | 0.995 | 0.918 | 0.650 |
| 6 | 1.000 | 1.000 | 0.998 | 1.000 | 1.000 | 0.973 | 0.988 |
| 8 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.993 | 1.000 |

Shielding SATURATES in viable, fast: the collective jump is
1->2->3, and by n=3 viable is 1.000 (eta=1.5) / 0.992 (band
centre eta=2.0), with nothing left for n=4, 6, 8 to add. But
the underlying quantities keep rising after the thresholded
readout saturates: fidelity at eta=2.0 climbs 0.938 -> 0.995
(n=2->4), and imprint climbs at every step (0.735 -> 0.848 ->
0.918 -> 0.973 -> 0.993). Cold survival is a saturating
function of n; ordering the hot membrane is not — it is still
gaining at n=8.

- C1 PASS: viable(n=3)=1.000 >= 0.98; viable(8)-viable(3)=0
  <= 0.02; gain(1->2)=0.820 >= 0.50; gain(2->4)=0.106 <=
  0.25*0.820.
- C2 PASS: viable(n=3)=0.992 >= 0.95 at eta=2.0;
  viable(8)-viable(4)=0; gain(2->4)=0.180 <= 0.50*gain(1->2)
  =0.50*0.484.
- C3 PASS: fidelity(4)-fidelity(2)=0.057 >= 0.02 at eta=2.0;
  fidelity(8)=1.000 >= fidelity(4).
- C4 PASS: imprint(4)-imprint(2)=0.183 >= 0.08;
  imprint(8)-imprint(2)=0.258 >= 0.15 at eta=2.0.

## Arm B — melt band vs n_cold

Band-minimum viable over eta in [1.0, 2.5]: n=1 0.074 (at
eta=1.5), n=2 0.820 (eta=2.0), n=4 1.000 (no viable dip
anywhere on the grid; shallowest fidelity 0.993 at
eta=2.25-2.5). Damage centroid (fidelity-weighted): n=1 1.633,
n=2 1.936, n=4 2.365. The band does not just shallow as cold
membranes are added — its centre MOVES HOTTER, by ~0.37 eta per
doubling of n. Mechanism reading: more colds hold the hot
membrane ordered against stronger noise, so the worst-case
temperature — where hot phases are disordered enough to damage
but still coherent enough to pull — shifts up; past n=3 the
band is shallower than the viable threshold can see, and only
the fidelity dip locates it.

- C5 PASS: band-min viable 0.074 -> 0.820 -> 1.000; steps
  +0.746 (bar 0.30) and +0.180 (bar 0.10).
- C6 PASS (risky): centroid(n=4)-centroid(n=1)=0.732 >= 0.30;
  centroid(n=2)=1.936 >= centroid(n=1)=1.633. Robustness seed
  centroids 1.640/1.947/2.391 — same ordering, same shift.

## Arm C — coherence gate at scale

| arm | eta | pooled via | majority via | dissenter via | imprint |
|-----|-----|------------|--------------|---------------|---------|
| 3+1 dissenter | 1.5 | 0.750 | 1.000 | 0.000 | 0.980 |
| 3+1 dissenter | 2.0 | 0.740 | 0.986 | 0.000 | 0.900 |
| 2+1 dissenter | 1.5 | 0.565 | 0.848 | 0.000 | 0.911 |
| 2+1 dissenter | 2.0 | 0.440 | 0.660 | 0.000 | 0.791 |
| 4 all-different | 1.5 | 0.000 | — | — | 0.646 |
| 4 all-different | 2.0 | 0.000 | — | — | 0.600 |

One dissenter does NOT break the majority. At n=4 the three
agreeing membranes are untouched (majority viable 1.000 at
eta=1.5, 0.986 at band centre) and the dissenter is
sacrificed (viable 0.000 vs its own code, both etas). Pooled
viable 0.750 is exactly the 3/4 majority fraction. Contrast
v0.1.0: at n=2, disagreement destroyed shielding for BOTH
membranes (0.019). Coherence is a majority property: a 3-1
majority shields itself completely; a 2-1 majority is wounded
(majority viable 0.848 at eta=1.5, 0.660 at eta=2.0); no
majority (all-different) collapses to 0.000, same as n=2.
Note the imprint stays high with a dissenter (0.980 at
eta=1.5): the hot membrane crystallizes into the majority
code — the dissenter loses to the majority through the hot
membrane, not just to the noise.

- C7 PASS: majority viable 1.000 >= 0.95 (eta=1.5), 0.986 >=
  0.90 (eta=2.0); dissenter viable 0.000 <= 0.20.
- C8 PASS: pooled viable 2+1 (0.565) <= 3+1 (0.750) - 0.05.
- C9 PASS: all-different viable 0.000 <= 0.05; all-agree minus
  all-different = 1.000 >= 0.90.

## Arm D — imprint direction

Imprint at eta=3.0 by n: n=1 0.565, n=2 0.621, n=4 0.735,
n=8 0.885. The imprint-melt point shifts hotter with n just as
the cold-damage band does: eight colds at eta=3.0 imprint the
hot membrane (0.885) better than two colds at eta=2.0 (0.735),
and even at eta=4.0 eight colds hold imprint 0.756 where two
colds manage 0.566. Imprint-viable (hot fidelity >= 0.90) at
eta=2.0 jumps 0.008 (n=2) -> 0.158 (n=3) -> 0.650 (n=4) ->
0.988 (n=6): a sharp collective threshold in the
crystallization direction, one membrane later than the
cold-survival jump.

- C10 PASS: imprint(n=4, eta=3)=0.735 >= imprint(n=2, eta=3)
  +0.05=0.671; imprint(n=8, eta=3)=0.885 >= 0.80 and >=
  imprint(n=2, eta=2)=0.735.
- C11 PASS (risky): imprint-viable(n=4)=0.650 >= 0.40,
  imprint-viable(n=2)=0.008 <= 0.05 at eta=2.0.

## Arm E — controls (eta=1.5, total pull 4g in all three)

| arm | cold fidelity | cold viable | imprint |
|-----|---------------|-------------|---------|
| 4 cold, g=1 each | 0.999 | 1.000 | 0.988 |
| 2 cold, g=2 each | 0.926 | 0.704 | 0.898 |
| 1 cold, g=4 | 0.638 | 0.000 | 0.626 |

- C12 PASS: viable(4x g1) - viable(2x g2) = 0.296 >= 0.15;
  viable(1x g4)=0.000 <= 0.05; fidelity(2x g2)-fidelity(1x g4)
  =0.288 >= 0.10. At matched total coupling, splitting the
  pull across more membranes wins at every step 1->2->4:
  shielding is the split, not the sum. Extends v0.1.0 C5.
- C13 PASS: no collision n=4: viable 1.000 >= 0.98, imprint
  0.509 in [0.45, 0.55].

## Robustness (seed 404, kept out of package)

13/13. Key values: viable eta=1.5 by n 0.082/0.932/1.000/
1.000/1.000/1.000; eta=2.0 0.312/0.824/0.994/1.000/1.000/
1.000; band-min viable 0.082/0.824/1.000; centroids
1.640/1.947/2.391; 3+1 majority viable 1.000 (eta=1.5),
0.982 (eta=2.0), dissenter 0.000; 2+1 pooled 0.576;
all-different 0.000; 2 cold g=2 viable 0.692; imprint(n=8,
eta=3)=0.890. Every verdict survives the fresh seed.

## Reading

- Shielding saturates at three for survival, not for order.
  Viable is done by n=3 at both eta=1.5 and band centre;
  fidelity and especially imprint keep rising to n=8. "How
  many cold membranes" has two answers depending on which
  direction of order transfer you ask about.
- The melt band moves. Adding cold membranes shallows the
  band (min viable 0.074 -> 0.820 -> 1.000) AND shifts its
  centre hotter (centroid 1.633 -> 1.936 -> 2.365). There is
  no fixed worst temperature; the worst temperature is a
  function of how much order opposes the noise.
- Coherence is a majority property. 3-1: majority untouched,
  dissenter sacrificed, hot imprints the majority code. 2-1:
  majority wounded. 1-1 (v0.1.0) or all-different: collapse.
  The gate is not agreement per se, it is majority size.
- The split is the mechanism, at every scale tested: matched
  total pull 4g gives viable 0.000 / 0.704 / 1.000 for
  1 / 2 / 4 membranes.

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "shielding", "dissenter" are metaphors for noise level,
a coupling window, and code agreement. No claims about particle
physics, real colliders, thermodynamics, DNA, brains, or living
systems. Values are specific to N=48, a=0.25, kappa=0.1,
per-cold g=1, T_coll=10, sigma_cold=0.1, blocky code; pattern
dependence at scale and asymmetric pinning are untested here.
Pooled viable over membranes in a trial is correlated through
the shared hot membrane; margins are large against that.

## Next (by value)

1. **Fatigue vs shielding race**: repeated collisions at n=4
   (v0.1.0 Arm H collapsed n=2 viability 0.934 -> 0.178 over
   five hits). Does the n=4 majority's complete per-hit
   shielding also stop fatigue, or does damage still
   accumulate below the viable threshold?
2. **Dissenter dose**: 3+1 is free for the majority, 2+1
   wounds it — map majority viable vs dissenter fraction at
   fixed n=6 (5+1, 4+2, 3+3) to find where the majority
   property breaks.
3. **Band-edge law**: centroid shift ~0.37 eta per doubling —
   does it continue to n=8 (fidelity dip only) and does the
   worst-case eta scale with total pull n*g or with n alone
   (matched-pull sweep)?
4. **Code repair between collisions** (carried from v0.1.0):
   recalibration settle between repeated hits — does fatigue
   reverse, and at what pinning dose?
