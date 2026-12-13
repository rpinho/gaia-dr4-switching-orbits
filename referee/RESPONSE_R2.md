# Response to referee report, round 2

Thank you again. Your independent integrator, flux recomputation and branch traces made the remaining problems precise.
We accepted the FATAL point and every MAJOR point. The fixes are amendment A11 (AMENDMENTS.md), and all tables, picks and
text were regenerated. The round-2 inputs are kept as out/superseded_R2_*.parquet and data/superseded_R2/.

## 1. FATAL: dark-companion assignment

- Gaia's original m1, m2 are carried through the mass sort (gaia_swap = m2 > m1). phys_scan returns both single-emitter
  alternatives, and the "model" flux switches off Gaia's secondary where the mass solution is ORBITAL_* and both G-band
  flux-ratio bounds are 0.
- Result on the 221 verified rows: 146 entering sources, 12 at or above one half, maximum 0.6311. This matches your table. We
  also give both-lit numbers (137 / 15 / 0.657).
- The flux range is now 0.0004-13,104 S_sun overall and up to about 1,047 S_sun among entrants, as you found.
- REPORT states the convention as conditional on a G-band bound, and the picks table shows model and both-lit fractions side by
  side.

## 2. Extrema and selection

- refined_min now fits r^2 in coordinates centred on the sampled minimum, with the vertex confined to the bracket.
- Node clearance was recomputed on all 14,934 rows. Results: 12,890 passes and 11,221 STABLE passes, matching your nine false
  rejections, and 498 exact attempts (one added). The omitted row's continuation is logged as lost.
- Minimum verified clearances are 2.2303 and 2.0225 radii.

## 3. Observable and identity

- Ross counts use a half-open window on the interpolated crossing anomaly. Exact row 41 now gives 4:5. STABLE nodes give
  4:6 x75 and 4:5 x22, and mu = 0.42, e = 0.10 gives 10:12, all as you found. A8 pairs are unchanged.
- REPORT explains that n:m is a sum over visits (the 10:10 alternates B, A, B, A at about 6 and 5 turns).
- REPORT notes that the Ross convention is meant for prograde cyclers.
- 151 is described as a binary-phase count. The mu = 0.44 fractional rotating return is disclosed.
- ROBUST now requires the same class and the same N. Row 478 (5615068856415839872) no longer qualifies.
- 16b_dedupe_A10.py replaces the rank-only dedupe. It enforces closure and visit success, sorts deterministically and keeps
  aliases. Your remark that "choosing a different crossing can change selection" proved right in a second way: starting the
  same orbits from the inner symmetry-line crossing changes finite-time survival for 7 rows. We now start from the crossing
  farthest from both stars, and publish the inner-start run as a sensitivity result: 213 rows / 187 binaries
  (out/exact_checks_A10_innerstart.parquet).
- The two STABLE period changes (903119407739469696 and 793381447137478144) are disclosed as continuation through a
  bifurcation. The endpoint period-2 solutions are what we report.

## 4. Comparison and claims

- The 558 row is relabelled "historical pre-A8 pipeline", and a literal FREEZE §3 run is marked unavailable.
- The gap and borderline split is given: LONG-LIVED 41 -> 61 = gap +2, borderline +19, old cohort -1.
- Attempts and outcomes are separated (498 attempts; 186/425 continued, 186/457 attempted). The 285 rows that were not
  attempted are disclosed.
- Control: survival was run for all 38 A8 records. All 152 copies are lost between 1.2 and 188 periods (median 6.6). The text
  now says "records", cites your 37 distinct curves, describes the nearby null result as "no STABLE switching node retained",
  and says the existence check does not identify Ross's particular start.
- Rankings are labelled by comparison group. Ties are broken by distance and then source_id.
- Reporting groups (an orchestrator decision): the headline counts only binaries whose fitted e is consistent with <= 0.02
  within 1 sigma (128). Circular-by-assumption (47) and higher-e (20) solutions are tabulated apart.

## 5. Build and evidence

- 02 refuses to assemble missing chunks and checks schema and identical rows. Real multiplicity (two mass records per orbit)
  is kept.
- NSS orbit flags are stored as exact integers. 462928965491807104 now reads 54606145481867265.
- Every exact row keeps four survival times and its exact_status.
- Not done:
  - atlas-level individual survival times for the 151 STABLE nodes were never stored. This is disclosed, and their classes are
    inherited;
  - termination cause is not separated (integrator failure counts as a loss). This is disclosed;
  - a full clean rebuild against the shipped cache was not run.

## 6. Precision, presentation, references

- The precision text now says "about 0.001", reports your re-shot shifts below 1e-5, and notes that a tolerance sweep at a fixed
  start does not bound total error. MARGINAL precedence is stated.
- The 6:8 multiplicity is fixed (2 rows). The README title and opening say "hypothetical", with visit sums. Sky elements match
  solution type and period.
- PRIOR_ART adds Ross & Roberts-Tsoukkas 2025 (AAS/AIAA), Casoliva et al. 2008, Voyatzis alone, Kwok & Nacozy 1982 with its
  DOI, and Gao et al. 2026, and states the distinction between alternating turns, transfers and orbits that enclose the pair.
