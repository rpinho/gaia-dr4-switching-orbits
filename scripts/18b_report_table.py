"""Markdown picks table for REPORT.md from out/picks_A10.csv (model flux = Gaia-secondary-dark where both bounds are 0)."""
import pandas as pd
d = pd.read_csv('out/picks_A10.csv')
L = ["| Pick | Gaia DR4 source_id | d (pc) | G | DR4 solution | e (DR4 +- 1 sigma) | P_bin (d) | orbit (inertial; Ross) | period (d) | class | model HZ time (both lit) | model S range (S_sun) | REBOUND 1,000 P_bin | tilt ~1 deg |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in d.itertuples():
    sol = f"{r.solution_type}" + (f", {r.subtype}" if isinstance(r.subtype, str) else "") + f", sig {r.significance:.0f}"
    ee = f"{r.e_dr4:.3f} +- {r.e_err:.3f}" if r.e_dr4 > 0 else ("0, not fitted" if r.subtype == 'Circular' else f"0 +- {r.e_err:.4f}")
    tilt = "survives" if r.tilt1deg_status == 'survived' else f"lost at {r.tilt1deg_t:.0f} P_bin"
    hz = f"{r.hz_frac_model:.0%} ({r.hz_frac_both_lit:.0%})" + (" *" if r.dark_secondary else "")
    L.append(f"| {r.label} | {r.source_id} | {r.dist_pc:.0f} | {r.G:.1f} | {sol} | {ee} | {r.P_d:.1f} | {r.nA}:{r.nB}; {r.nA_ross}:{r.nB_ross} | {r.period_d:,.0f} | {r.cls} | {hz} | {r.S_min:.2f}-{r.S_max:,.0f} | {r.rebound_status}, MEGNO {r.rebound_megno:.1f} | {tilt} |")
print("\n".join(L))
