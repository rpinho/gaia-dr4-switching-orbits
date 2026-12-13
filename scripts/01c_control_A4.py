"""Control input for A8 (out/control_hd18195_A4.csv): minimal-period orbits from the fine control search, re-analysed with the
A4 lobe tracker, deduplicated by the A2 signature (N, minr1 5 dp, minr2 5 dp, trz 4 dp)."""
import sys; sys.path.insert(0, 'scripts')
import pandas as pd
from ertbp import analyse
from search import classify
f = pd.read_csv('out/control_hd18195_fine.csv')
f = f[f.minimal.astype(bool)]
rows = []
for r in f.itertuples():
    a = analyse(r.x0, r.vy0, r.mu, r.e, r.f0, int(r.N))
    if a is None: continue
    rows.append(classify(a))
c = pd.DataFrame(rows)
c['sig'] = c.N.astype(str) + '|' + c.minr1.round(5).astype(str) + '|' + c.minr2.round(5).astype(str) + '|' + c.trz.round(4).astype(str)
c = c.drop_duplicates('sig')
c.to_csv('out/control_hd18195_A4.csv', index=False)
print('minimal', len(f), 'unique', len(c))
