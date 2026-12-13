"""Post-hoc showcases (not FREEZE §7 picks): chosen after the A6c exact checks, from exact-STABLE rows with inertial n_A, n_B >= 1.
habitable = largest time fraction in the combined-flux HZ; closest_fitted_e = nearest with fitted e > 0 and significance >= 20;
highest_e = largest binary eccentricity. Same REBOUND + 1 deg checks as 12_top.py."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from exotic_utils import tap_async
import importlib.util
spec = importlib.util.spec_from_file_location('rc', 'scripts/08_rebound_check.py'); rc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rc)

ex = pd.read_parquet('out/exact_checks.parquet')
st = ex[(ex.exact_status == 'ok') & (ex.ex_cls == 'STABLE') & (ex.ex_nA >= 1) & (ex.ex_nB >= 1)].copy()
picks = {
    'habitable': st.sort_values(['hz_frac', 'dist_pc'], ascending=[False, True]).iloc[0],
    'closest_fitted_e': st[(st.e > 0) & (st.significance >= 20)].sort_values('dist_pc').iloc[0],
    'highest_e': st.sort_values(['e', 'dist_pc'], ascending=[False, True]).iloc[0],
}
top = pd.DataFrame(picks).T
ids = pd.DataFrame({'sid': top.source_id.astype('int64').unique()})
orb = tap_async('SELECT t.source_id, t.solution_type, t.inclination, t.pos_ascending_node, t.arg_periastron, t.period '
                'FROM tap_upload.t AS u JOIN gaiadr4.nss_two_body_orbit AS t ON t.source_id = u.sid', upload_df=ids)
rows, cfg = [], []
for label, r in top.iterrows():
    o = orb[orb.source_id == r.source_id]
    o = o[(o.period - r.P_d).abs() < 1e-6 * max(r.P_d, 1)] if len(o) else o
    o = o.iloc[0] if len(o) else None
    reb = rc.run(r.mu, r.e, r.ex_x0, r.ex_vy0, r.f0, int(r.N), nper=1000)
    sim = rc.build(r.mu, r.e, reb['x0'], reb['vy0'], r.f0); sim.particles[2].vz = 0.0175 * np.hypot(sim.particles[2].vx, sim.particles[2].vy)
    sim.move_to_com(); status3d, t3d = 'survived', 1000
    for k in range(1, 1001):
        sim.integrate(2 * np.pi * k)
        A, B, P = sim.particles[0], sim.particles[1], sim.particles[2]
        sep = np.linalg.norm(np.subtract(A.xyz, B.xyz)); dA = np.linalg.norm(np.subtract(P.xyz, A.xyz)); dB = np.linalg.norm(np.subtract(P.xyz, B.xyz))
        if min(dA, dB) < 1e-3 * sep or min(dA, dB) > 5 * sep: status3d, t3d = 'died', k; break
    rows.append(dict(label=label, source_id=int(r.source_id), dist_pc=r.dist_pc, G=r.G, P_d=r.P_d, e=r.e, M1=r.M1, M2=r.M2, mu=r.mu,
                     a_au=r.a_au, method=r.method, significance=r.significance, robust=r.robust, N=int(r.N), period_d=r.period_d,
                     nA=int(r.ex_nA), nB=int(r.ex_nB), nA_rot=int(r.ex_nA_syn), nB_rot=int(r.ex_nB_syn), k1=r.ex_k1, k2=r.ex_k2,
                     trz=r.ex_trz, cls=r.ex_cls, surv_min=r.ex_surv_min, hz_frac=r.hz_frac, S_min=r.S_min, S_max=r.S_max,
                     rebound_status=reb['status'], rebound_t=reb['t_end_Pbin'], rebound_megno=reb['megno'],
                     rebound_closure=reb['closure_after_1_period'], inclined1deg_status=status3d, inclined1deg_t=t3d,
                     sol_type=None if o is None else o.solution_type))
    sky = None
    if o is not None and pd.notna(o.inclination) and pd.notna(o.arg_periastron):
        sky = dict(inc=float(o.inclination), Om=float(o.pos_ascending_node), om=float(o.arg_periastron), dist_pc=float(r.dist_pc))
    hz = None
    cfg.append(dict(out=f'out/anim/showcase_{label}_{int(r.source_id)}.gif',
                    title=f'Gaia DR4 {int(r.source_id)}: {int(r.ex_nA)}:{int(r.ex_nB)} switching orbit, period {r.period_d:.0f} d (STABLE)',
                    mu=float(r.mu), e=float(r.e), x0=float(r.ex_x0), vy0=float(r.ex_vy0), f0=float(r.f0), N=int(r.N),
                    a_au=float(r.a_au), Pbin_d=float(r.P_d), skyang=sky))
pd.DataFrame(rows).to_csv('out/showcase_systems.csv', index=False)
json.dump(cfg, open('out/anim/showcase.json', 'w'), indent=1)
print(pd.DataFrame(rows).T.to_string())
