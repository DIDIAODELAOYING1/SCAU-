"""Validate the portable release with all network requests disabled."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
qa = root / "qa/acceptance"
qa.mkdir(exist_ok=True, parents=True)
portable = root.parent / "Digital-SCAU-Offline.html"
checked = {}
errors = []

def compare(page):
    page.wait_for_selector("#frame[data-ready=true]")
    assert page.locator("#camera option").count() == 19
    for i in range(19):
        page.select_option("#camera",index=i)
        page.wait_for_function("i=>document.querySelector('#frame').dataset.ready==='true' && +document.querySelector('#camera').value===i",arg=i)
        assert page.evaluate("Array.from(document.querySelectorAll('#frame img')).filter(i=>i.naturalWidth>0).length >= 2")
    return 19

with sync_playwright() as w:
    b = w.chromium.launch(channel="msedge",headless=True)
    ctx = b.new_context(viewport={"width":1366,"height":830},offline=True)
    ctx.set_default_timeout(20000)
    p = ctx.new_page()
    p.on("pageerror",lambda e:errors.append(str(e)[:150]))
    ctx.on("requestfailed",lambda r:errors.append(r.url.split("/")[-1][:100]))
    ctx.on("request",lambda r:errors.append("Unexpected fetch "+r.url[:80]) if r.url.startswith(("file:","http:","https:")) and r.url!=portable.as_uri() else None)
    p.goto(portable.as_uri(),timeout=80000)
    p.wait_for_function("window.campus && campus.rd.info.render.triangles>0",timeout=60000)
    checked["firstFramePollMs"] = round(p.evaluate("performance.now()"))
    if p.evaluate("!!campus.twin.intro"):p.click("#skip")
    p.wait_for_function("campus.twin.ready && !campus.flying")
    checked["tiles"] = p.evaluate("Object.keys(localTiles).length")
    assert checked["tiles"]==38
    p.click("#discover")
    p.click("#photoTour")
    checked["refs"] = p.locator("#refPick option").count()
    assert checked["refs"] == 8
    for i in range(checked["refs"]):
        p.select_option("#refPick",index=i)
        p.evaluate("document.querySelector('#overlay').decode()")
    p.click("#compEnd")
    p.click("#showAlbum")
    checked["album"] = p.locator("#plateList button").count()
    for i in range(checked["album"]):
        p.evaluate("document.querySelector('#photo').decode()")
        p.evaluate("document.querySelector('#nextPlate').click()")
    p.click("#closeAlbum")
    print(checked,errors,flush=True)
    if not p.is_visible("#pairing"):p.click("#discover")
    with ctx.expect_page() as other:p.click("#pairing")
    q = other.value
    checked["portablePairs"] = compare(q)
    q.close()
    ctx.close()
    assert not errors,errors
    ctx = b.new_context(viewport={"width":1366,"height":830},offline=True)
    ctx.on("requestfailed",lambda r:errors.append(r.url.split("/")[-1][:100]))
    p = ctx.new_page()
    p.goto((root / "开始浏览.html").as_uri())
    p.evaluate("Promise.all(Array.from(document.images,i=>{i.loading='eager';return i.decode()}))")
    p.screenshot(path=qa/"start.jpg",quality=90)
    checked["landingImages"] = p.locator("img").count()
    p.click("a[href='compare.html']")
    checked["localPairs"] = compare(p)
    p.close()
    ctx.close()
    ctx=b.new_context(offline=True)
    ctx.add_init_script("let ctx0=HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext=function(type,...args){return type.startsWith('webgl')?null:ctx0.call(this,type,...args)}")
    p=ctx.new_page()
    p.goto(portable.as_uri(),timeout=60000)
    p.wait_for_selector("body.no3d #loading a")
    p.locator("#loading a").first.click()
    p.wait_for_selector("#frame[data-ready=true]")
    checked["noWebGL"]=True
    b.close()

checked.update(errors=errors,passed=not errors)
print(checked)
(qa/"offline.json").write_text(json.dumps(checked,indent=2),encoding="utf8")
assert not errors,errors
