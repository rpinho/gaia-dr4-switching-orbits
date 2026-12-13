"""Stages B (mu continuation) and C (e continuation + analysis) of the atlas."""
import sys, os, glob, time, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from atlas import MU_GRID, E_GRID, mu_family, e_family
from ertbp import analyse
from search import classify

def is_switch(r):
    return bool(r['switch'] and r['nA_syn'] >= 1 and r['nB_syn'] >= 1)

def task_mu(args):
    fid, x0, vy0, mu0, N = args
    try:
        fam = mu_family(x0, vy0, mu0, N, list(MU_GRID))
    except Exception as ex:
        fam = {}
    return fid, N, fam

def task_sig(args):
    mu, N, x0, vy0 = args
    a = analyse(x0, vy0, mu, 0.0, 0.0, N)
    if a is None: return None
    return f"{N}|{a['minr1']:.5f}|{a['minr2']:.5f}|{a['trz']:.4f}"

def task_e(args):
    fid, mu, N, x0, vy0, f0 = args
    rows = []
    try:
        fam = e_family(x0, vy0, mu, N, f0, list(E_GRID))
    except Exception:
        return rows
    for e, (x, v) in fam.items():
        a = analyse(x, v, mu, e, f0, N)
        if a is None: continue
        a = classify(a); a['fid'] = fid; rows.append(a)
    return rows

if __name__ == '__main__':
    stage = sys.argv[1]
    NS = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [1, 2, 3, 4]
    tag = '_N' + ''.join(map(str, NS))
    if stage == 'mu':
        seeds = []; os.makedirs('out/seeds_A4', exist_ok=True)
        for p in sorted(glob.glob('out/seeds/*.parquet')):
            if int(p.split('_N')[1][0]) not in NS: continue
            d = pd.read_parquet(p)
            if not len(d): continue
            d = d[d.minimal]
            # reclassify under A4 lobes (seeds were classified by the half-plane rule)
            re = [analyse(r.x0, r.vy0, r.mu, 0.0, 0.0, int(r.N)) for r in d.itertuples()]
            d = pd.DataFrame([classify(a) for a in re if a is not None])
            if not len(d): continue
            d.to_parquet(p.replace('/seeds/', '/seeds_A4/'))
            d = d[d.switch & (d.nA_syn >= 1) & (d.nB_syn >= 1)]
            for k, r in enumerate(d.itertuples()):
                seeds.append((f'{os.path.basename(p)[:-8]}_{k}', r.x0, r.vy0, r.mu, int(r.N)))
        print('seeds', len(seeds), flush=True)
        out = []
        with Pool(16) as pool:
            for i, (fid, N, fam) in enumerate(pool.imap_unordered(task_mu, seeds, chunksize=1)):
                for m, (x, v) in fam.items():
                    out.append(dict(fid=fid, N=N, mu=m, x0=x, vy0=v))
                if i % 50 == 0: print(i, len(out), flush=True)
        pd.DataFrame(out).to_parquet(f'out/mu_nodes{tag}.parquet')
    elif stage == 'e':
        nodes = pd.read_parquet(f'out/mu_nodes{tag}.parquet')
        # A2 dedupe at e = 0 before e-continuation: same orbit reached from several seeds / crossings
        with Pool(16) as pool:
            sigs = pool.map(task_sig, [(r.mu, int(r.N), r.x0, r.vy0) for r in nodes.itertuples()], chunksize=16)
        nodes['sig'] = sigs
        n0 = len(nodes)
        nodes = nodes[nodes.sig.notna()].sort_values('fid').drop_duplicates(['mu', 'sig'])
        print('mu nodes', n0, '-> unique', len(nodes), flush=True)
        # dedupe at e=0 by analysing each node orbit once (A2 signature)
        tasks = [(r.fid, r.mu, int(r.N), r.x0, r.vy0, f0) for r in nodes.itertuples() for f0 in (0.0, np.pi)]
        print('e tasks', len(tasks), flush=True)
        rows = []; t = time.time()
        with Pool(16) as pool:
            for i, rr in enumerate(pool.imap_unordered(task_e, tasks, chunksize=4)):
                rows.extend(rr)
                if i % 500 == 0:
                    print(i, len(rows), f'{time.time()-t:.0f}s', flush=True)
                    pd.DataFrame(rows).to_parquet(f'out/atlas_raw{tag}_partial.parquet')
        pd.DataFrame(rows).to_parquet(f'out/atlas_raw{tag}.parquet')
