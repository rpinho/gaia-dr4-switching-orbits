"""FREEZE §7 top systems (on A6 exact classes), REBOUND checks (planar + 1 deg inclined, supplementary), animation configs."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from exotic_utils import tap_async
import importlib.util
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('rc', 'scripts/08_rebound_check.py'); rc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rc)

spec2 = importlib.util.spec_from_file_location('exm', 'scripts/11_exact.py'); exm = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(exm)
K = ['source_id', 'fid', 'f0', 'node_mu', 'node_e', 'N']
ex = pd.read_parquet('out/exact_checks.parquet')
cat = pd.read_parquet('out/catalog_binaries_x_orbits.parquet')
at = pd.read_parquet('out/atlas_all.parquet')
at = at[at.cls.isin(['STABLE', 'LONG-LIVED'])][['fid', 'f0', 'mu', 'e', 'x0', 'vy0']].rename(columns={'mu': 'node_mu', 'e': 'node_e'})
excols = [c for c in ex.columns if c.startswith('ex_') or c == 'exact_status']

def exact_row(r):
    """cached exact result for a catalog row, else compute it now (A6 procedure)."""
    m = ex[(ex.source_id == r.source_id) & (ex.fid == r.fid) & (ex.f0 == r.f0) & (ex.node_mu == r.node_mu) & (ex.node_e == r.node_e) & (ex.N == r.N)]
    if len(m): return m.iloc[0][excols].to_dict()
    a = at[(at.fid == r.fid) & (at.f0 == r.f0) & (at.node_mu == r.node_mu) & (at.node_e == r.node_e)].iloc[0]
    return exm.task((0, a.x0, a.vy0, r.node_mu, r.node_e, r.mu, r.e, r.f0, int(r.N)))[1]

def first_pass(cands, want, maxtry=40):
    """FREEZE §7 + A7: walk node-level candidates in ranking order; the pick is the first whose exact class is `want`
    with exact inertial n_A, n_B >= 1."""
    log = []
    for _, r in cands.head(maxtry).iterrows():
        d = exact_row(r); log.append((int(r.source_id), r.fid, d.get('ex_cls'), d.get('ex_nA'), d.get('ex_nB')))
        if d.get('exact_status') == 'ok' and d.get('ex_cls') == want and d['ex_nA'] >= 1 and d['ex_nB'] >= 1:
            return pd.concat([r, pd.Series(d)]), log
    return None, log

base = cat[cat.case & (cat.nA >= 1) & (cat.nB >= 1)].copy()
base['nm_sum'] = base.nA + base.nB; base['nm_diff'] = (base.nA - base.nB).abs()
sr = base[(base.cls == 'STABLE') & base.robust]
picks, tries = {}, {}
for label, cands in [('closest', sr.sort_values(['dist_pc', 'nm_sum'], ascending=[True, False])),
                     ('brightest', sr.dropna(subset=['G']).sort_values(['G', 'nm_sum'], ascending=[True, False])),
                     ('most_exotic', sr.sort_values(['nm_sum', 'nm_diff', 'dist_pc'], ascending=[False, False, True]))]:
    p_, log = first_pass(cands, 'STABLE'); tries[label] = log
    if p_ is not None: picks[label] = p_
ll = ex[(ex.exact_status == 'ok') & (ex.ex_cls == 'LONG-LIVED') & (ex.ex_nA >= 1) & (ex.ex_nB >= 1)]
if len(ll):
    picks['longest_lived_unstable'] = ll.sort_values(['ex_surv_med', 'ex_surv_min', 'dist_pc'], ascending=[False, False, True]).iloc[0]
json.dump({k: [list(map(str, t)) for t in v] for k, v in tries.items()}, open('out/top_pick_log.json', 'w'), indent=1)
top = pd.DataFrame(picks).T
ids = pd.DataFrame({'sid': top.source_id.astype('int64').unique()})
orb = tap_async('SELECT t.source_id, t.solution_type, t.inclination, t.pos_ascending_node, t.arg_periastron, t.period, t.eccentricity, '
                't.significance FROM tap_upload.t AS u JOIN gaiadr4.nss_two_body_orbit AS t ON t.source_id = u.sid', upload_df=ids)
rows, cfg = [], []
for label, r in top.iterrows():
    o = orb[(orb.source_id == r.source_id)]
    o = o[(o.period - r.P_d).abs() < 1e-6 * max(r.P_d, 1)] if len(o) else o
    o = o.iloc[0] if len(o) else None
    reb = rc.run(r.mu, r.e, r.ex_x0, r.ex_vy0, r.f0, int(r.N), nper=1000)
    # supplementary: same orbit with the planet tilted 1 deg out of the binary plane (tests the vertical index)
    sim = rc.build(r.mu, r.e, reb['x0'], reb['vy0'], r.f0); sim.particles[2].vz = 0.0175 * np.hypot(sim.particles[2].vx, sim.particles[2].vy)
    sim.move_to_com(); status3d, t3d = 'survived', 1000
    for k in range(1, 1001):
        sim.integrate(2 * np.pi * k)
        A, B, P = sim.particles[0], sim.particles[1], sim.particles[2]
        sep = np.linalg.norm(np.subtract(A.xyz, B.xyz)); dA = np.linalg.norm(np.subtract(P.xyz, A.xyz)); dB = np.linalg.norm(np.subtract(P.xyz, B.xyz))
        if min(dA, dB) < 1e-3 * sep or min(dA, dB) > 5 * sep: status3d, t3d = 'died', k; break
    zmax = abs(sim.particles[2].z) / sep
    rows.append(dict(label=label, source_id=int(r.source_id), dist_pc=r.dist_pc, G=r.G, P_d=r.P_d, e=r.e, M1=r.M1, M2=r.M2, mu=r.mu,
                     a_au=r.a_au, method=r.method, significance=r.significance, N=int(r.N), period_d=r.period_d, nA=int(r.ex_nA),
                     nB=int(r.ex_nB), nA_rot=int(r.ex_nA_syn), nB_rot=int(r.ex_nB_syn), k1=r.ex_k1, k2=r.ex_k2, trz=r.ex_trz,
                     cls=r.ex_cls, surv_med=r.ex_surv_med, hz_frac=r.hz_frac, S_min=r.S_min, S_max=r.S_max,
                     rebound_status=reb['status'], rebound_t=reb['t_end_Pbin'], rebound_megno=reb['megno'], rebound_closure=reb['closure_after_1_period'],
                     inclined1deg_status=status3d, inclined1deg_t=t3d, inclined1deg_zmax_over_sep=zmax,
                     sol_type=None if o is None else o.solution_type))
    sky = None
    if o is not None and pd.notna(o.inclination) and pd.notna(o.arg_periastron):
        sky = dict(inc=float(o.inclination), Om=float(o.pos_ascending_node), om=float(o.arg_periastron), dist_pc=float(r.dist_pc))
    cfg.append(dict(out=f'out/anim/{label}_{int(r.source_id)}.gif',
                    title=f'Gaia DR4 {int(r.source_id)}: {int(r.ex_nA)}:{int(r.ex_nB)} switching orbit, period {r.period_d:.1f} d ({r.ex_cls})',
                    mu=float(r.mu), e=float(r.e), x0=float(r.ex_x0), vy0=float(r.ex_vy0), f0=float(r.f0), N=int(r.N),
                    a_au=float(r.a_au), Pbin_d=float(r.P_d), skyang=sky))
pd.DataFrame(rows).to_csv('out/top_systems.csv', index=False)
# control illustration: HD 18195 inertial 3:4 period-2 orbit under A8 (least unstable of the three), UNSTABLE
hd = pd.read_csv('data/hd18195_nss_two_body_orbit.csv'); hd = hd[hd.solution_type == 'AstroSpectroSB1'].iloc[0]
c8 = pd.read_csv('out/control_hd18195_A8.csv'); c8 = c8[c8.switch_A8 & (c8.N == 2) & (c8[['cA_in', 'cB_in']].min(axis=1) == 3) & (c8[['cA_in', 'cB_in']].max(axis=1) == 4)]
c8 = c8.assign(kmax=np.maximum(c8.k1.abs(), c8.k2.abs())).sort_values('kmax').iloc[0]
cfg.append(dict(out='out/anim/control_HD18195_3to4_UNSTABLE.gif',
                title=f'HD 18195: {int(c8.cA_in)}:{int(c8.cB_in)} switching orbit, period 2 P_bin = 203 d (UNSTABLE)',
                mu=float(c8.mu), e=float(c8.e), x0=float(c8.x0), vy0=float(c8.vy0), f0=float(c8.f0), N=2, a_au=0.4898,
                Pbin_d=101.363, skyang=dict(inc=float(hd.inclination), Om=float(hd.pos_ascending_node), om=float(hd.arg_periastron), dist_pc=1000 / float(hd.parallax))))
# atlas illustration: the STABLE 3:4 orbit at mu = 0.16, e = 0 (no specific binary; a = 1 au, P_bin = 100 d for scale)
a8 = pd.read_parquet('out/atlas_SL_A9.parquet'); a34 = a8[a8.switch_A8 & (a8.cls == 'STABLE') & (a8.cA_in == 3) & (a8.cB_in == 4)].iloc[0]
cfg.append(dict(out='out/anim/atlas_stable_3to4_mu0.16_e0.gif', title='STABLE 3:4 switching orbit, mass ratio 0.16, circular binary (period 2 P_bin)',
                mu=float(a34.mu), e=float(a34.e), x0=float(a34.x0), vy0=float(a34.vy0), f0=float(a34.f0), N=int(a34.N), a_au=1.0, Pbin_d=100.0, skyang=None))
json.dump(cfg, open('out/anim/top.json', 'w'), indent=1)
print(pd.DataFrame(rows).T.to_string())
