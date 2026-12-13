"""Stage E: map DR4 binaries onto atlas nodes; habitable-zone flux along each STABLE / LONG-LIVED switching orbit (FREEZE §5)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from ertbp import prop, dense_track, refined_min

RSUN_AU = 0.00465047
S_IN, S_OUT = 1.11, 0.36


def lum(M):
    M = np.asarray(M, float)
    return np.where(M < 0.43, 0.23 * M ** 2.3, np.where(M <= 2.0, M ** 4, 1.4 * M ** 3.5))


def radius(M):
    M = np.asarray(M, float)
    return np.where(M < 1.0, M ** 0.8, M ** 0.57)


def planar_ok(k1, k2, e):
    """A3: at e = 0 drop the trivial index (closest to 2)."""
    if not (np.isfinite(k1) and np.isfinite(k2)): return False
    if e == 0.0:
        knt = k2 if abs(k1 - 2) < abs(k2 - 2) else k1
        return bool(abs(knt) < 2)
    return bool(abs(k1) < 2 and abs(k2) < 2)


def fetch_prov(sids, cache='data/prov_cache.parquet', batch=1500):
    """A10: DR4 orbit subtype / flags and nss_masses flag, m1_ref, flux-ratio bounds, for all solutions of these sources."""
    import os
    from exotic_utils import tap_async
    if os.path.exists(cache):
        o, m = pd.read_parquet(cache), pd.read_parquet(cache.replace('.parquet', '_m.parquet'))
    else:
        o = pd.DataFrame(columns=['source_id']); m = pd.DataFrame(columns=['source_id'])
    todo = sorted(set(int(x) for x in sids) - set(o.source_id.astype('int64')))
    for i in range(0, len(todo), batch):
        ids = ','.join(str(x) for x in todo[i:i + batch])
        oo = tap_async('SELECT source_id, solution_type, period, subtype, eccentricity, eccentricity_error, flags AS orbit_flags '
                       f'FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})', max_wait=600)
        mm = tap_async('SELECT source_id, combination_method, flag AS mass_flag, m1_ref, fluxratio_lower, fluxratio_upper '
                       f'FROM gaiadr4.nss_masses WHERE source_id IN ({ids})', max_wait=600)
        oo['orbit_flags'] = oo.orbit_flags.astype('Int64')       # R2: keep the NSS bit mask as an exact integer
        o = pd.concat([x for x in (o, oo) if len(x)], ignore_index=True); m = pd.concat([x for x in (m, mm) if len(x)], ignore_index=True)
        o.to_parquet(cache); m.to_parquet(cache.replace('.parquet', '_m.parquet'))
        print('prov', i + batch, '/', len(todo), flush=True)
    return o, m


def sample_orbit(r, n=400):
    """Positions (x, y) and f at n points uniform in f over one period."""
    T = 2 * np.pi * r.N
    fs = r.f0 + np.linspace(0, T, n, endpoint=False)
    s = np.array([r.x0, 0.0, 0.0, r.vy0])
    xy = np.zeros((n, 2)); xy[0] = s[:2]
    for k in range(1, n):
        s, st, _ = prop(s, fs[k - 1], fs[k], r.mu, r.e, 1e-11, False, 2_000_000)
        xy[k] = s[:2]
    return fs, xy


def fetch_G(sids, cache='data/g_cache.parquet', batch=2000):
    """G magnitudes in batches of plain IN-lists (the upload join hits the 60 s anonymous limit)."""
    import os
    from exotic_utils import tap_async
    have = pd.read_parquet(cache) if os.path.exists(cache) else pd.DataFrame({'source_id': pd.Series([], dtype='int64'), 'G': []})
    todo = sorted(set(int(x) for x in sids) - set(have.source_id.astype('int64')))
    for i in range(0, len(todo), batch):
        ids = ','.join(str(x) for x in todo[i:i + batch])
        for tries in range(3):
            try:
                g = tap_async(f'SELECT source_id, phot_g_mean_mag AS G FROM gaiadr4.gaia_source WHERE source_id IN ({ids})', max_wait=600)
                break
            except RuntimeError as ex:
                print('G batch retry', i, str(ex)[:80])
        else:
            raise RuntimeError('G fetch failed')
        have = pd.concat([have, g[['source_id', 'G']]], ignore_index=True)
        have.to_parquet(cache)
        print('G', i + batch, '/', len(todo), flush=True)
    return have.drop_duplicates('source_id')


def main():
    import glob
    at = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('out/atlas_N[1-4].parquet'))], ignore_index=True)
    at.to_parquet('out/atlas_all.parquet')
    at = at[at.cls.isin(['STABLE', 'LONG-LIVED'])].copy()
    # A8: per-visit loop counts (scripts/13_reclassify_A8.py); only true switching nodes are mapped
    # A10: STABLE / LONG-LIVED switching nodes at fundamental period, incl. the survival-gap nodes (16_survival_gap_A10.py)
    at = pd.read_parquet('out/atlas_SL_A10.parquet')
    at['key'] = at.fid + '|' + at.f0.round(3).astype(str)
    lookup = {(round(m, 3), round(e, 2), k): (c, int(n)) for m, e, k, c, n in zip(at.mu, at.e, at.key, at.cls, at.N)}  # R2: ROBUST needs same class AND same N
    cat = pd.read_parquet('data/catalog_clean.parquet')
    cat['mu_n'] = np.clip(np.round(cat.mu / 0.005) * 0.005, 0.01, 0.5).round(3)
    cat['e_n'] = (np.round(cat.eccentricity / 0.02) * 0.02).round(2)
    cat['e_lo'] = (np.floor(cat.eccentricity / 0.02) * 0.02).round(2)
    cat['e_hi'] = np.minimum((np.ceil(cat.eccentricity / 0.02) * 0.02), 0.8).round(2)
    d = cat.mu - cat.mu_n
    cat['mu_2'] = np.clip(cat.mu_n + np.where(d >= 0, 0.005, -0.005), 0.01, 0.5).round(3)
    L1, L2 = lum(cat.M1.values), lum(cat.M2.values)
    cat['L1'], cat['L2'] = L1, L2
    cat['R1_au'], cat['R2_au'] = radius(cat.M1.values) * RSUN_AU, radius(cat.M2.values) * RSUN_AU
    groups = cat.groupby(['mu_n', 'e_n']).indices
    rows = []
    for (mu_n, e_n), node in at.groupby(['mu', 'e']):
        idx = groups.get((round(mu_n, 3), round(e_n, 2)))
        if idx is None: continue
        bfull = cat.iloc[idx]
        for r in node.itertuples():
            fa, p1, p2, wt, st = dense_track(float(r.x0), float(r.vy0), float(r.mu), float(r.e), float(r.f0), int(r.N))
            if st != 0: continue
            w = wt / wt.sum()                                        # time weights D^2 df on the dense track
            m1n, m2n = refined_min(fa, p1), refined_min(fa, p2)      # refined minima, units of a
            for b in [bfull.iloc[i:i + 200] for i in range(0, len(bfull), 200)]:
                a = b.a_au.values[:, None]
                d1, d2 = p1[None, :] * a, p2[None, :] * a
                S = b.L1.values[:, None] / d1 ** 2 + b.L2.values[:, None] / d2 ** 2
                inhz = (S >= S_OUT) & (S <= S_IN)
                dm1, dm2 = m1n * b.a_au.values, m2n * b.a_au.values
                peri_ok = (dm1 > 2 * b.R1_au.values) & (dm2 > 2 * b.R2_au.values)
                robust = []
                for bb in b.itertuples():
                    ok = all(lookup.get((bb.mu_n, ee, r.key)) == (r.cls, int(r.N)) for ee in (bb.e_lo, bb.e_hi)) and \
                         lookup.get((bb.mu_2, bb.e_n, r.key)) == (r.cls, int(r.N))
                    robust.append(ok)
                for j, bb in enumerate(b.itertuples()):
                    rows.append(dict(source_id=bb.source_id, m1_gaia=bb.m1, m2_gaia=bb.m2, gaia_swap=bool(bb.m2 > bb.m1), mu=bb.mu, e=bb.eccentricity, P_d=bb.period, a_au=bb.a_au,
                                     M1=bb.M1, M2=bb.M2, dist_pc=bb.dist_pc, G=np.nan, method=bb.combination_method,
                                     significance=bb.significance, node_mu=mu_n, node_e=e_n, fid=r.fid, f0=r.f0, N=r.N,
                                     period_d=r.N * bb.period, nA_syn=int(r.cA_syn), nB_syn=int(r.cB_syn), nA=int(r.cA_in), nB=int(r.cB_in),
                                     planar_stable=planar_ok(r.k1, r.k2, r.e), nA_ross=int(r.rossA), nB_ross=int(r.rossB), count_margin=r.count_margin, origin=r.origin, vertical_stable=bool(abs(r.trz) < 2),
                                     fig8=r.fig8, cls=r.cls, k1=r.k1, k2=r.k2, trz=r.trz, surv_min=r.surv_min,
                                     surv_med=r.surv_med, robust=robust[j], peri_ok=bool(peri_ok[j]),
                                     dmin_A_au=dm1[j], dmin_B_au=dm2[j], clear_A=dm1[j] / bb.R1_au, clear_B=dm2[j] / bb.R2_au, dmax_A_au=d1[j].max(), dmax_B_au=d2[j].max(),
                                     S_min=S[j].min(), S_max=S[j].max(), hz_frac=float((inhz[j] * w).sum()),
                                     hzA_in_au=np.sqrt(bb.L1 / S_IN), hzA_out_au=np.sqrt(bb.L1 / S_OUT),
                                     hzB_in_au=np.sqrt(bb.L2 / S_IN), hzB_out_au=np.sqrt(bb.L2 / S_OUT)))
    out = pd.DataFrame(rows)
    out['case'] = out.peri_ok
    o, m = fetch_prov(out.source_id.unique())
    o = o.astype({'source_id': 'int64', 'orbit_flags': 'Int64'}); m = m.astype({'source_id': 'int64'})
    cl = pd.read_parquet('data/catalog_clean.parquet')[['source_id', 'solution_type', 'period']]
    sel = cl.merge(o, on='source_id', suffixes=('', '_o'))
    sel = sel[(sel.solution_type == sel.solution_type_o) & ((sel.period - sel.period_o).abs() < 1e-6 * sel.period)]
    sel = sel.drop_duplicates('source_id')[['source_id', 'solution_type', 'subtype', 'eccentricity_error', 'orbit_flags']]
    # R3: mass metadata from the mass record of the ADOPTED combination method (a source can have several mass records)
    mm = m[['source_id', 'combination_method', 'mass_flag', 'm1_ref', 'fluxratio_lower', 'fluxratio_upper']].rename(columns={'combination_method': 'method'})
    amb = mm.duplicated(['source_id', 'method'], keep=False)
    print('ambiguous mass records (same source and method), rejected:', int(amb.sum()))
    mm = mm[~amb]
    out = out.merge(sel, on='source_id', how='left').merge(mm, on=['source_id', 'method'], how='left')
    out['dark_secondary'] = out.method.str.startswith('ORBITAL') & (out.fluxratio_upper.fillna(1) == 0) & (out.fluxratio_lower.fillna(1) == 0)
    out['prov_mismatch'] = out.mass_flag.fillna('').str.contains('A') & (out.solution_type == 'Orbital')
    out.to_parquet('out/catalog_binaries_x_orbits.parquet')  # saved before G fetch
    if len(out):
        out = out.drop(columns='G').merge(fetch_G(out.source_id.unique()), on='source_id', how='left')
    out.to_parquet('out/catalog_binaries_x_orbits.parquet')
    print('rows', len(out), 'binaries', out.source_id.nunique())
    print(out.groupby(['cls', 'robust', 'case']).size())


if __name__ == '__main__':
    main()
