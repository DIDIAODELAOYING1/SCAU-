"""Aerial theme for the Wushan campus film, 18 measures. No external sounds.

Run python work/flight_music.py for the deterministic stereo 48 kHz master.
Piano, plucked cedar, strings, percussion and room response are synthesized.
"""
import numpy as np
from scipy import signal, ndimage
from scipy.io import wavfile
from pathlib import Path
import re
sr = 48000
size = 54 * sr
beat = .75
tau = 2 * np.pi
rng = np.random.default_rng(37521)
rand = rng.uniform
d = np.zeros((size, 2), 'f')
s = np.zeros_like(d)
def timeline(length):
    return np.arange(int(length*sr), dtype=np.float32)/sr
def midi(note):
    a,sharp,octv = re.fullmatch('([A-G])(#?)([0-9])',note).groups()
    return 12*(int(octv)+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[a]+len(sharp)
def hz(note):
    return 440 * 2**((midi(note)-69)/12)
def edge(t,w):
    return .5-.5*np.cos(np.clip(t/w,0,1)*np.pi)
def place(when,y,gain,pan,send=.4):
    i=round(when*sr)
    n=min(len(y),size-i)
    start=max(0,-i)
    if start>=n:return
    for ch,c in enumerate((1-pan,1+pan)):
        j=slice(i+start,i+n)
        a=y[start:n]*(gain*c**.5)
        d[j,ch]+=a
        s[j,ch]+=a*send
def air(n,bands):
    q=signal.butter(2,bands,'bandpass',output='sos',fs=sr)
    y=signal.sosfilt(q,rng.standard_normal(n))
    return (y/(1e-12+y.std())).astype('f')
def trem(t,f):
    return np.sin(t*tau*f + rand(0,tau))
def note(when,pitch,duration,strength=1,instrument='felt',pan=0):
    f=hz(pitch)
    vel=strength
    k=midi(pitch)
    warm=np.clip((k-57)*.009,-.21,.26)
    a=rand(.93,1.03)
    if instrument=='felt':
        t=timeline(min(5,duration+1.45))
        x=np.zeros_like(t)
        # Three lightly mismatched strings; partials spread faster in the treble.
        B=.00017+.00014*((k-55)/20)**2
        for n,h in enumerate([1,.51,.28,.155,.135,.065,.044,.022,.017,.006],1):
            fn=f*n*(1+B*(n*n-1))**.5
            tau0=1.5*2**((60-k)/29)/n**.94
            amp=h*(.32+vel*.68)**(1-1/n)*rand(.88,1.08)
            phase=rand(-.28,.28)
            fi=t*(fn*tau)+phase+.055*n*(1-np.exp(-47*t))
            spread=fn*.00072+rand(.05,.18)
            partial=np.sin(fi)*.56+.29*np.sin(fi+tau*spread*t)+.15*np.sin(fi-tau*spread*1.32*t+.26)
            x+=amp*partial*(.70*np.exp(-t/tau0)+.30*np.exp(-.44*t/tau0))
        # Impulse through the felt and undamped board.
        m=int(.14*sr)
        u=t[:m]
        x[:m]+=(.050*air(m,[450,3900])+.025*air(m,[120,330]))*np.exp(-u*67)
        x*=edge(t,.0058-.0015*vel)*np.exp(-np.maximum(t-duration,0)*5.6)
        x*=edge(t[-1]-t,.075)
        place(when,x,.126*a*vel*(1+warm*.19),pan+warm*.55,.48)
    elif instrument=='cedar':
        t=timeline(duration+1.07)
        x=np.zeros_like(t)
        pos=rand(.17,.32)
        for n,h in enumerate([1,.39,.26,.17,.11,.06,.033,.022,.011],1):
            fn=f*n*(1+.00013*n*n)**.5
            x+=h*np.sin(t*tau*fn+pos*n)*np.exp(-t*(3.05+.47*n**1.52))
        x+=.29*np.sin(t*tau*f*3.95)*np.exp(-t*35)
        x+=.09*air(len(t),[400,2600])*np.exp(-t*109)
        x*=edge(t,.003)*edge(t[-1]-t,.1)*np.exp(-np.maximum(t-duration,0)*9)
        place(when,x,.105*a*vel,pan,.35)
    elif instrument=='light':
        t=timeline(4.1)
        x=np.zeros_like(t)
        for r,h,z in [(1.,1,1.04),(1.0007,.42,.93),(2.004,.17,.43),(2.997,.07,.25),(4.02,.02,.12)]:
            x+=h*np.sin(t*tau*f*r)*np.exp(-t/z)
        x*=edge(t,.009)*edge(t[-1]-t,.55)
        place(when,x,.044*a*vel,pan,.91)
    elif instrument=='bass':
        t=timeline(duration+.5)
        x=np.zeros_like(t)
        for n,h in enumerate([1,.45,.195,.095,.046,.017],1):
            x+=h*np.sin(t*tau*f*n+.22*n*(1-np.exp(-41*t)))*np.exp(-t*(.35+.18*n**1.35))
        x*=edge(t,.025)*edge(t[-1]-t,.5)
        place(when,x,.119*vel,0,.115)

def strings(start,pitch,dur,weight,side):
    f=hz(pitch)
    t=timeline(dur+.78)
    ensemble=np.zeros_like(t)
    # Separate bows. Drift is in cents, no fixed phase or common vibrato.
    for i in range(5):
        cent=(i-2)*3.25+rand(-2,2)
        wobble=rand(3,11)*trem(t,rand(4.3,5.84))+rand(2,5)*trem(t,rand(.39,1.17))
        phase=rand(0,tau)+np.cumsum((1+.0005776*(cent+wobble))*(f*tau/sr),dtype='d').astype('f')
        v=np.zeros_like(t)
        for n,g in enumerate([1,.47,.31,.18,.139,.085,.057,.042,.019],1):
            # Upper partials roll off gently above 1700 Hz.
            v+=g/(1+(f*n/1700)**2)*np.sin(n*phase+rand(-1,1))
        ensemble+=v*(1+.065*trem(t,rand(.7,1.3))+.02*trem(t,rand(5,8)))
    ensemble*=.4472
    amp=edge(t,rand(.49,.81))*edge(t[-1]-t,rand(.62,.93))
    amp*=.88+.16*np.sin(t*np.pi/(dur+.78))+.05*trem(t,rand(.47,.76))
    ensemble+=.034*air(len(t),[500,2800])
    place(start-.24+rand(-.043,.022),ensemble*amp,.030*weight,side,.59)

def foot(start,w):
    t=timeline(.42)
    y=np.sin(tau*(64*t+.88*(1-np.exp(-61*t))))*np.exp(-12*t)
    y+=.14*air(len(t),[90,480])*np.exp(-33*t)
    place(start,y*edge(t,.004)*edge(t[-1]-t,.075),w*.128,0,.12)
def brush(start,w,pan,hit=False):
    t=timeline(.33)
    if hit:
        y=.68*air(len(t),[560,5200])*np.exp(-t*26)
        y+=.56*air(len(t),[160,390])*np.exp(-t*18)
        y+=.55*np.sin(tau*(245*t+.12*(1-np.exp(-45*t))))*np.exp(-t*34)
        y+=.22*np.sin(tau*472*t)*np.exp(-t*63)
        place(start,y*edge(t,.003)*edge(t[-1]-t,.06),w*.049,pan,.4)
    else:
        y=air(len(t),[5300,11500])*np.exp(-t*30)
        place(start,y*edge(t,.012)*edge(t[-1]-t,.06),w*.025,pan,.24)
def breeze(at,dur,w):
    t=timeline(dur)
    for pan in (-.62,.62):
        y=air(len(t),[2000,7600])*.31+air(len(t),[450,1800])*.64
        place(at-dur*.57,y*edge(t,dur*.57)*edge(t[-1]-t,dur*.43),w*.007,pan,.79)

# Root, left hand, upper harmony. Keep the lower register open.
changes=[
    'D2 A2 D3 F#3 A3 E4',         # 0, sunrise
    'C#2 A2 E3 A3 C#4 E4',
    'B1 F#2 B2 F#3 A3 D4',        # 6 s, southern gate
    'G2 D3 G3 B3 D4 F#4',
    'F#2 A2 D3 F#3 A3 E4',
    'A2 E3 A3 C#4 E4 F#4',
    'G2 D3 G3 B3 D4 A4',          # 18 s, lake
    'F#2 A2 D3 A3 C#4 F#4',
    'E2 B2 E3 G3 B3 D4',
    'A1 E2 A2 E3 A3 D4',
    'B1 F#2 B2 F#3 A3 D4',        # 30 s, faculty buildings
    'F#2 C#3 E3 A3 C#4 E4',
    'G2 D3 G3 B3 D4 A4',
    'A2 E3 A3 C#4 E4 A4',         # 39 s, track
    'B1 G2 D3 G3 B3 D4',
    'A1 E2 A2 E3 A3 D4',
    'D2 A2 D3 F#3 A3 E4',         # 48 s, panorama
    'D2 A2 D3 F#3 A3 E4',
]
# Tuples specify beat in measure, pitch, length (beats), touch.
melody=[
 [(0,'F#5',1.81,.72),(1.85,'E5',.52,.49),(2.5,'A4',1.36,.68)],
 [(0,'E5',1.4,.74),(1.5,'C#5',1.02,.59),(3,'A4',.4,.5),(3.5,'B4',.4,.70)],
 [(0,'D5',1.27,.86),(1.5,'F#5',.5,.80),(2,'E5',.85,.77),(3,'D5',.55,.67),(3.5,'A4',.4,.44)],
 [(0,'B4',1.68,.81),(2,'A4',.4,.51),(2.5,'D5',1.27,.84)],
 [(0,'F#5',1.16,.88),(1.5,'A5',.44,.74),(2,'E5',1.20,.77),(3.5,'D5',.4,.56)],
 [(0,'C#5',1.20,.81),(1.5,'B4',.46,.63),(2,'A4',1.62,.69)],
 [(0,'B4',.8,.75),(1,'D5',.49,.62),(1.5,'A5',1.35,.86),(3,'G5',.78,.74)],
 [(0,'F#5',1.32,.79),(1.5,'E5',.42,.58),(2,'D5',1.86,.73)],
 [(0,'G4',.73,.55),(1,'B4',.5,.62),(1.5,'F#5',1.26,.81),(3,'E5',.84,.71)],
 [(0,'D5',.9,.73),(1,'C#5',1.28,.70),(2.48,'A4',.60,.50),(3.49,'B4',.48,.63)],
 [(0,'D5',1.35,.94),(1.5,'F#5',.42,.74),(2,'E5',.71,.77),(3,'D5',.8,.70)],
 [(0,'C#5',1.68,.81),(2,'A4',.44,.54),(2.5,'C#5',1.0,.76),(3.5,'E5',.45,.67)],
 [(0,'G5',1.2,.93),(1.5,'F#5',.48,.68),(2,'D5',1,.82),(3.49,'B4',.51,.64)],
 [(0,'C#5',.93,.83),(1,'E5',.5,.72),(1.5,'A5',1.34,.87),(3,'E5',.82,.80)],
 [(0,'D5',.88,.9),(1,'G5',.5,.70),(1.5,'B5',1.25,.84),(3,'A5',.63,.78),(3.5,'G5',.42,.58)],
 [(0,'F#5',.85,.79),(1,'E5',1.14,.82),(2.45,'D5',.75,.69),(3.25,'C#5',.47,.58)],
 [(0,'D5',2.08,.84),(1.85,'A4',.9,.60),(2.6,'F#5',1.1,.66)],
 [(0,'D5',2.1,.65)],
]
# Accompaniment figures: first digit is voice, second is onset in eighth notes.
figs=['00 11 23 34 56','00 21 32 44 55 36',
      '00 11 32 43 54 35 46','00 21 32 53 44 35 26 47',
      '00 11 32 43 54 35 46 37','00 21 32 43 54 46',
      '00 12 33 54 46 37','00 11 22 43 34 55 36',
      '00 11 32 43 54 36 47','00 21 32 43 54 35 46',
      '00 11 32 43 54 35 46 37','00 21 32 53 44 35 26 47',
      '00 11 32 43 54 35 46 37','00 21 32 43 54 46 37',
      '00 11 32 43 54 35 46 37','00 11 32 43 54 35',
      '00 11 22 33 44 55 46','']
density=[.55,.60,.81,.80,.83,.76,.67,.66,.70,.73,.91,.89,.96,1,1,.88,.81,.31]
for i,ch in enumerate(changes):
    now=i*3
    amps=density[i]
    pitches=ch.split()
    if i<17:
        note(now,pitches[0],2.95 if i==16 else 1.91,amps,'bass')
        note(now+.018,pitches[1],1.95,.59*amps,'felt',-.15)
        note(now+.036,pitches[3],1.5,.43*amps,'felt',-.11)
        if i in (2,3,4,5,8,10,11,12,13,14):
            note(now+1.5,pitches[0],1.26,amps*.69,'bass')
        if i in (2,4,6,8,10,12,14,16):
            note(now+.044,pitches[4],1.93,.39*amps,'felt',-.11)
    if i<17:
        for j,st in enumerate((2,3,4,5)):
            p = pitches[st]
            if i in (0,2,4,8,10,14,16) and j==0:
                p=p[:-1]+str(int(p[-1])+1)
            if i in (9,15) and st==5:
                strings(now,p,1.3,amps*.79,.52)
                strings(now+1.28,'C#4',1.82,amps*.89,.52)
            else:
                strings(now,p,4.22 if i==16 else 3,amps*[.76,1,.93,.72][j],[-.41,.39,-.24,.54][j])
    for k in figs[i].split():
        voice,step=map(int,k)
        if voice==0:continue
        pitch=pitches[voice]
        if voice==1:
            pitch=pitch[:-1]+str(int(pitch[-1])+1)
        if i in (9,15) and step>=4 and voice==5:pitch='C#4'
        at=now+.375*step+rand(-.012,.016)+(.014 if step%2 else 0)
        if i==16:at+=step**2*.0035
        a=amps*(.64 if step in (2,4) else .47)*rand(.85,1.14)
        pan=([-.37,.36,.18,-.38,.32,-.24][voice]+rand(-.045,.045))*(1 if i%3 else -1)
        note(at,pitch,.58,a,'cedar',pan)
    for b,p,beats,touch in melody[i]:
        t=now+b*beat+rand(.007,.026)
        note(t,p,beat*beats,touch,'felt',.014)
        if (b==0 and i in (0,2,4,6,10,12,14,16,17)) or (b==1.5 and i in (6,8,13,14)):
            chime=p[:-1]+str(int(p[-1])+1)
            note(t+.031,chime,2,touch*.51,'light',-.36 if i%4 else .34)
    if i in range(2,16):
        feel=amps*(.71 if i<6 else .47 if i in (6,7) else .72 if i in (8,9) else .91)
        foot(now,feel)
        if i!=15:foot(now+1.5,(.79 if i%2 or i==7 else .63)*feel)
        if i in (3,5,9,11,12,14):
            foot(now+2.629,feel*.39)
        if i!=6:
            for count in ([1] if i==15 else [1,3]):
                brush(now+.75*count+rand(.006,.022),feel*rand(.69,.92),.14,True)
        for e in range(5 if i==15 else 8):
            vol=.37 if e%2==0 else .79
            brush(now+.375*e+rand(-.011,.016)+.006*(e%2),feel*vol*rand(.81,1.14),(-.34 if e%2 else .34))
            if i in (4,8,10,11,12,13,14) and e in (1,4,7):
                brush(now+.375*e+.199,feel*.36,.21)
foot(0,.38)
foot(48,.8)
for t,dur,w in [(1.35,4.7,.5),(6,3,.75),(18,4,.79),(30,3.8,.78),(39,2.6,.73),(48,5.45,1)]:
    breeze(t,dur,w)
# A few answering notes above the water, then a gentle widening of the last chord.
for at,p,vol,pan in [
    (2.62,'D6',.36,.42),(4.89,'E6',.26,.33),(11.68,'F#5',.32,.37),
    (17.22,'E5',.35,-.51),(17.63,'F#5',.33,-.27),(22.92,'A5',.32,.47),
    (23.38,'D6',.28,.38),(27.81,'E5',.34,-.39),(28.87,'A5',.29,.41),
    (35.30,'A5',.32,-.35),(38.22,'B5',.29,.47),
    (48.05,'F#4',.63,-.27),(48.12,'A4',.60,-.36),
    (49.10,'E5',.39,-.17),(50.43,'A5',.51,.45),(50.99,'D6',.54,.27)]:
    note(at,p,1,vol,'light',pan)
print('Scored',flush=True)

# A warm hall with asymmetric early reflections and frequency-dependent decay.
def band(x,b,kind='lowpass',order=2):
    return signal.sosfilt(signal.butter(order,b,btype=kind,output='sos',fs=sr),x,axis=0).astype('f')
wet=np.zeros_like(d)
for ch in (0,1):
    u=timeline(3.45)
    early=np.zeros_like(u)
    for dt,am in [(.020,.18),(.036,-.15),(.044,.11),(.056,.099),(.073,-.071),(.093,.065),(.115,.051),(.154,.047)]:
        early[int(sr*(dt+rand(-.003,.003)))]=am
    raw=rng.standard_normal(len(u))
    ir=band(raw,4100)*np.exp(-6.91*u/2.14)+.58*band(raw,1800)*np.exp(-6.91*u/2.83)
    ir*=edge(u-.021,.08)*edge(u[-1]-u,.34)
    ir=ir/np.sqrt(np.dot(ir,ir))*.68+early
    ir=band(ir,186,'highpass')
    src=s[:,ch]*.72+s[:,1-ch]*.28
    wet[:,ch]=signal.oaconvolve(src,ir,mode='full')[:size]
    # Single, very low-level cross reflection at a dotted eighth.
    delay=round((.5625+.019*ch)*sr)
    wet[delay:,ch]+=.10*band(s[:-delay,1-ch],2900)
mix=band(d+wet,36,'highpass')
mix-=.12*band(mix,[190,420],'bandpass',1)
mix+=.16*band(mix,2080,'highpass',1)
# Smooth stereo-linked level control with short look-ahead.
e=np.mean(mix**2,axis=1)
env=np.sqrt(np.maximum(0,ndimage.uniform_filter1d(e,size=int(sr*.16))))
trim=1/np.maximum(1,env/.117)**.39
mix*=ndimage.uniform_filter1d(trim,size=int(sr*.1))[:,None]
t=timeline(54)
mix*=(edge(t,.087)*edge(54-t,2.22))[:,None]
# Simple gated K-weighting at 48 kHz.
def loudness(x):
    k=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1,-1.69065929318241,.73248077421585],
                [1,-2,1,1,-1.99004745483398,.99007225036621]])
    y=signal.sosfilt(k,x,axis=0)
    energy=np.sum(y*y,axis=1).reshape(-1,sr//10).mean(axis=1)
    energy=np.convolve(energy,np.ones(4)/4,mode='valid')
    above=energy[energy>1e-7]
    return -.691+10*np.log10(np.mean(above[above>above.mean()*.1]))
gain=10**((-16.15-loudness(mix))/20)
def round_transients(x):
    return x/(1+(abs(x)/.815)**6)**(1/6)
y=round_transients(mix*gain)
y=round_transients(mix*gain*10**((-16.15-loudness(y))/20))
assert np.isfinite(y).all() and np.max(np.abs(y))<.90
print('LUFS',round(float(loudness(y)),2),'dBFS peak',round(float(20*np.log10(abs(y).max())),2))
print('RMS per measure',np.round(10*np.log10(np.mean(y.reshape(18,-1)**2,axis=1)),1))
print('L/R correlation',round(float(np.corrcoef(y.T)[0,1]),3))
print('L/R rms difference dB',round(float(10*np.log10(np.mean(y[:,0]**2)/np.mean(y[:,1]**2))),2))
# TPDF dither for the stereo PCM master.
pcm=y*32766+rng.random(y.shape,dtype='f')-rng.random(y.shape,dtype='f')
pcm=np.rint(pcm).astype('<i2')
pcm[:56]=0
pcm[-500:]=0
wavfile.write(Path(__file__).with_name('flight_music.wav'),sr,pcm)
print('Ready',len(y)/sr,'seconds')
