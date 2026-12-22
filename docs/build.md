# Digital SCAU 2.0 · 华南农业大学五山校区

[开始浏览](https://didiaodelaoying1.github.io/SCAU-/开始浏览.html) · [进入三维校园](https://didiaodelaoying1.github.io/SCAU-/index.html) · [从行政楼开始](https://didiaodelaoying1.github.io/SCAU-/index.html#614119172) · [省电模式](https://didiaodelaoying1.github.io/SCAU-/index.html?lite) · [19 组同机位对照](https://didiaodelaoying1.github.io/SCAU-/compare.html) · [54 秒影片](../media/Digital-SCAU-720p.mp4)

![行政楼与稻香草海](../qa/final/16-lawn.jpg)

在 [SCAU- 原工程](https://github.com/DIDIAODELAOYING1/SCAU-) 的独立副本上制作。覆盖广州天河五山的主区、泰山、启林及部分周边街区。校外建筑以简化体量表示。建议从南门、稻香草海、行政楼、洪泽湖、红满堂开始游览，再去图书馆、紫荆桥和启林北试验田。

**本版适合校园浏览与模型编辑。** 670 条建筑档案中，行政楼、红满堂、五号楼和图书馆总馆达到 B 级，666 条为 C 级。另有 26 条 C 级地标。没有达到多视角与实测尺寸双重验证的 A 级对象。楼高、路宽、树位及构件比例含估算。请在[精度报告](accuracy.md)核对来源和疑点。

## 打开与排错

1. 在 Windows 上解压整个工程，双击上级目录的“打开数字校园.cmd”（完整工程包内），或用 Edge、Chrome 打开仓库根目录的 [index.html](https://didiaodelaoying1.github.io/SCAU-/index.html)。保留旁边的 tiles、work、references 和 qa 文件夹。无需安装 Python 或 Blender。
2. 只复制网页时，请取交付目录下的 **Digital-SCAU-Offline.html**。此文件内含模型分区、原图册、实景预览和新旧对比，复制后可单独运行。两段 MP4、Blender 工程和独立模型另存。不要只拷走分目录版的 index.html。
3. 如果聊天窗口只显示代码或空白，请在文件资源管理器中找到 HTML，右键选“打开方式 → Microsoft Edge”。三维页面需要 WebGL 2、JavaScript 和 gzip 流解码。显存紧张可用[省电模式](https://didiaodelaoying1.github.io/SCAU-/index.html?lite)。设备缺少 WebGL 时可直接打开[静态入口](https://didiaodelaoying1.github.io/SCAU-/开始浏览.html)、[对比图](https://didiaodelaoying1.github.io/SCAU-/compare.html)或[轻量影片](../media/Digital-SCAU-720p.mp4)。手机文件预览器可能不执行脚本，移动端宜使用浏览器访问静态站点。
4. 需要本机 HTTP 预览时，在仓库根目录启动下方命令，访问 [本机页面](http://127.0.0.1:8080/)，用 Ctrl+C 停止。此命令仅供本机访问。

```powershell
python -m http.server 8080 --bind 127.0.0.1
```

## 操作

| 想做的事 | 操作 |
| --- | --- |
| 进入校园 | 开场点击“跳过航拍”或按 Esc。进入“探索”可重播，网页采用实时三维相机，带配乐的版本在 MP4 中 |
| 搜索与看楼 | 输入建筑名、学院或湖泊，选取结果。点建筑查看说明、来源、精度和相关机位。部分地点可改名，并能备份个人地名 |
| 转动与移动 | 左键拖动旋转，右键或按住 Shift 拖动平移，滚轮缩放。手机用单指转动、双指平移和缩放。小地图可定位 |
| 步行、飞行 | 在“探索”选择模式，拖动转向，WASD 或方向键移动，Shift 加速，飞行时 Q 降 E 升。触屏可用方向和升降按钮。Esc 退出 |
| 实景对照 | 在行政楼等有照片的地点点“实景对照”。选照片，拖透明度，调整观察角度后可重置。8 张有署名的历史照片中 4 张有特征点拟合，4 张只设近似机位。个人照片经浏览器在本机读取 |
| 环境与机位 | “探索”含 7 种天气和时段、4 种季节、画质、机位保存及截图。机位保存在当前浏览器，隐私设置可能禁止保存 |
| 看图、测距与导览 | “建筑图集”保留 57 张上游渲染图。“原版对比”使用 19 组实机截图。底部“校园漫游”提供自动导览。步行测距使用静态路网，“图层”控制可见性与建筑高度着色 |

### 资料和文件

| 类别 | 从这里开始 |
| --- | --- |
| 可编辑三维工程 | [Blender 工程](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU.blend)、[全校 GLB](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU.glb)、[9 个独立地标和坐标说明](models.md) |
| 影片与静帧 | [1080p](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU.mp4)、[720p](../media/Digital-SCAU-720p.mp4)、[镜头表和复建](movie.md)、[8 张 2560×1440 渲染图](../media/blender/) |
| GIS | [GeoPackage 原始底库](../work/reference/campus-geography.gpkg)、[QGIS 工程](../outputs/GIS/五山校区.qgz)、[13 个 GeoJSON 图层与两幅卫星裁片](../outputs/GIS/) |
| 场景和材质 | [模型脚本](../work/model.py)、[地形与通行](geometry.md)、[15 类材质库](../materials/README.md)、[参数表](../materials/catalog.json) |
| 依据与档案 | [实景资料库](../references/README.md)、[107 条资料记录](reference-sources.json)、[696 份档案索引](../references/buildings/index.csv)、[可信度和误差](model-accuracy.json) |
| 测试与进度 | [原工程分析](original-project-analysis.md)、[开发计划](improvement-plan.md)、[视觉迭代](iterations.md)、[性能](performance.md)、[接续记录](../PROJECT_STATUS.md) |
| 原始资料 | [原版提交](https://github.com/DIDIAODELAOYING1/SCAU-/tree/1cddf672192387042fe53b8130649b08d68dd844)、[上游建模笔记](../work/guide.md)、[上游发行包清单](upstream-assets.json) |

## 重建网页和模型

以下是 Windows PowerShell 下的复建顺序。使用 Python 3.12、Node.js 与 npm，安装依赖需联网。仅处理可信来源的工程及其缓存。重新生成会覆盖同名成果，请将人工编辑的模型另存副本。运行脚本时位于仓库根目录。

```powershell
$env:PYTHONUTF8='1'
python -m venv work/.venv
$py = 'work/.venv/Scripts/python.exe'
& $py -m pip install -r work/requirements.txt
npm.cmd ci --prefix work --ignore-scripts
& $py work/prepare.py
& $py work/paths.py
& $py work/model.py
& $py work/materials.py
& $py work/webdata.py
& $py work/flight2.py
& $py work/accuracy.py
& $py work/pack2.py
```

- 归档底图、OSM 与高程数据已在 work 下。QGIS 工程随附，重建工程文件另用 QGIS 的 Python 启动器运行 work/make_qgis.py。仅上游独立影像检查 work/geo_check.py 另需 work/requirements-geo.txt。不要将修改输出 GeoJSON 当作修改生成器的输入。
- 地标题字依赖中文字体。几何从 work/model.py 进入，行政楼、南门和传统建筑分别查 admin_detail.py、gate_detail.py 和 twin_heritage.py。work/webdata.py 生成基础包和近景分区。work/accuracy.py 同时生成参考相机解，网页打包器会读取这些结果。
- 修改前端应编辑 work/index.html 模板、studio.html、studio.css、viewer.js、world.js、twin.js、actions.js、exhibit.js、surface.glsl 和 sky.glsl。仅改界面可直接执行 pack2.py。entry.js 和 bundle.js 是自动生成文件。旧版 work/pack.py、site.py、release.py 等保留供回查，不适用于本版发布。
- [Blender 导出、导入和静帧验证](models.md)使用 Blender 5.3。[影片生成](movie.md)使用 Edge、Playwright、FFmpeg 和 FFprobe。模型与网页读取共同的场景数据，改动 Blender 工程不会自动回写网页。

## 验证与打包

以下步骤需要本机 Microsoft Edge。原版与最终版机位截图均已随附。仅在更新页面、拍摄机位或场景后才需重拍。重拍旧版需要先从基线提交取回原版网页，另存为 original.html。若使用随附的对照图，可略过 audit.py original。先重建网页，再执行下列命令。单文件输出到当前项目的上一级。

```powershell
& $py work/accuracy.py --check
& $py work/audit.py original
& $py work/audit.py final
& $py work/pack2.py --portable
& $py work/test2.py
& $py work/accept_offline.py
& $py work/perf2.py
```

[普通入口与触控记录](../qa/acceptance/result.json)和[离线检查](../qa/acceptance/offline.json)独立于[性能采样](../qa/performance.json)。本机模拟触控不能验证手机真机帧率。网页使用 gzip、纹理图集、实例化植被、视锥剔除、近远两级几何和动态分辨率，尚未加入 Meshopt、Draco、KTX2 或通用遮挡剔除。

## 部署与署名

若有相应发布授权，可使用静态服务器保留相对路径部署。移动访问宜优先部署分目录版，至少带上 index.html、tiles、work/plate*.jpg、实景照片及署名、compare.html 与 qa/original、qa/final。静态入口与影片还需开始浏览.html、media 和相关说明。服务器应按 UTF-8 提供 HTML、按 JavaScript 提供分块文件，并支持 MP4 分段请求。无需后端接口。

原项目由 DIDIAODELAOYING1 发布。© OpenStreetMap contributors、Overture Maps Foundation。Contains modified Copernicus Sentinel data (2026). 另用 SRTM、East Asian Buildings 和 Three.js。地图数据库、照片、代码和模型授权不同。仓库根目录未见统一许可，公开部署或再分发前请核实原工程及资产授权，保留[来源和许可](sources.md)、[逐张照片署名](../references/CREDITS.md)及[地图数据声明](../work/reference/data-notice.txt)。

复核整个交付目录可用 `python -X utf8 work/release2.py`。确认上级目录有“打开说明.txt”“打开数字校园.cmd”（完整工程包内）和单文件网页后，加 `--zip` 可生成完整压缩包并逐项检查 CRC，同时写入主要文件的 SHA-256 校验值。该命令会覆盖上级同名发布包。校验使用本版固定的图片数、模型数与影片长度，变更这些约定后需同步调整校验脚本。
