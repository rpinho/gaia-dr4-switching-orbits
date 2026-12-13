"""Stage A (A1): grid seeds at e=0 for 11 mu values, N=1..4."""
import sys, os, time, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from search import find_orbits_par, classify, minimal_period
SEEDS = [0.03, 0.05] + [round(x, 2) for x in np.arange(0.10, 0.501, 0.05)]
os.makedirs('out/seeds', exist_ok=True)
def sig(o): return (o['N'], round(o['minr1'], 5), round(o['minr2'], 5), round(o['trz'], 4))
if __name__ == '__main__':
    with Pool(14) as pool:
        for N in (1, 2, 3, 4):
            for mu in SEEDS:
                p = f'out/seeds/mu{mu:.3f}_N{N}.parquet'
                if os.path.exists(p): continue
                t = time.time()
                orbs, nc = find_orbits_par(mu, 0.0, N, 0.0, 900, 700, smooth=1.5, pool=pool, xr=(-2.0, 2.2), vr=(-4.5, 4.5))
                rows, seen = [], set()
                for o in orbs:
                    o = classify(o)
                    if sig(o) in seen: continue
                    seen.add(sig(o)); o['minimal'] = minimal_period(o, mu, 0.0); rows.append(o)
                df = pd.DataFrame(rows); df.to_parquet(p)
                nsw = int((df.switch & df.minimal & (df.nA_syn > 0) & (df.nB_syn > 0)).sum()) if len(df) else 0
                print(f'mu {mu} N {N} cand {nc} orbits {len(df)} switching {nsw} {time.time()-t:.0f}s', flush=True)
