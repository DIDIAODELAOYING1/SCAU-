from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parent
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader','--disable-background-timer-throttling','--no-first-run'])
    if 'final' in sys.argv or 'board' in sys.argv:
        board=b.new_page(viewport={'width':1500,'height':1127},device_scale_factor=2)
        board.goto((root/'showcase.html').as_uri())
        board.evaluate('()=>Promise.all([...document.images].map(i=>i.decode()))')
        assert board.evaluate('document.images.length==9 && document.body.scrollWidth==1500')
        board.screenshot(path=root/'showcase.png',full_page=True)
        board.screenshot(path=root/'showcasecheck.png',full_page=True,scale='css')
        board.close()
        if 'board' in sys.argv:
            b.close()
            sys.exit(0)
    p=b.new_page(viewport={'width':1536,'height':900},device_scale_factor=1,accept_downloads=True)
    p.on('console',lambda e:print(e.type,e.text[:1750],flush=True))
    p.on('pageerror',lambda e:print('error',str(e)[:1700],flush=True))
    p.goto((root.parent/'outputs/五山校园沙盘.html').as_uri(),timeout=40000)
    p.wait_for_function('window.campus && campus.rd.info.render.triangles>0',timeout=30000)
    def snap(k):
        p.wait_for_function('!campus.flying');p.wait_for_timeout(540);p.screenshot(path=root/(k+'.png'),timeout=30000);print(k,p.evaluate('[campus.view, campus.rd.info.render.triangles,document.querySelectorAll(".tag:not([hidden])").length]'),flush=True)
    snap('overview')
    if 'final' in sys.argv:
        p.locator('#search').fill('红满堂');p.locator('#search').press('Enter')
        assert p.evaluate('campus.selected.key')=='205489317'
        snap('hall6')
        p.locator('#home').click()
        p.wait_for_function('!campus.flying')
    if 'simple' in sys.argv:sys.exit()
    p.locator('#departments').click()
    assert p.locator('#teaching button').count()==6
    assert p.locator('#colleges button').count()==26
    if 'final' in sys.argv:
        p.wait_for_function("document.querySelectorAll('#teaching img').length === 6 && [...document.querySelectorAll('#teaching img')].every(i=>i.naturalWidth>0)")
    snap('directory')
    p.evaluate("""()=>{for (let [i,b] of [...document.querySelectorAll('#teaching button')].entries()){
       if(i)document.querySelector('#departments').click()
       b.click()
       if(campus.selected?.name!=='第'+'一二三四五六'[i]+'教学大楼')throw Error(b.title)
    }}""")
    p.locator('#departments').click()
    p.locator('#teaching button').nth(3).click()
    assert p.evaluate('campus.selected.key')=='205495146'
    snap('study4')
    p.evaluate("""()=>{for (let [i,b] of [...document.querySelectorAll('#colleges button')].entries()){
       document.querySelector('#departments').click();b.click()
       let name=b.lastChild.textContent
       if(!campus.selected?.units?.includes(name))throw Error(name)
    }}""")
    for term,key,shot in [('农林讲习所','nonglin','gateway'),('启林北实验田','qilinfield','farming'),('植物保护学院','914297532','plantprotection'),('国际教育学院','205485830','six'),('软件学院','8503651','soft')]:
        p.locator('#search').fill(term);p.locator('#search').press('Enter')
        assert p.evaluate('campus.selected.key')==key
        snap(shot)
    if 'check' in sys.argv:sys.exit()
    p.locator('#home').click();p.wait_for_function('!campus.flying')
    p.locator('#showAlbum').click()
    p.wait_for_function("document.querySelector('#photo').naturalWidth>0")
    if 'final' in sys.argv:
        assert p.locator('#plateList button').count()==57
        from academic_sites import ROWS
        assert p.evaluate("""()=>Array.from(document.querySelectorAll('#plateList button')).slice(20,45).map(b=>b.lastChild.textContent)""")==[r[1] for r in ROWS[:25]]
        print('Gallery titles, six teaching buildings and 26 colleges verified')
        assert p.evaluate("document.querySelector('#plateNumber').textContent")=='01 / 57'
    snap('albumview')
    p.locator('#nextPlate').click()
    if 'final' in sys.argv:
        assert p.locator('#plateNumber').inner_text()=='02 / 57'
        p.locator('#plateList button').nth(4).click()
    p.locator('#locate').click();p.wait_for_function('!campus.flying')
    if 'final' in sys.argv:
        assert p.evaluate('campus.selected.key')=='1492101746'
        assert abs(p.evaluate('campus.view.w')-116)<1
    p.locator('#home').click()
    for term,fname in [('奥冠','aoguan'),('树伞广场','canopies'),('南门牌坊','southview'),('荷园','heweb'),('芷园','zhiweb'),('稻香园','daoweb'),('莘园','xinweb'),('绿榕园','lvweb')]:
        p.locator('#search').fill(term);p.locator('#search').press('Enter');snap(fname)
        assert term in p.locator('#info h2').inner_text()
    p.locator('#home').click();p.wait_for_function('!campus.flying')
    p.locator('#options').click()
    for layer in ['city','street','viaduct']:
        p.locator('#layer_'+layer).uncheck()
    p.locator('#options').click()
    p.locator('#bridge').click()
    assert p.locator('#layer_viaduct').is_checked()
    p.locator('#options').click()
    for layer in ['city','street']:p.locator('#layer_'+layer).check()
    p.locator('#options').click()
    snap('bridge')
    p.locator('#connect').click();snap('express')
    p.locator('#search').fill('华南快速路高架桥');p.locator('#search').press('Enter')
    assert p.evaluate('campus.selected.key')=='s4'
    p.locator('#search').fill('紫荆桥');p.locator('#search').press('Enter')
    assert p.evaluate('campus.selected.key')=='zijing'
    if 'bridge' in sys.argv:sys.exit()
    for key,fn in [('linfeng','pavilion'),('360207032','dairy'),('317102401','westmeal'),('solarterms','garden'),('lionfountain','fountain'),('canopy','grove'),('bauhinia','blossom')]:
        p.evaluate('(k)=>campus.choose(campus.places.find(q=>q.key===k))',key);snap(fn)
    p.locator('#home').click();p.wait_for_function('!campus.flying')
    p.locator('#search').fill('行政楼');p.locator('#search').press('Enter');snap('detail')
    p.locator('#editName').click();p.locator('#nick').fill('个人地名测试');p.locator('#nickSave').click()
    assert p.locator('#info h2').inner_text()=='个人地名测试'
    p.reload();p.wait_for_function('window.campus && campus.rd.info.render.triangles>0')
    p.locator('#search').fill('个人地名测试');p.locator('#search').press('Enter')
    assert p.locator('#info h2').inner_text()=='个人地名测试'
    p.locator('#editName').click();p.locator('#nickDefault').click()
    assert p.locator('#info h2').inner_text()=='行政楼'
    with p.expect_download() as output:p.locator('#shot').click()
    print('export',output.value.suggested_filename)
    p.locator('#startAt').click()
    p.locator('#to').select_option(label='第四教学大楼');snap('walking')
    print('dist',p.locator('#distance').inner_text())
    p.locator('#home').click();p.wait_for_timeout(1000)
    p.locator('#time').click();p.evaluate("campus.choose(campus.places.find(q=>q.key==='southgate'))");snap('gate')
    p.locator('#time').click();p.evaluate('campus.zone(1)');snap('central')
    p.evaluate("campus.choose(campus.places.find(q=>q.key==='1492101744'))");snap('stadium')
    p.evaluate('campus.zone(1)');p.wait_for_function('!campus.flying')
    p.locator('#options').click();p.locator('#heat').click();p.locator('#layer_trees').click();snap('heat')
    p.locator('#layer_trees').click();p.locator('#heat').click();p.locator('#options').click()
    p.locator('#play').click();p.wait_for_timeout(1650);p.locator('#pause').click();snap('tour')
    p.evaluate("()=>{for(let n=0;n<28;n++)document.getElementById('next').click()}")
    assert p.evaluate('campus.selected.key')=='southgate'
    p.locator('#stop').click();p.wait_for_timeout(1100)
    p.set_viewport_size({'width':980,'height':889})
    p.locator('#departments').click();snap('schools980')
    assert p.evaluate("document.documentElement.scrollWidth<=980 && document.querySelector('#schools').getBoundingClientRect().right<=980")
    p.locator('#closeSchools').click()
    for term,fname in [('荷园','he980'),('芷园','zhi980'),('莘园','xin980')]:
        p.locator('#search').fill(term);p.locator('#search').press('Enter');snap(fname)
        p.locator('#entrance').click();snap(fname+'_detail')
        assert p.evaluate('campus.view.w<50')
        p.locator('#entrance').click();p.wait_for_function('!campus.flying')
        assert p.evaluate('campus.view.w>90')
    p.locator('#home').click();p.wait_for_function('!campus.flying')
    p.set_viewport_size({'width':390,'height':844});snap('mobile')
    p.locator('#search').fill('5号楼');p.locator('#search').press('Enter');snap('m_detail')
    p.locator('#bridge').click();snap('m_bridge')
    b.close()
