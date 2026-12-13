import sys, time, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from search import find_orbits_par, classify, minimal_period
m1, m2, e = 1.25847, 0.26765004, 0.089177072982457
mu = m2 / (m1 + m2)
if __name__ == '__main__':
    rows = []
    with Pool(14) as pool:
        for N in (1, 2):
            for f0 in (0.0, np.pi):
                t = time.time()
                orbs, nc = find_orbits_par(mu, e, N, f0, 900, 700, smooth=1.5, pool=pool, xr=(-2.0, 2.2), vr=(-4.5, 4.5))
                for o in orbs:
                    o = classify(o); o['minimal'] = minimal_period(o, mu, e); rows.append(o)
                print('N', N, 'f0', f0, nc, 'cand', len(orbs), 'orbits', round(time.time() - t, 1), 's', flush=True)
    df = pd.DataFrame(rows); df.to_csv('out/control_hd18195_fine.csv', index=False)
    pd.set_option('display.width', 250)
    sw = df[df.switch & df.minimal]
    print(sw[['N','f0','x0','vy0','nA_in','nB_in','nA_syn','nB_syn','fig8','lmax','trz','lin_stable','minr1','minr2']].to_string())
