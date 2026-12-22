# 五山校园的 54 秒连续航拍

[720p 轻量版](../media/Digital-SCAU-720p.mp4) · [1080p 高清版](https://github.com/DIDIAODELAOYING1/SCAU-/releases/download/v2.0.0/Digital-SCAU.mp4) · [逐帧检查与校验值](../media/Digital-SCAU.json) · [三维航线检查](../qa/flight.json)

影片按三维模型连续取景。开头和结尾显示五山校区及模型覆盖的周边街区。模型边界之外没有补绘整个天河区。建筑细节、树位、道路高程与湖岸均受原数据和推断方法限制。照片只在网页的实景对照功能中提供。成片没有拼接外部航拍视频或未经许可的图片。

## 取景顺序

| 片中时间 | 主要画面 |
| --- | --- |
| 0–4 秒 | 校园及周边，镜头向南门下降 |
| 4–11 秒 | 南门牌坊、入口道路与花树 |
| 11–18 秒 | 稻香草海和行政楼，绕向西侧 |
| 18–24 秒 | 洪泽湖、红满堂浅穹顶及连续拱 |
| 24–32 秒 | 图书馆总馆、教学区和第六教学大楼 |
| 32–41 秒 | 紫荆桥、泰山区学生公寓 |
| 41–50 秒 | 启林北试验田与全校俯瞰 |
| 50–54 秒 | 中英文校名和 Digital SCAU 片尾 |

## 复建

从工程根目录执行。先按项目说明生成模型、纹理、前端脚本依赖和分区数据，确保 `work/scene.bin`、`work/trees.json`、`work/base64.txt`、`tiles` 均存在。以下命令使用 Python 3.12、Playwright 配合本机 Microsoft Edge、FFmpeg 和 FFprobe。需要可用的 WebGL 2 以及带中文字形的本机字体。此机使用 Noto Serif SC 和微软雅黑。

```powershell
python -X utf8 work/flight2.py
python -X utf8 work/pack2.py
python -X utf8 work/flight_music.py
python -X utf8 work/movie2.py --samples-only
python -X utf8 work/movie2.py
python -X utf8 work/movie2.py --verify-only
python -X utf8 work/movie2.py --portable
```

保留原项目 `flight_cam.py` 的开头航线，新增南门穿越、行政楼绕行、紫荆桥和北侧农田等控制点。用 PCHIP、三次样条和高斯平滑生成 20 Hz 路径表。镜头与模型的距离按网页透视规则计算，120 Hz 采样检查眼点与可见三角形包围盒和树冠近似体的关系。结果仅对静态场景和指定路径有效，不能用作实际无人机的航线或安全依据。

`movie2.py` 直接载入 `index.html?audit`，将相机和环境时间固定到各帧的时刻，待近景模型载入后合成画面与字幕。试样模式输出 35 个主机位和联系表。正式渲染写入 `media/Digital-SCAU.mp4`，以 30 帧每秒输出 1920 × 1080 画面，使用 H.264、BT.709、AAC 双声道 48 kHz。快速飞行段采用多个子帧取样。配乐由原项目的 `flight_music.py` 以固定种子生成。其他软件版本和显卡可能产生不同编码和文件校验值。

轻量版从高清母片缩放至 1280 × 720，保留完整 54 秒与 30 帧每秒。两个版本均通过 FFmpeg 全片解码，并在 256 × 144 灰度抽样中检查连续帧。检查明细另见[轻量版记录](../media/Digital-SCAU-720p.json)。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 和 [Overture Maps Foundation](https://docs.overturemaps.org/attribution/)。Contains modified Copernicus Sentinel data (2026). 原工程与配乐来源为 [DIDIAODELAOYING1/SCAU-](https://github.com/DIDIAODELAOYING1/SCAU-)。公开传播前请核实原工程、音乐和衍生作品的授权条件，详见[资料说明](sources.md)。
