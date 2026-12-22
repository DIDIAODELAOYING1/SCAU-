# 原版复核

本机已有的干净 Git 工作树与重新从 [上游](https://github.com/DIDIAODELAOYING1/SCAU-) 克隆的 main 同为 1cddf672192387042fe53b8130649b08d68dd844。两个 index.html 的 SHA-256 均为 f2b5931d837cfaab93f80c0ad2b7f9609b03cca79a6681b974903343fe60c144。项目独立复制，原站可从基线提交恢复为 original.html，继续共用 57 张 plate 图。README 链接的 v1.0.0 有九个发行资产，实查见 upstream-assets.json。仓库本身没有 blend、GLB、视频与工作缓存。此版从源码生成，未将上游成片当作交付。

## 数据和几何
- 原版 work/guide.md 给出资料和复建顺序。prepare.py 从 reference/campus-geography.gpkg、greater.osm、outer.geojson 和人工条目提取矢量。EPSG:4326 转 32649 后减 (740899,2563289) 米，X 东 Y 北，Z 上。GeoJSON 保留经纬度，QGIS 工程有 13 个矢量层和两幅 10 m Sentinel-2 裁片。影像不够解析窗格或门址。
- 复跑原始 prepare 得校内 670 条建筑，447 个名称为模型编号，137 个为地址。607 条高度按面积和用途分配层数后推算，公寓和住宅按 3.3 m，普通楼按 3.7 m，特殊编号另行覆盖。OSM 直接高度 4 条，层数换算 3 条。其余见原版脚本运行记录及原代码。三条门前轮廓和两个看台附属对象有复核标记，地铁仅显示入口。
- model.py 将 N23E113 SRTM 采样至 16 m 网格，平滑后减 23 m，压平建筑、湖泊及运动场。道路按类型宽度缓冲，湖岸分层，桥面纵坡见 viaduct.py。paths.py 分段连通步道，在 4358 个节点间生成 4596 条边。步行测量采用平面最短路径，未计起终点至路网的距离。
- 通用楼按多边形挤出并加窗带和设备。行政楼、牌坊、五号楼、红满堂、六座教学楼、院楼、食堂、看台、试验田多已有专用建模函数。树位来自固定随机种子、林地和路边退距。原树冠是少量随机凸包，表面主要依靠顶点色。高度、门向、桥下净空、树种及位置均含推定。
- Mesh.emit 写出 JSON 头、每三角形 36 字节坐标加 4 字节颜色。blend.py、网页、影片分别读同源几何。编辑 blend 不会反向改写 GIS。Blender 用离线材质和独立相机，网页使用合批 ShaderMaterial、局部阴影、接触遮蔽及夜间光斑纹理。相机为焦点、方位、俯角及取景宽度插值。exhibit.js 管图库，actions.js 管检索、路线和交互。pack.py 组合脚本并用 esbuild 打包，site.py 校验 57 张图片并外置。
- 原航片使用 flight_cam.py 中的 PCHIP、三次样条和高斯平滑。flight.py 分块剔除并输出颜色与法线，flight_scene、lens、finish、pack 四个着色器依次处理光照、遮蔽与景深、字幕及 NV12。movie 使用 NVENC，music 程序合成 54 秒双声道，check 校验封装、帧和音频。原路线后段经过运动场和奥冠，未飞到试验田。

## 实测
Edge 159 无头模式，RTX 5060 Laptop D3D11。原版 HTML 24,728,706 字节，早期首个可读取帧 1.34 秒，最终复拍这次为 2.50 秒，741 组、1,995,400 个数据三角形、9,098 棵树、2,595 栋校外体量。全景主通道 11 次绘制，1,995,402 个三角形。近距离行政楼仍提交全景数量，整层合并使裁剪失效。标签和切换逻辑需要稳定的组编号。首轮渲染未使用独立贴图法线或天空环境。复拍结果见 [qa/original/metrics.json](../qa/original/metrics.json)，同分辨率比较见[性能报告](performance.md)。地图遵循 ODbL，代码与照片许可需分别核对，见 work/reference/data-notice.txt 与 README。

