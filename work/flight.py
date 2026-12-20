"""Render the offline diorama as one continuous tracked shot on a standalone GPU."""
from pathlib import Path
import json,sys,os,struct,time,subprocess
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent
O=P.parent/'outputs'
sys.path.insert(0,str(P/'filmdeps'))
import moderngl as gl
import flight_cam as cam

def mat(s,k,m):
    s[k].write(np.ascontiguousarray(m.T,'f4').tobytes())
def stage(path,defines=()):
    return (P/path).read_text().replace('#version 430','#version 430\n'+''.join('#define '+v+'\n' for v in defines))
def program(ctx,f,defs=()):
    return ctx.program(vertex_shader=stage(f,(*defs,'VTX')),fragment_shader=stage(f,defs))
def mesh():
    data=(P/'scene.bin').read_bytes()
    n=struct.unpack_from('<I',data)[0]
    groups=json.loads(data[4:4+n])['groups']
    tot=sum(g['n'] for g in groups)
    v=np.empty((tot,3,4),np.float32)
    bounds=[]; at=0; offset=n+4
    for g in groups:
        n=g['n']
        pos=np.frombuffer(data,dtype='<f4',count=n*9,offset=offset).reshape(n,3,3)
        rgba=np.frombuffer(data,dtype='u1',count=n*4,offset=offset+36*n).reshape(n,4).copy()
        rgba[:,3]={'water':2,'trees':3,'buildings':4,'icons':4,'city':5,'viaduct':6}.get(g['layer'],1)
        # Make spatial tiles to skip off-screen geometry during close approaches.
        if n>=7000:
            pt=pos.mean(axis=1)
            tile=(np.floor(pt[:,0]/105)+48*np.floor(pt[:,1]/105)).astype(np.int32)
            s=np.argsort(tile,kind='stable')
            pos=pos[s];rgba=rgba[s]
            ids=np.r_[0,1+np.where(np.diff(tile[s])!=0)[0],n]
        else: ids=np.array([0,n])
        v[at:at+n,:,:3]=pos
        v[at:at+n,:,3:]=rgba.view('f4').reshape(n,1,1)
        low=np.minimum.reduceat(pos.min(axis=1),ids[:-1],axis=0)
        high=np.maximum.reduceat(pos.max(axis=1),ids[:-1],axis=0)
        bounds.append(np.c_[low,high,3*(ids[:-1]+at),3*np.diff(ids)])
        offset+=n*40;at+=n
    return v,np.concatenate(bounds)
class Shot:
    def __init__(self,W,H,quick=False):
        t=time.perf_counter()
        self.W,self.H=W,H
        self.ctx=c=gl.create_standalone_context(require=430)
        print(c.info['GL_RENDERER'],W,H,flush=True)
        self.draw=program(c,'flight_scene.glsl')
        sh=program(c,'flight_scene.glsl',('SHADOW',))
        self.lens=program(c,'flight_lens.glsl')
        self.end=program(c,'flight_finish.glsl')
        self.post=c.vertex_array(self.lens,[])
        self.output=c.vertex_array(self.end,[])
        v,r=mesh()
        self.vertex=c.buffer(v)
        self.va=c.vertex_array(self.draw,[(self.vertex,'3f 4f1','pos','rgba')])
        shadowgeo=c.vertex_array(sh,[(self.vertex,'3f 4x','pos')])
        self.centers=(r[:,:3]+r[:,3:6])/2
        self.extents=(r[:,3:6]-r[:,:3])/2
        self.commands=np.array(np.stack((r[:,7],np.ones(len(r)),r[:,6],np.zeros(len(r)),np.zeros(len(r))),axis=1),np.uint32)
        self.indirect=c.buffer(self.commands)
        self.sun=cam.unit(np.array([.59,-.83,1.08]))
        self.draw['sun'].value=tuple(self.sun)
        c.enable_only(gl.DEPTH_TEST)
        self.maps=[]
        for name,matrix,size,ext,target in [
                ('fullmap','wide',(4096,3072) if quick else (8192,6144),[2510,1882.5],[0,0,0]),
                ('closemap','detail',(5120,4096) if quick else (12800,10240),[1110,888],[-120,-160,20])]:
            center=np.array(target)
            tr=np.diag([1/ext[0],1/ext[1],-1/2700,1])@cam.look(center+self.sun*2700.,center)
            tr[2,3]-=1.
            mat(self.draw,matrix,tr)
            mat(sh,'proj',tr)
            tex=c.depth_texture(size)
            tex.compare_func='<='
            tex.filter=(gl.LINEAR,gl.LINEAR)
            tex.repeat_x=tex.repeat_y=False
            fb=c.framebuffer(depth_attachment=tex)
            fb.use();fb.clear(depth=1.)
            shadowgeo.render(gl.TRIANGLES)
            self.maps.append((fb,tex))
            self.draw[name].value=len(self.maps)-1
        def img(filename):
            im=Image.open(P/filename).convert('L').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            tx=c.texture(im.size,1,im.tobytes())
            tx.build_mipmaps()
            tx.repeat_x=tx.repeat_y=False
            return tx
        self.ao=img('shade.png');self.plinth=img('plinth.png')
        self.draw['contact'].value=2
        self.lens['plinth'].value=3
        self.colors=c.texture((W,H),4)
        self.normals=c.texture((W,H),2,dtype='f2')
        self.depth=c.depth_texture((W,H));self.depth.compare_func=''
        for tx in [self.colors,self.normals,self.depth]:
            tx.repeat_x=tx.repeat_y=False
        for tx in (self.depth,self.normals):tx.filter=(gl.NEAREST,gl.NEAREST)
        self.lens['rgb'].value=4;self.lens['norms'].value=5;self.lens['zbuf'].value=6
        self.world=c.framebuffer([self.colors,self.normals],self.depth)
        self.comp=c.texture((W,H),4,dtype='f2')
        self.mix=c.framebuffer([self.comp])
        self.final_tex=c.texture((W,H),4)
        self.final=c.framebuffer([self.final_tex])
        self.end['source'].value=7
        self.end['title'].value=8
        self.empty=c.texture((1,1),4,b'\0'*4)
        self.title=None
        c.blend_func=(gl.ONE,gl.ONE)
        self.active=None
        c.finish()
        print('scene ready',round(time.perf_counter()-t,3),len(r),'tiles',flush=True)
    def cull(self,m):
        fr=np.r_[m[3]+m[:3],m[3]-m[:3]]
        ok=np.all(self.centers@fr[:,:3].T+fr[:,3]+self.extents@np.abs(fr[:,:3]).T>=-.08,axis=1)
        cmd=self.commands[ok]
        self.indirect.write(cmd)
        return len(cmd)
    def render(self,t,n=1,fps=60):
        c=self.ctx
        self.maps[0][1].use(0);self.maps[1][1].use(1)
        self.ao.use(2);self.plinth.use(3)
        self.colors.use(4);self.normals.use(5);self.depth.use(6);self.comp.use(7)
        self.mix.use();self.mix.clear()
        self.lens['weight'].value=1./n
        W,H=self.W,self.H
        for i in range(n):
            st=t+((i+.5)/n-.5)*.55/fps
            pr,view,eye,w=cam.perspective(st,W/H)
            if n>1:
                x,y=(i+.5)/n-.5,((i*(5 if n in (8,12) else 7 if n in (16,20) else 3))%n+.5)/n-.5
                if n==4:x,y=[(-.125,-.375),(.375,-.125),(-.375,.125),(.125,.375)][i]
                pr[0,2]=2*x/W;pr[1,2]=2*y/H
            m=pr@view
            k=self.cull(m)
            self.world.use();c.enable_only(gl.DEPTH_TEST)
            self.world.clear(.92,.94,.92,1.,depth=1.)
            mat(self.draw,'proj',m)
            self.draw['eye'].value=tuple(eye)
            self.draw['width'].value=w
            self.draw['t'].value=st
            self.va.render_indirect(self.indirect,mode=gl.TRIANGLES,count=k)
            self.mix.use();c.enable_only(gl.BLEND)
            mat(self.lens,'rot',view[:3,:3])
            self.lens['scale'].value=(1/pr[0,0],1/pr[1,1])
            self.lens['depthAB'].value=(pr[2,2],pr[2,3])
            self.lens['eye'].value=tuple(eye)
            self.lens['focus'].value=w*pr[0,0]/2
            self.post.render(gl.TRIANGLES,vertices=3)
        self.final.use();c.enable_only(0)
        if self.title is not None:
            self.title.draw(self.end,t,8)
        else:
            self.empty.use(8);self.end['offset'].value=0.;self.end['opacity'].value=0.
        self.output.render(gl.TRIANGLES,vertices=3)
    def sample(self,t,n=1):
        self.render(t,n)
        return Image.frombytes('RGB',(self.W,self.H),self.final.read(components=3,alignment=1))
def check():
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--width',type=int,default=640)
    ap.add_argument('--times',nargs='+',type=float,default=list(np.arange(0,54.01,1.5)))
    ap.add_argument('--n',type=int,default=1)
    ap.add_argument('--label',action='store_true')
    ap.add_argument('--full',action='store_true')
    ap.add_argument('--save',action='store_true')
    ap.add_argument('--out',default='testflight')
    ap.add_argument('--cols',type=int,default=4)
    args=ap.parse_args()
    shot=Shot(args.width,args.width*9//16,quick=not args.full)
    if args.label:
        from flight_title import Captions
        shot.title=Captions(shot.ctx,shot.W,shot.H)
    w=min(480,shot.W);h=int(w*9/16);cols=args.cols
    sheet=Image.new('RGB',(cols*w,h*((len(args.times)+cols-1)//cols)))
    t0=time.perf_counter()
    for i,s in enumerate(args.times):
        image=shot.sample(s,args.n)
        if args.save:image.save(P/(args.out+str(s)+'.png'))
        thumb=image.resize((w,h),Image.Resampling.LANCZOS)
        d=ImageDraw.Draw(thumb);d.text((6,3),str(round(s,2)),fill='white',stroke_width=2,stroke_fill='black',font_size=16)
        sheet.paste(thumb,((i%cols)*w,(i//cols)*h))
    print('avg ms',1000*(time.perf_counter()-t0)/len(args.times),shot.ctx.error,flush=True)
    sheet.save(P/(args.out+'.jpg'),quality=93)
if __name__=='__main__':check()
