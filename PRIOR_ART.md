# Prior art and credit (revised after referee rounds 1 and 2, 2026-12-13)

Search limits: arXiv, the web, and the referee's own searches (arXiv, ADS as accessible, Crossref; see
referee/REFEREE_REPORT_R1.md §5). "We did not find" is not evidence that nothing exists. Items marked (R1) were found by the
round-1 referee; we have read their abstracts or landing pages, not every full text.

## The idea, and the closest work

- **Shane Ross (@RossDynamicsLab), X post 2131756205827932374.** A hypothetical planet in the Gaia DR4 binary HD 18195 that loops
  3 times around one star and 4 around the other, repeating every 203 days. This is the idea this lane follows.
- **Shane Ross, X post 2131356572555391388 (R1).** An earlier cycling orbit in an individual Gaia DR4 binary (HD 52633, a 3 and 1
  example). Applying cycling orbits to a real Gaia DR4 binary is therefore his, not ours.
- **Ross & Roberts-Tsoukkas, "Stable Ballistic Prograde Cyclers in the Three-Body Problem", Phys. Rev. E 114, L052201
  (30 Nov 2026), DOI 10.1103/6jy8-bls1, arXiv:2606.29189.**
  - Free-period, prograde cyclers in the planar circular restricted problem, built from L1 manifold transport.
  - Planar and vertical linear stability, and return maps.
  - Stable subfamilies across mass ratios.
  - The outlook names primary eccentricity as future work.
  - Their counting rule (their eq. 3) uses directed crossings of the exterior rays y = 0, x < -mu (y' < 0) and x > 1-mu
    (y' > 0). Our A8 rule is different, a clipped signed winding with per-visit floors, and the two can disagree: the stable
    mu = 0.16 orbit is 3:4 by their rays and 2:3 rotating under A8. We publish both counts (A10).
  - Our e = 0 stable switching orbits overlap their result; family-by-family identity has not been shown.
- **Ross & Roberts-Tsoukkas 2025, "Stable, low-energy prograde Earth-Moon cycler orbits", AAS/AIAA Astrodynamics Specialist
  Conference (R2; ref. 35 of arXiv:2606.29189v3).** The same authors' earlier Earth-Moon cycler work.
- **Braik & Ross, arXiv:2605.31543 (R1):** orbital networks in the three-body problem.

## Older periodic orbits that visit both primaries

- Arenstorf 1963 (AIAA J., DOI 10.2514/3.1516) (R1): periodic orbits approaching both masses.
- Strömgren classes in the Copenhagen problem. Hénon 1973 (A&A 28, 415) (R1) tests their vertical stability at equal mass.
- Broucke 2001 (Celest. Mech. 81): spatial symmetric families grown from vertical-critical orbits; few have long stable segments.
- Earth-Moon periodic transfers and cyclers (R1): Leiva & Briozzo 2006 (Acta Astronaut., DOI 10.1016/j.actaastro.2005.12.006),
  2008 (Celest. Mech. Dyn. Astron., DOI 10.1007/s10569-008-9134-9), and Casoliva et al. 2010 (DOI 10.2514/1.46856). These come
  before our search for alternating orbits. Casoliva, Mease, Mondelo, Villac, Barrabés & Ollé 2008, "Families of cycler
  trajectories in the Earth-Moon system", AIAA/AAS Astrodynamics Specialist Conference (R2), is the precursor of the 2010 paper. Their forcing, sense of motion and use of propulsion differ.

## Methods we used, previously published

- Circular-to-elliptic continuation of resonant periodic orbits: Antoniadou & Libert, arXiv:1805.00288. Kwok & Nacozy 1982, Celest. Mech., DOI 10.1007/BF01228948.
- Gao et al. 2026, elliptic-problem bifurcations of cislunar families (DRO, Lyapunov, halo), Nonlinear Dyn.,
  DOI 10.1007/s11071-026-12604-7 (R1).
- Periodic orbits of planets in binaries: Voyatzis, arXiv:1704.00495.
- Chaotic "bouncing" between the stars of a binary: Moeckel & Veras 2012, arXiv:1201.6582.
- P-type and S-type stability limits: Dvorak 1989; Holman & Wiegert 1999.

## What may be new here

What follows is subject to the search limits above. We did not find a systematic catalog of switching periodic orbits across
real binaries, or across Gaia DR4. Nor did we find a stable switching orbit continued into the elliptic problem and checked at
the elements of real DR4 binaries. Our contribution is a candidate set of resonant (integer-period) elliptic switching
solutions, mapped at nominal DR4 parameters. Switching here means turns around each star summed over visits in a period;
it is distinct from transfers between the primaries and from orbits that enclose the pair. It does not claim the first stable cycler, the first application to a real binary,
or a sharp eccentricity limit.
