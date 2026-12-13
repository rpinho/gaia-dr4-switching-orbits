"""FREEZE §5 catalog cuts."""
import pandas as pd, numpy as np
d = pd.read_parquet('data/catalog_raw.parquet')
match = {'ASTROSPECTROSB1_M1':'AstroSpectroSB1','ORBITAL_SB1_M1':'Orbital','ORBITAL_LIA_M1':'Orbital','ORBITAL_M1':'Orbital',
         'SB2_M1':'SB2','ECLIPSINGSPECTROSB1_M1':'EclipsingSpectroSB1','ASTROSPECTROSB2':'AstroSpectroSB2','ECLIPSING_SB1_M1':'EclipsingBinary',
         'ORBITAL_SB2':'Orbital','ECLIPSINGSPECTROSB2':'EclipsingSpectroSB2','VIMO_M2':'VIMO','ECLIPSING_SB2':'EclipsingBinary','VIMO_M1':'VIMO','PAIR_M1':'Orbital'}
d['match'] = d.solution_type == d.combination_method.map(match)
d = d.sort_values(['source_id', 'match', 'significance'], ascending=[True, False, False]).drop_duplicates('source_id')
n0 = len(d)
d['M1'] = np.maximum(d.m1, d.m2); d['M2'] = np.minimum(d.m1, d.m2)
d['mu'] = d.M2 / (d.M1 + d.M2)
d['poe'] = d.parallax / d.parallax_error
cut = (d.eccentricity <= 0.80) & (d.mu >= 0.010) & (d.poe >= 10) & (d.M2 >= 0.08)
print('unique sources', n0, 'after cuts', cut.sum())
for c, m in [('e<=0.8', d.eccentricity <= 0.8), ('mu>=0.01', d.mu >= 0.01), ('poe>=10', d.poe >= 10), ('M2>=0.08', d.M2 >= 0.08)]:
    print(' fail', c, (~m).sum())
c = d[cut].copy()
c['dist_pc'] = 1000 / c.parallax
c['a_au'] = ((c.M1 + c.M2) * (c.period / 365.25) ** 2) ** (1 / 3)
c.to_parquet('data/catalog_clean.parquet')
print(c[['mu','eccentricity','period','a_au','dist_pc']].describe().to_string())
print('solution match fraction', c.match.mean())
