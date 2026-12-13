# Response to referee report, round 1

Thank you for a detailed and reproducible report. We accepted all three FATAL points and all MAJOR points. The fixes are
recorded as amendment A10 (AMENDMENTS.md), and every result in REPORT.md and README.md was recomputed. The pre-A10 outputs are
kept for the record (out/exact_checks.parquet, out/top_systems.csv, out/showcase_systems.csv, out/anim_superseded_R1/), and
the scripts that made them (11_exact.py, 12_top.py, 15_showcase.py) are labelled superseded.

## FATAL 1: physical catalog

- Clearance and flux are now computed on a dense track: accepted integrator steps with max step 1e-3 in f, and each minimum
  refined with a quadratic (`ertbp.dense_track`, `refined_min`, `phys_scan`). This is done at node level (07_catalog.py) and at
  the exact elements (17_exact_A10.py).
- The model-HZ fraction uses the dense D^2 df weights. A dark-companion scenario (L2 = 0) is reported for ORBITAL_* mass
  solutions whose flux-ratio bounds are both zero.
- Result: no exact-STABLE row fails the exact clearance test. The 32 pc showcase (5764226714053917696) is no longer
  eligible and has been withdrawn.
- The numbers 190, 25, 118 and 16 are withdrawn. The new figures are 221 verified rows in 194 binaries, 24 binaries within
  100 pc, 144 entering the model flux interval, and 12 spending at least half the period in it.
- REPORT.md separates candidates (node rows), exact-checked rows and verified rows throughout.

## FATAL 2: orbit identity

- Exact continuation now steps 5e-4 in mu and e with a secant predictor and a branch guard: a step is rejected if
  |dx0| > 0.01 or |dvy0| > 0.03 (scaled with step size), the step is halved down to 1e-6, and the row is reported lost
  otherwise. 31 of 497 rows were lost this way.
- The divisor-closure test runs at every stage: atlas (16_survival_gap_A10.py, 11,620 node periods reduced) and after exact
  correction (16 rows reduced). Counts and monodromy are recomputed at the fundamental N.
- Exact rows are deduplicated by source, fundamental N and refined minima. None remained after the guard.
- Your counterexamples now come out as you found them:
  - The highest-e showcase 903119407739469696 is 3:4 at N = 2, period 1,542.96 d.
  - The brightest pick 790631156243014272 is a STABLE 10:10 with period 859.63 d at (x0, vy0) = (1.0183462, -0.0438710).
  - The 12:12 and 6:8 doubled rows are gone.
- Seed labels are described as "seed keys, not proven connected families". No lower-bound language remains.

## FATAL 3: stability near degeneracy

- Monodromy is computed at tolerance 1e-13. A precision check at 1e-14 on all 221 verified rows keeps every one linearly stable,
  with indices moving by at most 0.001 (19_precision_A10.py). At 1e-11 one row flips, which we note.
- DR4 Circular-subtype solutions are run at e = 0 exactly, with the trivial index dropped.
- A MARGINAL class covers indices within 1e-5 of +-2. No verified row falls in it, but the two 10:10 picks sit near the vertical
  boundary (tr Z = -1.9988 and -1.9975), and the report says so.
- Survival censoring rule: 10^3 binary periods for all copies, extended to 10^4 if the orbit is linearly stable or at least 2
  copies survive. All four survival times are published.
- 3253873309421802624 is now exact-STABLE, as you found. "Longest-lived" is replaced by "a LONG-LIVED example".
- The survival gap is closed. A8 was run on all 78,540 lobe changers that never had survival and on 374 borderline UNSTABLE
  nodes. 3,448 switch under A8; none is linearly stable, so the gap adds no STABLE node and 21 LONG-LIVED.
- Node-to-exact agreement among non-ROBUST rows is now 186/425 (43.8%), reported with its denominator as a selected sample.

## MAJOR 4: Gaia provenance

- For each row we fetch the DR4 orbit subtype, orbit flags, nss_masses flag, m1_ref and flux-ratio bounds, matching the orbit
  actually used by solution type and period.
- Rows with a mass flag A paired with an Orbital solution are marked prov_mismatch and excluded from the verified counts
  (6 exact-STABLE rows).
- The picks table lists solution type, subtype, significance, mass flag and the dark-secondary marker.
- The twin-dwarf interpretation is removed. The "all four fixed" and "163 fitted" sentences are replaced by subtype counts.
- Not done: propagating correlated DR4 uncertainties across the narrow stable regions. It is named as a limitation.

## MAJOR 5: registration and scope

- REPORT.md has a table comparing the frozen rule with A8, A9 and A10. AMENDMENTS.md records A7's scope changes (A7, the
  walk clarification, A7b) with times.
- Exact attempts and failure reasons are in out/exact_checks_A10.parquet (exact_status). Explicit denominators replace
  "about 40%". No frequency interpretation is made.

## MAJOR 6: the observable and credit

- A8 is described as our own operational definition: clipped signed winding with per-visit floors. Inertial, rotating and Ross
  section counts are all published, along with a count-margin flag (108 verified rows within 0.01 turn).
- PRIOR_ART.md now credits Ross's HD 52633 post, Arenstorf 1963, Hénon 1973, Broucke 2001, Leiva & Briozzo 2006/2008,
  Casoliva et al. 2010, Braik & Ross, and the 2026 elliptic-bifurcation paper. It cites PRE 114, L052201, and the superseded
  e = 0.3-0.54 and ~144k text has been removed.

## MAJOR 7: wording

- README, CONTROL and REPORT now speak of "the roots we found". "Need", "only", "eccentricity is enough to break it" and "survive
  only to" are gone.
- "Model flux interval" / "model HZ" replaces "habitable" as a system property. The 203-day pattern is kept apart from Ross's
  actual trajectory.

## MAJOR 8: reproducible build

- 02_fetch_catalog.py now assembles data/catalog_raw.parquet from the chunks. Rebuilding it gave the same 677,632 rows.
- New 01c_control_A4.py reproduces the 431-row control input from the 838 fine rows (606 minimal), with an identical row set.
- The referee directory is in the bundle. The Reproduce section lists the A10 run order.

## MINOR 9: presentation

- Animations state that frames are uniform in binary true anomaly, not time. Sky panels are labelled illustrative, with
  DR4 i, Omega and omega.
- The tilt test reports the maximum |z|/separation over the run.
- The map has a density colorbar and node counts, with a note that points overlap. Not done: uncertainty ellipses on the map.
