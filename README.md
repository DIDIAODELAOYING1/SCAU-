# Digital SCAU 2.0 · 华南农业大学五山校区

**[进入三维校园](https://didiaodelaoying1.github.io/SCAU-/)**　·　[省电模式](https://didiaodelaoying1.github.io/SCAU-/?lite)　·　[54 秒校园航拍](https://didiaodelaoying1.github.io/SCAU-/media/Digital-SCAU-720p.mp4)　·　[19 组新旧对照](https://didiaodelaoying1.github.io/SCAU-/compare.html)

[![行政楼与春日花林](qa/final/04-corner.jpg)](https://didiaodelaoying1.github.io/SCAU-/#614119172)

从[南门牌坊](https://didiaodelaoying1.github.io/SCAU-/#southgate)进入，穿过稻香草海，沿[洪泽湖](https://didiaodelaoying1.github.io/SCAU-/#hongze)去看[红满堂](https://didiaodelaoying1.github.io/SCAU-/#205489317)。还可以越过[紫荆桥](https://didiaodelaoying1.github.io/SCAU-/#zijing)，到[启林北试验田](https://didiaodelaoying1.github.io/SCAU-/#qilinfield)看校园北面的田垄和灌渠。

## 浏览与操作

- 网页需要 WebGL 2。首次进入会播放可跳过的三维航拍，按 Esc 或点“跳过航拍”即可立即操作。也可[直接定位行政楼](https://didiaodelaoying1.github.io/SCAU-/#614119172)。
- 拖动旋转，右键平移，滚轮缩放。触屏支持单指转向和双指平移缩放。点“探索”选择步行、飞行、季节、天气或实景对照。WASD 移动，Q 降 E 升。
- 按建筑、学院、宿舍或湖泊名称搜索。点建筑查看资料、可信度和照片机位。步行测距基于静态路网，实际门禁和施工请以现场为准。
- 不支持 3D 的设备可以看[校园图集和影片](https://didiaodelaoying1.github.io/SCAU-/开始浏览.html)。

## 下载与编辑

| 文件 | 用途 |
| --- | --- |
| [单文件离线网页](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU-Offline.html) | 保存到本地后用 Edge 或 Chrome 打开，内含细节分区和对照图 |
| [完整工程 ZIP](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU-2.0.zip) | 含源代码、网页、影片、可编辑场景、单体模型、GIS 和贴图库。解压后查看“打开说明.txt” |
| [Blender 工程](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU.blend) · [全校 GLB](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU.glb) · [9 个独立地标](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | 机位、贴图和地标坐标详见[模型说明](docs/models.md) |
| [1080p 影片](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU.mp4) · [高清静帧](media/blender/) | 按三维模型渲染。影片含校名、地标字幕与配乐 |
| [地图工程](outputs/GIS/) · [原始底库](work/reference/campus-geography.gpkg) · [材质库](materials/) | 13 个矢量图层、两幅卫星裁片和 15 类材质 |
| [发布清单与校验值](https://github.com/DIDIAODELAOYING1/SCAU-/releases/tag/v2.0.0) | GitHub 的源码快照只包含仓库文件。需要可编辑大模型时请下载上方完整工程 |

## 数据与精度

本项目按广州天河五山校区地图与公开资料建立可编辑三维场景。670 条建筑记录中，行政楼、红满堂、五号楼和图书馆总馆为 B 级，其余 666 条及单列的 26 处地标为 C 级。没有达到多角度实拍和可靠尺寸双重验证的 A 级对象。立面、树位、路宽及高程含估算，仅供校园展示与建模研究。

[建筑档案](references/buildings/index.csv) · [精度说明](docs/accuracy.md) · [参考资料](references/README.md) · [地形和桥梁](docs/geometry.md) · [性能测试](docs/performance.md) · [视觉迭代](docs/iterations.md) · [复建步骤](docs/build.md)

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 和 [Overture Maps Foundation](https://docs.overturemaps.org/attribution/)，适用 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。Contains modified Copernicus Sentinel data (2026). 另用 NASA/USGS SRTM、East Asian Buildings 与 Three.js。感谢 zengsx 和古海岸遗址提供历史校园影像。详见[逐张照片署名](references/CREDITS.md)、[资料与许可](docs/sources.md)和[原始数据声明](work/reference/data-notice.txt)。
