# 华南农业大学五山校园三维沙盘 · 54 秒航拍

本工程按五山沙盘的离线三维几何重新渲染每一帧。相机位置和焦点连续插值，片长 54 秒。正式版使用 3840 × 2160、60 帧每秒、H.264、AAC。片中建筑细节与位置是沙盘复原，地图及资料许可见 work/guide.md。

- 在 work/flight_cam.py 中编辑航线。关键帧依次为秒数、焦点的三维坐标、取景宽度、方位、俯角。坐标单位为米。
- 在 work/flight_title.py 中调整文字与进出时间。使用本机 Noto Serif SC、Noto Sans SC 可变字体。缺少字体时可修改 FONT 和 font() 指向本机字体。
- work/flight_music.py 合成原创配乐。已附 48 kHz 双声道 WAV，默认直接使用。需要改变旋律时才需重新运行配乐脚本。
- work/flight_movie.py 负责离屏渲染与画面编码。添加 --plain 可导出无字幕版本，公开使用时请在配套说明中注明地图署名。
- 本次使用 Windows x64、Python 3.12、NVIDIA RTX 5060 Laptop、支持 OpenGL 4.3 的显卡驱动，以及包含 h264_nvenc 的 FFmpeg。已制作好的 MP4 可以独立播放。

在解压根目录的 PowerShell 中运行以下命令可重建视频。成片写到 work/fly_master.mp4。

```powershell
$env:PYTHONUTF8='1'
python -m venv .venv
& .venv/Scripts/python.exe -m pip install -r requirements.txt
& .venv/Scripts/python.exe work/flight_movie.py --width 3840 --fps 60 --samples 8
```

© OpenStreetMap contributors · https://www.openstreetmap.org/copyright · Overture Maps Foundation
