"""A8: per-visit loop counts for (1) the HD 18195 control orbits and (2) every STABLE / LONG-LIVED atlas node."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from ertbp import visit_counts

def task(a):
    i, x0, vy0, mu, e, f0, N = a
    try:
        return i, visit_counts(x0, vy0, mu, e, f0, N)
    except Exception as ex:
        return i, dict(v_status=-1)

def run(df, pool):
    tasks = [(i, r.x0, r.vy0, r.mu, r.e, r.f0, int(r.N)) for i, r in df.iterrows()]
    res = dict(pool.imap_unordered(task, tasks, chunksize=8))
    return df.join(pd.DataFrame.from_dict(res, orient='index'))

if __name__ == '__main__':
    with Pool(int(os.environ.get('NPROC', 12))) as pool:
        c = pd.read_csv('out/control_hd18195_A4.csv')
        c = run(c, pool); c.to_csv('out/control_hd18195_A8.csv', index=False)
        print('control orbits', len(c), 'A8 switching', int(c.switch_A8.sum()))
        print(c[c.switch_A8][['x0', 'vy0', 'f0', 'N', 'cA_syn', 'cB_syn', 'cA_in', 'cB_in', 'k1', 'k2', 'trz', 'lin_stable']].to_string())
        two = c[(c.N == 2)]
        print('period-2 orbits with {3,4} per-visit counts: syn',
              int(((two[['cA_syn', 'cB_syn']].apply(sorted, axis=1).astype(str)) == '[3, 4]').sum()),
              'in', int(((two[['cA_in', 'cB_in']].apply(sorted, axis=1).astype(str)) == '[3, 4]').sum()))
        import glob
        a = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('out/atlas_N[1-4].parquet'))], ignore_index=True)
        a.to_parquet('out/atlas_all.parquet')
        sl = a[a.cls.isin(['STABLE', 'LONG-LIVED'])]
        sl = run(sl, pool); sl.to_parquet('out/atlas_SL_A8.parquet')
        print(pd.crosstab([sl.N, sl.cls], sl.switch_A8))
