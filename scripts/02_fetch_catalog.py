import sys, os; sys.path.insert(0, 'scripts')
from exotic_utils import tap_async
import pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor
os.makedirs('data/chunks', exist_ok=True)
cols = ("m.source_id, m.m1, m.m1_lower, m.m1_upper, m.m2, m.m2_lower, m.m2_upper, m.fluxratio, m.combination_method, "
        "t.solution_type, t.significance, t.gof, t.flags, t.period, t.period_error, t.eccentricity, t.eccentricity_error, "
        "t.parallax, t.parallax_error, t.ra, t.dec, t.inclination, t.semi_major_axis, t.semi_amplitude_primary")
NCH = 256
edges = np.linspace(0, 6.92e18, NCH + 1).astype(np.int64)
def job(k):
    p = f'data/chunks/c{k:03d}.parquet'
    if os.path.exists(p): return k, -1
    q = f"""SELECT {cols} FROM gaiadr4.nss_masses AS m JOIN gaiadr4.nss_two_body_orbit AS t ON t.source_id = m.source_id
    WHERE m.source_id >= {edges[k]} AND m.source_id < {edges[k+1]} AND m.m2 IS NOT NULL AND t.eccentricity IS NOT NULL"""
    for att in range(4):
        try:
            d = tap_async(q, max_wait=600, maxrec=2000000); d.to_parquet(p); return k, len(d)
        except Exception as ex:
            err = str(ex)[:120]
    return k, err
with ThreadPoolExecutor(6) as ex:
    for k, n in ex.map(job, range(NCH)):
        print(k, n, flush=True)
# assemble the chunks (03_clean_catalog.py reads data/catalog_raw.parquet)
import glob
paths = sorted(glob.glob('data/chunks/c*.parquet'))
missing = [k for k in range(NCH) if f'data/chunks/c{k:03d}.parquet' not in paths]
if missing:   # R2: never assemble an incomplete catalogue
    raise SystemExit(f'missing chunks {missing}: rerun this script')
parts = [pd.read_parquet(p) for p in paths]
cols = set(parts[0].columns)
assert all(set(q.columns) == cols for q in parts), 'chunk schema mismatch'
raw = pd.concat(parts, ignore_index=True)
assert not raw.duplicated().any(), 'identical rows across chunks'
raw.to_parquet('data/catalog_raw.parquet')
print('catalog_raw rows', len(raw), 'sources', raw.source_id.nunique())
