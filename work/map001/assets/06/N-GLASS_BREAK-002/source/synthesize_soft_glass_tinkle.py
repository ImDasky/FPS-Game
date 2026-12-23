"""Original fictional small soft glass-like tinkle, two overlapping art colors. No actual break method, physical fracture/material model, destruction operation or recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=.78;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(611809)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
noise=B(1800,5200,-.24);fine=B(2900,6800,-.3)
def build(flat):
    y=np.zeros(n);regions=[]
    # Two overlapping, softly rounded art gestures, the second gently rises in color while fading level.
    for k,(st,L,amp,f1,f2) in enumerate([(.125,.22,.78,1925.,3280.),(.255,.20,.58,3490.,5570.)]):
        j=np.arange(round(L*sr));u=j/(len(j)-1);dt=j/sr;i=round(st*sr)+j
        E=np.sin(np.pi*u)**1.17*np.exp(-2.0*u);E[0]=E[-1]=0
        if flat and k==1:f1=1925.;f2=3280.
        tex=amp*E*(.42*np.sin(2*np.pi*f1*dt+.17*k)+.20*np.sin(2*np.pi*f2*dt+.6)+.14*noise[i]+.07*fine[i]);y[i]+=tex;regions.append(i)
    return y,regions
y,regions=build(False);bad,_=build(True);mask=np.zeros(n,bool)
for i in regions:mask[i]=True
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-36/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_SoftGlassTinkle_002.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong preserves second envelope, noise, amplitudes, start and duration; holds only the second art pitches to first gesture values.
wrongq=np.rint(bad*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(z):
    pw=abs(np.fft.rfft(z))**2;pw/=pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'1500_6500_pct':float(100*pw[(f>=1500)&(f<6500)].sum()),'largest_bin_pct':float(100*pw.max())}
def measure(z,start,end):
    seg=z[round(start*sr):round(end*sr)];ff=np.fft.rfftfreq(len(seg),1/sr);pw=abs(np.fft.rfft(seg*np.hanning(len(seg))))**2;pw/=pw.sum()
    return {'median_Hz':float(ff[np.searchsorted(np.cumsum(pw),.5)]),'above3300_pct':float(100*pw[ff>3300].sum()),'rms_dbfs':db(rms(seg))}
a=spectrum(x);b=spectrum(wrong);a1=measure(x,.17,.24);a2=measure(x,.35,.42);b1=measure(wrong,.17,.24);b2=measure(wrong,.35,.42)
i,j=regions;second=np.zeros(n,bool);second[j]=True;erase=x.copy();erase[mask]=0
receipt={'source':'original deterministic fictional small soft glass-like tinkle seed611809, two overlapping rounded art gestures with higher second color and softer level, no actual break method, material/fracture/destruction model or recording','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'actual_spectrum':a,'wrong_fixed_second_spectrum':b,'active_dbfs':db(rms(x[mask])),'event_regions_samples':[[int(r[0]),int(r[-1])+1] for r in regions],'overlap_s':(i[-1]+1-j[0])/sr,'actual_early_window':a1,'actual_late_window':a2,'wrong_early_window':b1,'wrong_late_window':b2,'actual_median_rise_Hz':a2['median_Hz']-a1['median_Hz'],'wrong_median_rise_Hz':b2['median_Hz']-b1['median_Hz'],'actual_early_late_rms_drop_db':a1['rms_dbfs']-a2['rms_dbfs'],'wrong_fixed_second_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_fixed_second_residual_db':db(rms(x-wrong)/rms(x)),'pcm_equal_outside_second':bool(np.array_equal(q[~second],wrongq[~second])),'outside_event_exact_zero':bool(np.all(q[~mask]==0)),'event_endpoints_zero':bool(q[i[0]]==0 and q[j[-1]]==0),'wrong_erased_event_rms':rms(erase[mask])}
print(json.dumps(receipt),flush=True)
assert -37<receipt['rms_dbfs']<-35 and receipt['peak_dbfs']<=-17 and receipt['clip_count']==0 and a['1500_6500_pct']>97 and 2100<a['median_Hz']<2700 and -34<receipt['active_dbfs']<-30
assert .085<receipt['overlap_s']<.095 and receipt['actual_median_rise_Hz']>1300 and a1['above3300_pct']<15 and a2['above3300_pct']>85 and abs(receipt['wrong_median_rise_Hz'])<40 and b2['above3300_pct']<15 and 5<receipt['actual_early_late_rms_drop_db']<9 and -6<receipt['wrong_fixed_second_residual_db']<0
assert receipt['pcm_equal_outside_second'] and receipt['outside_event_exact_zero'] and receipt['event_endpoints_zero'] and receipt['wrong_erased_event_rms']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,axes=plt.subplots(2,1,figsize=(10,5),dpi=120)
axes[0].plot(t,x,lw=.55,color='#70cfdb');axes[0].axvspan(.125,.345,color='cyan',alpha=.1);axes[0].axvspan(.255,.455,color='#e6b677',alpha=.13);axes[0].set(title='Actual original small soft tinkle — two overlapping finite color gestures',ylabel='Decoded FS')
axes[1].plot(t,x,lw=.55,color='#70cfdb',label='Actual');axes[1].plot(t,wrong,lw=.55,color='#e6b677',alpha=.6,label='Wrong second color fixed');axes[1].set(title='Actual higher second color vs wrong held first color',xlabel='Seconds',ylabel='Decoded FS');axes[1].legend();fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
