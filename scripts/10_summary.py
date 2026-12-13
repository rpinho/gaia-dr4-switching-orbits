"""Summaries: family table, (mu, e) stability map with DR4 binaries, top systems (FREEZE §7)."""
import sys, json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
at = pd.read_parquet('out/atlas_all.parquet')
print('lobe-changing nodes (all classes)', int((at.cls != '').sum()), at[at.cls != ''].cls.value_counts().to_dict())
# A8: true switching (>= 1 rotating-frame circuit around each star within a visit), STABLE / LONG-LIVED nodes
sw = pd.read_parquet('out/atlas_SL_A10.parquet')
sw = sw[sw.switch_A8.astype(bool)].copy()
sw['nm'] = sw.cA_in.astype(str) + ':' + sw.cB_in.astype(str)
sw['nm_rot'] = sw.cA_syn.astype(str) + ':' + sw.cB_syn.astype(str)
sw['nm_ross'] = sw.rossA.astype(int).astype(str) + ':' + sw.rossB.astype(int).astype(str)
fam = sw.groupby(['N', 'fid', 'f0']).agg(nm=('nm', lambda x: x.mode().iloc[0]), nm_rot=('nm_rot', lambda x: x.mode().iloc[0]), nm_ross=('nm_ross', lambda x: x.mode().iloc[0]), nodes=('cls', 'size'),
      stable=('cls', lambda c: int((c == 'STABLE').sum())), longlived=('cls', lambda c: int((c == 'LONG-LIVED').sum())),
      mu_lo=('mu', 'min'), mu_hi=('mu', 'max'), e_hi=('e', 'max'),
      e_hi_stable=('e', lambda x: float(x[sw.loc[x.index, 'cls'] == 'STABLE'].max()) if (sw.loc[x.index, 'cls'] == 'STABLE').any() else np.nan),
      fig8=('fig8', 'max')).reset_index()
fam.to_csv('out/families.csv', index=False)
print('families', len(fam), 'with STABLE nodes', int((fam.stable > 0).sum()), 'with LONG-LIVED', int((fam.longlived > 0).sum()))
print(sw.cls.value_counts())
print(sw[sw.cls == 'STABLE'].groupby('nm').size().sort_values(ascending=False).head(20))
cat = pd.read_parquet('data/catalog_clean.parquet')
fig, ax = plt.subplots(figsize=(8, 6))
hb = ax.hexbin(cat.mu, cat.eccentricity, gridsize=60, bins='log', cmap='Greys', mincnt=1)
fig.colorbar(hb, ax=ax, label='DR4 binaries per hexagon (log)')
for cls, c, m in [('LONG-LIVED', '#4ea8de', '.'), ('STABLE', '#e63946', 's')]:
    t = sw[sw.cls == cls]; ax.scatter(t.mu, t.e, s=8 if cls == 'STABLE' else 3, c=c, marker=m, label=f'{cls} switching nodes ({len(t)}; points overlap)', alpha=0.8)
ax.set_xlabel('mass ratio mu = M2/(M1+M2)'); ax.set_ylabel('binary eccentricity'); ax.legend(loc='upper right')
ax.set_title('Switching periodic orbits found (N <= 4, A10) vs Gaia DR4 binaries (grey)', fontsize=10)
plt.tight_layout(); plt.savefig('out/fig_atlas_map.png', dpi=130)
