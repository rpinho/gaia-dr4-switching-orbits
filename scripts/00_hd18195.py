import sys; sys.path.insert(0,'scripts')
from exotic_utils import tap_async
import pandas as pd; pd.set_option('display.width',250); pd.set_option('display.max_columns',100)
nb=tap_async("SELECT * FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id=5079466201014220160")
print(nb.T)
sid=int(nb.sort_values('angular_distance').source_id.iloc[0])
for t in ['nss_two_body_orbit','nss_masses']:
    d=tap_async(f"SELECT * FROM gaiadr4.{t} WHERE source_id={sid}"); print(t); print(d.T.to_string())
    d.to_csv(f'data/hd18195_{t}.csv',index=False)
