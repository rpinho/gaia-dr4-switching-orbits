"""A10 exact recomputation at each binary's own (mu, e) for STABLE-node case rows within 200 pc or node-ROBUST.
Guarded continuation, Circular subtype -> e = 0, fundamental period, MARGINAL band, A10 survival rule, dense physical scan,
Gaia provenance flags, dedupe."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from multiprocessing import Pool
from ertbp import newton, analyse, survive, visit_counts2, phys_scan, divisor_closure, prop

RSUN_AU = 0.00465047
def lum(M): return 0.23 * M ** 2.3 if M < 0.43 else (M ** 4 if M <= 2.0 else 1.4 * M ** 3.5)
def radius(M): return M ** 0.8 if M < 1.0 else M ** 0.57

def guarded(x, v, p0, p1, solve, step=5e-4, min_step=1e-6, dx=0.01, dv=0.03):
    """natural-parameter continuation p0 -> p1 with secant prediction and a branch-jump guard."""
    if p1 == p0: return x, v, p0
    sgn = 1.0 if p1 > p0 else -1.0
    p = p0; prev = None; h = step
    while sgn * (p1 - p) > 1e-12:
        hh = min(h, abs(p1 - p)); q = p + sgn * hh
        if prev is not None:
            (xp, vp, pp) = prev; t = (q - p) / (p - pp)
            gx, gv = x + t * (x - xp), v + t * (v - vp)
        else:
            gx, gv = x, v
        nx, nv, ok = solve(gx, gv, q)
        if ok and abs(nx - gx) < dx * max(hh / step, 0.05) and abs(nv - gv) < dv * max(hh / step, 0.05):
            prev = (x, v, p); x, v, p = nx, nv, q; h = min(step, h * 1.5)
        else:
            h *= 0.5
            if h < min_step: return x, v, p
    return x, v, p

def kclass(k1, k2, trz, e):
    if not (np.isfinite(k1) and np.isfinite(k2)): return False, False
    if e == 0.0:
        knt = k2 if abs(k1 - 2) < abs(k2 - 2) else k1; ks = [knt]
    else:
        ks = [k1, k2]
    lin = all(abs(k) < 2 for k in ks) and abs(trz) < 2
    marg = any(abs(abs(k) - 2) < 1e-5 for k in ks) or abs(abs(trz) - 2) < 1e-5
    return lin, marg

def task(a):
    (i, x0, vy0, mu_n, e_n, mu, e, f0, N, a_au, M1, M2) = a
    try:
        x, v, m = guarded(x0, vy0, mu_n, mu, lambda gx, gv, p: newton(gx, gv, p, e_n, f0, N, maxsteps=400_000))
        if abs(m - mu) > 1e-9: return i, dict(exact_status='lost_in_mu')
        x, v, ee = guarded(x, v, e_n, e, lambda gx, gv, p: newton(gx, gv, mu, p, f0, N, maxsteps=400_000))
        if abs(ee - e) > 1e-9: return i, dict(exact_status='lost_in_e')
        Nf = divisor_closure(x, v, mu, e, f0, N)
        r = analyse(x, v, mu, e, f0, Nf, tol=1e-13)
        if r is None: return i, dict(exact_status='collision')
        lin, marg = kclass(r['k1'], r['k2'], r['trz'], e)
        vc = visit_counts2(x, v, mu, e, f0, Nf)
        base = dict(exact_status='ok', e_used=e, ex_x0=x, ex_vy0=v, ex_N=Nf, ex_switch=vc['switch_A8'], ex_nA=vc['cA_in'], ex_nB=vc['cB_in'],
                    ex_nA_rot=vc['cA_syn'], ex_nB_rot=vc['cB_syn'], ex_nA_ross=vc['rossA'], ex_nB_ross=vc['rossB'],
                    ex_count_margin=vc['count_margin'], ex_k1=r['k1'], ex_k2=r['k2'], ex_trz=r['trz'], ex_lin_stable=lin, ex_marginal=marg)
        R1, R2 = radius(M1) * RSUN_AU, radius(M2) * RSUN_AU
        ph = phys_scan(x, v, mu, e, f0, Nf, a_au, R1, R2, lum(M1), lum(M2))
        base.update({'ex_' + k: val for k, val in ph.items()})
        if not vc['switch_A8']:
            return i, dict(base, ex_cls='NOT-SWITCHING')
        # R3 perturbation protocol: the two symmetry-line crossings of the orbit are its start (f0) and the state half a
        # period later (f0 + pi*Nf). Survival is classified from the crossing farther from both stars; the other crossing is
        # run too (paired sensitivity test, same offsets).
        sh, sth, _ = prop(np.array([x, 0., 0., v]), f0, f0 + np.pi * Nf, mu, e, 1e-12, False, 8_000_000)
        fh = (f0 + np.pi * Nf) % (2 * np.pi)
        clr = lambda xx: min(abs(xx + mu), abs(xx - 1 + mu))
        half_ok = sth == 0 and abs(sh[1]) < 1e-6 and abs(sh[2]) < 1e-6
        starts = [('f0', x, v, f0)] + ([('half', float(sh[0]), float(sh[3]), fh)] if half_ok else [])
        starts.sort(key=lambda t: -clr(t[1]))
        def run(xx, vv, ff):
            sv = survive(xx, vv, mu, e, ff, 1000, 1e-10)
            if lin or (sv >= 1000 - 1e-6).sum() >= 2:
                sv = survive(xx, vv, mu, e, ff, 10000, 1e-10)
            c = 'STABLE' if (lin and sv.min() >= 1e4 - 1e-6) else ('LONG-LIVED' if np.median(sv) >= 1e3 - 1e-6 else 'UNSTABLE')
            if c == 'STABLE' and marg: c = 'MARGINAL'
            return sv, c
        s, cls = run(*starts[0][1:])
        d = dict(base, ex_cls=cls, ex_s1=s[0], ex_s2=s[1], ex_s3=s[2], ex_s4=s[3], ex_surv_min=s.min(), ex_surv_med=float(np.median(s)),
                 ex_start=starts[0][0], ex_start_x=starts[0][1], ex_start_vy=starts[0][2], ex_start_f=starts[0][3], ex_start_clear=clr(starts[0][1]))
        if len(starts) > 1:
            s2, cls2 = run(*starts[1][1:])
            d.update(alt_start=starts[1][0], alt_start_clear=clr(starts[1][1]), alt_cls=cls2, alt_s1=s2[0], alt_s2=s2[1], alt_s3=s2[2], alt_s4=s2[3])
        return i, d
    except Exception as ex:
        return i, dict(exact_status='error:' + str(ex)[:60])

if __name__ == '__main__':
    c = pd.read_parquet('out/catalog_binaries_x_orbits.parquet')
    at = pd.read_parquet('out/atlas_SL_A10.parquet')[['fid', 'f0', 'mu', 'e', 'N', 'x0', 'vy0']].rename(columns={'mu': 'node_mu', 'e': 'node_e'})
    sel = c[(c.cls == 'STABLE') & c.case & ((c.dist_pc < 200) | c.robust)].merge(at, on=['fid', 'f0', 'node_mu', 'node_e', 'N'], how='left')
    sel['e_exact'] = np.where(sel.subtype == 'Circular', 0.0, sel.e)   # A10: Circular subtype has no fitted e
    print('A10 scope rows', len(sel), 'binaries', sel.source_id.nunique(), 'circular-subtype rows', int((sel.subtype == 'Circular').sum()), flush=True)
    tasks = [(i, r.x0, r.vy0, r.node_mu, r.node_e, r.mu, r.e_exact, r.f0, int(r.N), r.a_au, r.M1, r.M2) for i, r in sel.iterrows()]
    res = {}
    with Pool(int(os.environ.get('NPROC', 12))) as pool:
        for k, (i, d) in enumerate(pool.imap_unordered(task, tasks, chunksize=2)):
            res[i] = d
            if k % 100 == 0: print(k, flush=True)
    out = sel.join(pd.DataFrame.from_dict(res, orient='index'))
    # R2: the dark-companion scenario switches off Gaia's SECONDARY (nss_masses m2), whichever of our sorted stars it is.
    # gaia_swap = Gaia m2 > m1, i.e. Gaia's secondary is our star A, so only star B shines.
    sw = out.gaia_swap.fillna(False).astype(bool)
    for q in ('S_min', 'S_max', 'hz_frac'):
        out[f'ex_{q}_dark'] = np.where(sw, out[f'ex_{q}_Bonly'], out[f'ex_{q}_Aonly'])
    out['ex_hz_frac_model'] = np.where(out.dark_secondary.fillna(False), out.ex_hz_frac_dark, out.ex_hz_frac)
    out['ex_S_min_model'] = np.where(out.dark_secondary.fillna(False), out.ex_S_min_dark, out.ex_S_min)
    out['ex_S_max_model'] = np.where(out.dark_secondary.fillna(False), out.ex_S_max_dark, out.ex_S_max)
    # A10 dedupe: same source, same fundamental N, same refined minimum distances -> one orbit
    ok = out.exact_status == 'ok'
    out['dup_key'] = out.source_id.astype(str) + '|' + out.ex_N.astype('Int64').astype(str) + '|' + \
        (out.ex_dmin_A_au / out.a_au / 1e-5).round().astype('Int64').astype(str) + '|' + (out.ex_dmin_B_au / out.a_au / 1e-5).round().astype('Int64').astype(str)
    out['duplicate'] = ok & out.duplicated('dup_key') & out.dup_key.notna()
    out['verified'] = ok & ~out.duplicate & (out.ex_cls == 'STABLE') & out.ex_case_exact.fillna(False).astype(bool) & ~out.prov_mismatch.fillna(False)
    out.to_parquet('out/exact_checks_A10.parquet')
    print(out.exact_status.value_counts().head()); print(out[ok & ~out.duplicate].ex_cls.value_counts())
    print('verified rows', int(out.verified.sum()), 'binaries', out[out.verified].source_id.nunique())
