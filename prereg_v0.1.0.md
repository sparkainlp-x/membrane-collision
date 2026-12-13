<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.1.0 — Hot/cold membrane collision

Date: 2026-12-11. Frozen BEFORE the scored run. Jean's brief:
"Membrane explore. Make 1 hot 2 cold collision in Cern simulation.
+ add more." One HOT membrane collides with TWO COLD membranes,
collider-style: prepared initial states, a finite interaction
window, then measurement of the outgoing state — what survives,
what melts, what crystallizes, where the order goes.

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "luminosity", "debris" are metaphors for noise level, a
coupling window, coupling x duration, and flipped oscillators.
No claims about particle physics, real colliders, thermodynamics,
DNA, brains, or living systems. Order parameters are geometric
overlaps, not consciousness.

## Model (consistent with the DNA / wormhole membrane arcs)

Membranes are rings of N=48 Kuramoto phase oscillators with
double-well pinning, as in dna-fecundity-membrane:

  d(theta_i)/dt = kappa * sum_{ring neighbours} sin(theta_j - theta_i)
                  - a * sin(2 theta_i)
                  [+ inter-membrane coupling during the window]
                  [+ noise on the hot membrane during the window]

- a = 0.25, kappa = 0.1 (kappa/a = 0.4, below the DNA ring
  boundary r_50 = 0.67, so codes are stable alone), dt = 0.05.
- COLD membrane: prepared in a binary code (phases 0/pi) plus
  jitter sigma_cold = 0.1. No noise thereafter.
- HOT membrane: prepared uniform-random in phase (fully melted,
  no code), with ongoing phase noise of strength eta ("temperature")
  during the collision window only.
- COLLISION: site-to-site coupling (oscillator i of hot to
  oscillator i of each cold) at strength g, switched ON for
  T_coll = 10 (200 steps), then OFF. The two colds are NOT coupled
  to each other; they meet only through the hot membrane.
  Baseline g = 1.0 (g/a = 4, a strong collision).
- SETTLE: T_settle = 2 (40 steps), coupling and noise off, then
  measure. Window-end values are also recorded.
- Readouts: decoded bits (nearest 0/pi); fidelity F = fraction of
  bits matching the prepared code; viable = F >= 0.90 (DNA-arc
  convention); imprint fidelity = hot membrane's decoded bits vs
  cold-1's code; D = mean cos(theta - code*pi); crystallinity
  C = mean cos(2 theta) (alignment to the 0/pi axis); flips =
  sites whose decoded bit differs from the prepared code (debris).

Pilot (seed 99, 300 trials/point, grid-ranging only, never used to
move a bar) established the regime: at a=1 the cold code is
invulnerable at these couplings; at a=0.25, kappa=0.1, g=1,
T_coll=10 the interesting structure sits at eta ~ 1-2.5. Pilot
values are cited below only to show each bar is testable (not
saturated, not impossible); every bar is a round, meaningful
threshold, and the scored run uses fresh seeds.

## Design

500 trials per point. Scored seed 101 (FRESH — not used in the DNA
or wormhole arcs); robustness re-run seed 202, kept out of the
package, values cited in the write-up only. Power: viable is a
proportion, SE <= sqrt(0.25/500) = 0.022; fidelity SE <= ~0.007.
Every bar below has margin >= ~4 SE against the pilot value except
where noted (C8, C11, C13 are deliberately risky directional
claims with no pilot data — FAILs there are informative).

Random codes are drawn per trial. In pattern arms both colds carry
the SAME code; in the different-codes arm cold-2 carries an
independent per-trial random code.

### Arm A — temperature sweep (2 cold, blocky code, same code)
eta in {0, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0}.
Pilot: cold viable 1.000 at eta<=1.0, dipping to 0.830 at eta=2.0,
recovering to 1.000 at eta=4.0; imprint fidelity 1.000 at eta=0.5
falling to 0.631 at eta=3.0. Damage is NON-monotone in temperature:
a melt BAND, with recovery at high eta (hot phases diffuse too
fast to pull coherently — motional narrowing). The claims test
exactly that shape.

- C1 (melt band + recovery): min cold viable over eta in
  [1.0, 2.5] <= 0.92, AND cold viable(eta=4.0) >= that minimum
  + 0.08, AND cold viable(eta=0.5) >= 0.98.
- C2 (imprint melts with temperature): imprint fidelity(eta=0.5)
  >= 0.95 AND imprint fidelity(eta=3.0) <= 0.75 AND the drop
  between them >= 0.25.

### Arm B — order transfer (eta = 1.0, from Arm A)
Below the melt band, does order flow BOTH ways: cold survives AND
hot crystallizes into the cold code?
- C3: at eta=1.0, cold viable >= 0.95 AND hot imprint fidelity
  >= 0.90 AND hot D (vs cold code) >= 0.75. (Pilot: viable 1.000,
  imprint 0.988.)

### Arm C — collective shielding (eta = 1.5, blocky)
Why TWO cold? Arms: 2 cold same code (from A); 1 cold, g=1;
1 cold, g=2 (total-coupling control: same total pull on hot,
borne by one membrane); 2 cold, different codes.
Pilot viable: 2-cold 0.907, 1-cold 0.070, 1-cold-2g 0.000,
2-cold-different 0.073. Mechanism: two colds hold the hot
membrane more ordered (restoring pull 2g) while each cold bears
only g of transmitted noise; doubling g on one cold increases its
own load. Different codes compete for the hot membrane and
destroy the shielding.
- C4: viable(2 cold) - viable(1 cold) >= 0.40.
- C5: fidelity(1 cold, g=1) - fidelity(1 cold, g=2) >= 0.08 AND
  viable(2 cold) - viable(1 cold, g=2) >= 0.50. (Two membranes
  beat one membrane at matched total coupling.)
- C6: viable(2 cold, same code) - viable(2 cold, different
  codes) >= 0.30. (Shielding requires code coherence.)

### Arm D — pattern dependence (eta = 1.5, 2 cold, same code)
Blocky (half 0, half 1; 2 walls) vs stripes (width 8; 6 walls) vs
random (~24 walls). DNA arc: blocky survived 1.000 vs random
0.184 at its boundary. Pilot viable here: blocky 0.913,
stripes 0.817, random 0.017.
- C7: viable(blocky) - viable(random) >= 0.40 AND
  viable(stripes) - viable(random) >= 0.30 AND
  viable(blocky) - viable(stripes) >= 0.02.
- C8 (debris at walls, RISKY, no pilot data): in the stripes arm,
  flip rate at wall-adjacent sites (a neighbour carries the
  opposite bit) >= 1.5x flip rate at interior sites. Mechanism:
  wall sites get less neighbour support from kappa.

### Arm E — controls
- C9 (no collision, g=0, eta=1.5): cold viable >= 0.98 for
  blocky AND for random codes, AND hot imprint fidelity in
  [0.45, 0.55] (no imprint without coupling). Pilot: viable 1.000,
  imprint 0.496.
- C10 (cold-cold, eta=0): hot slot replaced by a cold membrane
  carrying the same blocky code. Collision with an ordered
  identical membrane is harmless: cold viable >= 0.98 AND
  "imprint" fidelity >= 0.98. Separates coupling per se from
  disorder/noise as the damaging agent.

### Arm F — luminosity (eta = 1.5, 2 cold, blocky)
Matched fluence g*T_coll = 10: (g=0.5, T=20), (g=1, T=10, from A),
(g=2, T=5). Does damage depend on the product (fluence law) or on
strength and duration separately?
- C11 (RISKY, no pilot data): viable(g=0.5, T=20) >=
  viable(g=2, T=5) + 0.08. Directional guess: long-and-weak is
  gentler because pinning repairs between kicks, while short-and-
  strong drags oscillators over the barrier coherently. If C11
  fails, the fluence comparison is reported as measured.

### Arm G — glancing vs head-on (eta = 1.5, 2 cold, blocky)
Glancing: only a contiguous patch of 12 of 48 sites coupled
(same g=1 per coupled site). Head-on is Arm A at eta=1.5.
- C12: flip rate inside the patch >= 3x flip rate outside it,
  AND viable(glancing) >= viable(head-on) + 0.05. (Damage
  localizes to the contact patch; the rest of the ring shields
  by distance.)

### Arm H — repeated collisions (eta = 1.5, 2 cold, blocky)
Five successive collisions; fresh hot membrane each round
(uniform + noise), cold phases carry over, settle between rounds.
Anneal or fatigue?
- C13 (RISKY, no pilot data): mean cold fidelity after round 5
  <= mean cold fidelity after round 1 - 0.03. Directional guess:
  fatigue — each settle crystallizes that round's damage into the
  code, so flips accumulate. Paired across rounds (same trials).

## Scoring

13 claims C1-C13. A claim passes only if every bar in it holds on
the scored seed. Robustness seed reported alongside; bars never
moved after measuring. Deterministic re-run must reproduce
results_v0.1.0.json byte-for-byte.
