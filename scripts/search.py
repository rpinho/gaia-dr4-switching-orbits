import numpy as np, time
from ertbp import residual_grid, newton, analyse, l1_x

def grid_axes(mu, nx=700, nv=500):
    xs = np.linspace(-1.6, 1.8, nx)
    xs = xs[(np.abs(xs + mu) > 0.01) & (np.abs(xs - 1 + mu) > 0.01)]
    vys = np.linspace(-3.5, 3.5, nv)
    return xs, vys

def candidates(R, smooth=0.5):
    y, vx = R[..., 0], R[..., 1]
    c = []
    for i in range(R.shape[0] - 1):
        for j in range(R.shape[1] - 1):
            yy = y[i:i+2, j:j+2]; vv = vx[i:i+2, j:j+2]
            if np.isnan(yy).any(): continue
            if yy.min() < 0 < yy.max() and vv.min() < 0 < vv.max():
                # smoothness filter: chaotic cells have wildly different corner residuals
                if (yy.max() - yy.min()) < smooth and (vv.max() - vv.min()) < smooth:
                    c.append((i, j))
    return c

def dedupe(orbs, tol=1e-6):
    out = []
    for o in orbs:
        dup = False
        for p in out:
            if p['N'] == o['N'] and p['f0'] == o['f0'] and abs(p['x0'] - o['x0']) < tol and abs(p['vy0'] - o['vy0']) < tol:
                dup = True; break
        if not dup: out.append(o)
    return out

def find_orbits(mu, e, N, f0, nx=700, nv=500, tol_grid=1e-9):
    xs, vys = grid_axes(mu, nx, nv)
    R = residual_grid(xs, vys, mu, e, f0, N, tol_grid, 200_000)
    orbs = []
    for i, j in candidates(R):
        x0, vy0, ok = newton(0.5 * (xs[i] + xs[i+1]), 0.5 * (vys[j] + vys[j+1]), mu, e, f0, N, maxsteps=300_000)
        if not ok: continue
        a = analyse(x0, vy0, mu, e, f0, N)
        if a is None or a['closure'] > 1e-6: continue
        orbs.append(a)
    return dedupe(orbs)

def minimal_period(o, mu, e):
    """True if N is the minimal multiple (orbit not periodic with N' < N dividing N)."""
    from ertbp import prop, stm_init
    for Np in range(1, o['N']):
        if o['N'] % Np: continue
        if o['f0'] != 0.0 and False: pass
        s, st, _ = prop(np.array([o['x0'], 0, 0, o['vy0']]), o['f0'], o['f0'] + 2 * Np * np.pi, mu, e, 1e-12, False, 4_000_000)
        if st == 0 and np.max(np.abs(s[:4] - np.array([o['x0'], 0, 0, o['vy0']]))) < 1e-6:
            return False
    return True

def classify(o):
    nA, nB = int(round(abs(o['inA']))), int(round(abs(o['inB'])))
    sA, sB = int(round(abs(o['synA']))), int(round(abs(o['synB'])))
    sw = (o['nAB'] + o['nBA']) > 0
    o.update(nA_in=nA, nB_in=nB, nA_syn=sA, nB_syn=sB, switch=sw)
    o['nA_full'] = int(np.floor(abs(o['inA']) + 1e-6)); o['nB_full'] = int(np.floor(abs(o['inB']) + 1e-6))
    o['fig8'] = bool(np.sign(o['synA']) != np.sign(o['synB']) and sA > 0 and sB > 0)
    return o

def _refine(args):
    x, v, mu, e, f0, N = args
    from ertbp import newton, analyse
    x0, vy0, ok = newton(x, v, mu, e, f0, N, maxsteps=300_000)
    if not ok: return None
    a = analyse(x0, vy0, mu, e, f0, N)
    if a is None or a['closure'] > 1e-6: return None
    return a

def find_orbits_par(mu, e, N, f0, nx, nv, smooth=0.5, pool=None, xr=(-1.6, 1.8), vr=(-3.5, 3.5)):
    xs = np.linspace(xr[0], xr[1], nx)
    xs = xs[(np.abs(xs + mu) > 0.01) & (np.abs(xs - 1 + mu) > 0.01)]
    vys = np.linspace(vr[0], vr[1], nv)
    R = residual_grid(xs, vys, mu, e, f0, N, 1e-9, 200_000)
    cand = candidates(R, smooth)
    args = [(0.5*(xs[i]+xs[i+1]), 0.5*(vys[j]+vys[j+1]), mu, e, f0, N) for i, j in cand]
    res = pool.map(_refine, args, chunksize=1) if pool else list(map(_refine, args))
    return dedupe([r for r in res if r is not None]), len(cand)
