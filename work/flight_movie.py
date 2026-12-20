"""Generate the continuous shot directly from the model and its score."""
import subprocess,queue,time,threading,argparse
from flight import P,O,Shot
from flight_title import Captions

def movie(w=2560,fps=60,samples=8,trial=False,plain=False):
    h=w*9//16
    assert h%2==0
    n=fps*54
    path=P/('fly_trial.mp4' if trial else 'fly_master.mp4' if not plain else 'fly_clean.mp4')
    shot=Shot(w,h)
    if not plain:shot.title=Captions(shot.ctx,w,h)
    c=shot.ctx
    convert=c.compute_shader((P/'flight_pack.glsl').read_text(encoding='utf-8'))
    yuv=c.texture((w,h+h//2),1)
    dst=c.framebuffer([yuv])
    nbytes=w*h*3//2
    gpu=[c.buffer(reserve=nbytes,dynamic=True) for _ in range(4)]
    bitrate='32M' if w<=2560 else '55M'
    maxrate='58M' if w<=2560 else '85M'
    cmd=['ffmpeg','-y','-hide_banner','-nostdin','-loglevel','warning','-f','rawvideo','-pix_fmt','nv12','-color_range','tv','-colorspace','bt709','-s:v',f'{w}x{h}','-framerate',str(fps),'-i','pipe:0','-i',str(P/'flight_music.wav'),
         '-map','0:v:0','-map','1:a:0','-c:v','h264_nvenc','-preset','p6','-tune','hq','-profile:v','high','-rc','vbr','-b:v',bitrate,'-maxrate',maxrate,'-bufsize',maxrate,'-cq','16','-bf','3','-g',str(2*fps),'-rc-lookahead','24','-spatial-aq','1','-aq-strength','7','-temporal-aq','1','-multipass','qres',
         '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-ar','48000','-shortest','-movflags','+faststart','-metadata','title=华南农业大学 · 五山校园三维沙盘','-metadata','comment=一镜到底 | © OpenStreetMap contributors, Overture Maps Foundation | https://www.openstreetmap.org/copyright',str(path)]
    enc=subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=2*nbytes)
    q=queue.Queue(6)
    errors=[]
    def worker():
        try:
            while True:
                frame=q.get()
                if frame is None:break
                assert enc.stdin.write(frame)==nbytes
            enc.stdin.close()
        except BaseException as e:errors.append(e)
    thread=threading.Thread(target=worker,daemon=True)
    thread.start()
    def send(data):
        while not errors:
            try:q.put(data,timeout=.25);return
            except queue.Full:pass
        raise RuntimeError(str(errors[0]))
    if trial:
        moments=[s+j/fps for s in [0.,3.25,7.,9.42,14.66,21.,25.3,27.,31.,35.,39.5,43.,48.,53.5] for j in range(fps//3)]
    else:
        moments=[(i+.5)/fps for i in range(n)]
    total=len(moments)
    start=time.perf_counter()
    for i in range(total+len(gpu)):
        buf=gpu[i%len(gpu)]
        if i>=len(gpu):send(buf.read())
        if i>=total:continue
        t=moments[i]
        # More time samples on fast moves to smooth the fine lines of roofs and roads.
        fast=(2.45<t<6.25 or 8.6<t<12.05 or 22.94<t<24.42 or 26.4<t<28.6 or 38.3<t<41.38 or 45.3<t<46.6 or 49.55<t<52.1)
        shot.render(t,samples+4 if fast else samples,fps)
        shot.final_tex.use(0)
        yuv.bind_to_image(0,read=False,write=True)
        convert.run((w+31)//32,(h+15)//16)
        c.memory_barrier()
        dst.read_into(buf,components=1,alignment=1)
        if i%120==0 or i==total-1:
            elapsed=time.perf_counter()-start
            print(f'{i+1:4d}/{total}  t={t:.3f}  elapsed {elapsed:.1f}s   {(i+1)/elapsed:.1f}fps  {c.error}',flush=True)
    send(None)
    thread.join()
    status=enc.wait()
    if errors or status:raise RuntimeError((errors,status))
    print(path,path.stat().st_size,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--trial',action='store_true')
    ap.add_argument('--plain',action='store_true')
    ap.add_argument('--width',type=int,default=2560)
    ap.add_argument('--fps',type=int,default=60)
    ap.add_argument('--samples',type=int,default=8)
    a=ap.parse_args()
    movie(a.width,a.fps,a.samples,a.trial,a.plain)
