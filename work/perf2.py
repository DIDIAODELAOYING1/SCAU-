"""Measure the same local orbit in two editions; no changes to the HTML or camera files."""
import json
import os
import statistics
import subprocess
import sys
import psutil
from playwright.sync_api import sync_playwright
from audit import root, cams, pose, load

ORBIT = """async ({view, warmup, frames})=>{
 const r=campus.rd,g=r.getContext(),pixel=new Uint8Array(4);
 const step=async ()=>{
   document.querySelector('#heat').dispatchEvent(new Event('change'));
   await new Promise(requestAnimationFrame);
   g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,pixel);
 };
 r.setPixelRatio(1);
 Object.assign(campus.view,view);
 campus.twin?.invalidate();
 let stable=0;
 for(let i=0;i<150 && stable<4;i++){
   await step();
   stable=campus.twin && !campus.twin.ready ? 0 : stable+1;
 }
 if(stable<4)throw Error('tiles still loading');
 for(let i=0;i<warmup;i++)await step();
 const info=r.info, reset=info.autoReset, samples=[];
 info.autoReset=false;
 let a=info.render.frame,t=performance.now();
 try{
   for(let i=0;i<frames;i++){
     info.reset();
     campus.view.a+=.25;
     await step();
     const now=performance.now(), {calls,triangles,points,frame}=info.render;
     if(!calls||!triangles||frame<=a)throw Error('missed draw');
     samples.push([+(now-t).toFixed(3),calls,triangles,points,frame-a]);
     t=now;a=frame;
   }
 }finally{ info.autoReset=reset }
 if(g.getError()!==g.NO_ERROR || g.isContextLost())throw Error('GL error');
 return {samples,buffer:[g.drawingBufferWidth,g.drawingBufferHeight],heap:performance.memory?.usedJSHeapSize,
   geometries:info.memory.geometries,textures:info.memory.textures};
}"""


def memory(browser):
    """Restrict all host counters to the browser started in this run."""
    session = browser.new_browser_cdp_session()
    processes = session.send('SystemInfo.getProcessInfo')['processInfo']
    session.detach()
    children = {p.pid:p for p in psutil.Process().children(recursive=True)}
    rss, gpu, skipped = [], [], []
    for item in processes:
        pid, kind = int(item['id']), item['type']
        if pid not in children:
            skipped.append(kind)
            continue
        if kind.lower() == 'gpu':
            gpu.append(pid)
        try:
            stat = children[pid].memory_info()
            rss.append(dict(kind=kind,rss=stat.rss,private=getattr(stat,'private',None)))
        except psutil.Error:
            skipped.append(kind)
    out = dict(processes=rss,skipped=skipped,workingSetBytes=sum(i['rss'] for i in rss),
               privateBytes=sum(i['private'] for i in rss) if all(i['private'] for i in rss) else None)
    if os.name != 'nt' or not gpu:
        out['gpuStatus'] = 'Windows GPU process unavailable'
        return out
    # WMI filters on just the GPU process IDs, e.g. pid_1234_luid_..._phys_0.
    where = ' OR '.join("Name LIKE 'pid[_]%d[_]%%'" % pid for pid in gpu)
    command = ('[Console]::OutputEncoding=[Text.Encoding]::UTF8; $ErrorActionPreference="Stop"; '
               'Get-CimInstance -ClassName Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory '
               '-Filter "'+where+'" | Select-Object DedicatedUsage,SharedUsage | ConvertTo-Json -Compress')
    try:
        proc = subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],
                              capture_output=True,timeout=18,encoding='utf8',errors='replace')
        counters = json.loads(proc.stdout.strip() or '[]')
        if isinstance(counters,dict):
            counters = [counters]
        if not counters:
            out['gpuStatus'] = proc.stderr[:240] or 'no counter returned'
        else:
            out['gpuInstances'] = counters
            out['dedicatedBytes'] = sum(int(c['DedicatedUsage']) for c in counters)
            out['sharedBytes'] = sum(int(c['SharedUsage']) for c in counters)
    except (ValueError,subprocess.SubprocessError,OSError,TypeError) as exc:
        out['gpuStatus'] = str(exc)[:240]
    return out


def sizes():
    def sumfiles(files):
        files = list(files)
        return dict(count=len(files),bytes=sum(f.stat().st_size for f in files))
    cams = json.loads((root/'references/photos.json').read_text('utf-8-sig'))
    files = {f.name:f.stat().st_size for f in (root/'original.html',root/'index.html',
             root.parent/'Digital-SCAU-Offline.html',root/'models/Digital-SCAU.glb',
             root/'models/Digital-SCAU.blend',root/'media/Digital-SCAU.mp4',root/'media/Digital-SCAU-720p.mp4')
             if f.exists()}
    files.update(tiles=sumfiles(root.glob('tiles/*.js')),album=sumfiles(root.glob('work/plate*.jpg')),
        references=sumfiles(root/'references'/i['file'] for i in cams),
        landmarks=sumfiles(root.glob('models/landmarks/*.glb')),
        comparisons=sumfiles(f for edition in ['original','final'] for f in root.glob('qa/'+edition+'/[0-9][0-9]-*.jpg')))
    return files


def run(pw,version,w,h,mobile):
    browser,page,first = load(pw,version,w,h,mobile)
    record = dict(version=version,viewport=[w,h],mobileEmulation=mobile,defaultFirst=first,views={})
    errors,tiles = [],set()
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('requestfailed',lambda req:errors.append(req.url.split('/')[-1][:100]))
    # PerformanceResourceTiming omits file:// resources in Chromium.
    page.on('response',lambda r:tiles.add(r.url.split('/')[-1]) if '/tiles/' in r.url and r.ok else None)
    try:
        for name in ['02-aerial','03-office','11-lake']:
            view = page.evaluate(ORBIT,dict(view=pose(cams[name]),warmup=12,frames=120))
            assert view['buffer'] == [w,h],view['buffer']
            ms,calls,tris,points,passes = zip(*view['samples'])
            view.update(fps=round(1000/statistics.mean(ms),2),p95ms=sorted(ms)[113],tileFiles=sorted(tiles),
                        calls=[min(calls),max(calls)],triangles=[min(tris),max(tris)],
                        passes=[min(passes),max(passes)],
                        tileBytes=sum((root/'tiles'/n).stat().st_size for n in tiles))
            print(name,view['fps'],view['p95ms'],view['calls'],view['triangles'],view['passes'],view['tileBytes'])
            record['views'][name] = view
        record['memory'] = memory(browser)
        print(record['memory'])
        if errors:
            raise RuntimeError(errors)
    finally:
        page.close()
        browser.close()
    return record


if __name__=='__main__':
    from perf_report import write_report
    out = root/'qa/performance.json'
    if '--report-only' in sys.argv:
        write_report(root,json.loads(out.read_text('utf8')))
        sys.exit(0)
    data = dict(files=sizes(),python=sys.version.split()[0],psutil=psutil.__version__,
                camera='audit.cams',angleStepDegrees=.25,warmup=12,frames=120,
                sampleKeys=['ms','calls','triangles','points','renderPasses'],runs=[])
    with sync_playwright() as pw:
        for w,h,touch in [(1920,1080,False),(390,844,True)]:
            for version in ['original','final']:
                data['runs'].append(run(pw,version,w,h,touch))
    out.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    write_report(root,data)
