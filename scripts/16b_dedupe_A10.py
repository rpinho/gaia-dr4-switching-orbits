"""R2 fix: deterministic selection of the A10 STABLE/LONG-LIVED switching nodes from out/atlas_a10_all.parquet.
Enforces closure <= 1e-6 and visit-propagation success, sorts by (origin, mu, e, f0, x0, vy0) with a stable sort before
keeping the first of each duplicate key (largest start clearance), keeps all aliases, and recounts the counts (half-open Ross window) at the fundamental N."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from ertbp import visit_counts2

def vc(a):
    i, x0, vy0, mu, e, f0, N = a
    return i, visit_counts2(x0, vy0, mu, e, f0, N)

if __name__ == '__main__':
    out = pd.read_parquet('out/atlas_a10_all.parquet')
    ok = (out.a10_status == 'ok') & (out.v_status.fillna(1) == 0) & (out.closure <= 1e-6)
    sw = out[ok & out.switch_A8.fillna(False).astype(bool) & out.cls.isin(['STABLE', 'LONG-LIVED'])].copy()
    print('excluded by closure/visit status:', int((~ok & out.switch_A8.fillna(False).astype(bool) & out.cls.isin(['STABLE', 'LONG-LIVED'])).sum()))
    sw['key'] = sw.mu.round(3).astype(str) + '|' + sw.e.round(2).astype(str) + '|' + sw.f0.round(3).astype(str) + '|' + sw.N.astype(str) \
                + '|' + (sw.minr1 / 1e-4).round().astype(int).astype(str) + '|' + (sw.minr2 / 1e-4).round().astype(int).astype(str)
    sw['origin_rank'] = sw.origin.map({'SL': 0, 'border': 1, 'gap': 2})
    # representative of each orbit: start on the symmetry-line crossing farthest from both stars (the perturbation test is best
    # conditioned there); a start deep in a lobe at high speed gives a different finite-time survival (R2 sensitivity)
    sw['start_clear'] = np.minimum((sw.x0 + sw.mu).abs(), (sw.x0 - 1 + sw.mu).abs())
    sw = sw.sort_values(['origin_rank', 'start_clear', 'mu', 'e', 'f0', 'x0', 'vy0'], ascending=[True, False, True, True, True, True, True], kind='mergesort')
    sw['aliases'] = sw.groupby('key').fid.transform(lambda s: ';'.join(s.astype(str)))
    sw = sw.drop_duplicates('key').copy()
    with Pool(int(os.environ.get('NPROC', 12))) as p:
        res = dict(p.map(vc, [(i, r.x0, r.vy0, r.mu, r.e, r.f0, int(r.N)) for i, r in sw.iterrows()]))
    R = pd.DataFrame.from_dict(res, orient='index')
    chg = (R.rossA != sw.rossA) | (R.rossB != sw.rossB)
    print('Ross counts changed by the half-open window:', int(chg.sum()), 'A8 pairs changed:', int(((R.cA_in != sw.cA_in) | (R.cB_in != sw.cB_in)).sum()))
    for c in R.columns: sw[c] = R[c]
    drop = ~sw.switch_A8.astype(bool)
    print('no longer switching under cyclic counting (dropped):', sw[drop].index.tolist())
    sw = sw[~drop].copy()
    sw.to_parquet('out/atlas_SL_A10.parquet')
    print(pd.crosstab(sw.N, sw.cls))
