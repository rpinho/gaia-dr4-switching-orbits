"""Planar elliptic restricted three-body problem in pulsating rotating coordinates (independent variable f).
Star A (1-mu) at x=-mu, star B (mu) at x=1-mu. State: x,y,vx,vy [+ 16 planar STM] [+ z-variational 4].
Adaptive Dormand-Prince 8(7)-free: we use RK DOPRI5 with tight tolerances; validated against REBOUND in 05_rebound_check.py."""
import numpy as np
from numba import njit, prange

RCOLL = 1e-3
RESC = 5.0


@njit(cache=True)
def l1_x(mu):
    # circular-problem L1 between the stars (Newton on the collinear equation)
    x = 1 - mu - (mu / 3.0) ** (1.0 / 3.0)
    for _ in range(60):
        r1 = x + mu; r2 = x - 1 + mu
        f = x - (1 - mu) * r1 / abs(r1) ** 3 - mu * r2 / abs(r2) ** 3
        df = 1 + 2 * (1 - mu) / abs(r1) ** 3 + 2 * mu / abs(r2) ** 3
        x -= f / df
    return x


@njit(cache=True)
def rhs(f, s, mu, e, n):
    """n=4: planar; n=20: + STM; n=24: + STM + vertical (z, vz) 2x2 STM."""
    out = np.zeros(n)
    x, y, vx, vy = s[0], s[1], s[2], s[3]
    rho = 1.0 + e * np.cos(f)
    dx1 = x + mu; dx2 = x - 1 + mu
    r1s = dx1 * dx1 + y * y; r2s = dx2 * dx2 + y * y
    r1 = np.sqrt(r1s); r2 = np.sqrt(r2s)
    r13 = r1s * r1; r23 = r2s * r2
    m1 = 1 - mu
    ox = x - m1 * dx1 / r13 - mu * dx2 / r23
    oy = y - m1 * y / r13 - mu * y / r23
    out[0] = vx; out[1] = vy
    out[2] = 2 * vy + ox / rho
    out[3] = -2 * vx + oy / rho
    if n >= 20:
        r15 = r13 * r1s; r25 = r23 * r2s
        oxx = (1 - m1 / r13 - mu / r23 + 3 * m1 * dx1 * dx1 / r15 + 3 * mu * dx2 * dx2 / r25) / rho
        oyy = (1 - m1 / r13 - mu / r23 + 3 * m1 * y * y / r15 + 3 * mu * y * y / r25) / rho
        oxy = (3 * m1 * dx1 * y / r15 + 3 * mu * dx2 * y / r25) / rho
        # Phi' = A Phi, Phi stored row-major in s[4:20]
        for j in range(4):
            p0 = s[4 + 0 * 4 + j]; p1 = s[4 + 1 * 4 + j]; p2 = s[4 + 2 * 4 + j]; p3 = s[4 + 3 * 4 + j]
            out[4 + 0 * 4 + j] = p2
            out[4 + 1 * 4 + j] = p3
            out[4 + 2 * 4 + j] = oxx * p0 + oxy * p1 + 2 * p3
            out[4 + 3 * 4 + j] = oxy * p0 + oyy * p1 - 2 * p2
    if n >= 24:
        kz = -(e * np.cos(f) + m1 / r13 + mu / r23) / rho
        # [z, vz] for two columns: s[20],s[21] = col0 (z,vz); s[22],s[23] = col1
        out[20] = s[21]; out[21] = kz * s[20]
        out[22] = s[23]; out[23] = kz * s[22]
    return out


# Dormand-Prince 5(4) coefficients
c2, c3, c4, c5 = 1 / 5, 3 / 10, 4 / 5, 8 / 9
a21 = 1 / 5
a31, a32 = 3 / 40, 9 / 40
a41, a42, a43 = 44 / 45, -56 / 15, 32 / 9
a51, a52, a53, a54 = 19372 / 6561, -25360 / 2187, 64448 / 6561, -212 / 729
a61, a62, a63, a64, a65 = 9017 / 3168, -355 / 33, 46732 / 5247, 49 / 176, -5103 / 18656
b1, b3, b4, b5, b6 = 35 / 384, 500 / 1113, 125 / 192, -2187 / 6784, 11 / 84
e1, e3, e4, e5, e6, e7 = 71 / 57600, -71 / 16695, 71 / 1920, -17253 / 339200, 22 / 525, -1 / 40


@njit(cache=True)
def prop(s0, f0, f1, mu, e, tol, track, maxsteps, hmax=0.02):
    """Propagate from f0 to f1. Returns (state, status, info).
    status: 0 ok, 1 collision, 2 escape, 3 maxsteps.
    info (if track): [minr1, minr2, synodic winding A, synodic winding B, f-time in A, f-time in B,
                      lobe changes A->B, lobe changes B->A, f_end]"""
    n = s0.shape[0]
    s = s0.copy()
    f = f0
    h = 1e-3 if f1 > f0 else -1e-3
    xl1 = l1_x(mu)
    info = np.zeros(9)
    info[0] = 1e9; info[1] = 1e9
    th1 = np.arctan2(s[1], s[0] + mu); th2 = np.arctan2(s[1], s[0] - 1 + mu)
    rLA = xl1 + mu; rLB = 1 - mu - xl1
    r1_0 = np.sqrt((s[0] + mu) ** 2 + s[1] ** 2); r2_0 = np.sqrt((s[0] - 1 + mu) ** 2 + s[1] ** 2)
    lobe = 0 if (s[0] < xl1 and r1_0 < rLA) else (1 if (s[0] >= xl1 and r2_0 < rLB) else 2)
    last = lobe
    status = 0
    steps = 0
    while (f1 - f) * np.sign(h) > 1e-14:
        if abs(h) > abs(f1 - f):
            h = f1 - f
        k1 = rhs(f, s, mu, e, n)
        k2 = rhs(f + c2 * h, s + h * a21 * k1, mu, e, n)
        k3 = rhs(f + c3 * h, s + h * (a31 * k1 + a32 * k2), mu, e, n)
        k4 = rhs(f + c4 * h, s + h * (a41 * k1 + a42 * k2 + a43 * k3), mu, e, n)
        k5 = rhs(f + c5 * h, s + h * (a51 * k1 + a52 * k2 + a53 * k3 + a54 * k4), mu, e, n)
        k6 = rhs(f + h, s + h * (a61 * k1 + a62 * k2 + a63 * k3 + a64 * k4 + a65 * k5), mu, e, n)
        sn = s + h * (b1 * k1 + b3 * k3 + b4 * k4 + b5 * k5 + b6 * k6)
        k7 = rhs(f + h, sn, mu, e, n)
        err = 0.0
        for i in range(4):  # error control on the physical state only
            ei = h * (e1 * k1[i] + e3 * k3[i] + e4 * k4[i] + e5 * k5[i] + e6 * k6[i] + e7 * k7[i])
            sc = tol * (1.0 + max(abs(s[i]), abs(sn[i])))
            err = max(err, abs(ei) / sc)
        steps += 1
        if steps > maxsteps:
            status = 3
            break
        if err <= 1.0:
            f += h
            s = sn
            x = s[0]; y = s[1]
            r1 = np.sqrt((x + mu) ** 2 + y * y); r2 = np.sqrt((x - 1 + mu) ** 2 + y * y)
            if track:
                if r1 < info[0]: info[0] = r1
                if r2 < info[1]: info[1] = r2
                t1 = np.arctan2(y, x + mu); t2 = np.arctan2(y, x - 1 + mu)
                d1 = t1 - th1; d2 = t2 - th2
                d1 = (d1 + np.pi) % (2 * np.pi) - np.pi
                d2 = (d2 + np.pi) % (2 * np.pi) - np.pi
                nl = 0 if (x < xl1 and r1 < rLA) else (1 if (x >= xl1 and r2 < rLB) else 2)
                if lobe == 0:
                    info[2] += d1; info[4] += h
                elif lobe == 1:
                    info[3] += d2; info[5] += h
                if nl != lobe:
                    if nl != 2:
                        if last == 0 and nl == 1: info[6] += 1
                        if last == 1 and nl == 0: info[7] += 1
                        last = nl
                    lobe = nl
                th1 = t1; th2 = t2
            if r1 < RCOLL or r2 < RCOLL:
                status = 1
                break
            if r1 > RESC and r2 > RESC:
                status = 2
                break
        fac = 0.9 * (1.0 / max(err, 1e-12)) ** 0.2
        fac = min(5.0, max(0.2, fac))
        h = h * fac
        if abs(h) > hmax:
            h = hmax * np.sign(h)
    info[8] = f
    return s, status, info


@njit(cache=True, parallel=True)
def residual_grid(xs, vys, mu, e, f0, N, tol, maxsteps):
    """Residual (y, vx) at f0 + N*pi for symmetric ICs (x0, 0, 0, vy0)."""
    out = np.full((xs.shape[0], vys.shape[0], 2), np.nan)
    for i in prange(xs.shape[0]):
        for j in range(vys.shape[0]):
            s0 = np.array([xs[i], 0.0, 0.0, vys[j]])
            s, st, info = prop(s0, f0, f0 + N * np.pi, mu, e, tol, False, maxsteps)
            if st == 0:
                out[i, j, 0] = s[1]; out[i, j, 1] = s[2]
    return out


def stm_init(x0, vy0, vertical=True):
    n = 24 if vertical else 20
    s = np.zeros(n)
    s[0] = x0; s[3] = vy0
    s[4:20] = np.eye(4).ravel()
    if vertical:
        s[20] = 1.0; s[21] = 0.0; s[22] = 0.0; s[23] = 1.0
    return s


def newton(x0, vy0, mu, e, f0, N, tol=1e-12, maxit=12, maxsteps=2_000_000):
    """Correct (x0, vy0) so that y = vx = 0 at f0 + N*pi. Returns (x0, vy0, ok)."""
    for it in range(maxit):
        s, st, _ = prop(stm_init(x0, vy0, False), f0, f0 + N * np.pi, mu, e, tol, False, maxsteps)
        if st != 0:
            return x0, vy0, False
        F = np.array([s[1], s[2]])
        if np.max(np.abs(F)) < 1e-10:
            return x0, vy0, True
        Phi = s[4:20].reshape(4, 4)
        J = np.array([[Phi[1, 0], Phi[1, 3]], [Phi[2, 0], Phi[2, 3]]])
        try:
            d = np.linalg.solve(J, -F)
        except np.linalg.LinAlgError:
            return x0, vy0, False
        lim = 0.05
        sc = min(1.0, lim / max(np.max(np.abs(d)), 1e-300))
        x0 += sc * d[0]; vy0 += sc * d[1]
    return x0, vy0, False


def analyse(x0, vy0, mu, e, f0, N, tol=1e-12, maxsteps=4_000_000):
    """Full-period monodromy, vertical stability, loop counts."""
    s, st, info = prop(stm_init(x0, vy0, True), f0, f0 + 2 * N * np.pi, mu, e, tol, True, maxsteps)
    if st != 0:
        return None
    M = s[4:20].reshape(4, 4)
    lam = np.linalg.eigvals(M)
    lmax = float(np.max(np.abs(lam)))
    trz = float(s[20] + s[23])
    # Broucke stability indices: lambda^4 - a l^3 + b l^2 - a l + 1, k^2 - a k + (b - 2) = 0
    a_ = float(np.trace(M)); b_ = 0.5 * (a_ * a_ - float(np.trace(M @ M)))
    disc = a_ * a_ - 4 * (b_ - 2)
    if disc >= 0:
        k1 = 0.5 * (a_ + np.sqrt(disc)); k2 = 0.5 * (a_ - np.sqrt(disc))
        if e == 0.0:  # drop the trivial index (closest to 2) of the autonomous circular problem
            knt = k2 if abs(k1 - 2) < abs(k2 - 2) else k1
            planar_ok = abs(knt) < 2
        else:
            planar_ok = abs(k1) < 2 and abs(k2) < 2
    else:
        k1 = k2 = np.nan; planar_ok = False  # complex instability
    T = 2 * N * np.pi
    synA = info[2] / (2 * np.pi); synB = info[3] / (2 * np.pi)
    inA = (info[2] + info[4]) / (2 * np.pi); inB = (info[3] + info[5]) / (2 * np.pi)
    closure = float(np.max(np.abs(s[:4] - np.array([x0, 0.0, 0.0, vy0]))))
    return dict(x0=x0, vy0=vy0, mu=mu, e=e, f0=f0, N=N, lmax=lmax, trz=trz,
                lin_stable=bool(planar_ok and abs(trz) < 2), k1=k1, k2=k2,
                minr1=info[0], minr2=info[1], synA=synA, synB=synB, inA=inA, inB=inB,
                fA=info[4] / T, fB=info[5] / T, nAB=int(info[6]), nBA=int(info[7]), closure=closure)


@njit(cache=True)
def survive(x0, vy0, mu, e, f0, nper, tol, hmax=0.2):
    """Survival time (binary periods) of 4 perturbed copies."""
    out = np.zeros(4)
    d = 1e-6
    pert = ((d, 0.0), (-d, 0.0), (0.0, d), (0.0, -d))
    for k in range(4):
        s = np.array([x0 + pert[k][0], pert[k][1], 0.0, vy0])
        f = f0
        alive = True
        chunk = 2 * np.pi * 10
        while f < f0 + 2 * np.pi * nper - 1e-9:
            s, st, info = prop(s, f, f + chunk, mu, e, tol, False, 50_000_000, hmax)
            if st != 0:
                f = info[8]
                alive = False
                break
            f += chunk
        out[k] = (f - f0) / (2 * np.pi)
    return out


@njit(cache=True)
def prop_visits(x0, vy0, mu, e, f0, N, tol=1e-12, maxsteps=8_000_000):
    """A8 per-visit loop counts. Integrates 2 periods; counts visits that END in the second period (so every visit is
    complete). A visit = maximal stretch between entries into different lobes (A4 lobes); time outside both lobes does not
    end a visit but adds no winding. Per visit: rotating-frame (synodic) winding w about that visit's star while inside
    its lobe, and f-time dt inside it. Returns
    [status, circA_syn, circB_syn, circA_in, circB_in, maxA_syn, maxB_syn, visitsA, visitsB]
    where circ = sum over visits of floor(|w|/2pi) (rotating frame) or floor(|w + dt|/2pi) (inertial), max in turns."""
    T = 2.0 * np.pi * N
    s = np.array([x0, 0.0, 0.0, vy0])
    f = f0; f1 = f0 + 2.0 * T
    h = 1e-3
    xl1 = l1_x(mu); rLA = xl1 + mu; rLB = 1 - mu - xl1
    out = np.zeros(9)
    th1 = np.arctan2(s[1], s[0] + mu); th2 = np.arctan2(s[1], s[0] - 1 + mu)
    r1 = np.sqrt((s[0] + mu) ** 2); r2 = np.sqrt((s[0] - 1 + mu) ** 2)
    cur = 0 if (s[0] < xl1 and r1 < rLA) else (1 if (s[0] >= xl1 and r2 < rLB) else -1)
    complete = False
    wv = 0.0; dtv = 0.0
    steps = 0
    while f1 - f > 1e-14:
        if h > f1 - f:
            h = f1 - f
        k1 = rhs(f, s, mu, e, 4)
        k2 = rhs(f + c2 * h, s + h * a21 * k1, mu, e, 4)
        k3 = rhs(f + c3 * h, s + h * (a31 * k1 + a32 * k2), mu, e, 4)
        k4 = rhs(f + c4 * h, s + h * (a41 * k1 + a42 * k2 + a43 * k3), mu, e, 4)
        k5 = rhs(f + c5 * h, s + h * (a51 * k1 + a52 * k2 + a53 * k3 + a54 * k4), mu, e, 4)
        k6 = rhs(f + h, s + h * (a61 * k1 + a62 * k2 + a63 * k3 + a64 * k4 + a65 * k5), mu, e, 4)
        sn = s + h * (b1 * k1 + b3 * k3 + b4 * k4 + b5 * k5 + b6 * k6)
        k7 = rhs(f + h, sn, mu, e, 4)
        err = 0.0
        for i in range(4):
            ei = h * (e1 * k1[i] + e3 * k3[i] + e4 * k4[i] + e5 * k5[i] + e6 * k6[i] + e7 * k7[i])
            sc = tol * (1.0 + max(abs(s[i]), abs(sn[i])))
            err = max(err, abs(ei) / sc)
        steps += 1
        if steps > maxsteps:
            out[0] = 3
            return out
        if err <= 1.0:
            f += h
            s = sn
            x = s[0]; y = s[1]
            r1 = np.sqrt((x + mu) ** 2 + y * y); r2 = np.sqrt((x - 1 + mu) ** 2 + y * y)
            if r1 < RCOLL or r2 < RCOLL:
                out[0] = 1
                return out
            t1 = np.arctan2(y, x + mu); t2 = np.arctan2(y, x - 1 + mu)
            d1 = (t1 - th1 + np.pi) % (2 * np.pi) - np.pi
            d2 = (t2 - th2 + np.pi) % (2 * np.pi) - np.pi
            th1 = t1; th2 = t2
            nl = 0 if (x < xl1 and r1 < rLA) else (1 if (x >= xl1 and r2 < rLB) else -1)
            if nl >= 0 and nl != cur:
                # finalize the visit to `cur`
                if cur >= 0 and complete and f >= f0 + T:
                    cs = np.floor(abs(wv) / (2 * np.pi) + 1e-9)
                    ci = np.floor(abs(wv + dtv) / (2 * np.pi) + 1e-9)
                    out[1 + cur] += cs; out[3 + cur] += ci
                    out[5 + cur] = max(out[5 + cur], abs(wv) / (2 * np.pi)); out[7 + cur] += 1
                complete = cur >= 0
                cur = nl; wv = 0.0; dtv = 0.0
            if nl >= 0 and nl == cur:
                wv += d1 if cur == 0 else d2
                dtv += h
        fac = 0.9 * (1.0 / max(err, 1e-12)) ** 0.2
        fac = min(5.0, max(0.2, fac))
        h = h * fac
        if h > 0.02:
            h = 0.02
    return out


def visit_counts(x0, vy0, mu, e, f0, N):
    o = prop_visits(float(x0), float(vy0), float(mu), float(e), float(f0), int(N))
    return dict(v_status=int(o[0]), cA_syn=int(o[1]), cB_syn=int(o[2]), cA_in=int(o[3]), cB_in=int(o[4]),
                maxA_syn=float(o[5]), maxB_syn=float(o[6]), visitsA=int(o[7]), visitsB=int(o[8]),
                switch_A8=bool(o[0] == 0 and o[1] >= 1 and o[2] >= 1))


@njit(cache=True)
def prop_visits2(x0, vy0, mu, e, f0, N, tol=1e-12, maxsteps=12_000_000, hmax=0.005):
    """A10 per-visit counts. Integrates 3 periods, resetting to the exact start at each period boundary (R3); visits that END in the third period are counted (complete by construction).
    Returns [status, cA_syn, cB_syn, cA_in, cB_in, maxA, maxB, visitsA, visitsB, rossA, rossB, marg]
    ross = directed section crossings in the third period (y: + to - at x < -mu; y: - to + at x > 1-mu);
    marg = smallest distance (turns) of any counted per-visit |winding| (rotating or inertial) to an integer."""
    T = 2.0 * np.pi * N
    s = np.array([x0, 0.0, 0.0, vy0])
    f = f0; f1 = f0 + 3.0 * T
    h = 1e-3
    xl1 = l1_x(mu); rLA = xl1 + mu; rLB = 1 - mu - xl1
    out = np.zeros(12); out[11] = 1.0
    th1 = np.arctan2(s[1], s[0] + mu); th2 = np.arctan2(s[1], s[0] - 1 + mu)
    r1 = abs(s[0] + mu); r2 = abs(s[0] - 1 + mu)
    cur = 0 if (s[0] < xl1 and r1 < rLA) else (1 if (s[0] >= xl1 and r2 < rLB) else -1)
    complete = False
    wv = 0.0; dtv = 0.0
    yprev = s[1]
    steps = 0
    s0 = s.copy()
    nb = f0 + T                     # R3: next period boundary; the state is reset to the exact start there (cyclic orbit)
    while f1 - f > 1e-14:
        if h > f1 - f:
            h = f1 - f
        if nb < f1 and h > nb - f:
            h = nb - f
        k1 = rhs(f, s, mu, e, 4)
        k2 = rhs(f + c2 * h, s + h * a21 * k1, mu, e, 4)
        k3 = rhs(f + c3 * h, s + h * (a31 * k1 + a32 * k2), mu, e, 4)
        k4 = rhs(f + c4 * h, s + h * (a41 * k1 + a42 * k2 + a43 * k3), mu, e, 4)
        k5 = rhs(f + c5 * h, s + h * (a51 * k1 + a52 * k2 + a53 * k3 + a54 * k4), mu, e, 4)
        k6 = rhs(f + h, s + h * (a61 * k1 + a62 * k2 + a63 * k3 + a64 * k4 + a65 * k5), mu, e, 4)
        sn = s + h * (b1 * k1 + b3 * k3 + b4 * k4 + b5 * k5 + b6 * k6)
        k7 = rhs(f + h, sn, mu, e, 4)
        err = 0.0
        for i in range(4):
            ei = h * (e1 * k1[i] + e3 * k3[i] + e4 * k4[i] + e5 * k5[i] + e6 * k6[i] + e7 * k7[i])
            sc = tol * (1.0 + max(abs(s[i]), abs(sn[i])))
            err = max(err, abs(ei) / sc)
        steps += 1
        if steps > maxsteps:
            out[0] = 3
            return out
        if err <= 1.0:
            xo = s[0]
            f += h
            s = sn
            x = s[0]; y = s[1]
            r1 = np.sqrt((x + mu) ** 2 + y * y); r2 = np.sqrt((x - 1 + mu) ** 2 + y * y)
            if r1 < RCOLL or r2 < RCOLL:
                out[0] = 1
                return out
            if f > f0 + 2.0 * T - 1e-3:
                # R2: half-open window [2T - d, 3T - d), d = 1e-3 rad, on the interpolated crossing anomaly, so a symmetry
                # crossing at the window seam is counted once
                if yprev > 0.0 and y <= 0.0:
                    lam = yprev / (yprev - y); xc = xo + (x - xo) * lam; fc = f - h + h * lam
                    if xc < -mu and fc >= f0 + 2.0 * T - 1e-3 and fc < f0 + 3.0 * T - 1e-3: out[9] += 1
                if yprev < 0.0 and y >= 0.0:
                    lam = (-yprev) / (y - yprev); xc = xo + (x - xo) * lam; fc = f - h + h * lam
                    if xc > 1 - mu and fc >= f0 + 2.0 * T - 1e-3 and fc < f0 + 3.0 * T - 1e-3: out[10] += 1
            yprev = y
            t1 = np.arctan2(y, x + mu); t2 = np.arctan2(y, x - 1 + mu)
            d1 = (t1 - th1 + np.pi) % (2 * np.pi) - np.pi
            d2 = (t2 - th2 + np.pi) % (2 * np.pi) - np.pi
            th1 = t1; th2 = t2
            nl = 0 if (x < xl1 and r1 < rLA) else (1 if (x >= xl1 and r2 < rLB) else -1)
            if nl >= 0 and nl != cur:
                if cur >= 0 and complete and f >= f0 + 2.0 * T:
                    ws = abs(wv) / (2 * np.pi); wi = abs(wv + dtv) / (2 * np.pi)
                    out[1 + cur] += np.floor(ws + 1e-9); out[3 + cur] += np.floor(wi + 1e-9)
                    out[5 + cur] = max(out[5 + cur], ws); out[7 + cur] += 1
                    out[11] = min(out[11], abs(ws - np.round(ws)), abs(wi - np.round(wi)))
                complete = cur >= 0
                cur = nl; wv = 0.0; dtv = 0.0
            if nl >= 0 and nl == cur:
                wv += d1 if cur == 0 else d2
                dtv += h
            if f >= nb - 1e-12 and nb < f1:
                # cyclic reset: an unstable orbit drifts off the periodic curve within a few periods (R3); the closure
                # mismatch is at most one period's drift. yprev keeps the pre-reset sign so the seam crossing counts once.
                s = s0.copy(); f = nb; nb = nb + T
                th1 = np.arctan2(s[1], s[0] + mu); th2 = np.arctan2(s[1], s[0] - 1 + mu)
        fac = 0.9 * (1.0 / max(err, 1e-12)) ** 0.2
        fac = min(5.0, max(0.2, fac))
        h = h * fac
        if h > hmax:
            h = hmax
    return out


def visit_counts2(x0, vy0, mu, e, f0, N):
    o = prop_visits2(float(x0), float(vy0), float(mu), float(e), float(f0), int(N))
    return dict(v_status=int(o[0]), cA_syn=int(o[1]), cB_syn=int(o[2]), cA_in=int(o[3]), cB_in=int(o[4]),
                maxA_syn=float(o[5]), maxB_syn=float(o[6]), visitsA=int(o[7]), visitsB=int(o[8]),
                rossA=int(o[9]), rossB=int(o[10]), count_margin=float(o[11]),
                switch_A8=bool(o[0] == 0 and o[1] >= 1 and o[2] >= 1))


@njit(cache=True)
def dense_track(x0, vy0, mu, e, f0, N, tol=1e-12, hmax=1e-3, maxn=4_000_000):
    """A10: one period on accepted adaptive steps (max step hmax). Returns arrays f, rho1 = r1*D, rho2 = r2*D (D = (1-e^2)/(1+e cos f),
    i.e. distances in units of the binary semi-major axis), and the time weight w = D^2 * df, plus status."""
    T = 2.0 * np.pi * N
    fa = np.empty(maxn); p1 = np.empty(maxn); p2 = np.empty(maxn); w = np.empty(maxn)
    s = np.array([x0, 0.0, 0.0, vy0]); f = f0; f1 = f0 + T; h = 1e-4; n = 0
    D = (1 - e * e) / (1 + e * np.cos(f))
    fa[0] = f; p1[0] = abs(x0 + mu) * D; p2[0] = abs(x0 - 1 + mu) * D; w[0] = 0.0; n = 1
    status = 0
    while f1 - f > 1e-14:
        if h > f1 - f:
            h = f1 - f
        k1 = rhs(f, s, mu, e, 4)
        k2 = rhs(f + c2 * h, s + h * a21 * k1, mu, e, 4)
        k3 = rhs(f + c3 * h, s + h * (a31 * k1 + a32 * k2), mu, e, 4)
        k4 = rhs(f + c4 * h, s + h * (a41 * k1 + a42 * k2 + a43 * k3), mu, e, 4)
        k5 = rhs(f + c5 * h, s + h * (a51 * k1 + a52 * k2 + a53 * k3 + a54 * k4), mu, e, 4)
        k6 = rhs(f + h, s + h * (a61 * k1 + a62 * k2 + a63 * k3 + a64 * k4 + a65 * k5), mu, e, 4)
        sn = s + h * (b1 * k1 + b3 * k3 + b4 * k4 + b5 * k5 + b6 * k6)
        k7 = rhs(f + h, sn, mu, e, 4)
        err = 0.0
        for i in range(4):
            ei = h * (e1 * k1[i] + e3 * k3[i] + e4 * k4[i] + e5 * k5[i] + e6 * k6[i] + e7 * k7[i])
            sc = tol * (1.0 + max(abs(s[i]), abs(sn[i])))
            err = max(err, abs(ei) / sc)
        if err <= 1.0:
            f += h; s = sn
            x = s[0]; y = s[1]
            r1 = np.sqrt((x + mu) ** 2 + y * y); r2 = np.sqrt((x - 1 + mu) ** 2 + y * y)
            if r1 < RCOLL or r2 < RCOLL:
                status = 1
                break
            if n >= maxn:
                status = 3
                break
            D = (1 - e * e) / (1 + e * np.cos(f))
            fa[n] = f; p1[n] = r1 * D; p2[n] = r2 * D; w[n] = D * D * h; n += 1
        fac = 0.9 * (1.0 / max(err, 1e-12)) ** 0.2
        fac = min(5.0, max(0.2, fac))
        h = h * fac
        if h > hmax:
            h = hmax
    return fa[:n], p1[:n], p2[:n], w[:n], status


def refined_min(fa, p):
    """minimum of p(f) >= 0. R2: quadratic fitted to p^2 (smooth at a minimum) in coordinates centred on the sampled minimum,
    vertex accepted only inside the bracketing steps and never below 0."""
    best = float(p.min())
    q = p * p
    i = np.where((p[1:-1] <= p[:-2]) & (p[1:-1] <= p[2:]))[0] + 1
    for k in i:
        u0, u2 = fa[k - 1] - fa[k], fa[k + 1] - fa[k]
        if u0 >= 0 or u2 <= 0: continue
        s0, s2 = (q[k - 1] - q[k]) / u0, (q[k + 1] - q[k]) / u2
        a = (s0 - s2) / (u0 - u2); b = s0 - a * u0
        if a > 0:
            uv = -b / (2 * a)
            if u0 <= uv <= u2:
                best = min(best, float(np.sqrt(max(q[k] - b * b / (4 * a), 0.0))))
    return best


S_IN, S_OUT = 1.11, 0.36

def phys_scan(x0, vy0, mu, e, f0, N, a_au, R1_au, R2_au, L1, L2):
    """A10 physical quantities on the dense track: refined min distances (au), clearance in stellar radii, flux extrema and
    HZ time fraction for (L1, L2) and for a dark secondary (L1, 0)."""
    fa, p1, p2, w, st = dense_track(float(x0), float(vy0), float(mu), float(e), float(f0), int(N))
    if st != 0:
        return dict(ph_status=int(st))
    d1 = refined_min(fa, p1) * a_au; d2 = refined_min(fa, p2) * a_au
    S = L1 / (p1 * a_au) ** 2 + L2 / (p2 * a_au) ** 2
    SA = L1 / (p1 * a_au) ** 2          # light from star A only (star B dark)
    SB = L2 / (p2 * a_au) ** 2          # light from star B only (star A dark)
    Smax = max(L1 / d1 ** 2 + L2 / (p2[np.argmin(p1)] * a_au) ** 2, L2 / d2 ** 2 + L1 / (p1[np.argmin(p2)] * a_au) ** 2, S.max())
    W = w.sum()
    hz = lambda X: float(w[(X >= S_OUT) & (X <= S_IN)].sum() / W)
    return dict(ph_status=0, dmin_A_au=d1, dmin_B_au=d2, clear_A=d1 / R1_au, clear_B=d2 / R2_au,
                case_exact=bool(d1 > 2 * R1_au and d2 > 2 * R2_au),
                S_min=float(S.min()), S_max=float(Smax), hz_frac=hz(S),
                S_min_Aonly=float(SA.min()), S_max_Aonly=float(max(L1 / d1 ** 2, SA.max())), hz_frac_Aonly=hz(SA),
                S_min_Bonly=float(SB.min()), S_max_Bonly=float(max(L2 / d2 ** 2, SB.max())), hz_frac_Bonly=hz(SB),
                n_track=int(len(fa)))


def divisor_closure(x0, vy0, mu, e, f0, N):
    """smallest proper divisor M of N with closure < 1e-6 after M binary periods (returns N if none)."""
    for M in [d for d in (1, 2, 3) if d < N and N % d == 0]:
        s, st, _ = prop(np.array([x0, 0., 0., vy0]), f0, f0 + 2 * np.pi * M, mu, e, 1e-12, False, 8_000_000)
        if st == 0 and np.max(np.abs(s - np.array([x0, 0., 0., vy0]))) < 1e-6:
            return M
    return N
