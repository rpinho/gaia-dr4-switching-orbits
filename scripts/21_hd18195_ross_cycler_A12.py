"""A12: Independent verification of Dr. Shane Ross's HD 18195 (3,4) cycler.

Verifies the HD 18195 (3,4) cycler initial conditions shared by Dr. Shane Ross
(Virginia Tech) in our own ERTBP integrator (scripts/ertbp.py) and in a full
planar three-body integration with an Earth-mass planet (eps = 1.96e-6), and
maps the narrow stability window in binary eccentricity next to the fold.
"""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import ertbp  # noqa: E402


def full_3body_check(x0, vy0, mu, e, f0=0.0, eps=1.96e-6, nloops=8, P_bin_days=101.363):
    """Independent full planar 3-body check with an Earth-mass planet (DOP853)."""
    def puls_to_inert(x, y, xp, yp, f):
        D = (1.0 - e * e) / (1.0 + e * np.cos(f))
        Dp = (1.0 - e * e) * e * np.sin(f) / (1.0 + e * np.cos(f)) ** 2
        fdot = (1.0 + e * np.cos(f)) ** 2 / (1.0 - e * e) ** 1.5
        cf, sf = np.cos(f), np.sin(f)
        R = np.array([[cf, -sf], [sf, cf]])
        Rp = np.array([[-sf, -cf], [cf, -sf]])
        pos = D * (R @ np.array([x, y]))
        vel = (Dp * (R @ np.array([x, y])) + D * (Rp @ np.array([x, y])) + D * (R @ np.array([xp, yp]))) * fdot
        return pos, vel

    masses = np.array([1.0 - mu, mu, eps])
    init = [
        puls_to_inert(-mu, 0.0, 0.0, 0.0, f0),
        puls_to_inert(1.0 - mu, 0.0, 0.0, 0.0, f0),
        puls_to_inert(x0, 0.0, 0.0, vy0, f0),
    ]
    r0 = np.array([p[0] for p in init])
    v0 = np.array([p[1] for p in init])
    r0 -= (masses[:, None] * r0).sum(axis=0) / masses.sum()
    v0 -= (masses[:, None] * v0).sum(axis=0) / masses.sum()

    def deriv(_t, z):
        r = z[:6].reshape(3, 2)
        acc = np.zeros((3, 2))
        for i in range(3):
            for j in range(3):
                if i != j:
                    d = r[j] - r[i]
                    acc[i] += masses[j] * d / (d[0] * d[0] + d[1] * d[1]) ** 1.5
        return np.concatenate([z[6:], acc.ravel()])

    t_end = nloops * 4.0 * np.pi
    t_eval = np.linspace(0.0, t_end, max(40000, nloops * 4000))
    sol = solve_ivp(
        deriv,
        (0.0, t_end),
        np.concatenate([r0.ravel(), v0.ravel()]),
        t_eval=t_eval,
        method="DOP853",
        rtol=1e-12,
        atol=1e-13,
    )
    Z = sol.y.T
    s1, s2, pl = Z[:, 0:2], Z[:, 2:4], Z[:, 4:6]
    dA = np.linalg.norm(pl - s1, axis=1)
    dB = np.linalg.norm(pl - s2, axis=1)
    return {
        "nloops": int(nloops),
        "binary_orbits": int(2 * nloops),
        "days": float(nloops * 2 * P_bin_days),
        "eps": float(eps),
        "success": bool(sol.success),
        "min_dist_A_a": float(dA.min()),
        "min_dist_B_a": float(dB.min()),
        "max_dist_bary_a": float(np.linalg.norm(pl, axis=1).max()),
    }


def verify_case(label, mu, e, x0_in, vy0_in, refine=False, nper_surv=10000):
    if refine:
        x0, vy0, ok = ertbp.newton(x0_in, vy0_in, mu, e, 0.0, 2, tol=1e-13)
    else:
        x0, vy0, ok = x0_in, vy0_in, True
    res = ertbp.analyse(x0, vy0, mu, e, 0.0, 2, tol=1e-13)
    vc = ertbp.visit_counts2(x0, vy0, mu, e, 0.0, 2)
    # Half-period crossing
    s_half, st_h, _ = ertbp.prop(ertbp.stm_init(x0, vy0, False), 0.0, 2.0 * np.pi, mu, e, 1e-13, False, 2_000_000)
    x_half, vy_half = float(s_half[0]), float(s_half[3])
    surv_f0 = ertbp.survive(x0, vy0, mu, e, 0.0, nper_surv, 1e-11)
    surv_fhalf = ertbp.survive(x_half, vy_half, mu, e, 2.0 * np.pi, nper_surv, 1e-11)
    # Exact winding in pulsating rotating frame around Star A (-mu, 0) and Star B (1-mu, 0)
    def er3bp_rhs(f, s):
        x, y, vx, vy = s
        r1 = np.hypot(x + mu, y)
        r2 = np.hypot(x - 1.0 + mu, y)
        ox = x - (1.0 - mu) * (x + mu) / r1**3 - mu * (x - 1.0 + mu) / r2**3
        oy = y - (1.0 - mu) * y / r1**3 - mu * y / r2**3
        g = 1.0 / (1.0 + e * np.cos(f))
        return [vx, vy, 2.0 * vy + g * ox, -2.0 * vx + g * oy]

    sol_w = solve_ivp(er3bp_rhs, (0.0, 4.0 * np.pi), [x0, 0.0, 0.0, vy0], method="DOP853", rtol=1e-12, atol=1e-13, dense_output=True)
    F = np.linspace(0.0, 4.0 * np.pi, 20000)
    X = sol_w.sol(F)
    wA = float((np.unwrap(np.arctan2(X[1], X[0] + mu))[-1] - np.unwrap(np.arctan2(X[1], X[0] + mu))[0]) / (2 * np.pi))
    wB = float((np.unwrap(np.arctan2(X[1], X[0] - 1.0 + mu))[-1] - np.unwrap(np.arctan2(X[1], X[0] - 1.0 + mu))[0]) / (2 * np.pi))
    out = {
        "label": label,
        "mu": float(mu),
        "e": float(e),
        "x0": float(x0),
        "vy0": float(vy0),
        "newton_ok": bool(ok),
        "closure": float(res["closure"]),
        "k1": None if np.isnan(res["k1"]) else float(res["k1"]),
        "k2": None if np.isnan(res["k2"]) else float(res["k2"]),
        "k_complex": bool(np.isnan(res["k1"])),
        "trz": float(res["trz"]),
        "lmax": float(res["lmax"]),
        "lin_stable_2d": bool((not np.isnan(res["k1"])) and abs(res["k1"]) < 2.0 and abs(res["k2"]) < 2.0),
        "lin_stable_3d": bool(res["lin_stable"]),
        "winding_A_rot": wA,
        "winding_B_rot": wB,
        "visit_counts_A8": vc,
        "surv_f0_10k": [float(v) for v in surv_f0],
        "surv_fhalf_10k": [float(v) for v in surv_fhalf],
        "half_crossing": {"x": x_half, "vy": vy_half},
    }
    return out


def scan_eccentricity_band(mu, e0, x0, vy0):
    """Continue in e upward and downward from (e0, x0, vy0) to measure the stable band width."""
    rows = []
    for direction in (-1, 1):
        xc, vyc = x0, vy0
        for step in range(0 if direction == 1 else 1, 60):
            ec = e0 + direction * step * 0.0001
            if ec < 0:
                break
            xn, vyn, ok = ertbp.newton(xc, vyc, mu, ec, 0.0, 2, tol=1e-12)
            if not ok:
                break
            res = ertbp.analyse(xn, vyn, mu, ec, 0.0, 2, tol=1e-12)
            if res is None or res["closure"] > 1e-8:
                break
            st2d = (not np.isnan(res["k1"])) and abs(res["k1"]) < 2.0 and abs(res["k2"]) < 2.0
            st3d = bool(res["lin_stable"])
            rows.append({
                "e": round(float(ec), 6),
                "x0": float(xn),
                "vy0": float(vyn),
                "k1": None if np.isnan(res["k1"]) else float(res["k1"]),
                "k2": None if np.isnan(res["k2"]) else float(res["k2"]),
                "trz": float(res["trz"]),
                "stable_2d": bool(st2d),
                "stable_3d": bool(st3d),
            })
            xc, vyc = xn, vyn
    rows.sort(key=lambda r: r["e"])
    stable_3d = [r["e"] for r in rows if r["stable_3d"]]
    stable_2d = [r["e"] for r in rows if r["stable_2d"]]
    return {
        "step_de": 0.0001,
        "n_continued": len(rows),
        "e_min_continued": rows[0]["e"] if rows else None,
        "e_max_continued": rows[-1]["e"] if rows else None,
        "stable_2d_e_range": [min(stable_2d), max(stable_2d)] if stable_2d else None,
        "stable_2d_width": round(max(stable_2d) - min(stable_2d), 6) if stable_2d else 0.0,
        "stable_3d_e_range": [min(stable_3d), max(stable_3d)] if stable_3d else None,
        "stable_3d_width": round(max(stable_3d) - min(stable_3d), 6) if stable_3d else 0.0,
        "samples": rows,
    }


def main():
    mu_exact = 0.175379
    e_exact = 0.08912617510407744
    x0_exact = -0.8716723892202598
    vy0_exact = 0.11057742936958961

    c_exact = verify_case("ross_exact", mu_exact, e_exact, x0_exact, vy0_exact, refine=False)
    c_dr4 = verify_case("dr4_nominal_refined", 0.1754, 0.0892, -0.87187, 0.11093, refine=True)
    band = scan_eccentricity_band(mu_exact, e_exact, x0_exact, vy0_exact)
    tb8 = full_3body_check(x0_exact, vy0_exact, mu_exact, e_exact, nloops=8)
    tb50 = full_3body_check(x0_exact, vy0_exact, mu_exact, e_exact, nloops=50)

    out = {
        "system": "HD 18195 = HIP 13564 = Gaia DR4 5079466201014220160",
        "credit": "Initial conditions shared by Dr. Shane Ross (Virginia Tech), Dec 2026.",
        "ross_exact": c_exact,
        "dr4_nominal_refined": c_dr4,
        "eccentricity_band": {k: v for k, v in band.items() if k != "samples"},
        "full_3body_earth_mass_8loops": tb8,
        "full_3body_earth_mass_50loops": tb50,
    }
    out_path = ROOT / "out" / "hd18195_ross_cycler_A12.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
