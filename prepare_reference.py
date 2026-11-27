"""Extract matching, versioned Burkina Faso data from HarvestStat v1.2."""
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np
r=Path(__file__).parent/'data'
df=pd.read_csv(r/'harveststat_v1.2.csv',low_memory=False)
bf=df[(df.country_code=='BF')&(df['product']=='Maize')].copy()
bf.to_csv(r/'bf_maize_all_records.csv',index=False)
ref=bf[(bf.season_name=='Main')&(bf.crop_production_system=='Rainfed (PS)')&bf.harvest_year.between(2015,2023)].copy()
assert len(ref)==404 and ref.fnid.nunique()==45 and not ref.duplicated(['fnid','harvest_year']).any()
ref.to_csv(r/'bf_maize_rainfed.csv',index=False)
g=gpd.read_file(r/'harveststat_v1.2.gpkg');g=g[g.country_code=='BF'].to_crs(4326);g=g[g.fnid.isin(ref.fnid)].copy()
assert len(g)==45 and g.fnid.is_unique and set(g.fnid)==set(ref.fnid) and g.geometry.is_valid.all()
g[['fnid','admin_1','admin_2','geometry']].to_file(r/'bf_provinces.geojson',driver='GeoJSON')
ok=ref['yield'].notna()&ref.area.gt(0)&ref.production.ge(0)&ref.qc_flag.eq(0)
assert np.allclose(ref.loc[ok,'yield'],ref.loc[ok,'production']/ref.loc[ok,'area'],rtol=1e-6,atol=1e-8)
print('Rainfed records',len(ref),'valid',ok.sum(),'provinces',len(g));print(ref.assign(valid=ok).groupby('harvest_year').valid.agg(['size','sum']))
