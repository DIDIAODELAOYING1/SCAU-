"""Produce a Chinese report from saved local Edge measurements."""
import json


def mib(n):
    return f'{n / 2**20:,.2f}' if n is not None else '未取得'


def span(pair):
    a,b = pair
    return f'{a:,}' if a == b else f'{a:,}–{b:,}'


def res(pair):
    return '×'.join(map(str,pair))


def write_report(root,data):
    audit = {v:json.loads((root/f'qa/{v}/metrics.json').read_text('utf8')) for v in ('original','final')}
    runs = data['runs']
    assert len(runs)==4
    names = dict(original='原版',final='2.0')
    labels = {'02-aerial':'全校鸟瞰','03-office':'行政楼','11-lake':'洪泽湖'}
    desktop = next(i for i in runs if not i['mobileEmulation'] and i['version']=='final')
    sample = desktop['defaultFirst']
    rates = [i['fps'] for i in desktop['views'].values()]
    latencies = [i['p95ms'] for i in desktop['views'].values()]
    slowest = labels[min(desktop['views'],key=lambda k:desktop['views'][k]['fps'])]
    result = '三个机位的平均值均达到 60 FPS。' if min(rates)>=60 else '部分机位平均值低于 60 FPS。'
    out = []
    add = out.append
    add(f"""# Digital SCAU 2.0 性能实测

在本机 1920×1080 绘制缓冲区下，2.0 三个机位的平均帧率为 **{min(rates):.1f}–{max(rates):.1f} FPS**，其中{slowest}最低。{result}三个机位中最高的第 95 百分位帧耗时为 {max(latencies):.1f} 毫秒。桌面显卡的竖屏模拟只能检验布局和该显卡上的负载，**手机真机的 30 FPS 目标仍待验证**。

基准使用 Windows 上的无头 Edge {sample['browser']} 和 WebGL 2，显卡由浏览器报告为 `{sample['gl']}`。每个版本、每种尺寸单独启动临时浏览器，页面从本地文件加载。以下速率表示脚本持续改变视角时的渲染吞吐，实际显示还受屏幕刷新率、浏览器合成和设备功耗限制。

## 首次显示

从开始访问页面到外部测试脚本首次确认已绘制三角面并取得 WebGL 状态，包括脚本等待和往返开销。两版初次加载各自使用默认像素比例，之后的帧率测试再统一像素比例。每格为单次采样，启动前磁盘缓存状态未控制。计时不含浏览器进程启动、航拍播放、近景分块、相册及影片。

| 版本 | 视口 | 首次绘制缓冲区 | 耗时（秒） | 主画面绘制调用 | 主画面三角面 | JS 堆（MiB） |
| --- | --- | --- | ---: | ---: | ---: | ---: |""")
    def ident(run):
        return names[run['version']]+' | '+res(run['viewport'])+(' 模拟' if run['mobileEmulation'] else '')
    for run in runs:
        f=run['defaultFirst']
        add(f"| {ident(run)} | {res(f['buffer'])} | {f['elapsed_s']:.2f} | {f['draw']['calls']} | {f['draw']['triangles']:,} | {mib(f['heap'])} |")
    add("""
## 同分辨率连续转动

在每个机位等待当前请求的分块加载结束，再预热 12 帧。随后每次转动 0.25°，连续采样 120 帧。每帧在动画回调后用 WebGL 同步读回 1 个像素，核对渲染器确实绘制了画面。FPS 按总帧数除以总时长计算，P95 为耗时从小到大排列的第 114 帧。同步读回增加了开销。测试参数 `?audit` 禁用自动航拍和动态分辨率，视口和缓冲区等大。竖屏模拟启用触摸，像素比固定为 1。

| 版本 | 缓冲区 | 机位 | 平均 FPS | P95（毫秒） | 每帧绘制调用 | 每帧三角面 | 渲染遍数 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |""")
    for run in runs:
        for name,o in run['views'].items():
            add(f"| {ident(run)} | {labels[name]} | {o['fps']:.1f} | {o['p95ms']:.1f} | {span(o['calls'])} | {span(o['triangles'])} | {span(o['passes'])} |")
    add("""
这里累计了同一帧的全部渲染遍数。洪泽湖和行政楼附近会绘制湖面倒影，部分几何会重复提交。预热阶段的阴影生成和切换机位时的解码停顿未计入稳态帧率。点精灵另记为 points。2.0 把建筑和树木拆分成可切换细节及独立剔除的组，全校视角绘制调用增多，主画面三角面减少。近景的反射使部分帧的总三角面数超过原版。

## 内存与显存快照

| 版本 | 视口 | 工作集总和（MiB） | 专用提交量（MiB） | GPU 专用（MiB） | GPU 共享（MiB） |
| --- | --- | ---: | ---: | ---: | ---: |""")
    for run in runs:
        m=run['memory']
        numbers=' | '.join(mib(m.get(k)) for k in ['workingSetBytes','privateBytes','dedicatedBytes','sharedBytes'])
        add(f'| {ident(run)} | {numbers} |')
    add("""
按鸟瞰、行政楼、洪泽湖顺序运行，在最后一个机位采样一次。使用浏览器调试接口列出进程，仅统计测试脚本启动的 Edge 子进程。工作集可能重复统计共享页，专用提交量可能包含未驻留的内容。GPU 数据取自 Windows GPU Process Memory 中该浏览器 GPU 进程的 DedicatedUsage 与 SharedUsage，含浏览器表面和驱动开销。各项存在重叠，不能相加求总量。以上均为瞬时读数，峰值和长时间运行增长仍待测量。JS 堆来自 Chromium 的近似分桶读数，覆盖范围小于浏览器进程。

## 固定机位截图时的另一组记录

| 版本 | 桌面视口 | 实际缓冲区 | 首次显示（秒） | 桌面机位数 | 主画面绘制调用范围 | 主画面三角面范围 |
| --- | --- | --- | ---: | ---: | ---: | ---: |""")
    for v,a in audit.items():
        views=list(a['views'].values())
        def bounds(k):
            return span([min(o[k] for o in views),max(o[k] for o in views)])
        add(f"| {names[v]} | 1280×720 | {res(a['buffer'])} | {a['elapsed_s']:.2f} | {len(views)} | {bounds('calls')} | {bounds('triangles')} |")
    add(f"""
截图脚本使用 Edge {audit['final']['browser']}，另各拍摄 1 个 390×844 的触控竖屏机位。脚本默认读取 Three.js 最后一遍绘制的统计值。原始文件中的 orbit.fps 只反映短时间动画回调的频率，本文的帧率结论使用上方逐帧同步读回的数据。

## 磁盘资源

| 文件或组合 | 数量 | 大小（MiB） |
| --- | ---: | ---: |""")
    groups={'tiles':'近景建筑分块','album':'原有相册','references':'实景对照照片','landmarks':'独立地标 GLB','comparisons':'新旧机位截图'}
    for key,stat in data['files'].items():
        n,size=(stat['count'],stat['bytes']) if isinstance(stat,dict) else (1,stat)
        add(f'| {groups.get(key,key)} | {n} | {mib(size)} |')
    add(f"""
资源按 1 MiB = 1,048,576 字节换算。分目录版的 index.html 内嵌基础模型、代码和图集，细节分块按距离异步读取。单文件版包含这些分块、相册、实景照片和新旧对比图，解码按需进行，首次读取的文件更大。上述性能表测量分目录版。GLB、Blender 和影片为独立交付文件，打开网页无需预读。

## 复测

从工程根目录运行 `python -X utf8 work/perf2.py`，需要 Python、Playwright、本机 Edge 与 psutil（实测 {data['psutil']}）。Windows 显存计数器不可用时脚本在结果中给出原因。仅重排既有报告可加 `--report-only`。完整同步采样保存在 [performance.json](../qa/performance.json)，截图对应的记录在 [原版](../qa/original/metrics.json)和 [2.0](../qa/final/metrics.json)。采样数组各列按 sampleKeys 排列。

移动设备优先尝试 [轻量入口](../index.html?lite)，可缩小阴影缓冲区，降低分辨率，并关闭湖面反射和飘落花瓣。下一步应在 Android 和 iOS 真机上按连续航拍、步行、快速切换分区分别测量温升、内存峰值和长帧比例。
""")
    (root/'docs/performance.md').write_text('\n'.join(out),encoding='utf8')
