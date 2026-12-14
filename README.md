# Hypothetical planets that take turns orbiting two suns: switching orbits across Gaia DR4 binaries

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25146482.svg)](https://doi.org/10.5281/zenodo.25146482)

The question: in which real binary stars could a hypothetical planet (a massless test particle in a simple model) loop
around one star and then the other, `(m,n)` — `m` turns around star A and `n` around star B in each repeat — on a stable orbit?
Following standard astrodynamics cycler notation, loop counts are written in parentheses `(m,n)` (whereas `m:n` denotes an orbital
period resonance; for example, the HD 18195 `(3,4)` cycler has a `2:1` binary period ratio). The `m` and `n` are summed over the
visits in one repeat.

The idea is Shane Ross's (@RossDynamicsLab). He showed a hypothetical planet in the Gaia DR4 binary HD 18195 that loops 3 times
around one star and 4 around the other, repeating every 203 days, and an earlier cycling orbit in HD 52633. His paper with
Michael Roberts-Tsoukkas (Phys. Rev. E 114, L052201; [arXiv:2606.29189](https://arxiv.org/abs/2606.29189)) found stable orbits
of this kind ("cyclers") in the circular restricted three-body problem and left the eccentric case as future work. We looked
at integer-period switching orbits in the elliptic restricted three-body problem, mapped onto the Gaia DR4 binaries with masses.

## What we found

- **HD 18195 (control — confirmed linearly stable, A12).** Dr. Shane Ross (Virginia Tech) shared the initial conditions for his
  HD 18195 `(3,4)` cycler (period `202.7 d`, `2:1` binary period ratio): `x0 = -0.8716723892202598, vy0' = 0.11057742936958961`
  at `mu = 0.175379, e = 0.08912617510407744` (and refined to `x0 = -0.87186723, vy0' = 0.11092576` at our rounded DR4 elements
  `mu = 0.1754, e = 0.0892`). Independent integration in our ERTBP code (`scripts/21_hd18195_ross_cycler_A12.py`) confirms it
  **is linearly stable** in-plane and out-of-plane (`closure = 8.19e-12`, Broucke indices `k1 = 1.8714, k2 = 0.6881`, vertical
  trace `tr Z = -1.8025`; at rounded DR4 elements, `closure = 7.63e-12`, `k1 = 1.8881, k2 = 0.6432, tr Z = -1.7997`), survives
  10,000 binary periods across all 4 perturbed copies from both symmetric crossings, and survives full planar three-body
  integration with an Earth-mass planet (`eps = 1.96e-6`, verified over 8 and 50 cycler loops). Our earlier `v1.0.1` coarse grid
  converged to 38 nearby unstable roots because the stable branch sits immediately next to a fold in eccentricity where the
  stable band is only `~0.0006–0.001` wide (`e in [0.08913, 0.08973]` at `mu = 0.175379`).
- **Stable switching orbits, in the roots we found.** 151 stable switching orbit nodes (one family at one mass ratio and
  eccentricity), from 720,771 stored atlas rows (with repeats). They survive 10,000 binary periods and are linearly stable in and out of the
  plane. 139 have binary eccentricity 0.02 or less and the highest has 0.10. This describes our seeds, not a proven limit. The
  most common are `(5,5)` and `(4,5)`. The most exotic are `(10,10)` and `(11,12)`.
- **The DR4 map.** 11,726 DR4 binaries sit next to a stable or long-lived switching orbit in mass ratio and eccentricity. Next to
  isn't enough: we tried recomputing 498 of those rows (within 200 pc, or robust to the grid) at each binary's own values. 198
  binaries kept a stable orbit clear of both stars. We count only the 142 whose Gaia-fitted eccentricity is 0.02 or less
  within one standard error; 20 of them are within 100 pc, the nearest at 34 pc, and 131 stay stable whichever of the orbit's
  two symmetric starting points we perturb. 36 more have DR4 orbits that are circular by assumption, listed apart.
- **No orbit stays in the model habitable zone.** 110 of the 142 have a stable switching orbit that enters the model flux interval 0.36-1.11 Earth flux at
  some point, and 10 spend at least half their time in it, at most 61% (Gaia DR4 156986384725473152, 125 pc, a 1,354-day `(4,5)`
  orbit). None stays in it the whole time: every one of these orbits leaves it each period. This is a flux statement in a simple
  model, with no climate calculation.

The most striking systems, both loop-counting conventions and the full tables are in `REPORT.md`. The animations are in `out/anim/`.

## What this is and isn't

- **These are hypothetical test-particle orbits.** Nothing here says any of these planets exist.
- **It is not peer-reviewed.** An AI referee checked it in a clean room over three rounds: the first rejected it, the second
  and third asked for revisions, and the third found no fatal problem. The last corrections were not re-audited. The reports
  and our answers are in `referee/`.
- **Flaws were found and fixed** (`AMENDMENTS.md`). The pre-registered rule for counting loops counted orbits around one star
  as switching (A8). Some 4-period orbits were 2-period orbits counted twice (A9). The referee found branch jumps, sampling too
  coarse for the star-clearance test, and fragile near-circular cases (A10). Its second round found the dark-companion flux
  switched off the wrong star when Gaia's secondary is the heavier one, plus smaller counting and selection errors (A11).
  Its third round found loop counts drifting on unstable orbits and a starting-point rule we hadn't fully applied (A11b).
  In `v1.0.2` (A12), after Dr. Shane Ross shared his HD 18195 `(3,4)` cycler initial conditions, we independently confirmed that
  it is linearly stable and explained why our earlier coarse grid missed its narrow `~0.001` eccentricity-fold window; we also
  adopted standard `(m,n)` cycler loop-count notation. The frozen and amended counts are both in `REPORT.md`.
- **The loop counts depend on the rule.** Ours is per visit, inside each star's lobe. Ross and Roberts-Tsoukkas count section
  crossings. We publish both, and they often differ.
- **The model is simple.** Planar restricted three-body problem, seeds only from circular-problem orbits at 11 mass ratios,
  periods up to 4 binary periods, survival checked to 10,000 binary periods. DR4 masses depend on stellar models, DR4
  "Circular" solutions have no fitted eccentricity, some mass solutions assume a dark companion, and the flux uses a simple
  mass-luminosity relation.

## Files

- `FREEZE.md`: pre-registration (frozen before the control and the scan). `AMENDMENTS.md`: every change, with dates and reasons.
- `CONTROL.md`: HD 18195. `REPORT.md`: method, results, limitations. `PRIOR_ART.md`: what was searched and found.
- `out/catalog_binaries_x_orbits.parquet`: DR4 binaries x switching orbits. `out/exact_checks_A10.parquet`: recomputed rows.
- `out/picks_A10.csv`, `out/families.csv`, `out/fig_atlas_map.png`, `out/anim/*.gif`.
- `scripts/`: everything, in run order (see `REPORT.md`, Reproduce).
- `data/catalog_clean.parquet` (113 MB, the cleaned DR4 catalogue) is in the Zenodo record; `scripts/02_fetch_catalog.py` and
  `03_clean_catalog.py` rebuild it from the ESA archive.

## Credits

Idea, HD 18195 `(3,4)` cycler initial conditions, eccentricity-fold context, and `(m,n)` cycler notation note: Dr. Shane Ross
(Virginia Tech, `@RossDynamicsLab`). Data: ESA Gaia DR4. AI agents (Claude, Gemini) did the analysis; I directed it.

License: CC-BY-4.0.
