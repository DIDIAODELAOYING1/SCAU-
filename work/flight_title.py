"""Typeset a small series of location captions as textures for the final pass."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import math
FONT=Path('C:/Windows/Fonts')
CUES=[
(0.,4.05,'华南农业大学','广州五山   /   校园三维沙盘'),
(5.46,9.04,'南门牌坊','十二根石柱分列前后，托起五开间牌坊'),
(12.32,17.74,'行政楼','主楼两侧，绿瓦屋顶逐级降低'),
(19.01,23.59,'红满堂','洪泽湖畔，一圈小拱环绕浅穹顶'),
(24.06,26.83,'图书馆总馆','从主校区向东，飞往昭阳湖'),
(28.79,32.52,'生命科学学院','北侧塔楼旁，宽台阶通向架空连廊'),
(33.75,38.15,'农学院','昭阳湖西岸，弧形外墙连接两座玻璃楼梯间'),
(40.86,45.21,'泰山运动场','白色弧形顶棚下，四色看台面向绿茵场'),
(46.29,49.75,'奥冠综合体育馆','三座场馆以架空平台和连廊相连'),
(50.7,54.1,'五山校园全景','地图数据  © OpenStreetMap contributors  ·  Overture Maps Foundation'),
]
@lru_cache(None)
def font(ft,size,weight):
    f=ImageFont.truetype(str(FONT/('NotoSerifSC-VF.ttf' if ft=='serif' else 'NotoSansSC-VF.ttf')),size)
    f.set_variation_by_axes([weight])
    return f
def art(i,W):
    sw=2
    k=W*sw/1920.
    a,b,title,sub=CUES[i]
    shot=i==0
    bmp=Image.new('RGBA',(int(W*.625)*sw,round(W*308/1920)*sw))
    d=ImageDraw.Draw(bmp)
    def text(x,y,txt,pt,spacing,fam,weight,color):
        f=font(fam,int(pt*k),weight)
        for c in txt:
            d.text((round(x*k),round(y*k)),c,font=f,anchor='ls',fill=color)
            x+=f.getlength(c)/k+spacing
    white='#fffcf1'; gold='#f7d78c'
    s=1.17 if shot else 1.
    x=111
    y=308-207 if shot else 308-175
    def line(pts,thick=1.8):
        d.line([(round((x+p*s)*k),round((y+q*s)*k)) for p,q in pts],fill=gold,width=max(1,round(thick*k)),joint='curve')
    line([(0,0),(48,0),(62,-1),(76,-5),(87,-12)])
    def leaf(x0,y0,a,l,w):
        p=[]
        for j in range(32):
            theta=j*math.pi/16
            h=.5*l*(1+math.cos(theta));v=w*math.sin(theta)**3
            p.append((round((x+s*(x0+h*math.cos(a)-v*math.sin(a)))*k),round((y+s*(y0+h*math.sin(a)+v*math.cos(a)))*k)))
        d.polygon(p,gold)
    for j in range(3):
        leaf(52+9*j,-j*j-.5,-.87-j*.1,14,2.6)
        leaf(54+9*j,-j*j+.3,.8-.17*j,14,2.6)
    leaf(80,-7.8,-.45,16,2.7)
    if shot:
        text(106,187,title,75,6,'serif',680,white)
        text(111,247,sub,31,4,'sans',480,white)
    else:
        text(107,199,title,55,3,'serif',680,white)
        text(111,246,sub,23 if i==len(CUES)-1 else 29,.4 if i==len(CUES)-1 else 1.45,'sans',480,white)
    return bmp.resize((bmp.width//sw,bmp.height//sw),Image.Resampling.LANCZOS)
def ease(x):
    x=min(1,max(0,x))
    return x*x*(3-2*x)
class Captions:
    def __init__(self,ctx,w,h):
        self.images=[]
        for i,cue in enumerate(CUES):
            image=art(i,w)
            tx=ctx.texture(image.size,4,image.tobytes())
            tx.repeat_x=tx.repeat_y=False
            self.images.append(tx)
    def draw(self,p,t,unit):
        for i,(a,b,_,_) in enumerate(CUES):
            if a<=t<b:
                start=ease((t-a)/(.68 if i in (0,len(CUES)-1) else .40))
                if not i:start=.97+.03*start
                end=1. if i==len(CUES)-1 else ease((b-t)/.44)
                p['opacity'].value=start*end
                p['offset'].value=(1.-start)*.015
                self.images[i].use(unit)
                return
        self.images[0].use(unit)
        p['opacity'].value=0.
        p['offset'].value=0.
