"""Create a portable QGIS project and A3 layout from the held-out 2022 GeoPackage."""
import os, sys
from pathlib import Path
mac=Path('/Applications/QGIS.app/Contents/Resources/qgis')
if mac.is_dir(): os.environ.setdefault('PROJ_DATA',str(mac/'proj'))
from qgis.core import *
from qgis.PyQt.QtGui import QColor,QFont
from qgis.PyQt.QtCore import Qt
out=Path(__file__).resolve().parent/'qgis'
app=QgsApplication([],False)
if mac.is_dir(): app.setPrefixPath(str(mac),True)
app.initQgis();p=QgsProject.instance();crs=QgsCoordinateReferenceSystem('EPSG:32630');p.setCrs(crs)
greens=['#ffffcc','#c2e699','#78c679','#31a354','#006837'];div=['#2166ac','#92c5de','#f7f7f7','#f4a582','#b2182b']
def symbol(color):return QgsFillSymbol.createSimple({'color':color,'outline_color':'#8c9693','outline_width':'0.15'})
def layer(field,title,edges,colors):
    l=QgsVectorLayer(str(out/'yield_2022.gpkg')+'|layername=yield_2022',title,'ogr');assert l.isValid() and l.featureCount()==45
    root=QgsRuleBasedRenderer.Rule(None)
    rule=QgsRuleBasedRenderer.Rule(symbol('#dedede'));rule.setFilterExpression(f'"{field}" IS NULL');rule.setLabel('No paired data');root.appendChild(rule)
    for i,c in enumerate(colors):
        rule=QgsRuleBasedRenderer.Rule(symbol(c));op='>=' if i==0 else '>';rule.setFilterExpression(f'"{field}" {op} {edges[i]} AND "{field}" <= {edges[i+1]}');rule.setLabel(f'{edges[i]:.2f} to {edges[i+1]:.2f}');root.appendChild(rule)
    l.setRenderer(QgsRuleBasedRenderer(root));p.addMapLayer(l);p.layerTreeRoot().findLayer(l.id()).setItemVisibilityChecked(False);return l
yedges=[0,.5,1,1.5,2,2.5];eedges=[-.8,-.48,-.16,.16,.48,.8]
layers=[layer('yield','Reference yield',yedges,greens),layer('pred','Held-out hindcast',yedges,greens),layer('error','Prediction minus reference',eedges,div)]
extent=QgsCoordinateTransform(layers[0].crs(),crs,p).transformBoundingBox(layers[0].extent());extent.scale(1.08);p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent,crs));p.layerTreeRoot().findLayer(layers[1].id()).setItemVisibilityChecked(True)
layout=QgsPrintLayout(p);layout.initializeDefaults();layout.setName('2022 maize yield hindcast');layout.pageCollection().pages()[0].setPageSize('A3',QgsLayoutItemPage.Landscape)
def place(it,x,y,w,h):layout.addLayoutItem(it);it.attemptMove(QgsLayoutPoint(x,y));it.attemptResize(QgsLayoutSize(w,h));return it
def label(s,x,y,w,h,size=11,bold=False):
    it=QgsLayoutItemLabel(layout);it.setText(s);it.setMargin(0);f=QFont('Helvetica Neue');f.setPointSizeF(size);f.setBold(bold);it.setFont(f);it.setFontColor(QColor('#173c42'));it.setVAlign(Qt.AlignVCenter);return place(it,x,y,w,h)
def box(x,y,w,h,c):
    it=QgsLayoutItemShape(layout);it.setShapeType(QgsLayoutItemShape.Rectangle);it.setSymbol(QgsFillSymbol.createSimple({'color':c,'outline_style':'no'}));return place(it,x,y,w,h)
label('Rainfed maize yield | Burkina Faso, 2022',10,7,400,13,23,True)
label('Retrospective November random forest | province-level holdouts | HarvestStat v1.2 boundaries',10,22,400,9,12)
for i,l in enumerate(layers):
    x=10+i*134;label(l.name(),x,37,130,8,14,True);it=QgsLayoutItemMap(layout);place(it,x,48,128,103);it.setCrs(crs);it.setLayers([l]);it.setKeepLayerSet(True);it.storeCurrentLayerStyles();it.setKeepLayerStyles(True);it.zoomToExtent(extent);it.setFrameEnabled(True);it.setFrameStrokeColor(QColor('#bac6c3'))
    if i==0:ref=it
    edges,cols=(yedges,greens) if i<2 else (eedges,div)
    label('t/ha',x,155,18,7,10,True)
    for j,c in enumerate(cols):
        box(x+j*24,165,24,5,c);label(f'{edges[j]:g}',x+j*24,171,24,6,9)
    label(f'{edges[-1]:g}',x+119,171,10,6,9)
box(10,184,6,6,'#dedede');label('No paired data (2 provinces)',19,183,120,8,10)
label('43 of 45 provinces mapped | 34 temporal, 9 joint holdouts',10,199,400,10,16,True)
label('November model performance across all held-out years',10,214,400,8,12,True)
for i,(name,metric,n) in enumerate([('Spatial','0.461 t/ha',50),('Temporal','0.415 t/ha',91),('Joint','0.311 t/ha',23)]):
    x=10+134*i;label(name,x,226,125,7,11,True);label(f'RMSE {metric} | n={n}',x,235,125,9,12)
label('Geographic transfer is weak: negative spatial and joint R². Climate-only is competitive with fusion.',10,251,400,8,12,True)
label('Ibrahim Kabore | November 2026 | HarvestStat, MODIS, CHIRPS, ERA5-Land | UTM 30N',10,269,400,8,10)
label('Hindcast, not operational forecast. No farm-level yield validation. Grey means no paired observation.',10,280,400,8,10)
p.layoutManager().addLayout(layout);layout.setReferenceMap(ref);p.setFilePathStorage(Qgis.FilePathType.Relative);p.setFileName(str(out/'Burkina_Maize_Yield.qgz'));assert p.write()
e=QgsLayoutExporter(layout);im=QgsLayoutExporter.ImageExportSettings();im.dpi=300;pdf=QgsLayoutExporter.PdfExportSettings();pdf.dpi=300
assert e.exportToImage(str(out/'Burkina_Maize_Yield.png'),im)==QgsLayoutExporter.Success
assert e.exportToPdf(str(out/'Burkina_Maize_Yield.pdf'),pdf)==QgsLayoutExporter.Success
print('Exported',len(p.mapLayers()),'layers')
