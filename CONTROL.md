# Control: HD 18195 (Gaia DR3/DR4 5079466201014220160), run 2026-12-12

DR4 AstroSpectroSB1: P = 101.363 d, e = 0.0892, M1 = 1.258, M2 = 0.268 Msun -> mu = 0.1754.
Ross's 203 d = 2 P_bin (202.73 d).

Search: exact (mu, e), N = 1, 2, f0 = 0 and pi, grid 900 x 700 over x0 in [-2, 2.2] and vy0 in [-4.5, 4.5].
Code: scripts/01b_control_fine.py. Output: out/control_hd18195_fine.csv.


## Result under A8 (per-visit circuits; this is the current reading)

Recount of the same 431 records with scripts/13_reclassify_A8.py (out/control_hd18195_A8.csv): 38 records switch under A8
(>= 1 whole rotating-frame circuit around each star within a visit).
- Period-2 P_bin orbits with {3, 4} per-visit counts: 2 in the rotating frame (4:3 rot, x0 = -0.6550 and -0.6515, f0 = pi)
  and 3 in the inertial frame (3:4, x0 = -0.9059 f0 = 0; -0.6926 and -0.7040, f0 = pi). Both frames give {3, 4}, so per FREEZE §3
  the control PASSES (existence), n:m is reported in the inertial frame, and the CASE test uses rotating-frame circuits (A8).
- All 38 A8-switching records at HD 18195 are linearly unstable (largest |k| from 9.3 to 2.9e6, one with complex indices; several have one index
  near -3e3). So a 203-day 3:4 pattern exists here, but none of the ones we found is linearly stable in this model.
- Survival (scripts/13c_control_survival_A8.py, out/control_hd18195_A8_survival.csv): all 152 perturbed copies (4 per record,
  offsets 1e-6) are lost before 1,000 binary periods, between 1.2 and 188 periods, median 6.6. The round-2 referee, with a
  different perturbation scheme, saw 1.23-245.7.
- The records are not all distinct curves: the round-2 referee matched 34 pairs related by phase, leaving at most 397 distinct
  control curves and 37 switching ones.
- Nearby atlas nodes (mu 0.172-0.178, e 0.08-0.10, N = 2-4): no STABLE switching node was retained there. Of the 721 stored
  rows in that box, 438 carry old UNSTABLE labels and 283 were never classified (round-2 referee count).
- The existence check finds 3:4 orbits with the same 203-day period. It does not identify Ross's particular starting point.
- Context from the atlas: a STABLE inertial 3:4 period-2 orbit (rotating 2:3, Ross counts 3:4) exists at mu = 0.160, e = 0 (family
  mu0.300_N2_9). The round-1 referee found a stable inertial 3:4 at mu = 0.20, e = 0.10. So among the roots we found,
  HD 18195's own 3:4 orbits are unstable while stable 3:4 orbits exist elsewhere in (mu, e); this does not show that
  eccentricity alone breaks it, and Ross's exact trajectory is not specified by his post.
- Reproduce: scripts/00_hd18195.py, 01b_control_fine.py (838 orbits), 01c_control_A4.py (606 minimal-period, 431 distinct),
  13_reclassify_A8.py (A8 counts, out/control_hd18195_A8.csv).

The A4 reading below (four inertial loops around A and three around B, for five orbits) used the flawed summed count and is
superseded.

## Superseded A4 reading: PASS (existence) in the INERTIAL frame

Historical (superseded) A4 reading. Reclassification is in out/control_hd18195_A4.csv: 431 unique minimal-period orbits, of which 62 are switching.

**Ross-like orbits.**
- Five distinct period-2 P_bin switching orbits make 4 inertial loops around A and 3 around B. Ross's wording is "3 around
  one, 4 around the other".
- (x0, vy0, f0): (-0.9465, 0.5944, 0), (-0.8628, 0.1215, 0), (-0.8305, -0.1380, 0), (-0.6246, -0.7717, pi),
  (0.4374, 0.5319, pi).
- In the synodic frame these orbits count 3:2. No synodic {3,4} orbit exists. So, per FREEZE §3, the reporting frame is
  INERTIAL. Synodic counts are kept as columns.

**Stability.** All five are strongly unstable.
- The largest Broucke index |k| ranges from 2.1e4 to 2.9e6. One has k = -6.9e5.
- Perturbed copies die after 2-58 P_bin (out of 1000).

**No stable switching orbit at N <= 2.** No switching orbit at HD 18195 is linearly stable for N <= 2. N = 3, 4 are
covered by the atlas.

## Superseded reading (pre-A4, kept for the record)

Under the frozen half-plane lobes, the control first read "synodic 4:3", with "stable 1:1, 2:2, 3:1 figure-eight".
Animating the 2:2 orbit showed that it is a circumbinary loop that never approaches either star. Those "stable switching"
orbits were circumbinary or near-circumbinary orbits that the half-plane rule mislabelled. A4 fixes this.

## Integrator validation (independent of the lobe definition)

**ERTBP survival test** (4 copies, 1e-6 perturbation, 1e4 P_bin; out/control_survival.txt):
- The three regular orbits listed above survive 1e4 P_bin.
- The x0 = -1.3804 orbit (pre-A4 "4:3", now 1:2) dies after 9-14 P_bin.

**REBOUND** (IAS15, real three-body problem, planet mass 1e-12; scripts/08_rebound_check.py,
out/rebound_check_hd18195.json):
- Closure after one period is 1e-10.
- The regular orbits give MEGNO 2.00-2.01 over 1000 P_bin.
- The unstable orbit dies at 21 P_bin, with MEGNO 32.9.
- The ERTBP propagator and the REBOUND integrator therefore agree.
