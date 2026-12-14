# Amendments to FREEZE.md

## A1 (2026-12-12, before the atlas/scan; compute, not data-driven)
FREEZE §2 asked for a grid search at all 99 mu nodes. The control showed one fine grid (900 x 700) costs ~25-30 min per mu
for N = 1..4, i.e. ~2 days for 99 nodes. Change: grid seeds at 11 mu values (0.03, 0.05, 0.10, ..., 0.50) at e = 0,
then natural continuation in mu to every node of the 0.005 grid, then in e as frozen. Only switching orbits (n_A, n_B >= 1
synodic, >= 1 lobe change) at the seed mu are continued (non-switching orbits are counted at the seeds only). Families born
between seed mu values and not reached by continuation are missed; this is a stated limitation.
State of knowledge when amended: catalog fetched and cut (counts and the mu/e/period summary printed by 03_clean_catalog.py);
no orbit was computed for any catalog binary other than the HD 18195 control.

## A2 (2026-12-12) Deduplication
The same orbit is found from each of its two perpendicular crossings (and, for odd N, once as an f0 = 0 and once as an
f0 = pi orbit). Orbits are merged when N, min r1, min r2 (5 decimals) and the vertical trace (4 decimals) agree.

## A3 (2026-12-12) Linear stability computed from Broucke indices
The FREEZE criterion |lambda| <= 1 + 1e-6 fails at e = 0: the circular problem is autonomous, its monodromy has a trivial
double eigenvalue 1 (Jordan block) that numerics split to |lambda| ~ 1 +- 1e-4. Implemented equivalently through the
Broucke stability indices k1, k2 (roots of k^2 - tr(M) k + (b - 2) = 0): planar-stable iff both are real with |k| < 2; at
e = 0 the index closest to 2 is the trivial one and is dropped. Vertical criterion unchanged. lmax is still reported.

## A4 (2026-12-12, before the atlas/scan) Lobes bounded by a sphere
Found when the first control animation was viewed: under the frozen half-plane rule (A if x < x_L1), a circumbinary
orbit at r ~ 1.5 that never comes near either star counts as "2:2 switching", which contradicts FREEZE §3's own P tag.
Fix: lobe A = {x < x_L1 and r1 < x_L1 + mu}; lobe B = {x >= x_L1 and r2 < 1 - mu - x_L1}; elsewhere = outside
(no winding counted). A lobe change is a visit to B after the last lobe visited was A (or the reverse), whether direct
through the L1 neck or via the outside region. Loop counts and the switching test use these lobes. CONTROL.md is
re-run under A4.

## S1 (2026-12-12) Sensitivity column, not a change to the case definition
After the first atlas results (N = 1), the primary loop count (winding / 2 pi, rounded) was found to credit a grazing
pass of more than half a turn through a lobe as one loop. As a sensitivity check, every orbit also carries nA_full /
nB_full = floor(|inertial winding| / 2 pi), i.e. full turns only. The FREEZE case definition (rounded) stays primary.
Results are reported under both.

## A5 (2026-12-12) Bug fix, survival threshold
Survival time is accumulated in 10-period chunks and ends at 9999.99999... rather than exactly 1e4, so the comparison
surv_min >= 1e4 failed for every orbit that survived the full span. The thresholds now carry a 1e-6 tolerance. N = 1, 2
were re-classified from the stored survival times (no orbit was re-integrated; a re-extension check found 0 affected
unstable nodes).

## A6 (2026-12-12) Exact recomputation for every binary whose nearest node is STABLE
FREEZE §7 gives an exact (mu, e) recomputation to the top cases only. Stable switching orbits turn out to live in narrow
eccentricity strips (e <~ 0.02 at N = 2), so nearest-node classes are coarse, and the frozen ROBUST test is satisfied
almost only by the 96 DR4 solutions with e fixed at exactly 0. To avoid reporting node artefacts, every binary x orbit
row whose nearest node is STABLE (robust or not) is continued to the binary's exact (mu, e) and re-tested (linear +
survival, same thresholds). The exact class is reported next to the node class, and the top-system ranking (§7) uses
exact-STABLE rows. Node-level ROBUST is still reported as frozen.

## A6b (2026-12-12 ~22:00 ET) Scope of the exact recomputation, set by compute
On a heavily shared machine (load average 60-120 from other jobs) the exact recheck runs at ~12 rows/min, i.e. ~19 h for
all 14k STABLE-node rows. It was ordered before any result came in (ROBUST rows first, then by distance). It is now limited
to: ROBUST rows, binaries within 200 pc, and binaries with G < 10. Every other catalog row carries its node class and
exact_status = 'not_run'. The top-system ranking draws only from rechecked rows; that is a stated limitation for
"brightest" and "most exotic" beyond 200 pc.

## A7 (2026-12-12, after the N=4 atlas, before any exact N=4 result was seen)
- **Exact-check scope A6c.** With N=4 the node-ROBUST STABLE rows grew from 129 to 7,324 (one N=4 1:1 figure-eight family alone maps to 3,437 binaries), so A6b (robust OR d<200 pc OR G<10) became ~10k rows. A6c: exact check for every STABLE-node row with d < 200 pc or G < 10, plus a fixed random sample of 500 node-ROBUST rows (numpy seed 12) to measure how often the node class survives exact recomputation. Other rows keep exact_status = 'not_run' and only their node class.
- **Reporting rule.** An "n:m" claim, and the top-system picks, require exact inertial loop counts n_A >= 1 and n_B >= 1. Orbits that switch lobes but make 0 inertial loops around one star (9 of 371 STABLE N=4 nodes) stay in the catalog, flagged.
- **Top systems** are ranked among A6 exact-STABLE rows (the direct test at the binary's own mu, e) instead of node-ROBUST; node ROBUST stays a column.
- **Observation that prompted this, recorded before ranking:** N=4 has STABLE nodes up to e = 0.54 (mu 0.025), unlike N <= 3 (e <= 0.10). REBOUND IAS15 spot checks of the three highest-e N=4 STABLE nodes: all survive 1,000 P_bin, MEGNO 1.53-1.99.
- **A7 clarification (top picks, written before running 12_top.py).** To honour FREEZE §7 ("among STABLE ROBUST cases") and A6 together: for each category, node-ROBUST STABLE case rows (node inertial n_A, n_B >= 1) are walked in ranking order, the exact (mu, e) check is run (or read from cache) for each, and the pick is the first whose exact class is STABLE with exact inertial n_A, n_B >= 1. Every attempt is logged in out/top_pick_log.json. "Longest-lived" is taken from exact LONG-LIVED rows.
- **A7b (2026-12-12 22:40 ET, before any G<10 exact result).** DR4 binaries with masses are mostly bright: G < 10 adds 4,537 STABLE-node rows beyond 200 pc, which is out of compute budget. The A6c scope is therefore d < 200 pc plus the 500-row ROBUST sample; the "brightest" top pick still gets its exact check on demand through the A7 walk. The stated scope in the README and catalog is this one.

## A8 (2026-12-12 ~22:45 ET): loops counted per visit. This supersedes the loop and CASE wording of FREEZE §3 and A4.
- **What was wrong.** FREEZE §3 adds up a star's winding over all of that star's visits and then rounds. Plots of the dominant
  N=4 STABLE families (mu0.300_N4_23, mu0.050_N4_41, mu0.300_N4_58) show that they circle only star B. Their outer swings dip
  into star A's lobe, and those partial arcs (at most 0.14 turn per visit) summed to "1 loop around A". The inertial count made
  it worse, because it adds the frame's rotation for all time spent in lobe A. The same flaw makes CASE (n_A, n_B >= 1) accept
  orbits that never go around one of the stars. Found by inspecting plots before any top system was chosen or reported.
- **New definition** (scripts/ertbp.py: prop_visits / visit_counts):
  - A visit is the stretch between entries into different A4 lobes. Time outside both lobes neither ends a visit nor adds winding.
  - For each complete visit, integrate 2 periods and count the visits that end in the second period.
  - The rotating-frame circuits of a visit are floor(|w| / 2 pi), where w is the winding around that visit's star while inside its lobe.
  - The inertial circuits of a visit are floor(|w + dt| / 2 pi), where dt is the f-time spent inside the lobe.
  - cA, cB = the sum over one period's visits.
- **CASE** = at least one complete rotating-frame circuit around A in some visit, and the same around B (cA_syn >= 1 and cB_syn >= 1),
  plus the frozen collision and periastron conditions. This is the counting convention (k1, k2) of Ross & Roberts-Tsoukkas
  (arXiv:2606.29189), whose prograde circuits are counted in the rotating frame. It is deliberately conservative: an orbit that
  circles a star only in the inertial sense (co-rotating near the lobe edge) is not counted.
- **Reporting frame.** FREEZE §3 applies again to the new counts: the frame whose per-visit counts give HD 18195 a {3, 4} orbit
  of period 2 P_bin; if neither frame or both do, the default is rotating-frame circuits for the CASE test and both frames reported.
- **Unchanged.** Stability classes (linear indices and survival) do not depend on loop counting. Survival was run on every
  lobe-changing node, and A8 cases are a subset of those. So A8 relabels which nodes are switching, and nothing is re-integrated
  for stability.
- **Consequence.** Every earlier count of "switching" nodes, STABLE switching nodes and catalog rows (STATUS.md, the handover
  note, and messages sent to the orchestrator) used the flawed count and is superseded.

## A9 (2026-12-12 ~22:55 ET): minimal period enforced after continuation
- **What was wrong.** FREEZE §2 counts periods in binary periods N, and the seed search took minimal periods, but the
  e-continuation never re-checked them. Of the 109 STABLE A8-switching N=4 nodes, 88 close after 2 binary periods: they are
  period-2 orbits traversed twice, started from their second perpendicular crossing, so their n:m was doubled (8:10 = 2 x 4:5,
  10:10 = 2 x 5:5). Found when the same binary showed both a 4:5 N=2 row and an 8:10 N=4 row. This was before top systems were chosen.
- **Rule.** An N=4 node is tested by propagating 2 binary periods (closure < 1e-6, out/N4_period2_check.parquet). If it closes,
  it is relabelled N=2 with all per-visit counts halved; if an N=2 switching STABLE/LONG-LIVED node at the same (mu, e, f0) has
  the same minimum distances to both stars (to 1e-4), it is a duplicate and dropped. Stability is unaffected: the period-4
  monodromy is the square of the period-2 one, so the linear and survival classes are the same. Broucke indices of relabelled
  nodes are left as computed for the doubled orbit (flagged), because only the class is reported for them.
- N=3 cannot be a repeat of N=2. A repeat of N=1 is excluded because no N=1 node switches under A8.

## A10 (2026-12-12 ~23:55 ET): corrections after blind referee round 1 (REJECT; referee/REFEREE_REPORT_R1.md)
Everything below is post-referee correction. The historical pre-A8 pipeline results (558 STABLE nodes; this is not a literal FREEZE §3 run, see REPORT) and the A8/A9
results are kept as historical rows in REPORT.md; the A10 results are the current ones.
1. **Survival prefilter.** 06_survival.py ran survival only on nodes whose old rounded synodic counts were >= 1 each, so 78,540
   lobe-changing nodes were never tested. A10 runs the A8 test on all of them and survival on the A8 positives (16_survival_gap.py).
2. **Loop counting, implementation.** prop_visits now integrates 3 periods and counts visits ending in the third, so no visit is
   cut at the boundary. The max step is 0.005, and a count is flagged MARGINAL-COUNT when a per-visit winding lies within 0.01 turn
   of an integer. It also records Ross & Roberts-Tsoukkas's own section counts: directed crossings of y = 0 with x < -mu, y' < 0
   (around A) and x > 1-mu, y' > 0 (around B). Both counts are published. A8 is described as our own operational definition
   (clipped signed winding with per-visit floors), not theirs.
3. **Period and closure.** Every node and every exact orbit is tested for closure at each proper divisor of N; a repeated orbit
   is reduced to its fundamental period, with counts and monodromy recomputed there. Atlas nodes with closure > 1e-6 are excluded.
4. **Exact recomputation.**
   - Continuation steps are 0.0005 in mu and e, with secant prediction. A branch-jump guard rejects a corrected point that moves
     more than 0.01 in x0 or 0.03 in vy0 from the prediction, and the step is then halved down to 1e-6.
   - Monodromy is computed at tolerance 1e-13.
   - Rows whose DR4 orbit subtype is Circular (e not fitted) use e = 0 exactly.
   - A node whose non-trivial Broucke index or vertical trace lies within 1e-5 of +-2 is MARGINAL, not STABLE.
   - Survival runs 10^3 P_bin for all four copies, extended to 10^4 when the orbit is linearly stable or at least two copies
     survive. All four times are recorded.
5. **Physical cuts and flux.** Star distances and flux extrema come from an adaptive integration with max step 1e-3 rad and
   quadratic refinement of each minimum, at the exact orbit. The 2R_i clearance is retested there. The HZ time fraction uses the
   D^2 df weight on that dense track.
   - For ORBITAL_* mass solutions whose G-band flux-ratio bounds are zero (secondary assumed dark), the HZ is also given with
     L2 = 0. That dark-companion scenario is the headline for those rows.
   - The node-level catalog uses dense per-node tracks (all accepted steps, max step 1e-3) in place of 400 uniform samples.
6. **Gaia provenance.** For each exact row: subtype, nss_masses flag, m1_ref and the flux-ratio bounds. Rows whose mass flag
   says OrbitalAlternative but whose selected solution is Orbital are flagged PROVENANCE-MISMATCH and kept out of verified counts.
7. **Duplicates.** Exact rows of the same source with the same fundamental N and the same refined minimum distances (to 1e-5)
   are one orbit; one row is kept.
8. **Picks.**
   - "Longest-lived" is replaced by "a LONG-LIVED example", because survival is censored and the top rows tie.
   - Showcases are re-chosen from rows that pass every A10 check.
   - The tilt test reports the maximum height, not the final one.

## A11 (2026-12-13 ~00:31 ET): corrections after referee round 2 (verdict REVISE, one FATAL)

Everything below is post-referee correction; no definition of switching, stability or the catalog cuts changes.
1. Dark-companion flux (the FATAL): the alternative scenario now switches off Gaia's secondary (nss_masses m2), carried
   through the mass sort as gaia_swap = (m2 > m1). Previously the less massive of the sorted pair was always switched off,
   which is wrong for the rows where Gaia's m2 > m1. Both single-emitter alternatives are stored (ex_*_Aonly, ex_*_Bonly),
   and the reported "model" flux uses the Gaia-secondary-dark case where both G-band flux-ratio bounds are 0.
2. refined_min: the quadratic is fitted to r^2 in coordinates centred on the sampled minimum (the old uncentred fit lost
   precision at small step spacing). Node clearance was recomputed for all 14,934 catalog rows, and exact rows were rerun.
3. Ross section counts: crossings are counted on the half-open window [2T - d, 3T - d), d = 1e-3 rad, using the interpolated
   crossing anomaly, so a symmetry crossing at the seam is counted once. A8 counts are unchanged.
4. ROBUST requires the neighbouring node to have the same class AND the same N.
5. 16b_dedupe_A10.py: deterministic stable ordering before deduplication, closure <= 1e-6 and visit success enforced,
   aliases kept.
6. NSS orbit flags kept as exact integers (they were stored as floats); 02 refuses to assemble an incomplete catalogue.
7. Reporting groups by DR4 eccentricity constraint (orchestrator decision, 2026-12-13): the headline counts only binaries
   whose fitted e is consistent with <= 0.02 within 1 sigma; circular-by-assumption solutions (subtype Circular, or e exactly
   0) and fitted e above 0.02 are reported in separate tables. Pick labels name their comparison group.
8. HD 18195 control: survival for all 38 A8 records (13c_control_survival_A8.py) replaces the old "within about 60" sentence.

## A11b (2026-12-13 ~01:41 ET): corrections after referee round 3 (final round; verdict REVISE, no FATAL)

1. Cyclic counting: prop_visits2 resets the state to the exact start at each period boundary, so visits and section crossings
   are measured on the periodic curve rather than on a drifting unstable trajectory. Two LONG-LIVED atlas nodes (gap origin,
   N = 4, e = 0, mu = 0.455 and 0.025) then fail the switching gate and are dropped (61 -> 59 LONG-LIVED); 11 LONG-LIVED A8
   pairs change. All 151 STABLE nodes are unchanged.
2. Perturbation protocol: each exact orbit has two symmetry-line crossings, its start and the state half a period later.
   Survival is classified from the crossing farther from both stars; the other is run with the same offsets as a paired test
   (alt_* columns in out/exact_checks_A10.parquet). This replaces the A11 atlas-level rule, which only chose among stored
   representatives (round-3 finding: 47 verified rows had used the nearer crossing). Post-result choice.
3. Reporting groups follow Gaia's fit mask: e is unfitted only for subtype Circular. Zero estimates with an uncertainty
   (OrbitalAlternative) are fitted and enter the 1-sigma test. ROBUST-row picks are labelled "e = 0".
4. Mass metadata (flag, m1_ref, flux-ratio bounds) are joined on the adopted combination method, not the first record.
5. The A8 evidence figure is labelled as the historical pre-A8 pipeline, not a FREEZE §3 run.

## A11c (2026-12-13): release corrections after a clean-room confirmation pass (v1.0.1)

A short clean-room check of the A11b items reproduced every headline number (224 rows / 198 binaries; headline 142 / 20 /
110 / 10, max 61%; 36 circular by assumption; 20 higher e; 209 rows / 183 binaries STABLE from both crossings). It found
products not regenerated after A11b: out/families.csv and the out/fig_atlas_map.png legend still showed 61 LONG-LIVED and the
two dropped nodes; both are regenerated from out/atlas_SL_A10.parquet (151 STABLE, 59 LONG-LIVED, 62 family keys). Also
corrected: the higher-e group has 16 (not 17) binaries STABLE from both crossings; LAUNCH_FACTS gives the pooled control
median (6.4); REPORT notes that the intermediate out/atlas_a10_all.parquet predates the cyclic counter. No result changes.

## A12 (2026-12-14): HD 18195 (3,4) cycler confirmed linearly stable; (m,n) cycler notation adopted (v1.0.2)

1. **HD 18195 `(3,4)` control amended.** Dr. Shane Ross (Virginia Tech) shared the initial conditions for his HD 18195 `(3,4)`
   cycler (`x0 = -0.8716723892202598, vy0' = 0.11057742936958961` at `mu = 0.175379, e = 0.08912617510407744`, `f0 = 0`, `N = 2`
   binary orbits = `202.73 d`). Independent verification (`scripts/21_hd18195_ross_cycler_A12.py`,
   `out/hd18195_ross_cycler_A12.json`) confirms it is linearly stable in 3D (`closure = 8.19e-12`, `k1 = 1.8714, k2 = 0.6881,
   tr Z = -1.8025`), satisfies A8 switching with `(3,4)` loops, survives 10,000 binary periods across all 4 perturbed copies
   from both symmetric crossings, and survives full planar three-body integration with an Earth-mass planet (`eps = 1.96e-6`,
   verified over 8 and 50 cycler loops). The same holds at our rounded DR4 nominal elements (`mu = 0.1754, e = 0.0892`, refined
   `x0 = -0.87186723, vy0' = 0.11092576`, `closure = 7.63e-12`, `k1 = 1.8881, k2 = 0.6432, tr Z = -1.7997`, 4/4 copies survive
   10,000 binary periods from both crossings).
2. **Eccentricity-fold explanation.** Fine continuation (`de = 1e-4`) at `mu = 0.175379` confirms Dr. Ross's explanation: the
   stable `(3,4)` branch sits next to a fold in eccentricity (just below `e = 0.089126`) with a stable band only `~0.0006` wide
   (`e in [0.089126, 0.089726]`, `~0.001` scale), which is why our earlier `900 x 700` control grid and `de = 0.02` atlas steps
   converged to nearby unstable roots instead.
3. **Cycler notation.** Following Dr. Ross's note, cycler loop counts in documentation are written in parentheses `(m,n)`
   (e.g. `(3,4)`, `(4,5)`, `(5,5)`, `(10,10)`, `(11,12)`), reserving `m:n` for orbital period resonances (e.g. `2:1` binary
   period ratio for the `(3,4)` cycler). Existing CSV/parquet column strings from v1.0.1 are left untouched for reproducibility.
4. **Catalog unchanged.** The 151 atlas STABLE nodes, 224 verified rows / 198 DR4 binaries, 142 headline binaries, and model-HZ
   results are unchanged. Dr. Ross's private code archive is not included in the repository.
