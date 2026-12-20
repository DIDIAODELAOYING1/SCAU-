# 华南农业大学 · 五山校园三维沙盘

[下载离线沙盘](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan.html) · [下载 54 秒一镜到底影片](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan-1080p.mp4) · [全部文件与校验值](https://github.com/DIDIAODELAOYING1/SCAU-/releases/tag/v1.0.0)

[![华南农业大学五山校园三维沙盘航拍封面](docs/cover.jpg)](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan-1080p.mp4)

从南门牌坊进入校园，沿行政楼前的中轴走到洪泽湖，再越过紫荆桥，俯瞰启林北试验田。沙盘用 Three.js 展示校园和周边街区，附有 57 张 Blender 渲染图。可按建筑名称搜索、切换昼夜、测量步行距离，也可以启动校园漫游。

## 打开沙盘

- **单文件版**　下载 [SCAU-Wushan.html](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan.html)，保存到本地后用支持 WebGL 2 的新版 Edge 或 Chrome 打开。浏览沙盘和图集都可离线完成。
- **仓库版**　[下载源码 ZIP](https://github.com/DIDIAODELAOYING1/SCAU-/archive/refs/heads/main.zip) 后完整解压，打开根目录的 `index.html`。请保留同级的 `work/` 文件夹，网页会从中读取图集。
- **推荐路线**　在「学院与教学楼」中查找教一至教六和 26 个教学单位。在「运动场与球场」中切换 4 座运动场、70 片球场。也可以直接搜索「农林讲习所」「红满堂」「奥冠」或「启林北试验田」。

## 下载与编辑

| 文件 | 内容 |
| --- | --- |
| [4K 视频](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan-4K.mp4) · [1080p 视频](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan-1080p.mp4) | 54 秒，60 帧/秒，含地点字幕和原创配乐 |
| [Blender 工程](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan.blend) · [GLB 模型](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan.glb) | 编辑场景及相机，或将整个校园导入其他三维软件 |
| [QGIS 数据包](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan-GIS.zip) | 解压后打开 `outputs/GIS/五山校区.qgz`，可查看 13 个矢量图层和两期 Sentinel-2 影像 |
| [完整沙盘工程](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan-Project.zip) | 建模脚本、地图数据、交互网页、Blender、GLB、渲染图与使用说明 |
| [影片工程与原声](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v1.0.0/SCAU-Wushan-Flight.zip) | 相机航线、着色器、场景数据、字幕与 WAV 原声，附[渲染说明](docs/flight.md) |

**洪泽湖畔的红满堂**　影片约第 19 秒飞抵红满堂。沿灰白色浅穹顶向下看，可以看到环形高窗和一圈连续小拱。

![红满堂灰白穹顶、环形高窗和洪泽湖畔环境的影片实帧](docs/hall.jpg)

## 项目结构

- [使用说明与数据来源](work/guide.md)列出建模照片、楼宇位置、入口推定依据、运动场核查记录及完整重建命令。
- [work/](work/) 包含建模、Blender 渲染和 Three.js 源码。修改网页模板时编辑 [work/index.html](work/index.html)。按说明运行 `work/pack.py` 生成独立 HTML 后，再运行 `python work/site.py` 更新根目录入口。
- [outputs/GIS/](outputs/GIS/) 保存 QGIS 工程与地理数据。[GeoNeMo 影像覆盖记录](outputs/GeoNeMo-coverage.json)可用于核对两期影像的覆盖范围。
- 影片脚本在 `work/flight*.py` 和 `work/flight*.glsl`。直接重渲染建议使用影片工程包。若从仓库构建，先按沙盘说明运行至 `work/model.py`，再安装 `work/flight-requirements.txt` 中的依赖并运行 `work/flight_music.py` 生成原声。

## 资料与署名

校园基础几何来自[原校园项目的开放地理数据](https://github.com/DIDIAODELAOYING1/-/tree/8ec058c3afdbfb774b7c57b12df088a483327ecf)。建筑按公开图文和地图轮廓复原，部分门向、层高和周边体量为估算。卫星影像每像元约 10 米，可辅助核对场地范围。入口位置仍需实地确认。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 与 [Overture Maps Foundation](https://docs.overturemaps.org/attribution/)。衍生地图数据库按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。详见[数据声明](work/reference/data-notice.txt)。

Contains modified Copernicus Sentinel data (2026). [Three.js 许可](work/THREE-LICENSE.txt) · [GeoNeMo 许可](work/geonemo/skills/LICENSE) · [GeoNeMo 声明](work/geonemo/skills/NOTICE)
