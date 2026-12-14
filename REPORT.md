# Switching periodic orbits for hypothetical test particles in Gaia DR4 binaries

Every orbit here belongs to a hypothetical, massless test particle in the planar restricted three-body model. Nothing here
claims that any planet exists, could form, or has been observed.

## Idea and credit

Shane Ross (@RossDynamicsLab) posted a hypothetical planet in the Gaia DR4 binary HD 18195. It loops 3 times around one star
and 4 around the other, repeating every 203 days. In an earlier post he showed a cycling orbit in another DR4 binary,
HD 52633. With Michael Roberts-Tsoukkas (Phys. Rev. E 114, L052201, 2026; arXiv:2606.29189) he built stable prograde
"cyclers" in the *circular* restricted problem, and named binary eccentricity as future work.

This lane asks a narrower question. Starting from circular-problem seeds, which integer-period switching orbits continue into
the elliptic problem and stay stable in our test? And at which DR4 binaries' nominal elements do they exist? Older work on
orbits that visit both primaries (Arenstorf, Strömgren and Hénon classes, Broucke, Earth-Moon cyclers and transfers) is listed
in PRIOR_ART.md.

## Method

The analysis was frozen in FREEZE.md. Changes are recorded in AMENDMENTS.md: A1-A9 were made during the run, A10 after
referee round 1, A11 after round 2, and A12 in v1.0.2 (2026-12-14) after Dr. Shane Ross shared his HD 18195 `(3,4)` cycler
initial conditions. All are post-result corrections; the chronology is self-reported.

- **Model.** Planar elliptic restricted three-body problem in pulsating rotating coordinates, with the binary true anomaly f as
  the independent variable, plus the vertical variational equation. Mass ratio mu = M2/(M1+M2) <= 0.5.
- **Orbits.** Symmetric periodic orbits whose fundamental period is N = 1-4 binary periods.
  - Every orbit is checked for closure at each proper divisor of N (A9, A10). Closure must be <= 1e-6.
  - Seeds come from grid shooting at e = 0 at 11 mass ratios.
  - Continuation runs in mu (nodes every 0.005) and then in e (nodes every 0.02, up to 0.8).
- **Switching (A8, A10)** is our own operational definition.
  - The plane is split into two lobes at the circular L1 point, each bounded by a sphere (A4).
  - A visit is the stretch between entries into different lobes.
  - Within each visit we add up the signed winding around that visit's star while the particle is inside its lobe, clipped
    to the lobe.
  - Whole rotating-frame turns per visit are summed over a period. A switching orbit needs at least one around each star.
    Following standard astrodynamics cycler notation (A12, noted by Dr. Shane Ross), loop counts are written in parentheses
    `(m,n)` (whereas `m:n` denotes an orbital period resonance; e.g., the HD 18195 `(3,4)` cycler has a `2:1` binary period
    ratio). An `(m,n)` label is a sum over visits: a `(10,10)` orbit, for example, alternates B, A, B, A with about 6 and 5
    turns per visit. It need not make `m` loops in one uninterrupted stretch.
  - Loops are reported three ways:
    - inertial per-visit counts (the FREEZE §3 frame, `(m,n)` below);
    - rotating-frame per-visit counts;
    - Ross & Roberts-Tsoukkas's directed section crossings ("Ross counts"), counted once per period on a half-open window
      (A11). Their convention is meant for prograde cyclers; one STABLE node gives Ross `(1,0)`.
  - The three often differ. For example, the stable mu = 0.16 orbit is inertial `(3,4)`, rotating `(2,3)`, Ross `(3,4)`.
  - Counts whose per-visit winding lies within 0.01 turn of an integer are flagged.
- **Stability.**
  - STABLE: linearly stable, meaning the non-trivial Broucke indices satisfy |k| < 2 and the vertical trace |tr Z| < 2, with
    the trivial index dropped at e = 0. In addition, all 4 copies perturbed by 1e-6 must survive 10^4 binary periods.
  - Survival runs 10^3 binary periods, and is extended to 10^4 if the orbit is linearly stable or at least two copies survive
    (A10). A copy is lost when it comes within 1e-3 a of a star, when both star distances exceed 5 a, or when the integrator
    fails (a numerical censoring, not separated from physical loss). Copies start from whichever of the orbit's two symmetry-line
    crossings (its start, and half a period later) is farther from both stars; the other crossing is run as a paired test
    (A11b).
  - MARGINAL: an index within 1e-5 of +-2, applied at the exact stage to otherwise STABLE rows only.
  - LONG-LIVED: median survival of at least 10^3.
  - UNSTABLE: everything else.
- **Catalog.** Gaia DR4 nss_masses x nss_two_body_orbit, cut to e <= 0.8, mu >= 0.01, parallax/error >= 10 and
  M2 >= 0.08 Msun. That leaves 520,519 solutions.
  - Each binary takes the switching orbits of its nearest atlas node. These node rows are candidates.
  - Rows within 200 pc, and node-ROBUST rows, are recomputed at the binary's own (mu, e) with guarded continuation (A10).
  - DR4 orbits of subtype Circular (e not fitted) use e = 0.
- **Verified** means all of the following:
  - exact class STABLE;
  - star clearance > 2 stellar radii on a dense track with refined minima;
  - not a duplicate orbit;
  - no mismatch between the DR4 orbit used and the orbit behind the Gaia masses.
- **Flux.** S = L1/d1^2 + L2/d2^2 along the dense track, with a time weight. L comes from a main-sequence mass-luminosity
  relation. Where the Gaia mass solution is ORBITAL_* AND both G-band flux-ratio bounds are 0, the "model" flux switches off
  Gaia's secondary (nss_masses m2), whichever of our mass-sorted stars that is (A11; 25 sources have Gaia m2 > m1). This is
  a conditional convention: a G-band bound does not fix the bolometric luminosity. Both-lit fractions are published too.
  - "Model HZ" means 0.36 <= S <= 1.11 S_sun. It is a flux interval in this model, not habitability.
- **Independent check.** REBOUND IAS15 with real point masses: closure after one period, survival and MEGNO over 1,000 binary
  periods, and a supplementary run tilted about 1 degree out of the plane, reporting its maximum height.

## Historical pipeline versus amended rules (atlas STABLE switching nodes)

| Rule | STABLE switching nodes | Comment |
|---|---|---|
| Historical pre-A8 pipeline (A1 seeds, A4 spherical lobes, rounded synodic gate) | 558 | Counts orbits that circle only one star; the apparent STABLE nodes reach e = 0.54. 358 of the 558 pass S1's full-turn counts. A literal FREEZE §3 (half-plane) run is not available |
| A8 (per-visit circuits) | 215 | |
| A9 (fundamental period) | 151 | 64 duplicated period-2 orbits removed |
| A10/A11 (survival gap, divisors, closure, deterministic dedupe, cyclic counting) | 151 (N2 126, N3 4, N4 21) | The 78,540 untested lobe changers and 374 borderline UNSTABLE nodes add no STABLE node; LONG-LIVED goes 41 -> 59 (borderline +19, old cohort -1; the 2 gap additions fail switching under cyclic counting, A11b) |

Plot evidence for the A8 change: out/fig_A8_evidence.png. It shows 4 of the 262 N=4 nodes that were STABLE and switching
in the historical pre-A8 pipeline (not a literal FREEZE §3 run). None of them loops around one of the stars per visit: each circles star B only and swings toward
star A without going around it. The round-1 referee judged A8 a correction but different from Ross & Roberts-Tsoukkas's
counting convention, which is why both counts are published. Round 2 judged A10 "predominantly a disclosed, post-result
correction"; A8, A10 and A11 do not make those analyses prospective.

The 151 STABLE nodes sit at 114 distinct grid positions, with mu 0.07-0.50. 139 of them have e <= 0.02 and the highest has
e = 0.10. This describes the roots we found from our seeds; it is not a proven upper limit on eccentricity. The table has 59
LONG-LIVED switching nodes. The atlas files hold 720,771 stored rows, including repeats, untested rows and 8,805 closures
above 1e-6, so they are not a denominator of distinct switching orbits.
- Inertial `(m,n)` among STABLE nodes: `(5,5)` (54), `(4,5)` (47), `(10,10)` (13), `(4,3)` and `(3,3)` (7 each), `(5,6)` (6), `(3,4)` and `(7,8)` (4 each), and a
  few others.
- Ross counts for the same nodes: `(4,6)` (75), `(4,5)` (22), `(4,4)` (16), `(8,12)` (13), `(3,6)` (8), `(3,4)` (4), and others.
- 151 is a count of binary-phase periods (the first joint return of particle and binary). At e = 0 the rotating flow is
  autonomous, and the round-2 referee found one STABLE N=3 node (mu = 0.44) whose rotating orbit already closes after 1.5
  binary periods (`(2,2)` inertial on that primitive cycle). No verified circular row has such a fractional return.
- Map: out/fig_atlas_map.png. Family labels (seed keys, not proven connected families): out/families.csv.
  out/atlas_a10_all.parquet is the intermediate table from script 16 and carries the counts from before the A11b cyclic
  reset; script 16b recounts every retained node with the current counter, and the final tables use those counts.

## Control: HD 18195 (confirmed linearly stable, A12)

The DR4 AstroSpectroSB1 solution gives P = 101.363 d, e = 0.0892 and mu = 0.1754 (`2 P_bin = 202.73 d`, a `2:1` binary period ratio).
- **A12 (2026-12-14) — Dr. Shane Ross's `(3,4)` cycler confirmed linearly stable:** Following release v1.0.1, Dr. Shane Ross
  (Virginia Tech) shared his HD 18195 `(3,4)` cycler initial conditions (`x0 = -0.8716723892202598, vy0' = 0.11057742936958961`
  at `mu = 0.175379, e = 0.08912617510407744`, `f0 = 0`, `N = 2`). Independent integration (`scripts/21_hd18195_ross_cycler_A12.py`,
  `out/hd18195_ross_cycler_A12.json`) confirms it is linearly stable in-plane and out-of-plane (`closure = 8.19e-12`,
  `k1 = 1.8714, k2 = 0.6881, tr Z = -1.8025`), satisfies A8 switching with `(3,4)` loops, survives 10,000 binary periods across
  all 4 perturbed copies from both symmetric crossings, and survives full planar three-body integration with an Earth-mass planet
  (`eps = 1.96e-6`, verified over 8 and 50 cycler loops). At our rounded DR4 nominal elements (`mu = 0.1754, e = 0.0892`, refined
  from `x0 = -0.87187, vy0' = 0.11093` to `x0 = -0.87186723, vy0' = 0.11092576`), it likewise closes to `7.63e-12`, is linearly
  stable in 3D (`k1 = 1.8881, k2 = 0.6432, tr Z = -1.7997`), and survives 10,000 binary periods from both symmetric crossings.
- **Why the earlier v1.0.1 coarse grid missed it:** Fine continuation (`de = 1e-4` at `mu = 0.175379`) confirms Dr. Ross's
  explanation: the stable `(3,4)` branch sits right next to a fold in eccentricity (just below `e = 0.089126`) where the stable
  band is only `~0.0006` wide (`e in [0.089126, 0.089726]`, `~0.001` scale). Our earlier `900 x 700` control grid and `de = 0.02`
  atlas steps therefore converged to 38 nearby unstable switching roots instead (`|k|` from 9.3 to 2.9e6; perturbed copies lost
  in 1.2–188 binary periods, median 6.6; `out/control_hd18195_A8_survival.csv`).
- Additional stable `(3,4)` period-2 orbits exist elsewhere in `(mu, e)` (e.g., `mu = 0.16, e = 0` in our atlas and `mu = 0.20,
  e = 0.10` found by the round-1 referee).

See CONTROL.md.

## Catalog and exact rechecks

- **Candidates.** 14,887 rows of DR4 binary x STABLE/LONG-LIVED switching node, covering 11,726 binaries
  (out/catalog_binaries_x_orbits.parquet).
  - 12,851 rows (10,581 binaries) pass the dense clearance test at node level; 11,221 of them are STABLE-node rows (10,046
    binaries).
  - 41 cleared STABLE-node rows (28 binaries) are node-ROBUST: the neighbouring nodes in mu and e have the same class and the
    same N (A11). Every ROBUST row has e = 0, so ROBUST says nothing about tolerance to eccentricity.
- **Exact rechecks** (cleared STABLE-node follow-up; out/exact_checks_A10.parquet): 498 attempted rows (429 binaries), the
  cleared STABLE-node rows within 200 pc or node-ROBUST. 466 continued to the binary's own (mu, e); 32 lost the family on the
  way (5 in mu, 27 in e). 285 STABLE rows that meet the distance or ROBUST test but fail node clearance were not attempted.

  | | STABLE | LONG-LIVED | UNSTABLE |
  |---|---|---|---|
  | node-ROBUST (41 attempted) | 41 | 0 | 0 |
  | other (457 attempted, 425 continued) | 189 | 11 | 225 |

  So 189 of 425 non-ROBUST rows that continued (44.5%), or 189 of 457 attempted (41.4%), are STABLE at their own elements.
  This is a selected nearby sample, not a catalog-wide rate. 16 rows reduced to a shorter fundamental period at the exact
  stage (14 UNSTABLE, 2 STABLE).
- **Verified.** 224 rows (198 binaries); 6 exact-STABLE rows are excluded for a provenance mismatch. The binaries split three
  ways by Gaia's eccentricity fit (out/verified_*.csv):

  | Group | binaries | within 100 pc | enter model HZ | >= half the period in it | also STABLE from the other crossing |
  |---|---|---|---|---|---|
  | **Headline: fitted e (including zero estimates) consistent with <= 0.02 within 1 sigma** | **142** | 20 | 110 | 10 | 131 |
  | Circular by assumption (DR4 Circular subtype, e not fitted) | 36 | 2 | 25 | 0 | 36 |
  | Fitted e above 0.02 beyond 1 sigma (up to 0.108) | 20 | 2 | 13 | 2 | 16 |

  The headline and the "most striking" picks use the first group only. Circular-subtype solutions are run at e = 0, so their
  stability depends on an eccentricity DR4 did not fit. Zero estimates with an uncertainty (OrbitalAlternative solutions)
  are fitted and enter the 1-sigma test (A11b). With the earlier positive-estimate-only rule the headline was 128 binaries.
  - 24 verified binaries are within 100 pc; the nearest is 34 pc. The smallest verified clearances are 2.23 and 2.02 stellar
    radii.
  - DR4 subtypes (rows): 138 Elliptical, 57 Circular, 29 OrbitalAlternative with no subtype. 171 of the 198 verified sources
    have more than one DR4 orbit solution; we use the one behind the Gaia masses.
  - Inertial `(m,n)` (rows): `(4,5)` (130), `(5,5)` (58), `(10,10)` (10), `(3,4)` (8), `(5,6)` (7), `(3,3)` (6), `(6,8)` (2), and one each of `(4,4)`, `(6,6)` and `(11,12)`.
  - 106 verified rows have a per-visit winding within 0.01 turn of an integer (a sensitivity flag, not an error estimate).
  - **Starting-point test (A11b).** Each orbit crosses the symmetry line twice per period. Survival is classified from the
    crossing farther from both stars (95 of 466 rows use the half-period crossing). The other crossing is run with the same
    offsets: 209 of the 224 verified rows (183 binaries) are STABLE from both; 14 lose 1-2 of 4 copies from the nearer crossing,
    between 12 and 2,640 binary periods (LONG-LIVED there); one has no usable second crossing. Finite-time survival of linearly
    stable orbits is sensitive to where the 1e-6 perturbation is applied.
  - Precision: monodromy recomputed at tolerance 1e-14 for all 224 verified rows (production 1e-13) at the same starts. All
    stay linearly stable; indices move by about 0.001 at most (out/precision_check_A10.csv). At 1e-11 one row would flip. The
    round-2 referee, re-shooting the orbits with an independent code, found shifts below 1e-5. A tolerance sweep at a fixed
    start does not bound the total index error.

## Flux in the model HZ (conditional on the mass-luminosity relation and the dark-companion convention)

- In the headline group, 110 of 142 binaries have a stable switching orbit that enters the model HZ at some point. 10 spend at
  least half the period in it, at most 61%.
- Across all 198 verified binaries: 148 enter and 12 spend at least half the period, at most 63% (model flux). With both stars
  lit regardless of Gaia's flux-ratio bounds: 139 enter, 16 for at least half, at most 66%.
- No orbit stays inside the whole time. Along the verified orbits the model flux runs from 0.0004 to 13,000 S_sun, and from
  0.0004 to about 1,050 S_sun among those that enter the interval. Every one leaves the interval each period. This is a flux
  statement under a conditional luminosity prescription; there is no thermal or climate calculation, so it says nothing
  about habitability as such.

## Picks (out/picks_A10.csv)

Each pick names its comparison group. The headline-group picks are the "most striking" systems. The three ROBUST-row picks
follow the FREEZE §7 rule among node-ROBUST rows, all at e = 0. Ties are broken by distance and then source_id. All STABLE picks
survive all four 10^4-period copies.

| Pick | Gaia DR4 source_id | d (pc) | G | DR4 solution | e (DR4 +- 1 sigma) | P_bin (d) | orbit (inertial; Ross) | period (d) | class | model HZ time (both lit) | model S range (S_sun) | REBOUND 1,000 P_bin | tilt ~1 deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| headline group: closest | 6609340148918886144 | 34 | 10.0 | AstroSpectroSB1, Elliptical, sig 90 | 0.018 +- 0.010 | 54.7 | (4,5); (4,6) | 109 | STABLE | 0% (0%) | 2.96-463 | survived, MEGNO 2.0 | survives |
| headline group: brightest | 3882523343207286144 | 138 | 6.4 | AstroSpectroSB1, Elliptical, sig 62 | 0.011 +- 0.003 | 103.5 | (4,5); (4,6) | 207 | STABLE | 0% (0%) | 74.14-13,104 | survived, MEGNO 2.0 | survives |
| headline group: most loops (m+n) | 65074286452776448 | 217 | 14.6 | OrbitalAlternative, sig 7 | 0 +- 0.0115 | 4452.6 | (10,10); (8,12) | 17,810 | STABLE | 1% (3%) * | 0.00-1 | survived, MEGNO 4.5 | survives |
| headline group: most time in model HZ | 156986384725473152 | 125 | 12.0 | AstroSpectroSB1, Elliptical, sig 809 | 0.021 +- 0.002 | 677.2 | (4,5); (4,6) | 1,354 | STABLE | 61% (61%) | 0.34-98 | survived, MEGNO 2.0 | survives |
| ROBUST rows, FREEZE rule: closest (e = 0) | 2168493842042327296 | 56 | 16.6 | OrbitalAlternative, sig 9 | 0 +- 0.0006 | 7.3 | (5,5); (4,5) | 15 | STABLE | 28% (0%) * | 0.28-548 | survived, MEGNO 3.8 | survives |
| ROBUST rows, FREEZE rule: brightest (e = 0) | 790631156243014272 | 214 | 9.3 | Orbital, Circular, sig 152 | 0, not fitted | 214.9 | (10,10); (8,12) | 860 | STABLE | 0% (0%) | 5.10-1,200 | survived, MEGNO 4.9 | survives |
| ROBUST rows, FREEZE rule: most loops (e = 0) | 2378292068046417024 | 110 | 11.5 | Orbital, Circular, sig 96 | 0, not fitted | 74.7 | (10,10); (8,12) | 299 | STABLE | 6% (0%) * | 0.89-175 | survived, MEGNO 4.6 | survives |
| exact LONG-LIVED rows: nearest | 2892857222015436160 | 122 | 11.6 | AstroSpectroSB1, Elliptical, sig 1286 | 0.023 +- 0.001 | 1393.7 | (4,5); (4,6) | 2,787 | LONG-LIVED | 36% (36%) | 0.14-40 | survived, MEGNO 15.6 | lost at 826 P_bin |
| fitted e above 0.02: highest e | 903119407739469696 | 191 | 8.3 | AstroSpectroSB1, Elliptical, sig 65 | 0.108 +- 0.027 | 771.5 | (3,4); (4,4) | 1,543 | STABLE | 0% (0%) | 1.19-157 | survived, MEGNO 2.0 | survives |


\* Gaia mass solution ORBITAL_* with both G-band flux-ratio bounds 0: model flux switches off Gaia's secondary. For the
ROBUST closest pick (2168493842042327296) Gaia's m2 > m1, so the dark star is our more massive star A; with it dark the orbit
spends 28% of its time in the model HZ, and 0% with both lit.

- The headline "most loops" pick (65074286452776448, a `(10,10)` with a 17,810-day period) uses a low-significance
  OrbitalAlternative solution (significance 7) with a zero eccentricity estimate.
- The ROBUST closest pick is a low-significance OrbitalAlternative solution with mass flag A, and its clearance from star B is
  2.08 stellar radii.
- The `(10,10)` picks sit near the vertical-stability boundary (|tr Z| about 1.998). Each `(10,10)` alternates B, A, B, A with about
  6 and 5 turns per visit.
- The LONG-LIVED pick lost one of four copies in the round-2 referee's independent run (at 6,381 periods) and none in ours: its
  survival is sensitive.
- MEGNO depends on initialization and span, so values a little above 2 are not by themselves a diagnosis of chaos.
- The tilt test is one supplementary run per pick: v_z = 0.0175 |v| is added and the height is sampled 20 times per binary
  period.

Animations are in out/anim/: the nine picks, an unstable HD 18195 `(3,4)` root from the v1.0.1 coarse grid, and the stable `(3,4)` at mu = 0.16, e = 0.
Frames are uniform in binary true anomaly, not time, and the sky panels are illustrative.

## Limitations

- **Search.** Seeds come from circular-problem orbits at 11 mass ratios. Asymmetric orbits, periods above 4 binary periods and
  families not connected to the seeds are missing. Counts describe the roots found, not every family that exists.
- **Stability.** Planar survival to 10^4 binary periods plus linear vertical indices. That says nothing about stellar
  lifetimes, 3D nonlinear stability, or orbits that keep the same itinerary. Finite-time survival depends on where the
  perturbation is applied (starting-point sensitivity above), and integrator failures count as losses. Atlas-level survival
  times for the 151 STABLE nodes were not stored individually (only the class), so atlas classes are inherited; every
  verified row has its four exact survival times.
- **Exact scope.** Cleared STABLE-node rows nearby or ROBUST only (498 attempts). Other catalog rows are node-level candidates. Continuation is
  natural-parameter with a branch guard; it tests local connection and endpoints, not every path back to the circular seed.
  Two verified rows changed period during continuation (the round-2 referee traced a bifurcation joining branches near
  e = 0.106 and 0.096); their reported solutions are the period-2 orbits at the endpoint.
- **DR4 inputs.**
  - Masses are model-dependent: the primary masses come from isochrones, and some solutions carry mass warning flags.
  - Single nominal elements are used, without propagating correlated uncertainties across the narrow stable regions. 171 of
    198 verified sources have more than one DR4 orbit solution; we use the one behind the Gaia masses.
  - The dark-companion convention is conditional: a G-band flux-ratio bound does not fix the bolometric luminosity.
  - The flux uses a simple mass-luminosity relation.
- **Counting.** Counts depend on the counting rule, and both conventions are published.

## Did we find something new?

Yes, within these limits.
- A set of integer-period switching orbits continued from the circular into the elliptic restricted problem, stable in our test
  at e up to 0.10.
- Their map onto Gaia DR4 binaries: 224 orbit rows (198 binaries) verified at the binaries' own nominal elements, 142 of the
  binaries with a fitted eccentricity consistent with 0.02 or less.
- Independent confirmation (A12) that Dr. Shane Ross's HD 18195 `(3,4)` cycler is linearly stable in 3D and survives 10,000
  binary periods and full three-body Earth-mass integration, sitting in a `~0.0006` eccentricity-fold window missed by coarse
  grid shooting.

Stable cyclers in the circular problem are Ross & Roberts-Tsoukkas's result. Applying cycling orbits to individual DR4 binaries
starts with Ross's own posts. This is numerical evidence in a restricted model, independently spot-checked by a referee. It is
not a certificate and not a detection.

## Reproduce

```
uv venv --python 3.12 && uv pip install -r requirements.txt
python scripts/00_hd18195.py && python scripts/01b_control_fine.py && python scripts/01c_control_A4.py
python scripts/02_fetch_catalog.py && python scripts/03_clean_catalog.py   # DR4 via ESA TAP (anonymous)
python scripts/04_seeds.py
for N in 1 2 3 4; do python scripts/05_atlas.py mu $N; python scripts/05_atlas.py e $N; python scripts/06_survival.py _N$N; done
python scripts/13_reclassify_A8.py && python scripts/13c_control_survival_A8.py
python scripts/13b_period2_check_A9.py && python scripts/14_minperiod_A9.py && python scripts/20_fig_A8_evidence.py
python scripts/16_survival_gap_A10.py && python scripts/16b_dedupe_A10.py
python scripts/07_catalog.py && python scripts/17_exact_A10.py && python scripts/10_summary.py
python scripts/19_precision_A10.py && python scripts/18_picks_A10.py && python scripts/18b_report_table.py
python scripts/09_animate.py out/anim/picks_A10.json
python scripts/08_rebound_check.py
python scripts/21_hd18195_ross_cycler_A12.py
```

11_exact.py, 12_top.py and 15_showcase.py are the superseded pre-A10 versions, kept for the record. Compute: the atlas took
several hours on 12-16 cores; A10 and A11 took about 3 hours. Survival runs use fixed +-1e-6 offsets with no random seeds;
worker order is unordered, but every selection step sorts deterministically before choosing.
