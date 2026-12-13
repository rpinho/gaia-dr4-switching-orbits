# FREEZE — two_suns_1212 (switching orbits in Gaia DR4 binaries)

Frozen 2026-12-12, before the control and before any catalog scan. Only the HD 18195 DR4 row (data/hd18195_*.csv)
and the nss_masses row counts by combination_method have been looked at. Any later change goes in AMENDMENTS.md
with a reason and a date; the frozen text below is never edited.

Idea credit: Shane Ross (@RossDynamicsLab), X post 2131756205827932374 (HD 18195, 3:4 orbit, 203 d).

## 1. Model
- Planar elliptic restricted three-body problem (ERTBP), pulsating rotating coordinates, independent variable =
  binary true anomaly f. Units: instantaneous separation = 1, M1+M2 = 1. Star A (M1, larger) at x = -mu,
  star B (M2) at x = 1-mu, mu = M2/(M1+M2) <= 0.5 (swap if M2 > M1).
- Vertical (out-of-plane) linear stability from the z variational equation along the planar orbit.
- e = 0 is the circular RTBP.

## 2. Orbits searched
- Symmetric periodic orbits: perpendicular crossing of the syzygy axis (y = 0, x' = 0) at f = f0 and at f = f0 + N*pi,
  period 2*pi*N in f (= N binary periods), N = 1..4. Two branches: f0 = 0 (start at periastron) and f0 = pi (apastron).
- Seeds: grid search at e = 0 for each mu on a grid mu = 0.010, 0.015, ..., 0.500 (99 values), followed by
  Newton correction, deduplication and natural-parameter continuation in e from 0 to 0.80 in steps <= 0.01
  (step halving to 1e-4; a family that cannot be continued is recorded as ending at that e).
- Limitation stated up front: ERTBP orbits not connected to a circular-problem orbit are not found.

## 3. Definition of a case
- Visits: a point belongs to A if x < x_L1(mu) (circular-problem L1), else to B. A visit is a maximal time interval in one lobe.
- Loops: winding angle of the particle about each star accumulated over that star's visits, divided by 2*pi and rounded,
  over one period. Computed in both the inertial frame and the synodic frame.
- Convention (decided by the control, before the scan): the frame in which HD 18195 yields a 3:4 orbit with period
  2 P_bin is the reporting frame. If both or neither do, the inertial frame is used and the control is reported as
  passed/failed accordingly. The other frame's counts are always reported too.
- CASE = a symmetric periodic orbit with n_A >= 1 and n_B >= 1 loops and at least one A->B lobe change per period
  ("switching orbit", n:m = n_A:n_B), that does not pass within 1e-3 (normalized) of either star, and, for a real
  binary, keeps periastron to each star > 2 R_i (R = M^0.8 Rsun for M<1, M^0.57 Rsun for M>=1).
- Tags (not cases): S_A, S_B (only one star encircled), P (circumbinary: encircles both as a pair, no lobe-wise switching),
  co-orbital (no star encircled). Switching cases are further tagged "same-sense" or "figure-eight" (opposite sense of
  synodic winding around A and B).

## 4. Stability criterion
- Linear: planar monodromy (4x4) eigenvalues all with |lambda| <= 1 + 1e-6, and vertical 2x2 monodromy |trace| < 2.
- Nonlinear survival: 4 copies of the orbit with the initial position perturbed by 1e-6 (normalized) in +-x, +-y,
  integrated for SPAN = 10^4 binary periods; a copy dies on collision (r_i < 1e-3) or escape (r > 5).
- Classes: STABLE = linearly stable AND all 4 copies survive SPAN. LONG-LIVED = not STABLE and median survival >= 10^3
  binary periods. UNSTABLE = otherwise.
- Validation of the integrator: one stable control orbit is re-integrated with REBOUND (IAS15) for 10^3 P_bin with
  real masses; MEGNO reported.

## 5. Catalog
- Input: gaiadr4.nss_masses rows with m1 and m2 not null, joined to gaiadr4.nss_two_body_orbit (solution type matching
  the combination method; else the highest-significance solution with an eccentricity), flags as published.
- Cuts: eccentricity not null and <= 0.80; mu >= 0.010; parallax_over_error >= 10; 0.08 <= M2.
- Each binary takes orbit families and classes from the nearest atlas node (mu, e); a row is ROBUST if the class is the
  same at the bracketing e nodes and the two nearest mu nodes.
- Physical scaling: a = (M P^2)^(1/3) au; L = M^4 (0.43-2 Msun), 0.23 M^2.3 (<0.43), 1.4 M^3.5 (>2) Lsun.
- Habitable zone: combined flux S = L1/d1^2 + L2/d2^2 (Lsun/au^2); in HZ if 0.36 <= S <= 1.11. Report the time
  fraction in HZ (time weight dt = r^2 df / sqrt(G M a (1-e^2))) and the S range, plus per-star d/HZ edges.

## 6. Control (must pass before the scan)
- HD 18195 (DR4 AstroSpectroSB1, mu = 0.2677/(1.2585+0.2677), e = 0.0892): a switching orbit with 3:4 loops and period
  2 P_bin = 202.7 d must be found at the exact (mu, e). Fail = reported as such; scan still runs, flagged.
- Atlas integrity: at mu = 0.0121 the circular-problem Lyapunov-type families near L1 should appear (sanity only).

## 7. Top systems
- Among STABLE ROBUST cases: closest (parallax), brightest (G), most exotic (largest n+m; then largest |n-m|),
  and longest-lived among LONG-LIVED. Each top case gets an exact (mu, e) recomputation and the REBOUND check.

## 8. Reporting
- Report the honest verdict, including if few or no STABLE switching orbits exist. Hypothetical test-particle orbits
  only: nothing here claims any planet exists.
