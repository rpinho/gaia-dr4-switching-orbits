"""Plot evidence for A8: N=4 orbits that were STABLE and switching in the historical pre-A8 pipeline (not a literal FREEZE §3 run) but have no full
loop around one of the stars per visit. Rotating frame, one full period."""
import sys; sys.path.insert(0, 'scripts')
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from ertbp import prop
s = pd.read_parquet('out/atlas_SL_A8.parquet')
bad = s[(s.N == 4) & (s.cls == 'STABLE') & s.switch.astype(bool) & ((s.cA_syn < 1) | (s.cB_syn < 1))]
print('frozen-switching STABLE N=4 nodes with no loop around one star under A8:', len(bad))
pick = bad.sort_values('e', ascending=False).drop_duplicates('fid').head(4)
fig, ax = plt.subplots(1, 4, figsize=(16, 4.4))
for a, r in zip(ax, pick.itertuples()):
    n = 4000; fs = r.f0 + np.linspace(0, 2 * np.pi * r.N, n); st = np.array([r.x0, 0, 0, r.vy0]); xy = [st[:2]]
    for k in range(1, n):
        st, _, _ = prop(st, fs[k - 1], fs[k], r.mu, r.e, 1e-11, False, 2_000_000); xy.append(st[:2])
    xy = np.array(xy)
    a.plot(xy[:, 0], xy[:, 1], lw=0.7, color='tab:blue')
    a.plot([-r.mu], [0], 'o', color='orange', ms=9); a.plot([1 - r.mu], [0], 'o', color='crimson', ms=6)
    a.set_aspect('equal')
    a.set_title(f'mu={r.mu:.3f} e={r.e:.2f} N=4\nswitching in the historical pre-A8 pipeline; A8 loops per visit A:B = {int(r.cA_syn)}:{int(r.cB_syn)}', fontsize=9)
fig.suptitle('Historical pre-A8 pipeline: STABLE "switching" N=4 orbits that never loop around one star (rotating frame; orange = star A, red = star B)', fontsize=10)
fig.tight_layout(); fig.savefig('out/fig_A8_evidence.png', dpi=110)
