"""A single interpolated perspective camera, in the campus model's local metres."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
# seconds, target x/y/z, distance expressed as frame width, bearing from S, depression
K=np.array([
[-2,60,-214,7,5740,-18,45],
[0,31,-232,9,5150,-13,45],
[1.7,-5,-228,9,4300,-9,48],
[3.0,-85,-393,9,2200,-4,47],
[4.55,-130,-630,8,425,1,33],
[5.65,-125,-653,11,117,5,19],
[6.65,-124,-653,11.6,57,6,12],
[7.73,-124,-653,11.7,48,2,10],
[8.52,-125,-652,12,58,2,14],
[9.6,-146,-614,16,162,12,26],
[10.65,-251,-490,20,285,21,34],
[11.85,-384,-397,23,331,23,29],
[13.16,-477,-345,26,244,15,21],
[14.85,-487,-319,31,174,2,15],
[16.0,-488,-317,32,171,-10,17],
[17.75,-545,-305,24,276,-25,31],
[19.25,-661,-293,14,252,-30,39],
[20.6,-678,-246,15,113,-34,35],
[21.9,-677,-238,17,72,-47,27],
[22.72,-672,-235,17,98,-56,29],
[24.1,-588,-168,20,252,-78,36],
[25.65,-483,-89,25,315,-103,38],
[27.2,-202,29,16,680,-132,46],
[28.65,109,116,13,436,-159,39],
[30.25,178,73,21,175,-184,24],
[31.6,181,73,22,148,-201,21],
[32.9,154,134,17,232,-225,28],
[34.35,56,245,16,221,-257,29],
[35.9,24,252,21,159,-280,21],
[36.95,23,252,21,167,-293,22],
[38.25,88,179,19,337,-302,33],
[39.85,375,-92,20,917,-305,48],
[41.4,606,-436,19,416,-305,46],
[42.85,620,-464,18,260,-299,39],
[43.85,619,-468,18,242,-291,33],
[45.35,540,-571,29,354,-294,30],
[46.85,225,-640,27,490,-303,34],
[48.1,150,-652,30,409,-315,26],
[49.3,103,-611,26,715,-330,33],
[51.3,-38,-289,12,2850,-345,44],
[53.35,-24,-197,6,4980,-355,51],
[54.3,-16,-186,6,5100,-357,52],
[56,-14,-185,6,5120,-358,52],
],float)
def curve():
    a=K[:,1:].copy()
    a[:,3]=np.log(a[:,3])
    t=np.arange(-1.8,55.8,.01)
    p=PchipInterpolator(K[:,0],a)(t)
    p[:,4]=CubicSpline(K[:,0],a[:,4])(t)
    # Smooth all six channels with a symmetric shutter-independent kernel.
    return CubicSpline(t,gaussian_filter1d(p,26,axis=0))
path=curve()
def view(t):
    x,y,z,logw,a,p=path(t)
    w=np.exp(logw)
    return np.array([x,y,z]),w,a,p
def unit(v):
    return v/np.linalg.norm(v)
def look(eye,center):
    bz=unit(eye-center); bx=unit(np.cross((0,0,1),bz)); by=np.cross(bz,bx)
    m=np.eye(4);m[:3,:3]=[bx,by,bz]
    m[:3,3]=-m[:3,:3]@eye
    return m
def smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def perspective(t,aspect=16/9):
    tar,w,a,p=view(t)
    a,p=np.deg2rad([a,p])
    ratio=1.04+.55*smooth((np.log(w)-np.log(500))/np.log(4800/500))
    eye=tar+ratio*w*np.array([np.sin(a)*np.cos(p),-np.cos(a)*np.cos(p),np.sin(p)])
    cam=look(eye,tar)
    f=ratio*2
    near,far=w*.025, max(5600,ratio*w+4000)
    pr=np.array([[f,0,0,0],[0,f*aspect,0,0],[0,0,(far+near)/(near-far),2.*far*near/(near-far)],[0,0,-1,0]])
    return pr,cam,eye,w

