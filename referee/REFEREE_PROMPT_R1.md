You are a strict, independent, blind scientific referee for a celestial-mechanics / astrophysics journal (CeMDA, MNRAS,
AJ calibre). You have no prior context about how this bundle was made. Audit the package in your current working
directory (`./`) and give an evidence-backed verdict.

## Execution discipline
1. Work only inside `./`. Do not read or list anything outside `./`. Put every temporary script and download in
   `./_referee_audit/`.
2. Run every check yourself, in the foreground. Query live public services directly (ESA Gaia TAP `gaiadr4.nss_two_body_orbit`,
   `gaiadr4.nss_masses`, `gaiadr4.gaia_source`; arXiv; ADS; SIMBAD) and log the HTTP status of each query.
3. Build a venv in `./_referee_audit/` from `requirements.txt` if you need packages. Run Python with `nice -n 15`. Keep every
   integration bounded to a few minutes. The machine is shared: use at most 4 processes, and under 8 GB of RAM in total.
4. Read FREEZE.md first, then AMENDMENTS.md, CONTROL.md, REPORT.md, PRIOR_ART.md, the scripts, the CSV/parquet outputs and
   the figures and animations (inspect them visually).

## What you must test, with numbers
1. **Pre-registration.** Was FREEZE.md honoured? For each amendment (A1-A9, S1), was it justified and made before the
   relevant data were seen? Could any amendment have been chosen to produce the headline? Is the reporting-frame choice
   (inertial vs synodic), decided by the control, legitimate? A8 (per-visit loop counting) and A9 (minimal period) were
   made after flaws surfaced mid-run: judge whether they are corrections or result-shaping, and whether A8 matches the intent
   "loops n times around one star and m times around the other".
2. **The control (HD 18195).** Independently fetch the DR4 orbit and masses. Write your OWN integrator for the planar
   elliptic restricted three-body problem (do not import the authors' code). Reproduce at least one period-2 P_bin
   3:4 (inertial, per-visit) switching orbit at HD 18195 and its instability, and the STABLE 3:4 orbit at mu = 0.16, e = 0. Reproduce one STABLE orbit from the atlas: periodicity, Broucke
   indices, vertical trace, and survival.
3. **Method.** Check:
   - the pulsating-coordinate equations;
   - the variational and vertical equations;
   - the stability-index formula, including the trivial pair at e = 0;
   - the lobe and loop-counting definitions (A4, A8; S1 is superseded), on plotted orbits;
   - deduplication and minimal period (A2, A9);
   - continuation, e.g. families jumping branches;
   - the survival test, including the integrator tolerance and max step;
   - the REBOUND cross-check.
   Are STABLE / LONG-LIVED / UNSTABLE assigned as frozen?
4. **Catalog mapping.** Check the DR4 join, the solution-type matching, the cuts, the mass-ratio and separation
   conversion, and the nearest-node mapping and ROBUST flag. Check the A6/A7 exact recomputation on a few rows and the stated node-to-exact agreement, and the
   habitable-zone flux and time weighting. Pay particular attention to the reliability of the DR4 solutions behind the
   top systems: significance, solution type, whether e is fixed at 0, and whether the masses are model-dependent
   (ORBITAL_M1 etc.).
5. **Top systems and showcases.** For each named top system and post-hoc showcase, recompute the orbit at the binary's exact (mu, e), and check the stated
   period, loop counts, class and HZ statement.
6. **Novelty and credit.** Search for prior work on periodic orbits that alternate between the two stars of a binary
   (including Ross & Roberts-Tsoukkas arXiv:2606.29189 on circular-problem cyclers; circular and elliptic RTBP families, e.g. Stromgren / Henon classes, Broucke, "figure-eight" / "transfer" / "switching"
   orbits), and for any prior catalog applying such orbits to real binaries or to Gaia DR4. Is the credit to Shane Ross
   (idea) and to the prior literature complete and accurate?
7. **Wording.** Flag every overclaim. These are hypothetical test-particle orbits; nothing may imply that a planet exists.

## Output
Write `REFEREE_REPORT.md` in `./`. It must contain:
- a summary;
- each check above, with the numbers you obtained;
- a list of required fixes, each marked FATAL / MAJOR / MINOR;
- a final line that is exactly one of `VERDICT: ACCEPT`, `VERDICT: ACCEPT_WITH_EDITS`, `VERDICT: REVISE` or
  `VERDICT: REJECT`.

FATAL means a central claim is wrong, unsupported, or not novel as stated.
