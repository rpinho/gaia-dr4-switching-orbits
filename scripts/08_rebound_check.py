"""FREEZE §4 validation: integrate an ERTBP periodic orbit with REBOUND (IAS15), real 3-body with a tiny planet mass."""
import sys, json, numpy as np, rebound
sys.path.insert(0, 'scripts')
from ertbp import newton

def to_inertial(xi, vxi, f, e):
    r = (1 - e**2) / (1 + e * np.cos(f)); rp = r * e * np.sin(f) / (1 + e * np.cos(f))
    fd = np.sqrt(1 - e**2) / r**2
    R = np.array([[np.cos(f), -np.sin(f)], [np.sin(f), np.cos(f)]]); J = np.array([[0, -1], [1, 0]])
    X = r * R @ xi
    V = fd * R @ (rp * xi + r * J @ xi + r * vxi)
    return X, V

def build(mu, e, x0, vy0, f0, mp=1e-12):
    sim = rebound.Simulation(); sim.G = 1.0; sim.integrator = 'ias15'
    for xi, m in (((-mu, 0.0), 1 - mu), ((1 - mu, 0.0), mu)):
        X, V = to_inertial(np.array(xi), np.zeros(2), f0, e)
        sim.add(m=m, x=X[0], y=X[1], vx=V[0], vy=V[1])
    X, V = to_inertial(np.array([x0, 0.0]), np.array([0.0, vy0]), f0, e)
    sim.add(m=mp, x=X[0], y=X[1], vx=V[0], vy=V[1])
    sim.move_to_com()
    return sim

def run(mu, e, x0, vy0, f0, N, nper=1000):
    x0, vy0, ok = newton(x0, vy0, mu, e, f0, N)
    sim = build(mu, e, x0, vy0, f0)
    p0 = np.array(sim.particles[2].xyz)
    # one orbit period: binary period is 2*pi in these units
    sim.integrate(2 * np.pi * N)
    closure = float(np.linalg.norm(np.array(sim.particles[2].xyz) - p0))
    sim = build(mu, e, x0, vy0, f0); sim.init_megno()
    status, t_end = 'survived', nper
    for k in range(1, nper + 1):
        sim.integrate(2 * np.pi * k)
        A, B, P = sim.particles[0], sim.particles[1], sim.particles[2]
        dA = np.linalg.norm(np.subtract(P.xyz, A.xyz)); dB = np.linalg.norm(np.subtract(P.xyz, B.xyz))
        sep = np.linalg.norm(np.subtract(A.xyz, B.xyz))
        if min(dA, dB) < 1e-3 * sep or min(dA, dB) > 5 * sep:
            status, t_end = 'died', k; break
    return dict(mu=mu, e=e, N=N, f0=f0, x0=x0, vy0=vy0, closure_after_1_period=closure, status=status,
                t_end_Pbin=t_end, megno=float(sim.megno()))

if __name__ == '__main__':
    mu = 0.26765004 / (1.25847 + 0.26765004); e = 0.089177072982457
    res = [run(mu, e, -1.003546, 2.118713, 0.0, 1), run(mu, e, -1.848516, 2.560255, 0.0, 2),
           run(mu, e, -1.121621, 1.809441, np.pi, 2), run(mu, e, -1.380410, 2.117233, 0.0, 2, nper=200)]
    for r in res: print(r)
    json.dump(res, open('out/rebound_check_hd18195.json', 'w'), indent=1)
