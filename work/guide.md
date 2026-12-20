# 华南农业大学 · 五山校园沙盘

打开 `五山校园沙盘.html`，用新版 Edge 或 Chrome 即可离线浏览。模型、地图和 Three.js 都在文件内。打开资料链接时才需要联网。设备需支持 WebGL 2。

## 运动场和球场

点右上方跑道图标「运动场与球场」。选一座运动场，点详情卡的「看台」看近景，点「看全场」返回。也可以按球类筛选，选中某一片场地定位。直接在网页地址末尾添加 `#sports` 可让目录在打开时显示。

| 运动场 | 建议观察的位置 |
| --- | --- |
| 泰山 | 西侧主席台的白色弧形桁架、分色座席，红跑道两端的蓝色内区与南端投掷区。 |
| 华山 | 西侧分段看台和三座小棚，北端的跳高垫与深绿色条纹草坪。 |
| 六一（燕山） | 北弯道内的单片篮球场，东侧阶梯看台、围网和白色屏板。 |
| 启林南 | 蓝跑道、红色半圆区、西侧的绿色阶梯与东侧的计分屏和跳远道。 |

参考[华农体育学院场馆实景](https://tyb.scau.edu.cn/tycg/list.htm)及[校园建设整体提升工程项目建议书第 125 至 133 页](https://gf.gzggzy.cn/gz2/M00/43/51/CsUnsmbNkw6Aa-moAZvdJAzI81k615.pdf?fileId=8a45a731910207320191930672b8710a&attname=华南农业大学校园建设整体提升工程项目建议书-（审定稿）1226——盖章版.pdf#page=125)。[泰山主席台](https://www.openstreetmap.org/way/205495150)按看台重建。华山、启林南西侧各有一处附属建筑轮廓已并入看台，原记录保留在 GIS 的 `buildings.geojson`，可查看 `review` 字段。

球场目录列出 34 片篮球场（含一个半场）、12 片网球场、6 片排球场、3 片羽毛球场和 15 片匹克球场。模型配有 67 副篮架、36 张球网、97 组投光灯、590 根围网立柱和 32 张长凳。场号为沙盘内的查找编号。场线、器材、看台尺寸及局部场地边界均有简化。

`GIS/courts.geojson` 有 82 条记录，其中 70 片球场可按 `court_id` 查找，13 片缺少独立的 OSM 轮廓，根据校方图文补绘。启林北一组原标为羽毛球场。建议书修缮数为 14 片，沙盘按航拍里的两排各六片与横排三片展示，可兼用的场地仍需现场核实。泰山两片排球场缺少足够的定位依据，未另行添加。详情见 `source` 和 `review` 字段。

## 两座院楼的入口

- [生命科学学院](https://life.scau.edu.cn/10056/list.htm)的入口设在北立面西段。沿景石旁的宽台阶穿过白色题名塔楼旁的架空连廊，可看到院内的门厅。
- [农学院](https://nxy.scau.edu.cn/xygk_17945/list.htm)按[院楼实景](https://nxy.scau.edu.cn/nxyenglish/main.htm)改为八层红砖楼，保留两个天井、两座弧形玻璃楼梯间和北翼屋顶的红色院名。结合永根路与昭阳湖的位置，门厅暂放在东立面。
- 两处都参考了[华农校友刊第 97、108 页](https://scauxyh.scau.edu.cn/_upload/article/files/e2/7f/cdd05f964b84a82e10ce0f14b38b/e544cc81-16ef-4417-b7d6-432bda95c365.pdf#page=108)、地图道路与 [Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 的目视对照。入口位置与朝向由照片和道路关系推定，尚无实测坐标。`GIS/entrances.geojson` 记录两条从门厅指向道路的线。步行测距以台阶前的位置就近匹配路网，未计入门厅至路网的接入段。

## GeoNeMo 影像核查

用 [NVIDIA GeoNeMo 影像检索工具](https://github.com/NVIDIA/GeoNeMo/tree/d7d7f93cc6d8f9fb28ed6e3d832c229bd32e9d81/skills/skills/geonemo-imagery-discovery) 的 `select_region_footprints.py` 对照 [Earth Search 的 Sentinel-2 L2A 目录](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a)。查询范围为东经 113.332 至 113.374、北纬 23.148 至 23.174，时段为 2026 年 8 月 1 日至 12 月 17 日。返回的 33 景影像均与四座运动场和两座院楼的六个范围相交。

按整景云量排序，选取 2026 年 10 月 7 日及 11 月 29 日的真彩色影像，按原生分辨率裁出两幅 402 × 242 像素的 GeoTIFF。在 QGIS 图层面板中可分别勾选两期底图。用 `verify_raster_overlap.py` 检查两幅影像，分析网格内有效像元覆盖重合率为 100%。`GeoNeMo-coverage.json` 包含源文件链接、校验值、各区域的像元数、场内与跑道附近的颜色中位数。

每个像元覆盖约 10 米 × 10 米，可辅助比较操场整体色块。有效掩膜重合不代表地物精确配准，也不能排除云层或判断门的位置。影像来源为 [Copernicus Sentinel-2](https://dataspace.copernicus.eu/data-collections/copernicus-sentinel-missions/sentinel-2)。Contains modified Copernicus Sentinel data (2026).

完整工程在 `work/geonemo` 中保留检索记录、两幅裁片和 GeoNeMo 脚本及许可。默认从本地复核。如需补齐缺失的裁片，可给 `geo_check.py` 增加 `--fetch` 参数，按已归档的目录记录向公开影像库取数。

## 看建筑和渲染图

点击右上角学士帽「学院与教学楼」，可从六张缩略图直达教一至教六，或按 26 个教学单位查找相应院楼。共用楼宇的单位会定位到同一栋楼。还可以直接搜「教四」「软件学院」「农林讲习所」「启林北试验田」。

在农学院、生命科学学院、荷园、芷园、莘园的详情卡里，点击「看入口」可拉近查看门厅，再点「看全楼」返回。点击「俯视」可以对照道路方向。

右上角图片按钮「建筑图集」提供 57 张 Blender 渲染。用左右键或右侧目录切换，点击大图可收起目录，再点一次恢复。按「定位到沙盘」回到同一地点的三维视角。也可先搜建筑，在详情中点「看渲染图」。图集最后一张是整个矩形沙盘。

建议先看第 1 至 5 张，依次是行政楼正面和侧面、南门牌坊、奥冠三馆及树伞广场。第 6、7 张是农林讲习所门楼和启林北试验田。第 8 至 17 张可对照六座饭堂，其中芷园、莘园、荷园和稻香园另有入口或外廊近景。第 18 至 20 张是紫荆桥、5 号楼与红满堂。第 21 至 26 张展示教一至教六，第 27 至 45 张展示另外 19 处院楼和楼群，第 46 至 49 张是泰山、华山、六一与启林南运动场。第 50、51 张是农学院与生命科学学院的入口。第 52 至 56 张可对照看台与启林北球场，第 57 张是校区全景。

## 紫荆桥和华南快速

点击底部「紫荆桥」，可见树木园南侧至泰山的车道、两侧自行车棚和桥下华南快速。点卡片中的「北侧高架」，切换至主区与启林之间的华南快速高架和匝道，点「紫荆桥」可返回。用右键平移，沿道路继续查看。顶部图层菜单可以分别隐藏周边建筑、周边街道、快速路与紫荆桥。

点击空白搜索框会列出推荐地点。搜索「树木园林荫径」「林风亭」「二十四节气广场」「狮头喷水池」「行政楼前紫荆林」「西园饭堂」「华农酸奶文化馆」可逐处查看。选中地标后仍可旋转和放大。

## 漫游与操作

点击「校园漫游」开始 28 站导览。南门看牌坊和校名，奥冠看三座场馆之间的连廊和树伞，行政楼看六处绿瓦屋面与两侧退台，5号楼看朝西的门廊与院落。可暂停、前后切换，或搜索「红满堂」「天文台」「农学院」「教四」等地点。

| 操作 | 用法 |
| --- | --- |
| 调整观察角度 | 拖动旋转，右键或 Shift 加拖动平移，滚轮缩放。触屏单指旋转、双指平移和缩放。双击地面拉近。 |
| 识别建筑 | 点选模型或标签查看名称、参考高度及来源。按 / 开始搜索，Esc 退出。 |
| 记录本校常用叫法 | 详情内点「改名」，原名和新名都可搜索。使用右下角信息按钮导出、导入个人地名。浏览器可能按本地路径隔离存储，换设备或移动网页前请导出。 |
| 在不同区域切换 | 下方可选全校、主区、华山、六一、启林和泰山。放大后可点击左上角小地图定位。指北针恢复北向，右侧有俯视、回全校和截图按钮。 |
| 步行测距 | 在两个下拉菜单选起终点，或依次点选地点。可从建筑卡片点「从这出发」。按约每分钟 75 米估时。 |
| 图层和暮色 | 顶部图层菜单可以控制建筑、树木、水域、道路、运动场、草地和地名，也可切换建筑高度配色。月亮按钮切换模拟暮色。 |

## 文件和范围

- `五山校园.blend` 是 Blender 5.3 原生工程，分层保存 741 个网格、939 个材质和 53 个相机。11 号机位对准紫荆桥，12 号机位对准北侧高架，13 至 18 号对应六座饭堂，19 号对准树伞广场。20、21 号是农林讲习所门楼和试验田，22 至 27 号是教一至教六，28 至 46 号是院楼，47 号是校友会，48 至 51 号是华山、六一、泰山和启林南运动场，52、53 号是农学院与生命科学学院的入口。相机编号和图集顺序各自独立。校外体块分组合并，校内建筑按对象编辑，属性保留名称来源、高度依据和数据 ID。地面附属物按图层合并。选定相机后可在 Blender 中用 Ctrl + 数字键盘 0 切换机位。
- `五山校园.glb` 是带材质的静态交换模型，包含 1,994,614 个三角形。网页从同一套几何数据生成，单独实现点选、标注、漫游、测距和日夜着色。更改 Blender 工程不会自动写回网页。
- `GIS/五山校区.qgz` 配有 13 个相对路径 GeoJSON 图层和两期可切换的 Sentinel-2 影像，含 66 个校园地标。`frame.geojson` 是矩形展示范围，`boundary.geojson` 是校园轮廓。`neighborhood.geojson`、`streets.geojson`、`transport.geojson` 和 `outerland.geojson` 分别记录校外建筑、周边街巷、快速路及跨线桥和校外景观。复制时保留整个 GIS 文件夹。工程使用 WGS 84 / UTM zone 49N，EPSG 32649。GeoJSON 保存经纬度，EPSG 4326。Blender 场景以 (740899, 2563289) 为投影原点，X 向东、Y 向北、Z 向上，单位米。glTF 采用 Y 向上。
- `预览/建筑总览.png` 将九个地点并排列出，对应的排版文件是 `work/showcase.html`。另有 `六座教学楼.png`、`学院院楼.png`、`入口与试验田.png`、`四座运动场.png`、`看台与球场.png`、`两座院楼入口.png` 六张对照图。`预览` 目录还收录了交互截图与 57 张 Blender Cycles 渲染。行政楼正面、南门、奥冠和矩形全景为 3840 × 2160，17 张院楼图为 2048 × 1152，两座修订院楼、运动场与球场、院楼入口、六座教学楼、农林讲习所门楼、试验田和莘园、荷园入口近景为 2560 × 1440，其他为 3200 × 1800。本次使用 RTX 5060 Laptop GPU 和 OptiX，每张最多 20 次采样，教学楼、院楼和运动场最多 14 次采样，完成后降噪。网页内嵌同分辨率的 JPEG。完整压缩包还包含 `work` 目录，可按重建说明调整场景生成规则。

三个地块采用 [OSM 校园关系 12384400](https://www.openstreetmap.org/relation/12384400)，合计约 2.56 平方公里。展示底座覆盖东西 4,000 米、南北 2,400 米的矩形，面积 9.6 平方公里，保留通往泰山的紫荆桥、通往启林的接驳段和南门外环岛。底座边缘仅供展示，不能当成权属边界或校园实测红线。

### 如何理解数据

| 项目 | 范围和限制 |
| --- | --- |
| 建筑 | 670 条记录包括沿用参考项目 ID 的 292 条 OSM 建筑和 377 条 Overture Maps 建筑，以及根据 OSM 地点补绘的稻香园。稻香园门前 3 条轮廓与照片显示的空场冲突，GIS 用 `review` 字段标记，三维场景未拉伸。五山地铁站的地下轮廓保留在 GIS，网页和立体模型仅显示 A 口。 |
| 校外建筑 | 2,595 个简化体块，其中 246 个取自 OSM，2,349 个取自 Overture Maps。按校园边界、底座范围、道路和已有建筑筛除重复或冲突轮廓。缺少楼层和高度时按面积粗估，不设门窗和单栋详情。底图覆盖不完整，留白不等于空地。 |
| 名称 | 25 个 OSM 名称、137 个按地址组织的名称、5 个与相邻地点匹配的名称、56 个经校方资料和地图对照的名称。447 条仍用模型编号。学院等地点可一楼多用，附近地点匹配和楼号归属需要实地确认。 |
| 高度 | 4 条直接用 OSM 高度，3 条按 OSM 层数换算，1 条用场馆设计高度，44 条参考建筑资料和形态，8 条参考照片估算，酸奶文化馆按一层及屋面形态估算，607 条按建筑类别估算，其余为 1 处平台和 1 处地下设施示意。参考高度不包含全部檐口、屋脊和屋面构件。 |
| 形态 | 重点建筑用程序化几何单独建模。门窗、楼梯、天井、屋顶、树伞、钟楼与普通楼宇细部均有简化。底图可能保留已改变、遗漏或误识别的屋顶。 |
| 景观 | 地形采用 SRTM 融合高程，平滑后以 16 米网格采样，将水体、运动场和建筑地基局部整平。Z 为展示相对高程。9,098 株树木和 490 盏路灯按空间规则布置，花木和夜景为示意。 |
| 道桥 | 553 段校园道路与步道，522 段周边街巷，157 段快速路、匝道、跨线桥及接驳道路。后两类包括经底座范围裁切的线段。桥面与上下穿的关系取自 OSM 的桥梁及层级标注。路宽、桥面高程、坡度、墩位、车棚、绿化和静态车辆为展示估计，紫荆桥模型含两端接坡。 |
| 步行路网 | 步行计算使用 4,358 个节点和 4,596 条无向边，按共享 OSM 节点连接，包含部分台阶。以 Dijkstra 算法计算最近路网节点间的平面距离，不计两端接入距离。门禁、开放时段、道路施工和无障碍条件需现场确认。 |

从生科院到农学院，沙盘估计路网距离约 185 米，另有约 11 米和 5 米的接入段。另一例为行政楼至第四教学大楼，两端就近连接道路后约 1.59 公里。起点和终点分别有约 31 米、14 米的接入偏移。调整个人名称只影响当前浏览器中的展示，不改动地图数据。

## 教学楼与学院位置索引

按[华农教学单位目录](https://www.scau.edu.cn/17936/list.htm)整理 26 个教学单位，对应 23 处主要楼址。数学与信息学院、软件学院按校方目录合列。教三和教四另列为公共教学楼。下表第一列对应网页图集序号。点击单位名称可访问学院网站，点击轮廓可核对 OpenStreetMap 的地图对象。部分单位在其他楼也有办公室。

| 图集 | 沙盘位置 | 教学单位 | 底图 |
| --- | --- | --- | --- |
| 21 | 第一教学大楼 | [海洋学院](https://hy.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/614119192) |
| 22 | 第二教学大楼 | [水利与土木工程学院](https://wcce.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/362332924) |
| 23 | 第三教学大楼 | 公共教学 | [轮廓](https://www.openstreetmap.org/way/205503549) |
| 24 | 第四教学大楼 | 公共教学 | [轮廓](https://www.openstreetmap.org/way/205495146) |
| 25 | 第五教学大楼 | [外国语学院](https://sfs.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/957193796) |
| 26 | 第六教学大楼 | [继续教育学院](https://jxjy.scau.edu.cn/)、[国际教育学院](https://cie.scau.edu.cn/)、[广州都柏林国际生命科学与技术学院](https://gdic.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/205485830) |
| 27 | 农学院 | [农学院](https://nxy.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/400487945) |
| 28 | 资源环境学院 · 植物保护学院 | [资源环境学院](https://zyhjxy.scau.edu.cn/)、[植物保护学院](https://zb.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/914297532) |
| 29 | 林学与风景园林学院 | [林学与风景园林学院](https://lf.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/1005782930) |
| 30 | 园艺学院 | [园艺学院](https://yy.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/400487949) |
| 31 | 兽医学院 | [兽医学院](https://vet.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/relation/8503653) |
| 32 | 动物科学学院 | [动物科学学院](https://dongke.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/relation/8503654) |
| 33 | 生命科学学院 | [生命科学学院](https://life.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/1005782929) |
| 34 | 工程学院 | [工程学院](https://gcxy.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/693341416) |
| 35 | 食品学院 | [食品学院](https://spxy.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/relation/8504759) |
| 36 | 数学与信息学院、软件学院 | [数学与信息学院、软件学院](https://info.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/relation/8503651) |
| 37 | 人工智能与低空技术学院 | [人工智能与低空技术学院](https://dzxy.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/614119153) |
| 38 | 材料与化学工程学院 | [材料与化学工程学院](https://cmce.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/613986255) |
| 39 | 创客空间 · 生物质学院 | [生物质学院](https://cfb.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/205502513) |
| 40 | 马克思主义学院 | [马克思主义学院](https://mkszyxy.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/371361763) |
| 41 | 经济管理学院 | [经济管理学院](https://cem.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/205486720) |
| 42 | 公共管理学院 | [公共管理学院](https://ggglxy.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/875393865) |
| 43 | 人文与法学学院 | [人文与法学学院](https://rw.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/693341414) |
| 44 | 湾区设计与艺术学院 | [湾区设计与艺术学院](https://art.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/613986253) |
| 45 | 体育学院 · 12号楼 | [体育学院](https://tyb.scau.edu.cn/) | [轮廓](https://www.openstreetmap.org/way/383469184) |

### 建模依据

- 楼群顺序和方位结合[校方校园地图](https://www.scau.edu.cn/17991/list.htm)、[华农实景航拍](https://www.thepaper.cn/newsDetail_forward_9841528)与[新生指引](https://www.sohu.com/a/331521663_750868)对照。示意图用来辨认楼址，三维底面主要取自地图。各学院网页用于比对名称、办公点或可见的外墙。没有照片覆盖的背面和天井按建筑轮廓推定。
- 教一增加南面题字和丁颖像，教二增加红色通高柱和两侧白色楼梯间。楼址可查[海洋学院](https://hy.scau.edu.cn/2026/1111/c19871a451118/page.htm)和[水利与土木工程学院](https://wcce.scau.edu.cn/2024/0930/c4275a387284/page.htm)。教三表现东端圆形楼梯和天井，教四连同钟楼、东区实验楼和[三座圆形阶梯教室](https://www.thepaper.cn/newsDetail_forward_12305402)建模。教五表现弧形 A 栋及连接 B、C、D 栋的连廊。教六建出丁颖礼堂的长挑檐和入口台阶，结合[国际教育学院](https://cie.scau.edu.cn/jgsz/list.htm)及[广州都柏林国际生命科学与技术学院](https://gdic.scau.edu.cn/)资料定位。
- [资源环境学院](https://zyhjxy.scau.edu.cn/xyjs/list.htm)和植物保护学院均可定位到[资环楼](https://jwc.scau.edu.cn/_upload/article/files/d6/bc/c8ec41e94d41b87c83d5e492dd47/7f477708-d87e-4aa0-8bcd-c38a9e9795f2.pdf#page=1)。58 号楼按[数信学院东翼](https://info.scau.edu.cn/3765/list.htm)与[材料与化学工程学院西翼](https://cmce.scau.edu.cn/_t819/2026/1020/c4638a449393/page.htm)分别定位。另可核对[人工智能与低空技术学院](https://scau.edu.cn/2025/1225/c17646a425622/page.htm)、[生物质学院](https://cfb.scau.edu.cn/2026/1005/c19631a447917/page.htm)与[体育学院](https://tyb.scau.edu.cn/5411/list.htm)的资料。部分楼名和院名在搜索中保留旧称。

## 湖畔门楼、试验田和饭堂入口

- 农林讲习所门楼位于红满堂与洪泽湖之间。门楼宽 19.7 米、高 8.1 米，按[华农校方对复建门楼的介绍](https://scau.edu.cn/2025/0220/c18772a399727/page.htm)和[广州日报图片](https://huacheng.gz-cmc.com/pages/2024/11/03/SF128635873a5b2539824d443bb668fa.html)绘制主拱、侧门、铜色窗格、台阶和从右向左读的「農林講習所」题字。具体朝向、进深和小构件尺寸按标记及影像估算。
- 启林北试验田选取稻香园西侧的[主田块](https://www.openstreetmap.org/way/400487940)，约 1.11 公顷。模型分 4 列、6 行，增加沟渠、温棚、裸露棚架和农机。参考[农学院基地资料](https://nxy.scau.edu.cn/2016/1209/c14476a299832/page.htm)和[实验训练中心资料](https://syxl.scau.edu.cn/2025/0113/c18159a401113/page.htm)。周围另有 [400487938](https://www.openstreetmap.org/way/400487938)、[931675672](https://www.openstreetmap.org/way/931675672)、[931675673](https://www.openstreetmap.org/way/931675673)、[372102582](https://www.openstreetmap.org/way/372102582) 四个校界外地块作为周边农田展示。田内分区、作物、建筑设施为示意，地图边界不表示产权范围。
- 荷园的门厅移到东南折面，面向启林南路和运动场。芷园的蓝色楼梯塔、雨棚和台阶移到东侧靠近紫荆路的转角。莘园按[校方改造报道](https://scau.edu.cn/2025/0128/c18014a398460/page.htm)与[现场图文](https://www.scau.edu.cn/2025/0122/c17646a398299/page.htm)调整窗带、二层和首层柱廊，移除旧招牌。三座饭堂都保留整体和入口两个观察角度。

## 模型与照片对照

| 地点 | 模型中可以观察的细节 | 对照资料 |
| --- | --- | --- |
| 行政楼 | 中央主楼、逐级降低的两翼、两座角亭和独立门廊形成六处绿瓦坡顶。正面增加浮雕、棕榈、旗台和花径。47.2 米为建模参考高度。 | [航拍](https://k.sina.com.cn/article_5787187353_158f1789902001s3c8.html)、[校园影像](https://www.thepaper.cn/newsDetail_forward_22013839)、[广州日报花城图文](https://huacheng.gz-cmc.com/pages/2022/03/23/ea95355c95d14858890c6e545b1b0551.html)、[北面照片](https://commons.wikimedia.org/wiki/File:华南农业大学_行政办公楼北面_-_panoramio.jpg) |
| 红满堂 | 参考复建后的灰白色穹顶、环形高窗和连续小拱重做屋盖，顶心保留矮圆帽与细杆。外圈分为 20 个拱壳。屋面色值和各段尺寸按照片估算。 | [华农官网实景及航拍](https://scau.edu.cn/2025/0220/c18772a399730/page.htm)、[115 周年校庆影像](https://115.scau.edu.cn/2024/0409/c17398a371383/page.htm)、[原建筑壳体结构](https://www.sohu.com/a/1028719836_121124716) |
| 南门 | 茶山牌坊按前后两排共十二根石柱、五个开间建模，中央开间高，两侧逐级降低。加了莲花柱头、云纹、绿瓦和金色题字。净宽和进深按照片比例估算。 | [牌坊照片](https://commons.wikimedia.org/wiki/File:华南农业大学_新建南校门牌楼_-_panoramio.jpg)、[校门历史图文](https://www.thepaper.cn/newsDetail_forward_15325348)、[现场照片](https://www.sohu.com/a/913334332_121124287) |
| 奥冠 | 按综合体育馆建筑群处理。三座场馆沿紫荆路布置，增加外立面遮阳、架空平台、台阶、连廊和树伞。输入「树伞广场」可直接看近景。 | [设计团队的总平面、剖面及实景](https://www.gooood.cn/south-china-agricultural-university-gym-by-scut.htm)、[有方项目资料](https://www.archiposition.com/items/9628ce9147) |
| 西园、绿榕园、莘园 | 西园突出弧形露台，绿榕园建出高拱窗、玻璃转角和下层，莘园按改造后的照片重做退入式白色柱廊和二楼春晖园。 | [饭堂图集](https://www.sohu.com/a/414725897_761718)、[校园食堂图文](https://www.sohu.com/a/332322695_750868)、[校园介绍](https://www.thepaper.cn/newsDetail_forward_19891968) |
| 芷园、荷园、稻香园 | 芷园按三层就餐空间加蓝色楼梯塔表现，原 OSM 标为四层。荷园突出通高圆柱和门厅的深色幕墙。稻香园表现弧形外廊、蓝色窗带和采光院。 | [华农校方资料](https://www.scau.edu.cn/17991/list.htm)、[工程学院资料](https://gcxy.scau.edu.cn/2024/0311/c16786a368083/page.htm)、[饭堂图集](https://www.sohu.com/a/414725897_761718)、[稻香园地图节点](https://www.openstreetmap.org/node/4540665445) |

这些模型按公开照片和地图重新绘制。没有经过现场测量，背立面、屋面设备、层高和门窗间距等均有推定。稻香园仅有地点标记，其轮廓依据入口照片、校园示意图和道路关系补绘，复核宜从此处开始。渲染图的季节、光照和植物为展示效果。

## 资料与署名

- 参考 [DIDIAODELAOYING1 的校园项目](https://github.com/DIDIAODELAOYING1/-/tree/8ec058c3afdbfb774b7c57b12df088a483327ecf)。使用该版本的 [开放校园地理数据](https://github.com/DIDIAODELAOYING1/-/blob/8ec058c3afdbfb774b7c57b12df088a483327ecf/three-campus/public/data/open-campus-data.zip)、归档高程和公开地点信息。界面、三维几何及重建脚本在本次工作中另行编写，未嵌入参考项目的照片或现成建筑 GLB。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [Overture Maps Foundation](https://docs.overturemaps.org/attribution/)。本次扩展范围的 OSM 数据于 2026-12-16 获取。衍生地图数据库按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。Overture 数据采用 2026-11-18.0 版，含 Qian Shi 等的 [East Asian Buildings](https://doi.org/10.5281/zenodo.8174931)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。本项目选取、转换和标注了校园与周边子集。校外扩展使用 [Overture Maps](https://docs.overturemaps.org/) 的建筑数据，下载框为东经 113.332 至 113.374、北纬 23.148 至 23.174，共 5,147 条原始记录，归档在 `work/reference/outer.geojson`。
- 地形来自 [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)，N23E113。SRTM data courtesy of the U.S. Geological Survey。参见[上游署名说明](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)。归档 GeoPackage 的其他图层按原始 data-notice.txt 保留署名。
- 以高德公开地点核对相对位置与名称，包括[学校](https://ditu.amap.com/place/B00140TVEV)、[红满堂](https://www.amap.com/place/B00141U8UQ)、[华南农业博物馆](https://www.amap.com/place/B0FFMCY3XU)、[图书馆](https://www.amap.com/place/B00140USLN)、[农学院](https://www.amap.com/place/B00140TVGV)、[林学与风景园林学院](https://www.amap.com/place/B00140U7VB)和[综合体育馆](https://www.amap.com/place/B0HKRCSAW9)。高德坐标与 OSM 采用不同基准，未将高德坐标直接叠入 WGS84 图层，也未复制其底图。
- 校方建筑资料可参阅[校园文化路线](https://scau.edu.cn/xywhlx/list.htm)、[校报建筑图文](https://hnxb.scau.edu.cn/index.aspx?conid=3015)、[图书馆概貌](https://lib.scau.edu.cn/grgm/list.htm)、[综合体育馆介绍](https://www.scau.edu.cn/2023/0522/c18000a347149/page.htm)和[综合体育馆设计资料](https://www.archiposition.com/items/9628ce9147)。5 号楼按校方记载和底图开口朝西。昭阳湖在 OSM 中也写作邵阳湖。
- [紫荆桥南侧车道](https://www.openstreetmap.org/way/188244779)、[北侧车道](https://www.openstreetmap.org/way/853584765)与[下方华南快速](https://www.openstreetmap.org/way/1122231795)按跨线关系表现。[华农校报](https://hnxb.scau.edu.cn/phone/content.aspx?id=9055)记述了两侧自行车道及车棚。[高架西侧车道](https://www.openstreetmap.org/way/123630289)和[高架东侧车道](https://www.openstreetmap.org/way/256587002)在北面另行起桥。两处均按地图路网建模，不能据图量取净空或作为工程依据。
- [树木园和林风亭](https://scau.edu.cn/2025/0225/c18780a399835/page.htm)、[竹铭草海和节气广场](https://scau.edu.cn/2025/0225/c18780a399829/page.htm)、[狮头喷水池](https://scau.edu.cn/2025/0220/c18772a399726/page.htm)参考校方介绍。喷水池以 OSM 路口为定位参考，林风亭和节气广场依文字与周边园路推定位置。花林和林荫径参考[南方网校园赏花报道](https://static.nfnews.com/content/202103/01/c4864560.html)，花期与植被分布为示意。
- 西园饭堂的三层设置参考[华农校方报道](https://www.scau.edu.cn/2026/0101/c17646a426088/page.htm)和[抖音学生分享的公开文案](https://www.douyin.com/video/7685033793107150249)。[广州本地宝转载的参观攻略](https://www.sohu.com/a/997543820_121117451)列出南门经紫荆桥到泰山宿舍区的路线，并在饭堂部分注明小红书来源。此处仅能核对转载文字和抖音检索摘要，未能直接读取小红书原帖或逐帧核实视频。未采用社交平台图片或据此测算尺寸。
- 华农酸奶文化馆的原建筑、屋顶形态与六组花境参照[校方开馆报道](https://scau.edu.cn/2025/1216/c1300a424798/page.htm)，展示稻田另参考[校园酸奶文化馆报道](https://news.pedaily.cn/202611/572042.shtml)。花境、稻田、露台桌椅与门窗布局经过简化。
- [Three.js](https://threejs.org/) 0.180.0 按 MIT 许可使用，许可文本嵌入 HTML。

## 复现与编辑

完整 ZIP 解压后，在包含 `work` 和 `outputs` 的目录打开 PowerShell。以下命令适用于这次构建的 Windows x64 环境。已生成的 HTML、GLB 与 Blender 工程可独立使用，无需执行这些步骤。为保留个人修改，重新生成时请使用单独的解压副本。

```powershell
$env:PYTHONUTF8='1'
python -m venv work/.venv
& work/.venv/Scripts/python.exe -m pip install -r work/requirements.txt
npm.cmd ci --prefix work --ignore-scripts
& work/.venv/Scripts/python.exe work/prepare.py
& work/.venv/Scripts/python.exe work/paths.py
& work/.venv/Scripts/python.exe work/geo_check.py
& work/.venv/Scripts/python.exe work/model.py
blender -b --factory-startup --python-exit-code 1 -P work/blend.py
blender -b outputs/五山校园.blend --threads 8 --python-exit-code 1 -P work/views.py
& work/.venv/Scripts/python.exe work/pack.py
& python-qgis-ltr.bat work/make_qgis.py
```

重建使用 Python 3.12、Node.js、Blender 5.3 与 QGIS 3.44 LTR。最后一行按本机 QGIS Python 启动器的实际路径调整。生成门楼题字和招牌需本地中文字体，本机使用 Windows 字体，脚本也可查找 Noto CJK。网页代码在 `index.html`、`viewer.js`、`exhibit.js` 和 `actions.js`。修改行政楼看 `admin_detail.py`、`forecourt.py`，南门和奥冠分别看 `gate_detail.py`、`arena.py`，食堂看 `west_halls.py`、`east_halls.py`。田径场和看台见 `athletics.py`，各类球场见 `courts.py`，影像核查见 `geo_check.py`。院楼建模见 `faculty.py`，教学楼见 `study12.py`、`study36.py`、`study45.py`，学院与教学楼的关联和视角见 `academic_sites.py`。农林讲习所门楼和试验田分别在 `nonglin.py` 与 `trial_farm.py`。其余重点建筑参数集中在 `scau_sites.py`，其他地标见 `icons_scau.py`、`icons_extra.py`、`food_icons.py` 和 `garden_icons.py`。周边建筑及道路筛选看 `district.py`，高架纵坡、桥墩和紫荆桥细节看 `viaduct.py`。脚本从归档数据生成各项文件，GIS 单独编辑的改动需要另行同步至建模输入。

如需重做网页预览和发布压缩包，先完成上面的重建并确认本机装有 Edge。测试会在独立的无界面浏览器中打开本地 HTML，生成截图并检查图集、地点搜索、测距和漫游。发布脚本按本版数据数量和图像分辨率进行校验，增减模型后需同步调整断言。

```powershell
& work/.venv/Scripts/python.exe work/plates4.py
& work/.venv/Scripts/python.exe work/test_sports.py
& work/.venv/Scripts/python.exe work/testweb.py final
& work/.venv/Scripts/python.exe work/release.py
```
