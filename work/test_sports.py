"""Exercise the offline sports viewer, all court links, corrected entrances and album links."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
P=Path(__file__).resolve().parent
errors=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader','--disable-background-timer-throttling','--no-first-run'])
    p=b.new_page(viewport={'width':980,'height':889},device_scale_factor=1)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda q:errors.append(q.url[:150]) if q.url.startswith('http') else None)
    p.set_default_timeout(30000)
    p.goto((P.parent/'outputs/五山校园沙盘.html').as_uri()+'#sports',timeout=60000)
    p.wait_for_function('window.campus && campus.rd.info.render.triangles>0',timeout=40000)
    def shot(name):
        p.wait_for_function('!campus.flying');p.wait_for_timeout(460)
        p.screenshot(path=P/(name+'.png'));print(name,p.evaluate('campus.selected?.key'),flush=True)
    def press(css):p.locator(css).click()
    assert p.locator('#groundsDialog').is_visible()
    p.wait_for_function("document.querySelectorAll('#stadiums img').length===4&&[...document.querySelectorAll('#stadiums img')].every(i=>i.naturalWidth>300)")
    shot('athletes')
    keys=p.evaluate("""()=>{
        let seen=[]
        for(const tab of document.querySelectorAll('#sportTabs button')){
            tab.click()
            for(const c of document.querySelectorAll('#courtList button')){
                c.click()
                if(campus.selected.key!==c.dataset.court) throw Error(c.title)
                seen.push(c.dataset.court)
                document.querySelector('#grounds').click()
            }
        }
        return seen
    }""")
    assert len(keys)==len(set(keys))==70
    print(len(keys),'courts',flush=True)
    press('#sportTabs button[data-sport="pickleball"]')
    p.locator('#courtList button').nth(4).click();shot('pickle5')
    press('#options');p.locator('#layer_sports').uncheck();press('#options')
    for k in ['taishan','huashan','liuyi','qilin']:
        press('#grounds');press(f'[data-ground="{k}"]')
        shot(k+'5')
        assert p.locator('#layer_sports').is_checked() and p.evaluate('campus.selected.key')==k
        press('#entrance');shot(k+'5_stand')
        assert p.locator('#entrance').inner_text()=='看全场'
        press('#entrance')
    for name,key,tag in [('生科院','1005782929','life5'),('农学院','400487945','agri5')]:
        p.locator('#search').fill(name);p.locator('#search').press('Enter');shot(tag)
        assert p.evaluate('campus.selected.key')==key
        press('#entrance');shot(tag+'_door')
        assert p.evaluate('campus.view.w<68')
        press('#entrance')
    press('#showAlbum')
    assert p.locator('#plateList button').count()==57
    p.locator('#plateList button').nth(51-1).click()
    assert '生命科学学院' in p.locator('#plateTitle').inner_text()
    press('#locate');p.wait_for_function('!campus.flying')
    assert p.evaluate("campus.selected.key==='1005782929'&&campus.view.w<68")
    press('#startAt');p.locator('#to').select_option(label='农学院');shot('route5')
    print(p.locator('#distance').inner_text());assert '米' in p.locator('#distance').inner_text()
    press('#home');p.wait_for_function('!campus.flying')
    for w,h in [(1440,900),(1280,780),(980,889),(810,860),(740,810),(390,844)]:
        p.set_viewport_size({'width':w,'height':h})
        assert p.evaluate("""()=>{let a=document.getElementById('brand').getBoundingClientRect(),b=document.getElementById('tools').getBoundingClientRect()
        return (a.right<=b.left || a.bottom<=b.top+3) && b.right<=innerWidth+1}"""),w
    press('#grounds');shot('sports_mobile')
    assert p.evaluate("document.querySelector('#groundsDialog').getBoundingClientRect().right<=390")
    press('#closeGrounds')
    assert not errors,errors
    b.close()
print('PASS')
