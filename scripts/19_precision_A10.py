"""A10 convergence check: monodromy of every verified row recomputed at tolerance 1e-11 and 1e-14 (production 1e-13);
reports class changes and the largest index shifts."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from ertbp import analyse
import importlib.util
spec = importlib.util.spec_from_file_location('ex', 'scripts/17_exact_A10.py'); ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)
def t(a):
    i, x, v, mu, e, f0, N = a
    out = {}
    for tol in (1e-11, 1e-14):
        r = analyse(x, v, mu, e, f0, N, tol=tol)
        lin, marg = ex.kclass(r['k1'], r['k2'], r['trz'], e) if r else (False, False)
        out[tol] = (r['k1'], r['k2'], r['trz'], lin) if r else (np.nan, np.nan, np.nan, False)
    return i, out
if __name__ == '__main__':
    x = pd.read_parquet('out/exact_checks_A10.parquet'); v = x[x.verified]
    with Pool(12) as p:
        res = dict(p.map(t, [(i, r.ex_x0, r.ex_vy0, r.mu, r.e_used, r.f0, int(r.ex_N)) for i, r in v.iterrows()]))
    rows = []
    for i, r in v.iterrows():
        for tol, (k1, k2, trz, lin) in res[i].items():
            rows.append(dict(idx=i, source_id=r.source_id, tol=tol, dk=max(abs(k1 - r.ex_k1), abs(k2 - r.ex_k2)), dtrz=abs(trz - r.ex_trz), lin=lin))
    d = pd.DataFrame(rows); d.to_csv('out/precision_check_A10.csv', index=False)
    print(d.groupby('tol').agg(n=('lin', 'size'), still_lin=('lin', 'sum'), max_dk=('dk', 'max'), max_dtrz=('dtrz', 'max')))
