"""Procedural repeatable relief maps in physical units. No photo inputs."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
import json
root=Path(__file__).resolve().parents[1]/'materials'
np.random.seed(5049)
N=768
v,u=np.mgrid[:N,:N]/N
def noise(s):
 a=blur(np.random.randn(N,N),s,mode='wrap')
 return a/a.std()
def clamp(a):return np.clip(a,0,1)
def seam(a):return abs(np.mod(a+.5,1)-.5)
def img(a):return Image.fromarray((clamp(a)*255+.5).astype('u1'))
types={'brick':('红砖',.78,0,.005),'tile':('绿色琉璃瓦',.31,0,.028),'slate':('灰瓦',.63,0,.023),'concrete':('浅色混凝土',.76,0,.003),'cement':('水泥路面',.8,0,.006),'asphalt':('沥青',.87,0,.005),'paver':('步道砖',.76,0,.007),'granite':('花岗石',.42,0,.002),'metal':('金属栏杆',.32,.9,.0006),'glass':('幕墙玻璃',.13,0,.0002),'water':('水面',.084,0,.023),'grass':('草地',.86,0,.019),'dirt':('泥土',.94,0,.009),'bark':('树皮',.85,0,.018),'leaf':('叶脉',.57,0,.007)}
atlas=[Image.new('RGB',(2048,2048)) for i in range(3)]
out=[]
for idx,(key,(name,r,m,h)) in enumerate(types.items()):
 dest=root/key;dest.mkdir(exist_ok=True,parents=True)
 f=noise(.62); a=noise(3); b=noise(17);c=noise(41)
 value=.815+.025*f+.015*a+.017*b+.012*c
 relief=.48+.1*f+.06*a+.052*b
 occ=np.ones_like(u)
 if key in ('brick','paver','cement','granite'):
  cols,rows={'brick':(12,40),'paver':(12,24),'cement':(2,2),'granite':(5,6)}[key]
  row=np.floor(v*rows);x=u*cols+row*.5*(key in ('brick','paver'))
  edge=2.88*np.minimum(seam(x)/cols,seam(v*rows)/rows)+f*.00065
  t=clamp((edge-.002)/.004)
  relief=.1+relief*t
  value+=np.random.uniform(-.055,.055,(rows,cols))[row.astype(int),np.floor(x).astype(int)%cols]
  value=value*t+(.945 if key=='brick' else .54)*(1-t)
  occ=.75+.25*t
  if key=='granite':value+=.072*f
 elif key in ('tile','slate'):
  waves=(.5+.5*np.cos(2*np.pi*u*16))**3
  edge=clamp(seam(v*10)*25)
  relief=.16+.60*waves+.17*((10*v)%1)+.055*a
  value+=.08*waves-.16*(1-edge)
  occ=.88+.12*edge
 elif key=='bark':
  grain=np.sin(2*np.pi*u*58+b*1.7+a*.43)
  relief=.47+.23*grain+.09*a;value+=grain*.082
 elif key=='grass':value+=f*.047+a*.042+.022*c
 elif key=='asphalt':value+=.061*f+.02*a
 elif key=='leaf':relief+=.21*np.sin(2*np.pi*v*24+abs(u-.5)*91)
 elif key=='water':
  relief=.46+.12*b+.06*a+.09*np.sin(2*np.pi*(u*3+v*14)+b*.91)
  value=.82+.05*b+.008*a
 elif key in ('metal','glass'):value=.84+.01*a+.011*c
 def normal(a):
  xx,yy=[(np.roll(a,-1,axis=k)-np.roll(a,1,axis=k))*(-h*N/5.76) for k in (1,0)]
  n=np.dstack([xx,-yy,np.ones_like(xx)])
  return img(.5+.5*n/np.linalg.norm(n,axis=2,keepdims=True))
 maps=[img(value).convert('RGB'),normal(relief),img(np.dstack([occ,clamp(r*(1+.06*a+.03*b)),np.ones_like(u)*m]))]
 for i,(file,pic) in enumerate(zip(('basecolor','normal','orm'),maps)):
  pic.save(dest/(file+'.jpg'),quality=94,subsampling=0)
  atlas[i].paste(pic.resize((512,512),Image.Resampling.LANCZOS),(512*(idx%4),512*(idx//4)))
 img(relief).save(dest/'height.png')
 normal(f*.09+.04*a).save(dest/'detail-normal.jpg',quality=90,subsampling=0)
 out.append(dict(key=key,name=name,tile_m=2.88,amplitude_m=h,roughness=r,metalness=m,atlasIndex=idx))
for i,p in enumerate(atlas):p.save(root/f'atlas{i}.jpg',quality=91,subsampling=0)
(root/'catalog.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
(root/'README.md').write_text('所有纹理为本工程用固定随机种子生成。一个重复单元 2.88 米，红砖含灰缝约 240 × 72 毫米。basecolor 是与模型颜色相乘的中性明度，normal 为 OpenGL 切线法线，orm 的红绿蓝分别编码遮蔽、粗糙度与金属度。高度为归一化起伏，幅度见 catalog.json。网页使用 4 × 4 图集与分级采样，独立高度及细节法线供离线编辑。图集按从左至右、从上到下编号。',encoding='utf8')
