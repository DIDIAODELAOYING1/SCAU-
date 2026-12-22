# 校园模型与航拍图

在 Blender 5.3 中选择“文件 → 打开”，载入 [Digital-SCAU.blend](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU.blend) 即可从行政楼前的春季机位开始。场景默认显示顶点色，切换到渲染模式可查看贴图、玻璃反光和日照。按数字小键盘 0 退出相机，选中建筑后按小键盘句点聚焦。要更换镜头，可在大纲视图的“12 取景”集合选择相机并按 Ctrl 加小键盘 0。

若只想查看一座建筑，可先打开下方的静帧，或在 Blender 里新建空场景，通过“文件 → 导入 → glTF 2.0”载入一个独立地标的 GLB，按 Home 键显示全部物体。该方法也适合内存有限的设备。

全校 [Digital-SCAU.glb](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU.glb) 包括建筑、周边街区、校区地形、路网、场地、水面、桥梁和树木。导入软件需要支持顶点色、实例引用和 glTF 2.0 材质。文件内嵌贴图，可单独复制。Blender 工程额外保留了 62 台相机、光源、天空与集合。网页端另用压缩场景和实时着色器加载。

## 在 Blender 中编辑航线

默认相机为 A2 行政楼。打开“12 取景”集合，选中“A9 五山航拍 · 54 秒”，将光标移入三维视口，按 Ctrl 加小键盘 0 切换到飞行相机。按空格开始播放，时间轴上有 12 个地标标记。工程以每秒 60 帧记录第 1 至 3240 帧。在低性能设备上，可在实体视图预览并启用播放时丢帧。

网页和动画相机共用 [path2.json](../work/path2.json) 的 1,081 组米制机位。镜头每 3 帧记录一次位置、四元数和焦距，使用线性插值，最后一个锚点在第 3241 帧。该相机供继续编辑，不含字幕和音轨。独立影片由网页渲染器生成，着色、树木细节与 Blender 有差别。

## 独立地标

单体按照自身包围盒底面的中心设定局部原点。下表中的数量描述网格规模，几何精度另见 [精度记录](model-accuracy.json)。

| 模型 | 标识 | 三角面 | 范围 |
|---|---|---:|---|
| [行政楼](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | 614119172 | 100,824 | 六处绿瓦屋面、主楼、门廊、连廊和两翼 |
| [南门牌坊](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | southgate | 36,780 | 五开间、石柱、瓦脊与题字 |
| [五号楼](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | 614119155 | 43,860 | 校史馆西庭、门廊和两翼 |
| [红满堂](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | 205489317 | 25,114 | 现状外观推定，环窗与连续薄壳拱 |
| [图书馆总馆](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | 614119184 | 20,696 | 总馆主体，附属楼在全校场景另列 |
| [泰山钟楼](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | clock | 1,468 | 教四西侧钟楼 |
| [紫荆桥](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | zijing | 22,894 | 桥面、双侧车棚与桥墩，桥下快速路在全校场景另列 |
| [教六与丁颖礼堂](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | 205485830 | 22,548 | 丁颖礼堂位于学术交流中心，保留教六整栋外观，未推造礼堂内场 |
| [力耕不息铜牛](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/SCAU-Landmarks.zip) | bull | 8,232 | 截面拟合雕塑，位置与尺寸均有待实测 |

### 放回校园

[manifest.json](../models/manifest.json) 记录了各单体的偏移量，单位为米。原始平面坐标采用 WGS 84 / UTM 49N（EPSG:32649），原点为东距 740899、北距 2563289。Z 为局部相对展示高程。地形平滑、湖面、地基和道路均经过展示处理，不能据此复核工程净空、楼高或标高。

* Blender 坐标按东、北、上排列。把单体导入 Blender 后，加上对应 `offsetENU` 即回到全校位置。
* 原生 glTF 坐标按东、上、南排列。在 Three.js 中把单体根节点位置设为 `offsetGLTF`。该向量也存放在单体的 `scenes[0].extras.campusTranslation` 内。
* 用局部 Blender 坐标恢复地图点时，东距为 X 加 740899，北距为 Y 加 2563289。把单体放回整校前需隐藏原有同名单体，避免两套表面重合。

## 几何与着色

静态校园保留 665 个建筑组与 9 个图标组。程序依据材质用途、图层及上游配色分配 15 类材质。基础色来自网格角点的“色彩”属性。红砖、绿瓦、混凝土、草地、沥青、水面、金属、玻璃、花岗石、步道砖和水泥铺装各嵌入底色、法线和 ORM 三张图，共 33 张。立面 U 沿水平，V 沿坡向，标称 2.88 米一循环。涂装类型由脚本归类，会有误分。玻璃保留不透明衬底以遮蔽未建模室内。Blender 采用 Cycles、AgX、多重散射天空和日光，时间与透明度没有按拍照条件校准。

独立导出的 9,097 株树使用 61 个共享网格原型。树种及位置均为场景推定。原型包括分枝、树干、掌状叶片和花簇，近景在真实三角面上分布叶片，外围用简化树冠。细节按与重点区域的距离预先划分，647 株为细节树、1,366 株为中景树、7,084 株为远景树。编辑共享网格会同步影响同一原型的所有实例。要单独调整，可先复制网格数据。GLB 使用标准节点引用相同网格，导入时尽量保留实例。

Blender 与 GLB 沿用网页的静态几何源，包含本轮修订的紫荆桥桥面和湖岸。导出时替换树冠，将主路和过街标线下移约 6 厘米，减轻标线悬空产生的阴影。主路开放边缘向下补 0.48 米侧面，保留道路中心线、路面和边界。总计 789 个网格、9,825 个网格对象，存储 2,117,948 个三角面，按全部实例展开后为 12,897,494 个。该数值不可用作网页每帧绘制量。

## 重建与核验

先按主说明生成 `work/scene.bin`、`work/trees.json`、`work/summary.json` 和 `materials/`，并执行 `python work/flight2.py` 生成 `work/path2.json`。缺少路径文件时仅导出静态机位。下列命令从项目根目录执行。请另存人工修改过的文件，导出会覆盖同名模型。

```powershell
blender -b --factory-startup --python-exit-code 1 -P work/export2.py
blender -b models/Digital-SCAU.blend --python-exit-code 1 -P work/validate_models.py
python work/test_model_import.py --campus
blender -b models/Digital-SCAU.blend --python-exit-code 1 -P work/render2.py -- --samples 24
```

首两步使用 Blender 5.3。第三步为可选的独立导入测试，使用系统 Python、NumPy 和 trimesh 5.2.2。若要生成小图，可将第四步的 `--samples 24` 换成 `--cpu --width 960 --samples 8 --shots A2 A4 --output previews`。完整渲染默认优先使用 OptiX，无法使用时检查其他后端，再回退到 CPU。

* [模型清单](../models/manifest.json) 记录导出输入的 SHA-256、实例数量、文件大小、局部坐标与包围盒。
* [结构检查](../models/validation.json) 在重新打开 Blender 工程后，核对场景对象数、网格面数、贴图、相机与地标位置。抽查 A9 航线的 13 个锚点，朝向与焦距通过校验，相机位置相对轨迹计算值的最大差约为 1.17 毫米。另逐个读取十个 GLB 的缓冲区、图像、顶点、法线、索引和实例变换。
* [导入检查](../models/landmark-import.json) 使用 Trimesh 重新读取九个单体和全校 GLB。全校模型此次仅读取几何和实例变换，存储及展开面数均与清单一致。九个单体的面数与清单一致，包围盒尺寸最大差约 0.000008 米。这些差值反映文件读写精度，建筑实地误差未知。

## 渲染与迭代

八张静帧均从本版工程重新渲染，分辨率为 2560 × 1440，最多 24 个自适应采样。实际设备、相机变换和各图耗时见 [渲染记录](../media/blender/cameras.json)。

| 机位 | 检查重点 |
|---|---|
| [A1 南门牌坊](../media/blender/A1.png) | 题字、开间、两侧小门与台座 |
| [A2 行政楼](../media/blender/A2.png) | 六个屋面形态与前立面 |
| [A3 稻香草海](../media/blender/A3.png) | 中轴花木、铺装和校园相邻空间 |
| [A4 红满堂](../media/blender/A4.png) | 高窗、壳顶与台阶 |
| [A5 五号楼](../media/blender/A5.png) | 西庭与历史门廊 |
| [A6 图书馆](../media/blender/A6.png) | 东南立面、入口台阶和附属楼 |
| [A7 紫荆桥](../media/blender/A7.png) | 桥面纵坡及两端与道路的衔接 |
| [A8 洪泽湖](../media/blender/A8.png) | 湖岸、环湖步道与红满堂 |

Blender 试渲保存在 [qa/blender](../qa/blender/)。第一轮以 848 × 477 检查构图，发现南门左右空间不足、柱体边角阴影失真。第二轮以 960 × 540 复查，调整相机、改用平面法线、增加树冠花簇和石材贴图，并发现行政楼屋顶参数被循环变量覆盖。第三轮修复屋顶、补道路接地侧面、调整红满堂取景。[第二轮屋顶异常](../qa/blender/02/A2.png) 与 [第三轮修复结果](../qa/blender/03/A2.png) 使用相同机位。其余试渲包含机位调整，不作像素配准比较。
