"""Reproducible camera, QA and frame timing harness. Run with original, r1, r2 or final."""
from pathlib import Path
import sys,json,time,statistics,os,base64
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
cams={
 '01-top':[0,0,6,0,89.98,4480],'02-aerial':[0,-180,5,6,45,4660],
 '03-office':[-487,-320,30,2,12,164],'04-corner':[-487,-324,26,33,23,194],
 '05-gate':[-124,-653,12,4,9,39],'06-museum':[-908,-145,23,-78,22,145],
 '07-hall':[-677,-239,18,-33,27,82],'08-bridge':[444,-586,26,25,22,321],
 '09-dorm':[-1195,278,21,-21,30,365],'10-study':[722,274,12,52,28,270],
 '11-lake':[-741,-333,9,18,26,234],'12-farm':[1044,569,0,20,37,224],
 '13-ground':[-124,-653,7.95,0,0,24],'14-night':[-495,-362,18,22,24,352],
 '15-portrait':[-487,-315,27,6,18,182],'16-lawn':[-484,-385,16,2,26,314],
 '17-wetland':[-254,-344,12,-14,38,273],'18-ningyin':[-514,168,14,9,36,292],
 '19-poyang':[-376,-537,11,10,35,264]}
def pose(arr):return dict(zip(('x','y','z','a','p','w'),arr))
def load(pw,version,ww=1280,hh=720,mobile=False):
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-gpu','--use-angle=d3d11','--enable-unsafe-swiftshader','--disable-background-timer-throttling','--no-first-run','--disable-renderer-backgrounding','--force_high_performance_gpu'])
 p=b.new_page(viewport={'width':ww,'height':hh},device_scale_factor=1,has_touch=mobile,is_mobile=mobile,accept_downloads=True)
 p.on('console',lambda e:print(e.type,e.text[:2200],flush=True) if e.type in ('error','warning') else None)
 p.on('pageerror',lambda e:print('error',str(e)[:2000],flush=True))
 path=root/('original.html' if version=='original' else 'index.html')
 start=time.perf_counter()
 p.goto(path.as_uri()+'?audit',timeout=90000)
 p.wait_for_function('window.campus && campus.rd.info.render.triangles>0',timeout=90000)
 result=p.evaluate("""()=>{const r=campus.rd,g=r.getContext(),ext=g.getExtension('WEBGL_debug_renderer_info');g.finish();return {gl:ext&&g.getParameter(ext.UNMASKED_RENDERER_WEBGL),draw:r.info.render,meshes:r.info.memory,buffer:[g.drawingBufferWidth,g.drawingBufferHeight],heap:performance.memory?.usedJSHeapSize,ms:performance.now(),modelTriangles:campus.meta.groups.reduce((s,a)=>a.n+s,0),trees:campus.meta.trees,groups:campus.meta.groups.length}}""")
 result.update(elapsed_s=time.perf_counter()-start,htmlBytes=path.stat().st_size,browser=b.version)
 print(result,flush=True)
 return b,p,result
def bench(p):
 return p.evaluate("""async()=>{const t=[]; for(let i=0;i<50;i++){campus.view.a+=.4;document.querySelector('#heat').dispatchEvent(new Event('change'));await new Promise(requestAnimationFrame);t.push(performance.now());if(t.length>=12&&t.at(-1)-t[0]>12000)break} return {fps:(t.length-4)*1000/(t.at(-1)-t[3]),ms:t.slice(1).map((x,i)=>x-t[i])}}""")
def capture(p,arr,name,folder,clean=True):
 stats=p.evaluate("""async a=>{Object.assign(campus.view,a);campus.twin?.invalidate(); document.querySelector('#heat').dispatchEvent(new Event('change'));for(let i=0;i<120;i++){await new Promise(requestAnimationFrame);if(i>2&&(!campus.twin||campus.twin.ready))break}const r=campus.rd;r.getContext().finish();return {...r.info.render,heap:performance.memory?.usedJSHeapSize}}""",pose(arr))
 p.screenshot(path=folder/(name+'.jpg'),type='jpeg',quality=94,timeout=60000)
 print(name,stats,flush=True)
 return stats
if __name__=='__main__':
 version=sys.argv[1]
 folder=root/'qa'/version;folder.mkdir(exist_ok=True,parents=True)
 with sync_playwright() as pw:
  b,p,m=load(pw,version)
  p.screenshot(path=folder/'ui.jpg',quality=93)
  m['orbit']=bench(p)
  print(m['orbit']['fps'],flush=True)
  (folder/'metrics.json').write_text(json.dumps(m,indent=2))
  p.add_style_tag(content='body>*:not(#map){display:none!important}')
  m['views']={}
  for k,v in cams.items():
   if k=='15-portrait' or (len(sys.argv)>2 and k[:2] not in sys.argv[2:]):continue
   if k=='14-night':p.evaluate("document.querySelector('#time').click()")
   m['views'][k]=capture(p,v,k,folder)
   if k=='14-night':p.evaluate("document.querySelector('#time').click()")
  b.close()
  if len(sys.argv)==2:
   b,p,mob=load(pw,version,390,844,True)
   p.screenshot(path=folder/'mobile.jpg',quality=92)
   mob['orbit']=bench(p)
   p.add_style_tag(content='body>*:not(#map){display:none!important}')
   capture(p,cams['15-portrait'],'15-portrait',folder)
   b.close()
   m['mobile']=mob
  (folder/'metrics.json').write_text(json.dumps(m,indent=2))
  (folder/'cameras.json').write_text(json.dumps(cams,indent=1))
