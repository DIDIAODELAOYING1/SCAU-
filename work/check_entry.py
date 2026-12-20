from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader','--disable-background-timer-throttling','--no-first-run'])
    p=b.new_page(viewport={'width':980,'height':889},device_scale_factor=1)
    p.on('pageerror',lambda e:print(str(e)[:300]))
    p.goto((root.parent/'outputs/五山校园沙盘.html').as_uri()+'#205491391',timeout=60000)
    p.wait_for_function('window.campus && campus.rd.info.render.triangles>0',timeout=30000)
    for i,(k,name) in enumerate([('205491391','he'),('205495147','zhi'),('613936879','xin'),('schools','ui')]):
        if i:p.evaluate('k=>location.hash=k',k)
        p.wait_for_function("k=>k==='schools'?document.querySelector('#schools').open:campus.selected?.key===k&&!campus.flying",arg=k)
        p.wait_for_timeout(500);p.screenshot(path=root/(name+'_angle.png'))
        if name!='ui':
            p.locator('#entrance').click();p.wait_for_function('!campus.flying')
            p.wait_for_timeout(400);p.screenshot(path=root/(name+'_door.png'))
        print(k,p.evaluate('campus.view'))
    b.close()
