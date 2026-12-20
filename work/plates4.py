"""Generate local review sheets in Edge, or three supplemental presentation boards from the gallery JPEGs."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
from academic_sites import ROWS
P=Path(__file__).parent
titles={k:r[1] for k,r in enumerate(ROWS,22)}
titles.update({7:'芷园 · 东侧入口',8:'莘园 · 燕山',9:'荷园 · 东南立面',17:'芷园 · 楼梯与雨棚',18:'农林讲习所门楼',19:'莘园 · 柱廊',20:'启林北试验田',21:'荷园 · 门厅'})
titles.update({47:'泰山运动场 · 西侧主席台',48:'华山运动场 · 红跑道与跳高垫',49:'六一运动场 · 北弯道篮球场',50:'启林南运动场 · 蓝色跑道',51:'农学院 · 东侧门厅与台阶',52:'生命科学学院 · 北侧连廊与台阶',53:'泰山 · 弧形桁架与分色座席',54:'启林北 · 匹克球、篮球与排球',55:'华山 · 遮阳棚与西看台',56:'六一 · 东看台、围网与跳远道',57:'启林南 · 西侧绿色阶梯'})
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge',headless=True)
    draft='draft' in sys.argv
    p=b.new_page(viewport={'width':1440,'height':410},device_scale_factor=1 if draft else 2)
    layouts=[('入口与试验田',[18,20,7,17,9,21,8,19],2),('六座教学楼',list(range(22,28)),2),('学院院楼',list(range(28,47)),4)]
    layouts.extend([('四座运动场',[47,48,49,50],2),('两座院楼入口',[28,51,34,52],2),('看台与球场',[53,55,56,57,54,50],2)])
    if draft:layouts=[('changes',[18,20,7,17,9,21,8,19,22,23,24,25,26,27],4),('faculty',list(range(28,47)),4)]
    for k,(name,ids,n) in enumerate(layouts):
        html='<meta charset="utf-8"><title>五山校区</title><style>*{box-sizing:border-box}body{margin:0;font:17px "Microsoft YaHei";color:#133f36;background:#f7f6ef;padding:0 30px}header{display:flex;align-items:center;gap:25px;height:85px}b{font:700 33px SimSun,serif;letter-spacing:3px}header span{font-size:22px}small{color:#547369;margin-left:auto;font:15px Consolas}main{display:grid;gap:15px;grid-template-columns:repeat('+str(n)+',1fr)}img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}section{break-inside:avoid}footer{display:flex;align-items:center;height:52px;color:#52665d;font-size:14px}div{height:43px;display:flex;align-items:center;border-bottom:1px solid #c6d3c9;font-weight:600}em{margin-right:12px;color:#a66436;font:16px Consolas}</style>'
        html+='<header><b>华南农业大学</b><span>五山校区　/　'+name+'</span><small>WUSHAN CAMPUS　 ·　 BLENDER CYCLES</small></header><main>'
        for j,i in enumerate(ids):
            fn=f'hero{i}_draft.png' if draft else f'plate{i}.jpg'
            html+=f'<section><img src="{fn}"><div><em>{i if draft else j+1:02}</em>{titles[i]}</div></section>'
        if not draft and k==2:
            html+='<aside style="padding:18px 19px 0;background:#e7ede2;line-height:1.8;font-size:15px"><strong style="display:block;font-size:18px;margin-bottom:7px">另有 4 处院址位于教学楼</strong>教一　海洋学院<br>教二　水利与土木工程学院<br>教五　外国语学院（A 栋）<br>教六　继续教育学院、国际教育学院、<br>　　　广州都柏林国际生命科学与技术学院</aside>'
        foot='立面与高度依据公开资料推定，田间设施和作物分布为示意。' if k<3 else '参考华农体育学院实景与校方平面图。看台尺寸、场线与设施位置为示意。' if k!=4 else '入口方位参考院楼照片、校友刊和道路关系。农学院门厅位置为推定。'
        html+='</main><footer>'+foot+'<small>© OpenStreetMap contributors　·　Overture Maps Foundation</small></footer>'
        dst=P/('review-'+str(k)+'.html')
        dst.write_text(html,encoding='utf8')
        p.goto(dst.as_uri())
        if not draft:assert p.evaluate('[...document.images].every(im=>im.naturalWidth>100)')
        p.screenshot(path=P/(name+'.png'),full_page=True)
    b.close()
