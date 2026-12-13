import sys, time, json, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from search import find_orbits, classify, minimal_period
m1, m2, e = 1.25847, 0.26765004, 0.089177072982457
mu = m2 / (m1 + m2)
rows = []
for f0 in (0.0, np.pi):
    t = time.time()
    orbs = find_orbits(mu, e, 2, f0, int(sys.argv[1]), int(sys.argv[2]))
    for o in orbs:
        o = classify(o); o['minimal'] = minimal_period(o, mu, e); rows.append(o)
    print('f0', f0, len(orbs), 'orbits', round(time.time() - t, 1), 's', flush=True)
df = pd.DataFrame(rows)
df.to_csv('out/control_hd18195.csv', index=False)
pd.set_option('display.width', 250)
print(df[['f0','x0','vy0','minimal','switch','nA_in','nB_in','nA_syn','nB_syn','fig8','lmax','trz','lin_stable','minr1','minr2']].to_string())
