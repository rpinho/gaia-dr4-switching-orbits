"""R2: survival (4 copies, 1e-6 offsets, up to 1,000 binary periods) for every A8-switching HD 18195 control record."""
import sys; sys.path.insert(0, 'scripts')
import numpy as np, pandas as pd
from multiprocessing import Pool
from ertbp import survive
def t(a):
    i, x0, vy0, mu, e, f0 = a
    return i, survive(x0, vy0, mu, e, f0, 1000, 1e-10)
if __name__ == '__main__':
    c = pd.read_csv('out/control_hd18195_A8.csv'); c = c[c.switch_A8.astype(bool)]
    with Pool(8) as p:
        r = dict(p.map(t, [(i, r.x0, r.vy0, r.mu, r.e, r.f0) for i, r in c.iterrows()]))
    for k in range(4): c[f's{k+1}'] = [r[i][k] for i in c.index]
    c['surv_max'] = c[['s1', 's2', 's3', 's4']].max(axis=1); c['surv_med'] = c[['s1', 's2', 's3', 's4']].median(axis=1)
    c.to_csv('out/control_hd18195_A8_survival.csv', index=False)
    print('records', len(c), 'copies lost before 1000:', int((c[['s1','s2','s3','s4']] < 1000 - 1e-6).sum().sum()), 'of', 4 * len(c))
    print('range of copy lifetimes', c[['s1','s2','s3','s4']].min().min(), c[['s1','s2','s3','s4']].max().max(), 'median of medians', c.surv_med.median())
