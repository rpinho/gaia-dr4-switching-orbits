"""Atlas of symmetric periodic orbits over (mu, e): seeds at e=0, continuation in mu then in e (FREEZE §2)."""
import numpy as np
from ertbp import newton, analyse

MU_GRID = np.round(np.arange(0.010, 0.5001, 0.005), 3)
E_GRID = np.round(np.arange(0.0, 0.8001, 0.02), 2)


def continue_param(x0, vy0, p_from, p_to, solve, max_step, min_step=1e-4):
    """Natural-parameter continuation from p_from to p_to. solve(x0, vy0, p) -> (x, vy, ok).
    Uses linear extrapolation of (x0, vy0) from the last two points. Returns (x, vy, p_reached)."""
    p = p_from
    hist = [(p, x0, vy0)]
    step = max_step * np.sign(p_to - p_from)
    while abs(p_to - p) > 1e-12:
        if abs(step) > abs(p_to - p):
            step = p_to - p
        pn = p + step
        if len(hist) >= 2:
            (pa, xa, va), (pb, xb, vb) = hist[-2], hist[-1]
            w = (pn - pb) / (pb - pa)
            gx, gv = xb + w * (xb - xa), vb + w * (vb - va)
        else:
            gx, gv = hist[-1][1], hist[-1][2]
        x, vy, ok = solve(gx, gv, pn)
        if ok and abs(x - hist[-1][1]) < 0.05 + 5 * abs(step) and abs(vy - hist[-1][2]) < 0.1 + 20 * abs(step):
            p = pn
            hist.append((p, x, vy))
            step = np.sign(step) * min(abs(step) * 1.5, max_step)
        else:
            step /= 2
            if abs(step) < min_step:
                return hist[-1][1], hist[-1][2], p
    return hist[-1][1], hist[-1][2], p


def mu_family(x0, vy0, mu0, N, mus):
    """Continue an e=0 orbit found at mu0 to every node in mus (both directions). Returns {mu: (x0, vy0)}."""
    out = {}
    for direction in (+1, -1):
        targets = sorted([m for m in mus if (m - mu0) * direction >= -1e-12], key=lambda m: abs(m - mu0))
        x, v, mcur = x0, vy0, mu0
        for m in targets:
            solve = lambda gx, gv, p: newton(gx, gv, p, 0.0, 0.0, N, maxsteps=400_000)
            xn, vn, reached = continue_param(x, v, mcur, m, solve, max_step=0.005)
            if abs(reached - m) > 1e-9:
                break
            out[round(float(m), 3)] = (xn, vn)
            x, v, mcur = xn, vn, m
    return out


def e_family(x0, vy0, mu, N, f0, es):
    """Continue from e=0 to each e node. Returns {e: (x0, vy0)} up to where the family is lost."""
    out = {0.0: (x0, vy0)}
    x, v, ecur = x0, vy0, 0.0
    for en in es[1:]:
        solve = lambda gx, gv, p: newton(gx, gv, mu, p, f0, N, maxsteps=400_000)
        xn, vn, reached = continue_param(x, v, ecur, en, solve, max_step=0.01)
        if abs(reached - en) > 1e-9:
            break
        out[round(float(en), 2)] = (xn, vn)
        x, v, ecur = xn, vn, en
    return out
