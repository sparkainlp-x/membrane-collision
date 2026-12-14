<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Membrane Collision — 1 hot vs 2 cold

Classical toy simulation: one HOT membrane collides with TWO COLD
membranes, collider-style — prepared initial states, a finite
interaction window, then measurement of the outgoing state. What
survives, what melts, what crystallizes, where the order goes.

Jean's brief (2026-12-11): "Membrane explore. Make 1 hot 2 cold
collision in Cern simulation. + add more."

## Model

Membranes are rings of N=48 Kuramoto phase oscillators with
double-well pinning `-a*sin(2*theta)` (a=0.25, ring coupling
kappa=0.1), consistent with the dna-fecundity-membrane and
wormhole-cut-membrane arcs.

- **Cold** = prepared in a binary code (phases 0/pi) + jitter 0.1,
  no noise. Viable = decoded fidelity >= 0.90.
- **Hot** = uniform-random phases + ongoing phase noise `eta`
  ("temperature") during the window only.
- **Collision** = site-to-site coupling `g` (baseline 1.0) switched
  on for T=10, then off; settle T=2; measure fidelity, viable,
  imprint (hot decoded vs cold code), crystallinity
  C = mean cos(2 theta), D overlap, and flips ("debris").
- The two colds never couple to each other — only through the hot.

## Rounds

### v0.1.0 — melt band, collective shielding, pattern, luminosity, glancing, fatigue

13 frozen claims (prereg_v0.1.0.md), scored seed 101, 500
trials/point, robustness seed 202. See results_v0.1.0.md for the
measured table and verdicts. Headlines: cold damage is
non-monotone in temperature (a melt band with high-eta recovery);
two cold membranes shield each other far beyond one cold at
matched total coupling, but only if they carry the same code;
blocky codes survive where random codes melt; repeated collisions
fatigue the cold pair.

### v0.2.0 — three-or-more cold scaling

13 frozen claims (prereg_v0.2.0.md), scored seed 303, 500
trials/point, robustness seed 404. See results_v0.2.0.md.
Headlines: shielding saturates in viable by n_cold=3 (the jump
is 1->2->3), but fidelity and imprint keep rising to n=8; the
melt band shallows (min viable 0.074 -> 0.820 -> 1.000 for
n=1/2/4) and its centre shifts hotter (damage centroid
1.633 -> 1.936 -> 2.365); one dissenter in n=4 does not break
the majority (majority viable 1.000, dissenter 0.000) —
coherence is a majority property; at matched total pull 4g,
splitting across 1/2/4 membranes gives viable 0.000/0.704/1.000.

### v0.3.0 — fatigue vs shielding race

16 frozen claims (prereg_v0.3.0.md), scored seed 505, 500
trials/point, robustness seed 606 (15/16; the risky
rest-healing claim C10 fails there). See results_v0.3.0.md.
Headlines: shielding buys hits, it does not stop fatigue —
n=3 collapses at band centre over 10 hits (viable
0.996 -> 0.350), fidelity erodes under the viable threshold
at n=3/4, only n=6 is flat; rest between hits rescues
nothing and saturates within 10 time units; dissenter dose
at n=6 leaves the majority untouched at 5+1/4+2 and wounds
it only at parity 3+3 — protection tracks majority size,
not fraction.

### v0.4.0 — hits-to-failure law + pinning-dose repair

14 frozen claims (prereg_v0.4.0.md), scored seed 707, 200
trials/point, robustness seed 808 (14/14 both). See
results_v0.4.0.md. Headlines: 50-hit races at n=3/4/6/8 —
erosion rate at band centre falls 0.00618 -> 0.00193 ->
0.00031 -> 0.000013 per hit, exponential-or-steeper in n
(exp fit on n=3,4,6 predicts held-out n=8 within a factor
3.3, beating power/linear; robustness factor 3.9 of a
factor-4 bar, stated plainly); hits-to-failure multiplies
~3-6x per added membrane; code-blind pinning dose between
hits (8-16x baseline) does not repair (via20 ~0.11-0.14 vs
0.095 none), while a code-directed dose repairs in
proportion to dose x duration and at a_code=1 holds
viability at 1.000 — repair is an information problem, not
a strength or time problem.

### v0.5.0 — repair by coupling to the majority

16 frozen claims (prereg_v0.5.0.md), scored seed 909, 200
trials (600 specimens, paired arms), robustness seed 1010
(15/16 both; C16 dissenter-conversion fails on both).
See results_v0.5.0.md. Headlines: after the standard
fatigue protocol (n=3, eta=2.0, 10 hits, via 0.345), two
agreeing healthy partners at g=0.5, tau=10 repair fully
(via 1.000, fid 1.000), reaching the code-directed bound
with no external code knowledge and healers untouched;
threshold near total pull m*g ~ 0.5-1.0, dose g*tau with
a sharp knee; a single healer pays (partner fid 0.980);
a dissenter majority imprints the wrong code as
completely as a healthy one repairs (fid-to-dissenter
0.999); the fatigued trio is decode-synchronized
(agreement 1.000) and mutual coupling repairs exactly
nothing, while independently wounded partners repair
each other (via 0.890) — the information is in error
independence.

## Files

- `prereg_v0.1.0.md` / `prereg_v0.2.0.md` / `prereg_v0.3.0.md`
  / `prereg_v0.4.0.md` / `prereg_v0.5.0.md` — frozen claims and bars, before
  measuring
- `collision.py` — simulation module (unchanged in v0.2.0/
  v0.3.0/v0.4.0; `run_collision` takes any number of cold
  membranes)
- `fatigue.py` — v0.3.0 helpers (rest, repeated hits,
  majority/dissenter readout)
- `hits.py` — v0.4.0 helpers (fast trig-identity integrator,
  equivalence-tested vs `collision.py`; repair doses;
  failure-time / erosion-rate / scaling readouts)
- `majority.py` — v0.5.0 helpers (wound pool, batched
  coupling repair, mutual wounded repair, recovery
  summaries)
- `run_v010.py` / `run_v020.py` / `run_v030.py` /
  `run_v040.py` / `run_v050.py` — scored runs + claim
  evaluation (`--seed`, `--out`, `--trials`; v0.4.0 also
  `--workers`, results invariant to it)
- `test_collision.py` / `test_collision_v020.py` /
  `test_collision_v030.py` / `test_collision_v040.py` /
  `test_collision_v050.py` — unit tests
- `results_v0.1.0.md` / `.json`, `results_v0.2.0.md` / `.json`,
  `results_v0.3.0.md` / `.json`, `results_v0.4.0.md` / `.json`,
  `results_v0.5.0.md` / `.json` — measured results

Run: `python run_v010.py` / `python run_v020.py` /
`python run_v030.py` / `python run_v040.py` /
`python run_v050.py` (deterministic; reproduce the JSONs).
Tests: `python -m pytest test_collision.py
test_collision_v020.py test_collision_v030.py
test_collision_v040.py test_collision_v050.py -q`.

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "luminosity", "debris" are metaphors for noise level, a
coupling window, coupling x duration, and flipped oscillators.
No claims about particle physics, real colliders, thermodynamics,
DNA, brains, or living systems. All values are specific to this
toy's parameters (N=48, a=0.25, kappa=0.1, g=1, T_coll=10).

## License

AGPL-3.0-only. Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP).
