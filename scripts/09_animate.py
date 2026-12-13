"""Animations for Astra: rotating-frame loops | inertial view (| sky view if i, Omega, omega given). GIF via Pillow."""
import sys, json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
sys.path.insert(0, 'scripts')
from ertbp import prop, newton

def trajectory(mu, e, x0, vy0, f0, N, nper_show=2, nfr=360):
    T = 2 * np.pi * N * nper_show
    fs = f0 + np.linspace(0, T, nfr * nper_show)
    s = np.array([x0, 0, 0, vy0]); xy = [s[:2].copy()]
    for k in range(1, len(fs)):
        s, st, _ = prop(s, fs[k-1], fs[k], mu, e, 1e-11, False, 2_000_000); xy.append(s[:2].copy())
    xy = np.array(xy)
    r = (1 - e**2) / (1 + e * np.cos(fs))
    c, sn = np.cos(fs), np.sin(fs)
    def inert(px, py): return r * (c * px - sn * py), r * (sn * px + c * py)
    P = np.array(inert(xy[:, 0], xy[:, 1])).T
    A = np.array(inert(-mu * np.ones_like(fs), 0 * fs)).T
    B = np.array(inert((1 - mu) * np.ones_like(fs), 0 * fs)).T
    return fs, xy, P, A, B

def sky(xyz, inc, Om, om_peri):
    """Rotate orbital-plane coords (periastron along +x) to sky (East, North), standard Thiele-Innes convention."""
    i, O, w = np.radians([inc, Om, om_peri])
    x, y = xyz[:, 0], xyz[:, 1]
    xr = x * np.cos(w) - y * np.sin(w); yr = x * np.sin(w) + y * np.cos(w)
    north = xr * np.cos(O) - yr * np.cos(i) * np.sin(O)
    east = xr * np.sin(O) + yr * np.cos(i) * np.cos(O)
    return np.c_[east, north]

def animate(out, title, mu, e, x0, vy0, f0, N, a_au, Pbin_d, skyang=None, hz=None, fps=30):
    x0, vy0, ok = newton(x0, vy0, mu, e, f0, N)
    fs, xy, P, A, B = trajectory(mu, e, x0, vy0, f0, N, nper_show=1, nfr=360 * N)
    P, A, B = P * a_au, A * a_au, B * a_au
    npan = 3 if skyang else 2
    fig, ax = plt.subplots(1, npan, figsize=(5 * npan, 5.4), facecolor='black')
    for a_ in ax: a_.set_facecolor('black'); a_.set_aspect('equal'); a_.tick_params(colors='0.6'); [s.set_color('0.4') for s in a_.spines.values()]
    ax[0].set_title('rotating frame (stars fixed)', color='w', fontsize=10)
    ax[1].set_title('seen from above (inertial)', color='w', fontsize=10)
    ax[0].plot(xy[:, 0], xy[:, 1], color='0.35', lw=0.6)
    ax[0].plot([-mu], [0], 'o', color='#ffd166', ms=11); ax[0].plot([1 - mu], [0], 'o', color='#ef476f', ms=7)
    lim = 1.15 * max(np.abs(P).max(), 1e-9)
    ax[1].set_xlim(-lim, lim); ax[1].set_ylim(-lim, lim); ax[1].set_xlabel('au', color='0.6')
    if hz is not None:
        for (r_in, r_out) in [hz]:
            ax[1].add_patch(plt.Circle((0, 0), r_out, color='g', alpha=0.08)); ax[1].add_patch(plt.Circle((0, 0), r_in, color='k'))
    pr, = ax[0].plot([], [], 'o', color='#06d6a0', ms=4)
    trail, = ax[1].plot([], [], color='#06d6a0', lw=0.8)
    pa, = ax[1].plot([], [], 'o', color='#ffd166', ms=11); pb, = ax[1].plot([], [], 'o', color='#ef476f', ms=7); pp, = ax[1].plot([], [], 'o', color='#06d6a0', ms=4)
    if skyang:
        dist_pc = skyang['dist_pc']
        S = lambda Z: sky(Z, skyang['inc'], skyang['Om'], skyang['om']) / dist_pc * 1000  # mas
        sP, sA, sB = S(P), S(A), S(B)
        l2 = 1.15 * np.abs(sP).max()
        ax[2].set_xlim(l2, -l2); ax[2].set_ylim(-l2, l2); ax[2].set_title('on the sky, illustrative (mas, E left; DR4 i, Omega, omega)', color='w', fontsize=9)
        st, = ax[2].plot([], [], color='#06d6a0', lw=0.8)
        qa, = ax[2].plot([], [], 'o', color='#ffd166', ms=11); qb, = ax[2].plot([], [], 'o', color='#ef476f', ms=7); qp, = ax[2].plot([], [], 'o', color='#06d6a0', ms=4)
    txt = fig.suptitle('', color='w', fontsize=11)
    step = 2
    def upd(k):
        k = k * step
        pr.set_data([xy[k, 0]], [xy[k, 1]])
        j0 = 0; trail.set_data(P[j0:k+1, 0], P[j0:k+1, 1])
        pa.set_data([A[k, 0]], [A[k, 1]]); pb.set_data([B[k, 0]], [B[k, 1]]); pp.set_data([P[k, 0]], [P[k, 1]])
        days = (fs[k] - fs[0]) / (2 * np.pi) * Pbin_d   # approximate: f-time; labels only
        txt.set_text(f'{title}\nhypothetical test particle; frames are uniform in binary true anomaly, not time')
        if skyang:
            st.set_data(sP[j0:k+1, 0], sP[j0:k+1, 1]); qa.set_data([sA[k, 0]], [sA[k, 1]]); qb.set_data([sB[k, 0]], [sB[k, 1]]); qp.set_data([sP[k, 0]], [sP[k, 1]])
        return pr,
    anim = FuncAnimation(fig, upd, frames=len(fs) // step, interval=1000 / fps)
    anim.save(out, writer=PillowWriter(fps=fps), dpi=80)
    plt.close(fig)

if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1]))
    for c in cfg: animate(**c); print('wrote', c['out'], flush=True)
