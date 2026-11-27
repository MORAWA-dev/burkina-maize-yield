"""Monthly province aggregations, native product scale, cached by year/month."""
import ee,json,pandas as pd
def initialize(project):
    try:ee.Initialize(project=project)
    except ee.EEException:ee.Authenticate();ee.Initialize(project=project)
def provinces(path):
    js=json.loads(path.read_text());return ee.FeatureCollection([ee.Feature(ee.Geometry(f['geometry'],proj='EPSG:4326',geodesic=False).simplify(100),{'fnid':f['properties']['fnid']}) for f in js['features']])
def extract(fc,y,m):
    a=pd.Timestamp(y,m,1);b=a+pd.offsets.MonthBegin(1);start,end=str(a.date()),str(b.date());region=fc.geometry(1000)
    vi=ee.Image(ee.ImageCollection('MODIS/061/MOD13A3').filterDate(start,end).first());p=vi.select('NDVI').projection()
    lc=ee.Image(ee.ImageCollection('MODIS/061/MCD12Q1').filterDate('2010-01-01','2011-01-01').first()).select('LC_Type1');crop=lc.eq(12).Or(lc.eq(14)).reduceResolution(ee.Reducer.mean(),maxPixels=64).reproject(p).gte(.5).selfMask()
    good=vi.select('SummaryQA').eq(0);q=vi.select('DetailedQA');good=good.And(q.bitwiseAnd(1<<8).eq(0)).And(q.bitwiseAnd(1<<10).eq(0)).And(q.bitwiseAnd(1<<15).eq(0))
    z=vi.select(['NDVI','EVI']).multiply(.0001).rename(['ndvi','evi']);good=good.And(z.reduce(ee.Reducer.min()).gte(-.2)).And(z.reduce(ee.Reducer.max()).lte(1))
    optical=z.updateMask(good).updateMask(crop).addBands(good.unmask(0,False).updateMask(crop).rename('vi_coverage'))
    rain=ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY').filterDate(start,end);rp=ee.Image(rain.first()).select('precipitation').projection();rr=rain.select('precipitation').sum().updateMask(rain.select('precipitation').count().eq(a.days_in_month)).rename('rain').setDefaultProjection(rp)
    era=ee.Image(ee.ImageCollection('ECMWF/ERA5_LAND/MONTHLY_AGGR').filterDate(start,end).first());ep=era.select('temperature_2m').projection();et=era.select('total_evaporation_sum').multiply(-1000).rename('et');et=et.updateMask(et.gte(0));clim=era.select('temperature_2m').subtract(273.15).rename('temp').addBands(et)
    def reduce(im,pr,cols):
        reducer=ee.Reducer.mean().setOutputs(cols) if len(cols)==1 else ee.Reducer.mean()
        reg=im.reduceRegions(collection=fc,reducer=reducer,crs=pr,tileScale=4)
        items=reg.map(lambda f:ee.Feature(None,f.toDictionary(['fnid',*cols]))).getInfo()['features'];df=pd.DataFrame([f['properties'] for f in items]).reindex(columns=['fnid',*cols]);assert len(df)==45 and df.fnid.is_unique;return df
    o=reduce(optical,p,['ndvi','evi','vi_coverage']);r=reduce(rr,rp,['rain']);e=reduce(clim,ep,['temp','et']);assert r.rain.notna().all() and r.rain.ge(0).all(),'Rainfall extraction incomplete';return o.merge(r,on='fnid',validate='one_to_one').merge(e,on='fnid',validate='one_to_one').assign(year=y,month=m)
