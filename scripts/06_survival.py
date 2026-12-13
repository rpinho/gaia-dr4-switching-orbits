"""Stage D: dedupe atlas nodes (A2) and run nonlinear survival on switching nodes (FREEZE §4)."""
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from ertbp import survive
SPAN, LL = 10000, 1000

def task(args):
    i, x0, vy0, mu, e, f0, stable = args
    s = survive(x0, vy0, mu, e, f0, LL, 1e-10)
    if stable or np.median(s) >= LL - 1e-6:
        s = survive(x0, vy0, mu, e, f0, SPAN, 1e-10)
    return i, s

if __name__ == '__main__':
    tag = sys.argv[1] if len(sys.argv) > 1 else ''
    a = pd.read_parquet(f'out/atlas_raw{tag}.parquet')
    a['sw'] = a.switch & (a.nA_syn >= 1) & (a.nB_syn >= 1)
    a['sig'] = list(zip(a.N, a.minr1.round(5), a.minr2.round(5), a.trz.round(4)))
    a = a.sort_values(['fid', 'f0']).drop_duplicates(['mu', 'e', 'sig']).reset_index(drop=True)
    a.drop(columns='sig').to_parquet(f'out/atlas_dedup{tag}.parquet')
    sw = a[a.sw & (a.minr1 > 1e-3) & (a.minr2 > 1e-3)]
    print('nodes', len(a), 'switching', len(sw), 'lin stable switching', int(sw.lin_stable.sum()), flush=True)
    tasks = [(i, r.x0, r.vy0, r.mu, r.e, r.f0, bool(r.lin_stable)) for i, r in sw.iterrows()]
    surv = {}; t = time.time()
    with Pool(16) as pool:
        for k, (i, s) in enumerate(pool.imap_unordered(task, tasks, chunksize=8)):
            surv[i] = s
            if k % 2000 == 0: print(k, f'{time.time()-t:.0f}s', flush=True)
    a['surv_min'] = np.nan; a['surv_med'] = np.nan
    for i, s in surv.items():
        a.loc[i, 'surv_min'] = s.min(); a.loc[i, 'surv_med'] = np.median(s)
    cls = np.where(a.lin_stable & (a.surv_min >= SPAN - 1e-6), 'STABLE', np.where(a.surv_med >= LL - 1e-6, 'LONG-LIVED', 'UNSTABLE'))
    a['cls'] = np.where(a.surv_med.isna(), '', cls)
    a.drop(columns='sig').to_parquet(f'out/atlas{tag}.parquet')
    print(a[a.cls != ''].cls.value_counts())
