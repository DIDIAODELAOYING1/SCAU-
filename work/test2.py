"""Test real entry points, no app-specific flags or forced GPU in Edge."""
from pathlib import Path
import json,sys,time
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
result={}
out=root/'qa'/'acceptance';out.mkdir(exist_ok=True)
def test(b,mobile=False):
 p=b.new_page(viewport={'width':390,'height':844} if mobile else {'width':1440,'height':900},device_scale_factor=1,is_mobile=mobile,has_touch=mobile)
 p.set_default_timeout(18000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('console',lambda e: errors.append(e.text[:480]) if e.type=='error' else None)
 name='touch' if mobile else 'desktop'
 r=result[name]={'errors':errors}
 def snap(s):p.screenshot(path=out/(name+'-'+s+'.jpg'),quality=90,timeout=30000)
 def hit(s):
  q=p.locator('#'+s)
  if mobile:q.tap()
  else:q.click()
 def pause():p.wait_for_function('!campus.flying && campus.twin.ready')
 try:
  p.goto((root/('work/index.html' if mobile else 'index.html')).as_uri(),timeout=60000)
  p.wait_for_function('window.campus && campus.rd.info.render.triangles>0 || document.body.classList.contains("no3d")',timeout=45000)
  r['entry']=p.url.split('/')[-1]
  if not p.evaluate('!!window.campus'):raise RuntimeError(p.inner_text('#loading'))
  r['intro']=p.evaluate('!!campus.twin.intro')
  if r['intro']:hit('skip')
  pause();snap('start')
  r['render']=p.evaluate('campus.rd.info.render')
  r['collision']=p.evaluate("""() => {
    const {openWater,blocked}=campus.twin;
    return {
     openWater:openWater(-767.404,-318.845)&&openWater(-351.166,-530.745),
     bridges:campus.meta.walkBridges.length===4&&[[-441.874,99.45],[-1227.742,224.527],[-580.34,215.337],[-365.873,-576.951]].every(([x,y])=>!openWater(x,y)),
     gate:blocked(-119.62,-655.03,10)&&!blocked(-123.78,-655.03,10),
     office:blocked(-487,-314,22)&&!blocked(-487,-314,110)
    }
  }""")
  assert all(r['collision'].values()),r['collision']
  p.fill('#search','红满堂');p.press('#search','Enter');pause()
  assert p.evaluate('campus.selected.key')=='205489317'
  r['search']=True
  r['readableButton']=p.locator('#info .reference').evaluate("e=>getComputedStyle(e).color!==getComputedStyle(e).backgroundColor && !!e.innerText.trim()")
  assert r['readableButton']
  p.locator('#info .reference').click()
  p.wait_for_function('document.getElementById("overlay").naturalWidth>0');snap('reference')
  r['refCount']=p.locator('#refPick option').count()
  r['matchedViews']=0
  for i in range(r['refCount']):
   p.select_option('#refPick',index=i)
   p.evaluate('document.getElementById("overlay").decode()')
   if '特征点拟合' in p.inner_text('#source'):r['matchedViews']+=1
  assert r['matchedViews']==4
  hit('compEnd');hit('closeInfo')
  hit('discover')
  for i in range(7):p.select_option('#weather',index=i)
  for i in range(4):p.select_option('#season',index=i)
  p.select_option('#weather',index=1);p.select_option('#season',index=0)
  hit('bookmark');hit('backTo');pause()
  r['weather']=7;r['season']=4
  hit('discover');hit('walk');p.wait_for_timeout(250)
  a=p.evaluate('campus.twin.eye.toArray()')
  if mobile:
   c=p.locator('[data-code="KeyW"]').bounding_box()
   sess=p.context.new_cdp_session(p)
   sess.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':c['x']+15,'y':c['y']+15}]})
   p.wait_for_timeout(650);sess.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  else:
   p.keyboard.down('w');p.wait_for_timeout(670);p.keyboard.up('w')
  p.wait_for_timeout(150);z=p.evaluate('campus.twin.eye.toArray()')
  r['walk_m']=round(sum((x-y)**2 for x,y in zip(a,z))**.5,3);snap('walk')
  hit('stopPilot');hit('discover');hit('drone');p.wait_for_timeout(230)
  a=p.evaluate('campus.twin.eye.z');p.keyboard.down('e');p.wait_for_timeout(580);p.keyboard.up('e')
  r['flightUp_m']=p.evaluate('campus.twin.eye.z')-a
  hit('stopPilot');hit('departments')
  r['units']=p.locator('#colleges button').count();r['schools']=p.locator('#teaching button').count();hit('closeSchools')
  hit('grounds');r['courts']=p.evaluate('campus.meta.courts.length');hit('closeGrounds')
  hit('showAlbum');p.evaluate('document.querySelector("#photo").decode()');hit('closeAlbum')
  hit('measure')
  for id,key in [('from','southgate'),('to','614119172')]:
   n=p.evaluate('(k)=>campus.places.find(q=>q.key===k).idx',key);p.select_option('#'+id,str(n))
  r['route']=p.inner_text('#distance');hit('measure')
  hit('options');hit('layer_trees');hit('layer_trees');hit('options')
  hit('play');hit('pause');hit('next');hit('stop')
  if not mobile:
   with p.expect_download() as dl:hit('shot')
   r['screen']=dl.value.suggested_filename
  p.goto((root/'index.html').as_uri()+'#614119172');pause()
  r['hash']=p.evaluate('campus.selected?.key')
  snap('admin')
  r['pass']=not errors and r['hash']=='614119172' and r['walk_m']>0 and r['flightUp_m']>0 and '米' in r['route']
 except Exception as e:
  r['exception']=str(e)[:1100];snap('error');r['pass']=False
 finally:
  print(name,r,flush=True)
  (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
  p.close()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True)
 test(b);test(b,True);b.close()
assert all(s['pass'] for s in result.values())

