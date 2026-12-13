"""A9: relabel N=4 nodes that are period-2 orbits traversed twice; drop duplicates of existing N=2 nodes."""
import pandas as pd, numpy as np
a = pd.read_parquet('out/atlas_SL_A8.parquet')
p2 = pd.read_parquet('out/N4_period2_check.parquet')
a = a.merge(p2[['fid', 'f0', 'mu', 'e', 'p2']], on=['fid', 'f0', 'mu', 'e'], how='left')
a['p2'] = a.p2.fillna(False).astype(bool)
a['N_orig'] = a.N
d = a.p2 & (a.N == 4)
for c in ['cA_syn', 'cB_syn', 'cA_in', 'cB_in']:
    a.loc[d, c] = a.loc[d, c] // 2
a.loc[d, 'N'] = 2
a['doubled_k'] = d
# duplicates of existing N=2 nodes
n2 = a[(a.N_orig == 2) & a.switch_A8]
dup = np.zeros(len(a), bool)
for i, r in a[d].iterrows():
    m = n2[(n2.mu == r.mu) & (n2.e == r.e) & (n2.f0 == r.f0) & ((n2.minr1 - r.minr1).abs() < 1e-4) & ((n2.minr2 - r.minr2).abs() < 1e-4)]
    dup[a.index.get_loc(i)] = len(m) > 0
a['dup_of_N2'] = dup
print('N4 doubled', int(d.sum()), 'of which duplicates of an N2 node', int(dup.sum()))
a = a[~a.dup_of_N2].copy()
a.to_parquet('out/atlas_SL_A9.parquet')
t = a[a.switch_A8]
print(pd.crosstab([t.N, t.cls], t.doubled_k))
