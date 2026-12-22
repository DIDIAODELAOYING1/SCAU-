"""Render the complete 54-second opening from the standalone WebGL viewer.

Prerequisites: run flight2.py, pack2.py, flight_music.py in this order.
The renderer uses the same trajectory and camera projection as the website.
Only the location captions and credits are added after each 3D frame.
"""
from pathlib import Path
import argparse, base64, hashlib, json, shutil, subprocess, time
import numpy as np
from playwright.sync_api import sync_playwright
from audit import load

SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
MOVIE=ROOT/'media'/'Digital-SCAU.mp4'
SCORE=SRC/'flight_music.wav'
TESTS=[0.1,2.1,4.5,5.9,7.15,8.35,9.2,10.8,12.8,14.9,16.7,18.7,20.29,21.89,22.84,24.8,25.7,27.5,29.45,30.7,32.5,34.74,35.68,37.2,38.55,39.8,41.4,42.8,44.5,46.12,47.4,48.8,50.,51.5,53.]

SCRIPT=r"""([w,h,rate,count])=>{
 const screen=campus.rd.domElement,sheet=document.createElement('canvas')
 sheet.width=w;sheet.height=h
 const g=sheet.getContext('2d',{alpha:false}),scale=w/1920
 const cue=[
  [0,3.84,'广州 · 五山','华南农业大学'],
  [4.79,8.12,'南门牌坊','五山校区南入口'],
  [11.21,13.8,'稻香草海','行政楼南侧'],
  [13.83,17.34,'行政楼','校园中轴'],
  [17.58,20.02,'洪泽湖','湖畔步道'],
  [20.04,23.58,'红满堂','薄壳屋顶与环形高窗'],
  [24.04,26.9,'图书馆总馆','主校区'],
  [28.2,31.18,'第六教学大楼','丁颖礼堂'],
  [32.53,36.38,'紫荆桥','跨越华南快速干线'],
  [37.1,40.64,'泰山区','学生公寓'],
  [42.97,47.14,'启林北试验田','田垄与灌渠']
 ]
 const serif='"Noto Serif SC", "SimSun", serif',sans='"Microsoft YaHei",sans-serif'
 const ease=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)}
 function type(s,font,spacing,x,y,color,center=false){
  g.font=font;g.fillStyle=color;g.textAlign='left';g.textBaseline='alphabetic'
  const widths=[...s].map(c=>g.measureText(c).width)
  if(center)x-=(widths.reduce((a,b)=>a+b,0)+spacing*(widths.length-1))/2
  for(const [i,c] of [...s].entries()){g.fillText(c,x,y);x+=widths[i]+spacing}
 }
 function label(t){
  g.save();g.scale(scale,scale)
  const active=cue.find(([a,b])=>t>=a&&t<b)
  const title=ease((t-50.1)/1.17)
  const grad=g.createLinearGradient(0,1008,0,1080)
  grad.addColorStop(0,'rgba(10,25,23,0)');grad.addColorStop(1,'rgba(8,23,20,.46)')
  g.fillStyle=grad;g.fillRect(0,1008,1920,72)
  if(active){
   const [begin,end,name,description]=active
   const s=begin===0?1:ease((t-begin)/.38)
   g.save();g.globalAlpha=s*ease((end-t)/.39)
   g.translate(112,915+(1-s)*12)
   g.save();g.scale(1.4,1)
   const shade=g.createRadialGradient(18,115,27,18,115,407)
   shade.addColorStop(0,'rgba(8,35,28,.83)')
   shade.addColorStop(.6,'rgba(8,33,27,.50)')
   shade.addColorStop(1,'rgba(8,35,28,0)')
   g.fillStyle=shade;g.fillRect(-100,-400,535,587);g.restore()
   g.fillStyle='#f2cc84';g.fillRect(2,-86,52,4)
   g.shadowColor='rgba(0,0,0,.34)';g.shadowBlur=7;g.shadowOffsetY=2
   type(name,'600 56px '+serif,5,0,-5,'#fffdf2')
   type(description,'400 24px '+sans,3,2,43,'#f7f1df')
   g.restore()
  }
  if(title>0){
   g.save();g.globalAlpha=title
   g.fillStyle='rgba(6,33,30,.73)';g.fillRect(0,0,1920,1080)
   g.translate(0,(1-title)*16)
   type('华南农业大学','600 82px '+serif,15,960,492,'#fffdf1',true)
   type('SOUTH CHINA AGRICULTURAL UNIVERSITY','400 23px Arial',4.3,960,562,'#f8f6e9',true)
   g.fillStyle='#e8c280';g.fillRect(927,621,66,2)
   type('Digital SCAU','italic 42px Georgia',1.1,960,701,'#f2d090',true)
   g.restore()
  }
  g.shadowColor='#0009';g.shadowBlur=4;g.shadowOffsetY=1
  const credit='三维复原  ·  © OpenStreetMap contributors  /  Overture Maps Foundation'
  g.fillStyle='#fffef5';g.font='400 18px '+sans;g.textAlign='right';g.fillText(credit,1870,1043)
  g.restore()
 }
 const raf=()=>new Promise(requestAnimationFrame)
 async function render(t){
  for(let attempts=0;attempts<150;attempts++){
   if(campus.twin.capture)campus.twin.capture(t)
   else {campus.twin.movie(t);await raf()}
   if(campus.twin.ready)return
   await raf()
  }
  throw Error('Tile loading timeout at '+t)
 }
 window.sampleFrame=async t=>{
  const samples=(t>=2.7&&t<6.55||t>=7.1&&t<12.15||t>=16.9&&t<20.05||
   t>=22.9&&t<25.1||t>=26.4&&t<29.2||t>=30.5&&t<33.4||
   t>=35.3&&t<38||t>=39.2&&t<44.2||t>=46.1&&t<51.25)?count:1
  for(let j=0;j<samples;j++){
   const u=t+((j+.5)/samples-.5)*.15/rate
   await render(u)
   g.globalAlpha=1/(j+1);g.drawImage(screen,0,0,w,h)
  }
  g.globalAlpha=1;label(t)
  if(campus.rd.getContext().isContextLost())throw Error('WebGL context lost')
  return sheet.toDataURL('image/jpeg',.967).split(',')[1]
 }
 return [screen.width,screen.height,typeof campus.twin.capture]
}"""

def encoder(out,fps,nvenc):
    codec=(['-c:v','h264_nvenc','-profile:v','high','-preset','p6','-rc','vbr','-cq','16','-b:v','27M','-maxrate','45M','-bufsize','60M','-tune','hq','-bf','3']
      if nvenc else ['-c:v','libx264','-preset','fast','-threads','5','-crf','15','-profile:v','high'])
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin','-f','image2pipe','-framerate',str(fps),'-vcodec','mjpeg','-i','pipe:0',
        '-i',str(SCORE),'-map','0:v:0','-map','1:a:0','-vf','scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p',
        *codec,'-g',str(2*fps),'-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
        '-c:a','aac','-b:a','256k','-ar','48000','-shortest','-movflags','+faststart',
        '-metadata','title=华南农业大学 · 五山校区 | Digital SCAU 2.0',
        '-metadata','comment=3D reconstruction. © OpenStreetMap contributors https://www.openstreetmap.org/copyright / Overture Maps Foundation. Contains modified Copernicus Sentinel data (2026).',
        str(out)]
    return subprocess.Popen(args,stdin=subprocess.PIPE,bufsize=4*1024*1024)

def render(args,tmp):
    w=args.width;h=w*9//16
    assert w%32==0 and 640<=w<=3840
    testing=args.samples_only
    moments=TESTS if testing else [(i+.5)/args.fps for i in range(54*args.fps)]
    dest=tmp/'movie.mp4'
    errors=[]
    with sync_playwright() as pw:
        b,p,device=load(pw,'final',w,h)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('requestfailed',lambda r:errors.append(r.url[:200]))
        p.on('console',lambda e:errors.append(e.text[:1000]) if e.type=='error' else None)
        assert p.evaluate('campus.rd.info.programs.every(p=>p.diagnostics?.runnable!==false)'), 'Initial shader compilation failed'
        p.add_style_tag(content='body>*:not(#map){display:none!important}')
        info=p.evaluate(SCRIPT,[w,h,args.fps,args.samples])
        print('Canvas and deterministic clock',info,flush=True)
        assert info[:2]==[w,h]
        if not testing:assert info[-1]=='function','Rebuild index.html with the capture API first'
        pipe=None if testing else encoder(dest,args.fps,args.nvenc)
        start=time.perf_counter()
        try:
            for i,t in enumerate(moments):
                jpeg=base64.b64decode(p.evaluate('t=>window.sampleFrame(t)',t),validate=True)
                assert jpeg.startswith(b'\xff\xd8') and jpeg.endswith(b'\xff\xd9')
                if errors:raise RuntimeError(errors)
                if testing:(tmp/f'frame{i:02d}.jpg').write_bytes(jpeg)
                else:pipe.stdin.write(jpeg)
                if i%50==0 or i==len(moments)-1:
                    print(i+1,'/',len(moments),'at',round(t,3),'s, wall',round(time.perf_counter()-start,2),'s',flush=True)
        finally:
            b.close()
            if pipe:
                pipe.stdin.close()
                if pipe.wait():raise RuntimeError('ffmpeg failed')
    if testing:
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(tmp/'frame%02d.jpg'),'-vf',
                        'scale=320:180,tile=5x7','-frames:v','1','-q:v','2',str(tmp/'test.jpg')],check=True)
        return
    metrics=verify(dest,args.fps,w)
    metrics.update(trajectory_sha256=hashlib.sha256((SRC/'path2.json').read_bytes()).hexdigest(),
                   samples_on_fast_moves=args.samples,device=device['gl'],browser=device['browser'])
    MOVIE.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(dest,MOVIE)
    MOVIE.with_suffix('.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf8')

def verify(movie,fps,w):
    cmd=['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(movie)]
    probe=json.loads(subprocess.check_output(cmd))
    v,a=probe['streams']
    assert v['width']==w and v['height']==w*9//16 and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
    assert v['r_frame_rate']==f'{fps}/1' and int(v['nb_frames'])==54*fps and abs(float(v['duration'])-54)<.003
    assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2 and abs(float(a['duration'])-54)<.03
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-i',str(movie)]
    frames=np.frombuffer(subprocess.check_output(cmd+['-an','-vf','scale=256:144:flags=area,format=gray','-f','rawvideo','pipe:1']),np.uint8).reshape(-1,256*144)
    assert len(frames)==54*fps
    delta=np.concatenate([np.abs(np.diff(frames[k:k+41].astype('i2'),axis=0)).mean(axis=1) for k in range(0,len(frames),40)])
    avg=frames.mean(axis=1);stdev=frames.std(axis=1,dtype=np.float32)
    assert avg.min()>15 and avg.max()<248 and stdev.min()>5 and not (delta==0).any()
    sound=np.frombuffer(subprocess.check_output(cmd+['-vn','-f','f32le','pipe:1']),'<f4').reshape(-1,2)
    rms=float(np.sqrt(np.mean(sound**2)))
    assert abs(len(sound)/48000-54)<.035 and .01<rms<.5
    checks=dict(file=MOVIE.name if movie.name=='movie.mp4' else movie.name,bytes=movie.stat().st_size,duration_s=float(v['duration']),video='H.264',resolution=[w,w*9//16],fps=fps,
                frames=len(frames),repeated_frames=int((delta==0).sum()),mean_luma_range=[float(avg.min()),float(avg.max())],
                frame_difference_min_median_max=[float(delta.min()),float(np.median(delta)),float(delta.max())],
                audio='AAC stereo 48000 Hz',audio_duration_s=float(a['duration']),audio_rms=rms,sha256=hashlib.sha256(movie.read_bytes()).hexdigest())
    print(checks)
    return checks

def portable():
    """Create a lower-bandwidth progressive copy of the checked master."""
    mobile=MOVIE.with_name('Digital-SCAU-720p.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(MOVIE),'-vf','scale=1280:720:flags=lanczos',
        '-c:v','libx264','-threads','6','-preset','veryfast','-profile:v','high','-level:v','3.1',
        '-pix_fmt','yuv420p','-g','60','-b:v','5500k','-maxrate','7200k','-bufsize','14M',
        '-movflags','+faststart','-c:a','aac','-ac','2','-ar','48000','-b:a','160k',str(mobile)],check=True)
    return check_mobile(mobile)

def check_mobile(mobile):
    metrics=verify(mobile,30,1280)
    metrics.update(file=mobile.name,source_sha256=hashlib.sha256(MOVIE.read_bytes()).hexdigest())
    mobile.with_suffix('.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--samples-only',action='store_true')
    parser.add_argument('--verify-only',action='store_true')
    parser.add_argument('--portable',action='store_true',help='Encode and verify the 720p copy from the 1080p/30 master')
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--fps',type=int,choices=(24,25,30,60),default=30)
    parser.add_argument('--samples',type=int,choices=(1,2,3,4),default=3)
    parser.add_argument('--nvenc',action='store_true')
    parser.add_argument('--scratch',type=Path,default=SRC/'movie-cache')
    args=parser.parse_args()
    if args.portable:portable()
    elif args.verify_only:verify(MOVIE,args.fps,args.width)
    else:
        args.scratch.mkdir(parents=True,exist_ok=True)
        render(args,args.scratch.resolve())
