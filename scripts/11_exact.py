"""A6: exact (mu, e) recomputation for every binary x orbit whose nearest atlas node is STABLE (superset of FREEZE §7)."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from atlas import continue_param
from ertbp import newton, analyse, survive, visit_counts
from search import classify

def task(a):
    key, x0, vy0, mu_n, e_n, mu, e, f0, N = a
    try:
        x, v, m = continue_param(x0, vy0, mu_n, mu, lambda gx, gv, p: newton(gx, gv, p, e_n, f0, N, maxsteps=400_000), 0.002)
        if abs(m - mu) > 1e-9: return key, dict(exact_status='lost_in_mu')
        x, v, ee = continue_param(x, v, e_n, e, lambda gx, gv, p: newton(gx, gv, mu, p, f0, N, maxsteps=400_000), 0.005)
        if abs(ee - e) > 1e-9: return key, dict(exact_status='lost_in_e')
        r = analyse(x, v, mu, e, f0, N)
        if r is None: return key, dict(exact_status='collision')
        r = classify(r)
        vc = visit_counts(x, v, mu, e, f0, N)  # A8
        sw = bool(vc['switch_A8'])
        base = dict(exact_status='ok', ex_a8=True, ex_x0=x, ex_vy0=v, ex_switch=sw, ex_nA=vc['cA_in'], ex_nB=vc['cB_in'],
                    ex_nA_syn=vc['cA_syn'], ex_nB_syn=vc['cB_syn'], ex_k1=r['k1'], ex_k2=r['k2'], ex_trz=r['trz'],
                    ex_minr1=r['minr1'], ex_minr2=r['minr2'], ex_lin_stable=bool(r['lin_stable']))
        if not sw:
            return key, dict(base, ex_cls='NOT-SWITCHING', ex_surv_min=np.nan, ex_surv_med=np.nan)
        s = survive(x, v, mu, e, f0, 10000 if r['lin_stable'] else 1000, 1e-10)
        if not r['lin_stable'] and np.median(s) >= 1000 - 1e-6: s = survive(x, v, mu, e, f0, 10000, 1e-10)
        cls = 'STABLE' if (r['lin_stable'] and s.min() >= 1e4 - 1e-6) else ('LONG-LIVED' if np.median(s) >= 1e3 - 1e-6 else 'UNSTABLE')
        return key, dict(base, ex_cls=cls, ex_surv_min=s.min(), ex_surv_med=np.median(s))
    except Exception as ex:
        return key, dict(exact_status='error:' + str(ex)[:60])

if __name__ == '__main__':
    c = pd.read_parquet('out/catalog_binaries_x_orbits.parquet')
    at = pd.read_parquet('out/atlas_all.parquet')
    at = at[at.cls == 'STABLE'][['fid', 'f0', 'mu', 'e', 'x0', 'vy0']].rename(columns={'mu': 'node_mu', 'e': 'node_e'})
    sel = c[(c.cls == 'STABLE') & c.case].merge(at, on=['fid', 'f0', 'node_mu', 'node_e'], how='left')
    print('rows to check', len(sel), 'binaries', sel.source_id.nunique(), flush=True)
    K = ['source_id', 'fid', 'f0', 'node_mu', 'node_e', 'N']  # A9: N in key
    res = {}
    if os.path.exists('out/exact_checks.parquet'):
        old = pd.read_parquet('out/exact_checks.parquet')
        excols = [c for c in old.columns if c.startswith('ex_') or c == 'exact_status']
        if 'N' not in old.columns: old['N'] = -1
        m = sel[K].reset_index().merge(old[K + excols], on=K, how='inner')
        for _, r in m.iterrows():
            d = {c: r[c] for c in excols}
            if d.get('exact_status') == 'ok' and not (d.get('ex_a8') == True):  # pre-A8 cache: recount loops, keep stability
                row = sel.loc[r['index']]
                vc = visit_counts(d['ex_x0'], d['ex_vy0'], row.mu, row.e, row.f0, int(row.N))
                sw = bool(vc['switch_A8'])
                d.update(ex_a8=True, ex_switch=sw, ex_nA=vc['cA_in'], ex_nB=vc['cB_in'], ex_nA_syn=vc['cA_syn'], ex_nB_syn=vc['cB_syn'])
                if not sw: d['ex_cls'] = 'NOT-SWITCHING'
                d.pop('ex_nA_full', None); d.pop('ex_nB_full', None)
            res[r['index']] = d
        print('cached', len(res), flush=True)
    sel = sel.sort_values(['robust', 'dist_pc'], ascending=[False, True])  # robust rows, then nearest binaries first
    if os.environ.get('SCOPE', 'A6c') == 'A6c':  # A7: A6c scope
        rob = sel[sel.robust]
        samp = rob.loc[np.random.default_rng(12).choice(rob.index.values, size=min(500, len(rob)), replace=False)]
        sel['in_robust_sample'] = sel.index.isin(samp.index)
        sel = sel[(sel.dist_pc < 200) | sel.in_robust_sample]  # A7b: G<10 dropped
        sel = sel.sort_values(['in_robust_sample', 'dist_pc'], ascending=[False, True])
        print('A6c scope rows', len(sel), flush=True)
    tasks = [(i, r.x0, r.vy0, r.node_mu, r.node_e, r.mu, r.e, r.f0, int(r.N)) for i, r in sel.iterrows() if i not in res]
    print('to compute', len(tasks), flush=True)
    with Pool(int(os.environ.get('NPROC', 12))) as pool:
        for k, (i, d) in enumerate(pool.imap_unordered(task, tasks, chunksize=4)):
            res[i] = d
            if k % 500 == 0:
                print(k, flush=True)
                sel.join(pd.DataFrame.from_dict(res, orient='index')).dropna(subset=['exact_status']).to_parquet('out/exact_checks.parquet')
    ex = pd.DataFrame.from_dict(res, orient='index')
    out = sel.join(ex)
    out.to_parquet('out/exact_checks.parquet')
    print(out.exact_status.value_counts().head()); print(out.ex_cls.value_counts())
