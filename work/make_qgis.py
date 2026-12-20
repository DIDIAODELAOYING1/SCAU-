"""Build a portable QGIS 3 project and smoke-test it with the QGIS renderer.

Run in the project root with the Python interpreter bundled with QGIS.
The optional folder argument is for testing with a second set of GeoJSON files.
"""
import os
import re
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path.cwd().resolve()
FOLDER = (ROOT / (sys.argv[1] if len(sys.argv) > 1 else 'outputs/GIS')).resolve()
PROJECT = FOLDER / '五山校区.qgz'
PREVIEW = ROOT / 'work/qgis_test.png'
PROFILE = ROOT / 'work/qgis_profile'
PROFILE.mkdir(parents=True, exist_ok=True)
os.environ.update(TEMP=str(PROFILE), TMP=str(PROFILE),
                  QGIS_CUSTOM_CONFIG_PATH=str(PROFILE), QT_QPA_PLATFORM='offscreen',
                  QGIS_AUTH_DB_DIR_PATH=str(PROFILE), QGIS_DISABLE_MESSAGE_HOOKS='1')

from qgis.PyQt.QtCore import QSettings, QSize
from qgis.PyQt.QtGui import QColor, QFont, QFontDatabase
from qgis.core import (
    Qgis, QgsApplication, QgsProject, QgsVectorLayer, QgsRasterLayer, QgsCoordinateReferenceSystem,
    QgsCoordinateTransform, QgsReferencedRectangle, QgsPalLayerSettings, QgsTextFormat,
    QgsTextBufferSettings, QgsVectorLayerSimpleLabeling, QgsSingleSymbolRenderer,
    QgsCategorizedSymbolRenderer, QgsRendererCategory, QgsLineSymbol, QgsFillSymbol,
    QgsFeatureRequest, QgsMarkerSymbol, QgsMapSettings, QgsMapRendererParallelJob, QgsSettings,
)

TITLE = '华南农业大学 · 五山校区'
LAYERS = {
    'frame': '矩形底座', 'outerland': '周边地表与水系',
    'streets': '周边街道', 'neighborhood': '校外建筑',
    'boundary': '校区范围', 'landscape': '地表覆盖', 'water': '水系',
    'roads': '道路与步道', 'buildings': '建筑轮廓',
    'transport': '快速路与跨线桥', 'courts': '运动场与球场', 'entrances':'院楼入口方向（推定）', 'landmarks': '校园地标'
}
ATTRS = {
    'name': '名称', 'kind': '类型', 'osm_id': 'OSM 编号', 'levels': '层数',
    'height_m': '模型高度（米）', 'height_src': '高度依据', 'width_m': '模型宽度（米）',
    'bridge': '地图桥梁标识', 'layer':'地图层级', 'ref':'道路编号', 'lanes':'参考车道数',
}
BACKGROUND = QColor('#f5f5ef')


def fill(color, outline=None, width=0.13):
    return QgsFillSymbol.createSimple({
        'color': color, 'outline_color': outline or color, 'outline_width': str(width),
        'outline_style': 'solid' if outline else 'no', 'joinstyle': 'round',
    })


def road(width, color='#fffef5'):
    symbol = QgsLineSymbol.createSimple({'line_width': str(width), 'line_color': color,
                                         'capstyle': 'round', 'joinstyle': 'round'})
    symbol.setOutputUnit(Qgis.RenderUnit.MapUnits)
    return symbol


def categorized(field, classes):
    return QgsCategorizedSymbolRenderer(field, [
        QgsRendererCategory(value, symbol, label) for value, label, symbol in classes
    ])


def labels(layer):
    text = QgsTextFormat()
    font = QFont('Microsoft YaHei')
    font.setWeight(63)
    text.setFont(font)
    text.setSize(10)
    text.setColor(QColor('#193a35'))
    halo = QgsTextBufferSettings()
    halo.setEnabled(True)
    halo.setSize(0.85)
    halo.setColor(QColor('#fffef8'))
    halo.setOpacity(0.95)
    text.setBuffer(halo)
    pal = QgsPalLayerSettings()
    pal.fieldName = 'name'
    pal.placement = QgsPalLayerSettings.OrderedPositionsAroundPoint
    pal.offsetType = QgsPalLayerSettings.FromSymbolBounds
    pal.dist = 0.8
    pal.priority = 9
    pal.setFormat(text)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(pal))
    layer.setLabelsEnabled(True)


def style(layer, key):
    if key=='frame':
        renderer=QgsSingleSymbolRenderer(fill('#f2f1e9','#677f72',.48))
    elif key=='outerland':
        renderer=categorized('kind',[(v,v,fill(c)) for v,c in [('lake','#b2cdcf'),('grass','#dce4ce'),('wood','#c5d9c7'),('pitch','#d1dcd3'),('farmland','#d3cd79')]])
    elif key == 'neighborhood':
        renderer = QgsSingleSymbolRenderer(fill('#dce0dc','#b3bfba',.10))
    elif key == 'streets':
        renderer = QgsSingleSymbolRenderer(road(5,'#d3d5cd'))
    elif key == 'transport':
        renderer = categorized('kind', [
            ('motorway', '快速路主线', road(12,'#78878c')),
            ('ramp', '匝道', road(6,'#9a9fa0')),
            ('artery', '接驳道路', road(7,'#c4ada0')),
            ('zijing', '紫荆桥', road(17,'#bc693d')),
        ])
    elif key == 'boundary':
        renderer = QgsSingleSymbolRenderer(fill('#e3ebd6', '#6e9883', 0.35))
    elif key=='entrances':
        renderer=QgsSingleSymbolRenderer(road(2.2,'#c23b46'))
    elif key=='courts':
        renderer=categorized('sport',[(k,n,fill(c,'#fff7db',.27)) for k,n,c in [('track','田径场','#d67661'),('soccer','足球场','#5ca472'),('stand','看台','#5d7781'),('basketball','篮球场','#bc6951'),('volleyball','排球场','#36a4a3'),('tennis','网球场','#6093c9'),('pickleball','匹克球场','#d87da5'),('badminton','羽毛球场','#798b46')]])
    elif key == 'landscape':
        renderer = categorized('kind', [
            ('wood', '林地', fill('#a9cbb0')),
            ('grass', '草地', fill('#c7dfaa')),
            ('farmland', '农田', fill('#e1dca4')),
            ('pitch', '球场', fill('#9ccead', '#fdf8ee')),
            ('track', '跑道', fill('#e2977c', '#fcf5ea')),
            ('plaza', '广场', fill('#e1d9c8')),
            ('', '其他地表', fill('#d9e2cb')),
        ])
    elif key == 'water':
        renderer = QgsSingleSymbolRenderer(fill('#86c7ce', '#61abb2', 0.15))
    elif key == 'roads':
        renderer = categorized('kind', [
            (['motorway', 'trunk', 'primary', 'secondary', 'tertiary'], '主干道', road(10)),
            (['residential', 'unclassified', 'living_street'], '校内道路', road(7.5)),
            (['service', 'track'], '支路', road(4.5)),
            (['pedestrian', 'footway', 'path', 'steps', 'cycleway'], '慢行道路', road(2.6)),
            ('', '其他道路', road(3)),
        ])
    elif key == 'buildings':
        expr = ('CASE WHEN "height_m" > 30 THEN 3 WHEN "height_m" > 15 THEN 2 '
                'WHEN "height_m" > 0 THEN 1 ELSE 0 END')
        renderer = categorized(expr, [
            (1, '模型高度 ≤ 15 m', fill('#f3d5b4', '#bd896d')),
            (2, '模型高度 15–30 m', fill('#e3a078', '#b26f4c')),
            (3, '模型高度 > 30 m', fill('#b7614a', '#914531')),
            (0, '高度未标注', fill('#dfd4c9', '#ab9c91')),
        ])
    else:
        symbol = QgsMarkerSymbol.createSimple({
            'name': 'circle', 'color': '#075647', 'size': '3.0',
            'outline_color': '#fffef8', 'outline_width': '0.55',
        })
        renderer = QgsSingleSymbolRenderer(symbol)
        labels(layer)
    if key=='transport':
        renderer.setOrderBy(QgsFeatureRequest.OrderBy([QgsFeatureRequest.OrderByClause('"layer"',True)]))
        renderer.setOrderByEnabled(True)
    layer.setRenderer(renderer)
    layer.setDisplayExpression('coalesce(nullif("name",\'\'), "kind", to_string($id))')
    for field, label in ATTRS.items():
        idx = layer.fields().lookupField(field)
        if idx >= 0:
            layer.setFieldAlias(idx, label)


def build(project):
    project.clear()
    project.setFileName(str(PROJECT))
    project.setFilePathStorage(Qgis.FilePathType.Relative)
    project.setTitle(TITLE)
    project.setCrs(QgsCoordinateReferenceSystem('EPSG:32649'))
    project.setBackgroundColor(BACKGROUND)
    project.setSelectionColor(QColor('#fa485d'))
    meta = project.metadata()
    meta.setAuthor('SCAU Campus Model')
    meta.setAbstract('五山校区三维沙盘的地理底图。建筑高度含推估值，供展示参考。'
                     ' © OpenStreetMap contributors · https://www.openstreetmap.org/copyright')
    project.setMetadata(meta)
    totals = {}
    for key, title in LAYERS.items():
        path = FOLDER / (key + '.geojson')
        layer = QgsVectorLayer(str(path), title, 'ogr')
        if not layer.isValid() or layer.featureCount() < 1:
            raise RuntimeError('Invalid or empty layer: ' + str(path))
        if layer.crs().authid() != 'EPSG:4326':
            raise ValueError(f'{key} CRS is {layer.crs().authid()}')
        style(layer, key)
        totals[title] = layer.featureCount()
        project.addMapLayer(layer)
        if key == 'frame':
            tf = QgsCoordinateTransform(layer.crs(), project.crs(), project)
            bounds = tf.transformBoundingBox(layer.extent())
            bounds.scale(1.04)
            project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(bounds, project.crs()))
    # Toggle a georeferenced window above the vector basemap for comparison.
    for filename in sorted(FOLDER.glob('S2*_L2A.tif')):
        date=filename.stem.split('_')[2]
        image=QgsRasterLayer(str(filename),'Sentinel-2 · '+date+' · 10 m')
        if not image.isValid() or image.crs().authid()!='EPSG:32649':
            raise RuntimeError(str(filename))
        image.renderer().setOpacity(.80)
        project.addMapLayer(image,False)
        project.layerTreeRoot().insertLayer(2,image).setItemVisibilityChecked(False)
    # Keep GeoJSON links relative and omit local Windows user names.
    with tempfile.TemporaryDirectory(dir=PROFILE) as tmp:
        archive_path = Path(tmp) / PROJECT.name
        if not project.write():
            raise IOError(project.error())
        with zipfile.ZipFile(PROJECT) as source, zipfile.ZipFile(
            archive_path, 'w', compression=zipfile.ZIP_DEFLATED
        ) as output:
            for item in source.namelist():
                data = source.read(item)
                if item.endswith('.qgs'):
                    data = re.sub(rb' saveUser(?:Full)?="[^"]*"', b'', data)
                output.writestr(item, data)
        archive_path.replace(PROJECT)
    return totals


def check(project, totals):
    project.clear()
    with zipfile.ZipFile(PROJECT) as archive:
        doc = ET.fromstring(archive.read(next(s for s in archive.namelist() if s.endswith('.qgs'))))
        sources = [e.text for e in doc.findall('projectlayers/maplayer/datasource')]
        assert len(sources) == len(LAYERS)+len(list(FOLDER.glob("S2*_L2A.tif"))) and all(s.startswith('./') for s in sources), sources
    if not project.read(str(PROJECT)):
        raise RuntimeError(project.error())
    layers = project.layerTreeRoot().layerOrder()
    assert project.crs().authid() == 'EPSG:32649'
    assert all(q.isValid() for q in layers)
    assert all(not project.layerTreeRoot().findLayer(q.id()).isVisible() for q in layers if isinstance(q,QgsRasterLayer))
    layers=[q for q in layers if isinstance(q,QgsVectorLayer)]
    assert [l.name() for l in layers] == list(reversed(LAYERS.values()))
    assert all(l.isValid() and l.featureCount() == totals[l.name()] for l in layers)
    assert layers[0].labelsEnabled()
    settings = QgsMapSettings()
    settings.setDestinationCrs(project.crs())
    settings.setTransformContext(project.transformContext())
    settings.setBackgroundColor(project.backgroundColor())
    settings.setLayers(layers)
    extent = project.viewSettings().defaultViewExtent()
    settings.setExtent(extent)
    settings.setOutputSize(QSize(1920, round(1920 * extent.height() / extent.width())))
    settings.setOutputDpi(132)
    job = QgsMapRendererParallelJob(settings)
    job.start()
    job.waitForFinished()
    if job.errors():
        raise RuntimeError([e.message for e in job.errors()])
    image = job.renderedImage()
    if image.isNull() or not image.save(str(PREVIEW)):
        raise IOError('Map preview could not be saved')
    print('QGIS', Qgis.QGIS_VERSION, project.crs().authid(), 'relative paths', sources)
    print('Visible labels', len(job.takeLabelingResults().allLabels()), 'features', totals)
    print('Project', PROJECT, 'preview', PREVIEW)


def main():
    QSettings.setDefaultFormat(QSettings.IniFormat)
    QSettings.setPath(QSettings.IniFormat, QSettings.UserScope, str(PROFILE))
    if os.environ.get('QGIS_PREFIX_PATH'):
        QgsApplication.setPrefixPath(os.environ['QGIS_PREFIX_PATH'], True)
    app = QgsApplication([], False, str(PROFILE) + '/', 'external')
    app.initQgis()
    for font in ('msyh.ttc', 'msyhbd.ttc'):
        path = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / font
        if path.is_file():
            QFontDatabase.addApplicationFont(str(path))
    QgsSettings().setValue('/qgis/anonymize_saved_projects', True)
    project = QgsProject.instance()
    try:
        check(project, build(project))
    finally:
        project.clear()
        app.exitQgis()


if __name__ == '__main__':
    main()
