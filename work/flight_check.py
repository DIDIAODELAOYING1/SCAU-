"""Check presentation timestamps, full-frame motion and audio/video integrity."""
import sys,json,subprocess,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent

def inspect(path,w,trial=False):
    print(path.name, flush=True)
    data=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_streams','-show_format','-show_entries','packet=stream_index,pts,flags','-of','json',str(path)]))
    v,a=data['streams']
    duration=280/60 if trial else 54.
    expected=round(duration*60)
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['width']==w and v['height']==w*9//16
    assert int(v['nb_frames'])==expected and v['r_frame_rate']=='60/1'
    assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and a['channels']==2
    assert abs(float(a['duration'])-duration)<.025 and abs(float(v['duration'])-duration)<.0001
    pts=sorted([p['pts'] for p in data['packets'] if p['stream_index']==v['index']])
    assert len(pts)==expected and pts[0]==0 and np.all(np.diff(pts)==pts[1])
    print(v['width'],v['height'],v['r_frame_rate'],v['nb_frames'],v['duration'],a['duration'],'V',v['bit_rate'],'A',a['bit_rate'],flush=True)
    with path.open('rb') as f:
        head=f.read(2048)
        assert 0<head.index(b'moov')<100
    cmd=['ffmpeg','-v','error','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda','-i',str(path),'-map','0:v','-vf','scale_cuda=384:216:interp_algo=bilinear,hwdownload,format=nv12,extractplanes=y','-an','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','pipe:1']
    raw=subprocess.check_output(cmd)
    frames=np.frombuffer(raw,np.uint8).reshape(-1,216,384)
    assert len(frames)==expected
    avg=frames.mean(axis=(1,2));std=frames.std(axis=(1,2),dtype=np.float32)
    diffs=np.concatenate([np.mean(np.abs(np.diff(frames[j:j+61].astype('i2'),axis=0)),axis=(1,2)) for j in range(0,expected,60)])
    print('luma min/max/stdmin',avg.min(),avg.max(),std.min(),'frame delta min/median/max',diffs.min(),np.median(diffs),diffs.max(),'at',np.argmax(diffs)/60,'seconds')
    assert avg.min()>40 and avg.max()<235 and std.min()>10
    if not trial:
        assert (diffs==0).sum()==0
        print('peak frame deltas by second',np.round([diffs[j:j+60].max() for j in range(0,expected,60)],1))
    aud=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-vn','-map','0:a','-f','f32le','pipe:1'])
    pcm=np.frombuffer(aud,'<f4').reshape(-1,2)
    assert abs(len(pcm)/48000-duration)<.04 and np.isfinite(pcm).all()
    print('audio',len(pcm)/48000,'peak',abs(pcm).max(),'RMS',np.sqrt(np.mean(pcm**2)),flush=True)
    assert abs(pcm).max()<1. and np.sqrt(np.mean(pcm**2))>.015
    return frames
if __name__=='__main__':
    if '--trial' in sys.argv:
        inspect(P/'fly_trial.mp4',2560,True)
    else:
        master=inspect(P/'fly_master.mp4',3840)
        hd=inspect(P/'fly_hd.mp4',1920)
        d=np.array([np.abs(master[i:i+40].astype(np.int16)-hd[i:i+40]).mean() for i in range(0,len(master),40)])
        print('master vs HD thumbnail luma difference',d.mean(),d.max())
        assert d.max()<16
        print('PASS')

