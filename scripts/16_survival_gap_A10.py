"""A10: (1) A8 counts (v2) on every lobe-changing atlas node never survival-tested, plus UNSTABLE nodes whose censored median
could cross 10^3 under the A10 extension rule, plus all STABLE/LONG-LIVED nodes; (2) survival (A10 rule) for the A8 positives
among the first two sets; (3) fundamental period (divisor check) with counts and monodromy recomputed; (4) dedupe."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from ertbp import visit_counts2, survive, analyse, divisor_closure

LL = 1e3; SPAN = 1e4

def surv_a10(x0, vy0, mu, e, f0, lin):
    s = survive(x0, vy0, mu, e, f0, 1000, 1e-10)
    if lin or (s >= LL - 1e-6).sum() >= 2:
        s = survive(x0, vy0, mu, e, f0, 10000, 1e-10)
    return s

def cls_of(lin, s):
    return 'STABLE' if (lin and s.min() >= SPAN - 1e-6) else ('LONG-LIVED' if np.median(s) >= LL - 1e-6 else 'UNSTABLE')

def task(a):
    i, x0, vy0, mu, e, f0, N, need_surv, lin = a
    try:
        M = divisor_closure(x0, vy0, mu, e, f0, N)
        d = dict(N_fund=M)
        if M != N:
            r = analyse(x0, vy0, mu, e, f0, M)
            if r is None: return i, dict(d, a10_status='collision')
            lin = bool(r['lin_stable']); d.update(k1=r['k1'], k2=r['k2'], trz=r['trz'], lin_stable=lin)
        vc = visit_counts2(x0, vy0, mu, e, f0, M); d.update(vc)
        if vc['switch_A8'] and need_surv:
            s = surv_a10(x0, vy0, mu, e, f0, lin)
            d.update(s1=s[0], s2=s[1], s3=s[2], s4=s[3], surv_min=s.min(), surv_med=float(np.median(s)), cls=cls_of(lin, s))
        d['a10_status'] = 'ok'
        return i, d
    except Exception as ex:
        return i, dict(a10_status='error:' + str(ex)[:60])

if __name__ == '__main__':
    a = pd.read_parquet('out/atlas_all.parquet')
    ch = (a.nAB + a.nBA) > 0
    gap = a[ch & (a.cls == '')]; border = a[(a.cls == 'UNSTABLE') & (a.surv_med >= 500)]; sl = a[a.cls.isin(['STABLE', 'LONG-LIVED'])]
    tasks = [(i, r.x0, r.vy0, r.mu, r.e, r.f0, int(r.N), True, bool(r.lin_stable)) for i, r in pd.concat([gap, border]).iterrows()]
    tasks += [(i, r.x0, r.vy0, r.mu, r.e, r.f0, int(r.N), False, bool(r.lin_stable)) for i, r in sl.iterrows()]
    # do STABLE/LONG-LIVED and borderline first, then the gap
    tasks = tasks[len(gap):] + tasks[:len(gap)]
    print('gap', len(gap), 'border', len(border), 'S/LL', len(sl), flush=True)
    res = {}
    with Pool(int(os.environ.get('NPROC', 12))) as pool:
        for k, (i, d) in enumerate(pool.imap_unordered(task, tasks, chunksize=16)):
            res[i] = d
            if k % 5000 == 0:
                print(k, flush=True)
                pd.DataFrame.from_dict(res, orient='index').to_parquet('out/a10_partial.parquet')
    R = pd.DataFrame.from_dict(res, orient='index')
    base = a.loc[R.index, ['fid', 'f0', 'mu', 'e', 'N', 'x0', 'vy0', 'minr1', 'minr2', 'closure', 'fig8', 'cls', 'k1', 'k2', 'trz',
                           'lin_stable', 'surv_min', 'surv_med']]
    upd = R.drop(columns=[c for c in ['cls', 'k1', 'k2', 'trz', 'lin_stable', 'surv_min', 'surv_med'] if c not in R.columns], errors='ignore')
    out = base.copy()
    for c in R.columns:
        if c in out.columns:
            out[c] = R[c].where(R[c].notna(), out[c])
        else:
            out[c] = R[c]
    out['N_seed'] = out.N; out['N'] = out.N_fund.fillna(out.N).astype(int)
    out['origin'] = np.where(out.index.isin(gap.index), 'gap', np.where(out.index.isin(border.index), 'border', 'SL'))
    out.to_parquet('out/atlas_a10_all.parquet')
    sw = out[(out.a10_status == 'ok') & out.switch_A8.fillna(False).astype(bool) & out.cls.isin(['STABLE', 'LONG-LIVED'])].copy()
    # dedupe: same (mu, e, f0, N) and same min distances to 1e-4 -> one orbit (keep first: SL before gap)
    sw['key'] = sw.mu.round(3).astype(str) + '|' + sw.e.round(2).astype(str) + '|' + sw.f0.round(3).astype(str) + '|' + sw.N.astype(str) \
                + '|' + (sw.minr1 / 1e-4).round().astype(int).astype(str) + '|' + (sw.minr2 / 1e-4).round().astype(int).astype(str)
    sw['origin_rank'] = sw.origin.map({'SL': 0, 'border': 1, 'gap': 2})
    sw = sw.sort_values('origin_rank').drop_duplicates('key')
    sw.to_parquet('out/atlas_SL_A10.parquet')
    print(pd.crosstab([sw.N, sw.cls], sw.origin))
