# LAUNCH_FACTS: switching orbits across Gaia DR4 binaries (for Astra)

Status: RELEASED 2026-12-13, v1.0.1 the same day. Repo https://github.com/rpinho/gaia-dr4-switching-orbits · DOI https://doi.org/10.5281/zenodo.25146482 (all versions; v1.0.1 = 10.5281/zenodo.25147127). Blind AI referee: R1 REJECT, R2 REVISE, R3 REVISE with no fatal issue; R3 edits applied and not re-audited. Nothing posted on X. Every number below comes from REPORT.md and out/verified_*.csv.

## One sentence
Shane Ross showed a hypothetical planet that loops 3 times around one star of HD 18195 and 4 times around the other; we searched all Gaia DR4 binaries for stable orbits like that and found them in 198, though the HD 18195 ones we found are unstable.

## Facts you can quote
- **Idea:** Shane Ross (@RossDynamicsLab), X post on HD 18195. Prior art: Ross and Roberts-Tsoukkas, Phys. Rev. E 114, L052201 (2026), stable prograde cyclers in the circular restricted problem.
- **Model:** a massless test particle in the planar elliptic restricted three-body problem. Hypothetical orbits only; no planet is claimed.
- **Orbit atlas:** 151 stable switching orbit nodes (linearly stable in and out of the plane, 4 perturbed copies survive 10,000 binary periods). Binary eccentricity up to 0.10 among the roots we found (139 at 0.02 or less). Most common patterns: 5:5 and 4:5; most exotic 10:10 and 11:12.
- **DR4 binaries:** 11,726 sit next to a stable or long-lived switching orbit in mass ratio and eccentricity. Recomputed at each binary's own values (498 tried): 224 orbits in 198 binaries stay stable and clear of both stars.
- **Headline group:** 142 binaries with Gaia-fitted eccentricity 0.02 or less within one standard error; 20 within 100 pc, nearest 34 pc. 131 stay stable from both symmetric starting points. 36 more are circular by assumption, listed apart.
- **Model habitable zone (0.36-1.11 Earth flux):** 110 of the 142 have an orbit that enters it; 10 spend at least half the period in it, at most 61% (Gaia DR4 156986384725473152, 125 pc, 1,354-day 4:5 orbit). None stays in it the whole time.
- **HD 18195 control:** 3:4 orbits with the 203-day period exist there, and all 38 switching ones we found are unstable (all perturbed copies lost after 1.2-188 binary periods; pooled median 6.4). A stable 3:4 exists at mass ratio 0.16, circular binary. We did not reproduce Ross's exact starting point.
- **Picks (animations in out/anim/):**
  - closest: 6609340148918886144, 34 pc, 4:5, 109 d
  - brightest: 3882523343207286144, G 6.4, 138 pc, 207 d
  - most loops: 65074286452776448, 10:10, 17,810 d (low-significance Gaia orbit)
  - most time in model HZ: 156986384725473152, 61%
  - highest fitted eccentricity: 903119407739469696, e 0.108, 3:4, 1,543 d

## Do not say
- "planet found", "habitable planet", "Earth-like". These are test-particle orbits in a simple model.
- "not habitable" as a conclusion. There is no climate calculation; say "none stays in the model habitable-zone flux interval the whole time".
- "Ross was wrong". Say his HD 18195 3:4 orbits come out unstable in this model, and stable 3:4 orbits exist at other mass ratios.
- "first ever". Cyclers and switching orbits have a long literature (see PRIOR_ART.md); the new part is mapping stable ones onto Gaia DR4 binaries, as far as we found.
- "peer-reviewed".

## Visual idea
The animations in out/anim/ (GIFs, frames uniform in true anomaly). Best pair: control_HD18195_3to4_UNSTABLE.gif next to atlas_stable_3to4_mu0.16_e0.gif, the same 3:4 pattern unstable and stable. For a hero shot, headline_group_most_time_in_model_HZ_156986384725473152.gif with the model HZ ring drawn.

## Credits to carry in any post
Shane Ross (@RossDynamicsLab) for the idea and the PRE Letter; ESA Gaia DR4.
