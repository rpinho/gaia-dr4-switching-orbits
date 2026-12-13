"""A9: does each A8-switching STABLE / LONG-LIVED N=4 node already close after 2 binary periods?"""
import sys; sys.path.insert(0, 'scripts')
import numpy as np, pandas as pd
from ertbp import prop

def closes2(x0, vy0, mu, e, f0):
    s, st, _ = prop(np.array([x0, 0., 0., vy0]), f0, f0 + 4 * np.pi, mu, e, 1e-12, False, 4_000_000)
    return st == 0 and np.max(np.abs(s - np.array([x0, 0, 0, vy0]))) < 1e-6

a = pd.read_parquet('out/atlas_SL_A8.parquet'); a = a[a.switch_A8 & (a.N == 4)].copy()
a['p2'] = [closes2(r.x0, r.vy0, r.mu, r.e, r.f0) for r in a.itertuples()]
print(pd.crosstab(a.cls, a.p2))
a[['fid', 'f0', 'mu', 'e', 'p2']].to_parquet('out/N4_period2_check.parquet')
