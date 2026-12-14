# LAUNCH_FACTS: switching orbits across Gaia DR4 binaries (for Astra)

Status: RELEASED 2026-12-13, v1.0.1 the same day, v1.0.2 (A12) 2026-12-14. Repo https://github.com/rpinho/gaia-dr4-switching-orbits · DOI https://doi.org/10.5281/zenodo.25146482 (all versions; v1.0.2 = 10.5281/zenodo.25211103, v1.0.1 = 10.5281/zenodo.25147127). Blind AI referee: R1 REJECT, R2 REVISE, R3 REVISE with no fatal issue; R3 edits and A12 amendment applied and not re-audited. Every number below comes from REPORT.md, out/verified_*.csv, and out/hd18195_ross_cycler_A12.json.

## One sentence
Dr. Shane Ross (Virginia Tech) showed a hypothetical planet in HD 18195 on a linearly stable (3,4) cycler (3 loops around star A, 4 around star B, 2:1 binary period ratio); we confirmed its stability in both the ERTBP and full three-body problem and searched all Gaia DR4 binaries for similar stable switching orbits, finding them in 198 binaries.

## Facts you can quote
- **Idea & HD 18195 initial conditions:** Dr. Shane Ross (Virginia Tech, @RossDynamicsLab), X post on HD 18195 and shared `(3,4)` cycler initial conditions. Prior art: Ross and Roberts-Tsoukkas, Phys. Rev. E 114, L052201 (2026), stable prograde cyclers in the circular restricted problem.
- **Notation:** Cycler loop counts are written in parentheses `(m,n)` (e.g. `(3,4)`, `(4,5)`, `(5,5)`, `(10,10)`, `(11,12)`); `m:n` denotes an orbital period resonance (the HD 18195 `(3,4)` cycler has a `2:1` binary period ratio).
- **Model:** a massless test particle in the planar elliptic restricted three-body problem (plus full planar three-body verification with an Earth-mass planet for HD 18195). Hypothetical orbits only; no planet is claimed.
- **Orbit atlas:** 151 stable switching orbit nodes (linearly stable in and out of the plane, 4 perturbed copies survive 10,000 binary periods). Binary eccentricity up to 0.10 among the roots we found (139 at 0.02 or less). Most common patterns: `(5,5)` and `(4,5)`; most exotic `(10,10)` and `(11,12)`.
- **DR4 binaries:** 11,726 sit next to a stable or long-lived switching orbit in mass ratio and eccentricity. Recomputed at each binary's own values (498 tried): 224 orbits in 198 binaries stay stable and clear of both stars.
- **Headline group:** 142 binaries with Gaia-fitted eccentricity 0.02 or less within one standard error; 20 within 100 pc, nearest 34 pc. 131 stay stable from both symmetric starting points. 36 more are circular by assumption, listed apart.
- **Model habitable zone (0.36-1.11 Earth flux):** 110 of the 142 have an orbit that enters it; 10 spend at least half the period in it, at most 61% (Gaia DR4 156986384725473152, 125 pc, 1,354-day `(4,5)` orbit). None stays in it the whole time.
- **HD 18195 control (A12):** Dr. Ross's `(3,4)` cycler (`x0 = -0.8716723892202598, vy0' = 0.11057742936958961` at `mu = 0.175379, e = 0.08912617510407744`) **is linearly stable** (`closure = 8.19e-12`, `k1 = 1.8714, k2 = 0.6881, tr Z = -1.8025`), survives 10,000 binary periods from both symmetric crossings, and survives full 3-body Earth-mass integration (`eps = 1.96e-6`). Our earlier coarse grid converged to 38 nearby unstable roots because the stable band sits next to an eccentricity fold only `~0.0006–0.001` wide.
- **Picks (animations in out/anim/):**
  - closest: 6609340148918886144, 34 pc, `(4,5)`, 109 d
  - brightest: 3882523343207286144, G 6.4, 138 pc, 207 d
  - most loops: 65074286452776448, `(10,10)`, 17,810 d (low-significance Gaia orbit)
  - most time in model HZ: 156986384725473152, 61%
  - highest fitted eccentricity: 903119407739469696, e 0.108, `(3,4)`, 1,543 d

## Do not say
- "planet found", "habitable planet", "Earth-like". These are test-particle orbits in a simple model.
- "not habitable" as a conclusion. There is no climate calculation; say "none stays in the model habitable-zone flux interval the whole time".
- "Ross's HD 18195 example is unstable". It is confirmed linearly stable (A12); our earlier coarse grid missed its narrow `~0.001` eccentricity-fold window.
- "first ever". Cyclers and switching orbits have a long literature (see PRIOR_ART.md); the new part is mapping stable ones onto Gaia DR4 binaries, as far as we found.
- "peer-reviewed".

## Visual idea
The animations in out/anim/ (GIFs, frames uniform in true anomaly). Best pair: control_HD18195_3to4_UNSTABLE.gif next to atlas_stable_3to4_mu0.16_e0.gif, the same 3:4 pattern unstable and stable. For a hero shot, headline_group_most_time_in_model_HZ_156986384725473152.gif with the model HZ ring drawn.

## Credits to carry in any post
Shane Ross (@RossDynamicsLab) for the idea and the PRE Letter; ESA Gaia DR4.
