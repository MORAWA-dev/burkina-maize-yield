from pathlib import Path
import sys,json,numpy as np,pandas as pd
R=Path(__file__).parent;sys.path.insert(0,str(R/'code'));import yield_model as ym
raw=pd.read_csv(R/'data'/'bf_maize_rainfed.csv');assert len(raw)==404 and ym.labels(raw).eligible_label.sum()==387
rng=np.random.default_rng(42);rows=[]
for fnid in raw.fnid.unique():
    for y in ym.YEARS:
        for m in ym.MONTHS:rows.append(dict(fnid=fnid,year=y,month=m,ndvi=rng.uniform(.2,.7),evi=rng.uniform(.1,.5),rain=rng.uniform(5,200),temp=rng.uniform(20,35),et=rng.uniform(20,100),vi_coverage=.9))
monthly=pd.DataFrame(rows);a,cols=ym.feature_table(raw,monthly,7);assert len(cols)==10 and not any(c.endswith('_08') for c in cols);assert a.eligible.sum()==387
assert not set(a[a.split.eq('train')].fnid)&set(a[a.split.eq('joint_test')].fnid)
assert a[a.split.eq('train')].harvest_year.max()==2019
fit,score,pred,sel=ym.run(a,cols);assert len(score)==20 and len(pred)>0 and sel in score.model.values
print('Synthetic model integration passed; label support and splits:',a.groupby('split').eligible.sum().to_dict())
for p in (R/'notebooks').glob('*.ipynb'):
    n=json.loads(p.read_text());assert n['nbformat']==4
    for c in n['cells']:
        if c['cell_type']=='code':compile(''.join(c['source']).replace('%pip','# pip'),p.name,'exec')
    print('Compiled',p.name)
