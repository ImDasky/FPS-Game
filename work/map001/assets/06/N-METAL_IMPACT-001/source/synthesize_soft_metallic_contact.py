"""Original fictional soft metallic-like passive decor contact. Hand-authored noise and inharmonic sonic colors only; no actual hardware, equipment operation, weapon, physical material model or recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=.96;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(804935)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
front=B(750,2800,-.3);warm=B(170,820,-.3);texture=B(460,1700,-.35)
a=np.zeros(n);b=np.zeros(n);unpitched=np.zeros(n);mask=np.zeros(n,bool)
i=round(.14*sr)+np.arange(round(.075*sr));u=np.linspace(0,1,len(i));e=np.sin(np.pi*u)**.9*np.exp(-3.8*u);e[[0,-1]]=0
a[i]=e*(.51*front[i]+.27*warm[i]);mask[i]=True
# A single integrated short soft contact and decaying inharmonic color; artistic frequencies, not measured or predictive physics.
j=round(.168*sr)+np.arange(round(.37*sr));u=np.linspace(0,1,len(j));dt=np.arange(len(j))/sr
E=np.sin(np.pi*u)**.7*np.exp(-4*u);E[[0,-1]]=0
b[j]=E*(.38*np.sin(2*np.pi*826*dt+.3)+.23*np.sin(2*np.pi*1376*dt+1.1)+.11*np.sin(2*np.pi*2110*dt-.6)+.09*texture[j]);unpitched[j]=E*.09*texture[j];mask[j]=True
y=a+b;rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-35/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_SoftMetallicContact_001.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong keeps exact initial and noise tail fields/envelopes/gain; removes only the three authored inharmonic colors.
wrongq=np.rint((a+unpitched)*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(z):
    pw=abs(np.fft.rfft(z))**2;pw/=pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'650_2300_pct':float(100*pw[(f>=650)&(f<2300)].sum()),'largest_bin_pct':float(100*pw.max())}
def measure(z,start,end):
    seg=z[round(start*sr):round(end*sr)];hz=np.fft.rfftfreq(len(seg),1/sr);pw=abs(np.fft.rfft(seg*np.hanning(len(seg))))**2;pw/=pw.sum()
    v=[float(100*pw[np.abs(hz-v)<=25].sum()) for v in [826,1376,2110]]
    return {'median_Hz':float(hz[np.searchsorted(np.cumsum(pw),.5)]),'authored_three_band_pct':sum(v),'each_band_pct':v,'rms_dbfs':db(rms(seg))}
actual=spectrum(x);bad=spectrum(wrong);windows=[(.24,.34),(.35,.44),(.44,.53)]
am=[measure(x,a0,b0) for a0,b0 in windows];bm=[measure(wrong,a0,b0) for a0,b0 in windows]
tail=np.zeros(n,bool);tail[j]=True;erase=x.copy();erase[mask]=0
receipt={'source':'original deterministic fictional quiet metallic-like passive decor contact seed804935; one rounded noise gesture with overlapping decaying inharmonic color; no recording, actual equipment/operation, physical material or weapon model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'actual_spectrum':actual,'wrong_no_colors_spectrum':bad,'active_dbfs':db(rms(x[mask])),'initial_region_samples':[int(i[0]),int(i[-1])+1],'color_region_samples':[int(j[0]),int(j[-1])+1],'overlap_s':(i[-1]+1-j[0])/sr,'tail_windows_seconds':windows,'actual_tail_windows':am,'wrong_no_colors_tail_windows':bm,'actual_tail_first_last_rms_drop_db':am[0]['rms_dbfs']-am[-1]['rms_dbfs'],'wrong_no_colors_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_no_colors_residual_db':db(rms(x-wrong)/rms(x)),'pcm_equal_outside_color':bool(np.array_equal(q[~tail],wrongq[~tail])),'outside_event_exact_zero':bool(np.all(q[~mask]==0)),'event_endpoints_zero':bool(q[i[0]]==0 and q[j[-1]]==0),'wrong_erased_event_rms':rms(erase[mask])}
print(json.dumps(receipt),flush=True)
assert -36<receipt['rms_dbfs']<-34 and receipt['peak_dbfs']<=-13 and receipt['clip_count']==0 and 760<actual['median_Hz']<940 and actual['650_2300_pct']>82 and -33<receipt['active_dbfs']<-29
assert .04<receipt['overlap_s']<.05 and min(r['authored_three_band_pct'] for r in am)>86 and max(r['authored_three_band_pct'] for r in bm)<16 and 17<receipt['actual_tail_first_last_rms_drop_db']<24 and -5<receipt['wrong_no_colors_residual_db']<0
assert receipt['pcm_equal_outside_color'] and receipt['outside_event_exact_zero'] and receipt['event_endpoints_zero'] and receipt['wrong_erased_event_rms']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,axes=plt.subplots(2,1,figsize=(10,5),dpi=120)
axes[0].plot(t,x,lw=.55,color='#70cfdb');axes[0].axvspan(.14,.215,color='cyan',alpha=.10);axes[0].axvspan(.168,.538,color='#e6b677',alpha=.14);axes[0].set(title='Actual original soft metallic-like contact — finite 0.96 s cue',ylabel='Decoded FS')
axes[1].plot(t,x,lw=.55,color='#70cfdb',label='Actual');axes[1].plot(t,wrong,lw=.55,color='#e6b677',alpha=.6,label='Wrong authored color removed');axes[1].set(title='Actual decaying art color vs wrong same-noise tail',xlabel='Seconds',ylabel='Decoded FS');axes[1].legend();fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
