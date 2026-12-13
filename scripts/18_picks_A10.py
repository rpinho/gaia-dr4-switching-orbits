"""A10 picks from verified exact rows (exact STABLE, exact 2R clearance, not duplicate, no provenance mismatch).
FREEZE §7 picks are chosen among node-ROBUST rows; post-hoc showcases among all verified rows. REBOUND 1,000 P_bin + MEGNO,
and a ~1 deg tilt test reporting the maximum |z|/separation over the run (sampled 20 times per binary period)."""
import sys, re, json, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from exotic_utils import tap_async
import importlib.util
spec = importlib.util.spec_from_file_location('rc', 'scripts/08_rebound_check.py'); rc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rc)

ex = pd.read_parquet('out/exact_checks_A10.parquet')
ok = ex[(ex.exact_status == 'ok') & ~ex.duplicate]
# Reporting groups (A10 reporting rule): headline = fitted DR4 e consistent with <= 0.02 within 1 sigma
v = ok[ok.verified].copy()
# R3: follow Gaia's fit mask. e is NOT fitted for subtype Circular (no sigma); a zero estimate with a sigma IS fitted.
fitted = (v.subtype != 'Circular') & v.eccentricity_error.notna()
v['e_group'] = np.where(~fitted, 'circular by assumption (DR4 Circular subtype, e not fitted)',
                        np.where(v.e - v.eccentricity_error <= 0.02, 'fitted e consistent with <=0.02', 'fitted e above 0.02 (beyond 1 sigma)'))
v.to_parquet('out/verified_A10.parquet')
cols = ['source_id', 'dist_pc', 'G', 'solution_type', 'subtype', 'e', 'eccentricity_error', 'mu', 'P_d', 'ex_N', 'ex_nA', 'ex_nB',
        'ex_nA_rot', 'ex_nB_rot', 'ex_nA_ross', 'ex_nB_ross', 'ex_count_margin', 'ex_clear_A', 'ex_clear_B', 'ex_hz_frac',
        'ex_hz_frac_dark', 'ex_hz_frac_model', 'ex_S_min_model', 'ex_S_max_model', 'dark_secondary', 'gaia_swap', 'mass_flag',
        'orbit_flags', 'robust', 'ex_start', 'ex_start_clear', 'alt_cls']
for g, f in [('fitted e consistent with <=0.02', 'out/verified_headline_lowe.csv'),
             ('circular by assumption (DR4 Circular subtype, e not fitted)', 'out/verified_circular_by_assumption.csv'),
             ('fitted e above 0.02 (beyond 1 sigma)', 'out/verified_higher_e.csv')]:
    t = v[v.e_group == g].sort_values(['dist_pc', 'source_id'])[cols]
    t.assign(period_d=t.ex_N * t.P_d).to_csv(f, index=False)
v['nm_sum'] = v.ex_nA + v.ex_nB; v['nm_diff'] = (v.ex_nA - v.ex_nB).abs()
v['hz_eff'] = v.ex_hz_frac_model
H = v[v.e_group == 'fitted e consistent with <=0.02']
C = v[v.e_group.str.startswith('circular')]
picks = {}
# "most striking": headline group only (fitted DR4 e consistent with <= 0.02 within 1 sigma)
picks['headline group: closest'] = H.sort_values(['dist_pc', 'nm_sum', 'source_id'], ascending=[True, False, True], kind='mergesort').iloc[0]
picks['headline group: brightest'] = H.sort_values(['G', 'nm_sum', 'source_id'], ascending=[True, False, True], kind='mergesort').iloc[0]
picks['headline group: most loops (n+m)'] = H.sort_values(['nm_sum', 'nm_diff', 'dist_pc', 'source_id'], ascending=[False, False, True, True], kind='mergesort').iloc[0]
picks['headline group: most time in model HZ'] = H.sort_values(['hz_eff', 'dist_pc', 'source_id'], ascending=[False, True, True], kind='mergesort').iloc[0]
# FREEZE section 7 picks among node-ROBUST rows (all at e = 0: Circular subtype or a zero estimate)
vr = v[v.robust]
picks['ROBUST rows, FREEZE rule: closest (e = 0)'] = vr.sort_values(['dist_pc', 'nm_sum', 'source_id'], ascending=[True, False, True], kind='mergesort').iloc[0]
picks['ROBUST rows, FREEZE rule: brightest (e = 0)'] = vr.sort_values(['G', 'nm_sum', 'source_id'], ascending=[True, False, True], kind='mergesort').iloc[0]
picks['ROBUST rows, FREEZE rule: most loops (e = 0)'] = vr.sort_values(['nm_sum', 'nm_diff', 'dist_pc', 'source_id'], ascending=[False, False, True, True], kind='mergesort').iloc[0]
ll = ok[(ok.ex_cls == 'LONG-LIVED') & ok.ex_case_exact.fillna(False).astype(bool) & ~ok.prov_mismatch.fillna(False)]
if len(ll):
    picks['exact LONG-LIVED rows: nearest'] = ll.sort_values(['dist_pc', 'source_id'], kind='mergesort').iloc[0]
E = v[v.e_group.str.startswith('fitted e above')]
picks['fitted e above 0.02: highest e'] = E.sort_values(['e', 'dist_pc', 'source_id'], ascending=[False, True, True], kind='mergesort').iloc[0]
top = pd.DataFrame(picks).T
ids = pd.DataFrame({'sid': top.source_id.astype('int64').unique()})
orb = tap_async('SELECT t.source_id, t.solution_type, t.inclination, t.pos_ascending_node, t.arg_periastron, t.period '
                'FROM tap_upload.t AS u JOIN gaiadr4.nss_two_body_orbit AS t ON t.source_id = u.sid', upload_df=ids)
rows, cfg = [], []
for label, r in top.iterrows():
    N = int(r.ex_N); e = float(r.e_used)
    o = orb[orb.source_id == r.source_id]
    o = o[(o.solution_type == r.solution_type) & ((o.period - r.P_d).abs() < 1e-6 * max(r.P_d, 1))] if len(o) else o  # R2: match type and period
    o = o.iloc[0] if len(o) else None
    reb = rc.run(r.mu, e, r.ex_x0, r.ex_vy0, r.f0, N, nper=1000)
    sim = rc.build(r.mu, e, reb['x0'], reb['vy0'], r.f0); sim.particles[2].vz = 0.0175 * np.hypot(sim.particles[2].vx, sim.particles[2].vy)
    sim.move_to_com(); status3d, t3d, zmax = 'survived', 1000, 0.0
    for k in range(1, 20001):
        sim.integrate(2 * np.pi * k / 20)
        A, B, P = sim.particles[0], sim.particles[1], sim.particles[2]
        sep = np.linalg.norm(np.subtract(A.xyz, B.xyz)); dA = np.linalg.norm(np.subtract(P.xyz, A.xyz)); dB = np.linalg.norm(np.subtract(P.xyz, B.xyz))
        zmax = max(zmax, abs(P.z - 0.5 * (A.z + B.z)) / sep)
        if min(dA, dB) < 1e-3 * sep or min(dA, dB) > 5 * sep: status3d, t3d = 'lost', k / 20; break
    rows.append(dict(label=label, e_group=r.get('e_group', 'n/a (LONG-LIVED)'), e_err=r.eccentricity_error, source_id=int(r.source_id), dist_pc=r.dist_pc, G=r.G, P_d=r.P_d, e_dr4=r.e, e_used=e, subtype=r.subtype,
                     solution_type=r.solution_type, significance=r.significance, method=r.method, mass_flag=r.mass_flag,
                     dark_secondary=bool(r.dark_secondary), M1=r.M1, M2=r.M2, mu=r.mu, a_au=r.a_au, robust=bool(r.robust), N=N,
                     period_d=N * r.P_d, nA=int(r.ex_nA), nB=int(r.ex_nB), nA_rot=int(r.ex_nA_rot), nB_rot=int(r.ex_nB_rot),
                     nA_ross=int(r.ex_nA_ross), nB_ross=int(r.ex_nB_ross), count_margin=r.ex_count_margin,
                     k1=r.ex_k1, k2=r.ex_k2, trz=r.ex_trz, cls=r.ex_cls, surv=';'.join(f'{float(s):.0f}' for s in [r.ex_s1, r.ex_s2, r.ex_s3, r.ex_s4]),
                     clear_A=r.ex_clear_A, clear_B=r.ex_clear_B, S_min=r.ex_S_min_model, S_max=r.ex_S_max_model, hz_frac_model=r.ex_hz_frac_model, hz_frac_both_lit=r.ex_hz_frac,
                     hz_frac_gaia_secondary_dark=r.ex_hz_frac_dark, gaia_swap=bool(r.gaia_swap), rebound_status=reb['status'], rebound_t=reb['t_end_Pbin'],
                     rebound_megno=reb['megno'], rebound_closure=reb['closure_after_1_period'],
                     tilt1deg_status=status3d, tilt1deg_t=t3d, tilt1deg_zmax_over_sep=zmax))
    sky = None
    if o is not None and pd.notna(o.inclination) and pd.notna(o.arg_periastron):
        sky = dict(inc=float(o.inclination), Om=float(o.pos_ascending_node), om=float(o.arg_periastron), dist_pc=float(r.dist_pc))
    slug = re.sub(r'[^A-Za-z0-9]+', '_', label.split('(')[0]).strip('_')
    cfg.append(dict(out=f'out/anim/{slug}_{int(r.source_id)}.gif',
                    title=f'Gaia DR4 {int(r.source_id)}: {int(r.ex_nA)}:{int(r.ex_nB)} switching orbit, period {N * r.P_d:.0f} d ({r.ex_cls})',
                    mu=float(r.mu), e=e, x0=float(r.ex_x0), vy0=float(r.ex_vy0), f0=float(r.f0), N=N,
                    a_au=float(r.a_au), Pbin_d=float(r.P_d), skyang=sky))
pd.DataFrame(rows).to_csv('out/picks_A10.csv', index=False)
hd = pd.read_csv('data/hd18195_nss_two_body_orbit.csv'); hd = hd[hd.solution_type == 'AstroSpectroSB1'].iloc[0]
c8 = pd.read_csv('out/control_hd18195_A8.csv'); c8 = c8[c8.switch_A8 & (c8.N == 2) & (c8[['cA_in', 'cB_in']].min(axis=1) == 3) & (c8[['cA_in', 'cB_in']].max(axis=1) == 4)]
c8 = c8.assign(kmax=np.maximum(c8.k1.abs(), c8.k2.abs())).sort_values('kmax').iloc[0]
cfg.append(dict(out='out/anim/control_HD18195_3to4_UNSTABLE.gif', title='HD 18195: 3:4 switching orbit, period 2 P_bin = 203 d (UNSTABLE)',
                mu=float(c8.mu), e=float(c8.e), x0=float(c8.x0), vy0=float(c8.vy0), f0=float(c8.f0), N=2, a_au=0.4898, Pbin_d=101.363,
                skyang=dict(inc=float(hd.inclination), Om=float(hd.pos_ascending_node), om=float(hd.arg_periastron), dist_pc=1000 / float(hd.parallax))))
a10 = pd.read_parquet('out/atlas_SL_A10.parquet'); a34 = a10[(a10.cls == 'STABLE') & (a10.mu == 0.16) & (a10.cA_in == 3) & (a10.cB_in == 4)].iloc[0]
cfg.append(dict(out='out/anim/atlas_stable_3to4_mu0.16_e0.gif', title='STABLE 3:4 switching orbit (inertial), mass ratio 0.16, circular binary',
                mu=float(a34.mu), e=float(a34.e), x0=float(a34.x0), vy0=float(a34.vy0), f0=float(a34.f0), N=int(a34.N), a_au=1.0, Pbin_d=100.0, skyang=None))
json.dump(cfg, open('out/anim/picks_A10.json', 'w'), indent=1)
print(pd.DataFrame(rows).T.to_string())
