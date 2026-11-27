"""Leakage-aware province-year yield hindcasts. No current area or production predictors."""
import numpy as np,pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor,HistGradientBoostingRegressor

YEARS=range(2015,2024); MONTHS=range(6,12)
WEST=['Hauts-Bassins','Cascades','Sud-Ouest']
VARS=['ndvi','evi','rain','temp','et']
def labels(raw):
    a=raw.copy();assert not a.duplicated(['fnid','harvest_year']).any()
    good=a['yield'].notna()&a.area.gt(0)&a.production.ge(0)&a.qc_flag.eq(0)
    a['eligible_label']=good;return a
def split(a):
    a=a.copy();west=a.admin_1.isin(WEST);y=a.harvest_year
    a['split']=np.select([~west&(y<=2019),~west&(y==2020),west&(y<=2020),~west&(y>=2021),west&(y>=2021)],['train','validation','spatial_test','temporal_test','joint_test'],default='invalid');assert not a.split.eq('invalid').any();return a
def feature_table(raw,monthly,cutoff):
    assert cutoff in [7,9,11]; m=monthly[monthly.month.between(6,cutoff)].copy();assert not m.duplicated(['fnid','year','month']).any()
    m[['ndvi','evi']]=m[['ndvi','evi']].where(m.vi_coverage.ge(.5),np.nan)
    p=m.pivot(index=['fnid','year'],columns='month',values=VARS).reindex(columns=pd.MultiIndex.from_product([VARS,range(6,cutoff+1)]));p.columns=[f'{v}_{k:02}' for v,k in p.columns];p=p.reset_index().rename(columns={'year':'harvest_year'})
    a=split(labels(raw)).merge(p,on=['fnid','harvest_year'],how='left',validate='one_to_one');cols=[f'{v}_{k:02}' for v in VARS for k in range(6,cutoff+1)]
    # All climate variables present, at least half of vegetation months supported. Identical rows for all models at each cutoff.
    climate=[c for c in cols if c.startswith(('rain_','temp_','et_'))];opt=[c for c in cols if c.startswith('ndvi_')]
    a['eligible']=a.eligible_label&a[climate].notna().all(axis=1)&(a[opt].notna().sum(axis=1)>=int(np.ceil(len(opt)/2)));return a,cols
def models():
    imp=lambda:SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True)
    return {'ridge':make_pipeline(imp(),StandardScaler(),Ridge(alpha=10)), 'rf':make_pipeline(imp(),RandomForestRegressor(n_estimators=300,min_samples_leaf=5,max_features=.7,random_state=42,n_jobs=2)), 'hgb':make_pipeline(imp(),HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=8,min_samples_leaf=10,l2_regularization=2,random_state=42))}
def metrics(y,p):
    y,p=np.asarray(y),np.asarray(p);n=len(y)
    if not n:return dict(n=0,bias=np.nan,mae=np.nan,rmse=np.nan,r2=np.nan)
    e=p-y;den=np.sum((y-y.mean())**2);return dict(n=n,bias=e.mean(),mae=np.abs(e).mean(),rmse=np.sqrt(np.mean(e**2)),r2=1-np.sum(e**2)/den if den>0 else np.nan)
def run(a,cols):
    t=a[a.eligible].copy();train=t[t.split=='train'];val=t[t.split=='validation'];assert len(train)>=60 and len(val)>=15,'Insufficient support; report null result.'
    mean=train['yield'].mean();province=train.groupby('fnid')['yield'].mean();fits=models();rows=[];pred=[]
    for name,model in fits.items():model.fit(train[cols],train['yield'])
    for label in ['validation','spatial_test','temporal_test','joint_test']:
        subset=t[t.split==label]
        for name in ['global_mean','province_mean',*fits]:
            yhat=np.full(len(subset),mean) if name=='global_mean' else subset.fnid.map(province).fillna(mean).to_numpy() if name=='province_mean' else np.maximum(0,fits[name].predict(subset[cols])) if len(subset) else np.empty(0)
            rows.append(dict(model=name,split=label,**metrics(subset['yield'],yhat)));pred.append(subset[['fnid','admin_1','admin_2','harvest_year','split','yield']].assign(model=name,pred=yhat))
    scores=pd.DataFrame(rows);selected=scores[scores.split.eq('validation')].sort_values(['rmse','model']).iloc[0].model
    return fits,scores,pd.concat(pred,ignore_index=True),selected
