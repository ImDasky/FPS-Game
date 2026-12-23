"""Original fictional short rounded latch-like sonic cue, no real door mechanism/operation, recording or equipment model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=.82;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(640817)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
click=B(750,3300,-.15);fine=B(1350,4800,-.3);body=B(150,720,-.35)
y=np.zeros(n);mask=np.zeros(n,bool)
# Short rounded upper transient and separately seated lower gesture; artistic sonic design only.
N=round(.088*sr);j=np.arange(N);u=j/(N-1);dt=j/sr;i=round(.145*sr)+j;env=np.sin(np.pi*u)**.8*np.exp(-3.9*u);env[0]=env[-1]=0
y[i]=env*(.60*click[i]+.26*fine[i]+.16*np.sin(2*np.pi*(1280*dt-950*dt*dt)+.4));mask[i]=True;first=i
N=round(.154*sr);j=np.arange(N);u=j/(N-1);dt=j/sr;i=round(.313*sr)+j;env=np.sin(np.pi*u)**1.3*np.exp(-2.8*u);env[0]=env[-1]=0
y[i]=.65*env*(.52*body[i]+.36*np.sin(2*np.pi*(265*dt-260*dt*dt)+.6));mask[i]=True;second=i
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-34/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_LatchlikeCue_003.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
def spec(z):
    freq=np.fft.rfftfreq(len(z),1/sr);pw=abs(np.fft.rfft(z))**2;pw/=pw.sum()
    return {'median_Hz':float(freq[np.searchsorted(np.cumsum(pw),.5)]),'above800_pct':float(100*pw[freq>=800].sum()),'below500_pct':float(100*pw[freq<500].sum()),'largest_bin_pct':float(100*pw.max()),'rms_dbfs':db(rms(z)),'peak_dbfs':db(abs(z).max())}
# Wrong retains first rounded short transient exactly, deletes separate lower tail. Another wrong erases transient only.
wrongq=q.copy();wrongq[second]=0;wrong=wrongq.astype(float)/32768;wrong2=q.copy();wrong2[first]=0;wrong2_float=wrong2.astype(float)/32768
whole=spec(x);a=spec(x[first]);b=spec(x[second]);w=spec(wrong)
receipt={'source':'original deterministic fictional latch-like sound cue seed640817, two separate rounded short textures, no actual door mechanism, equipment operation/model or recording','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'whole_spectrum':whole,'first_transient':a,'second_lower_gesture':b,'active_dbfs':db(rms(x[mask])),'event_regions_samples':[[int(first[0]),int(first[-1])+1],[int(second[0]),int(second[-1])+1]],'outside_exact_zero':bool(np.all(q[~mask]==0)),'all_event_endpoints_zero':bool(all(q[i[0]]==0 and q[i[-1]]==0 for i in [first,second])),'wrong_tail_erased_whole_spectrum':w,'wrong_tail_erased_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_first_preserved':bool(np.array_equal(q[first],wrongq[first])),'wrong_tail_erased_rms':rms(wrong[second]),'wrong_transient_erased_rms':rms(wrong2_float[first]),'wrong_tail_preserved':bool(np.array_equal(q[second],wrong2[second]))}
print(json.dumps(receipt),flush=True)
assert -35<receipt['rms_dbfs']<-33 and receipt['peak_dbfs']<=-12.5 and receipt['clip_count']==0 and 800<whole['median_Hz']<1150
assert 1150<a['median_Hz']<1600 and a['above800_pct']>90 and 200<b['median_Hz']<350 and b['below500_pct']>78 and a['median_Hz']-b['median_Hz']>850
assert -28<a['rms_dbfs']<-25 and -32<b['rms_dbfs']<-29 and -30<receipt['active_dbfs']<-27 and w['median_Hz']-whole['median_Hz']>250
assert receipt['outside_exact_zero'] and receipt['all_event_endpoints_zero'] and receipt['wrong_first_preserved'] and receipt['wrong_tail_erased_rms']==0 and receipt['wrong_transient_erased_rms']==0 and receipt['wrong_tail_preserved']
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,axes=plt.subplots(2,1,figsize=(10,5),dpi=120)
axes[0].plot(t,x,lw=.55,color='#70cfdb');axes[0].axvspan(.145,.233,color='cyan',alpha=.10);axes[0].axvspan(.313,.467,color='#e6b677',alpha=.15);axes[0].set(title='Actual original 0.82 s latch-like cue — finite separated gestures',ylabel='Decoded FS')
axes[1].plot(t,x,lw=.55,color='#70cfdb',label='Actual');axes[1].plot(t,wrong,lw=.55,color='#e6b677',alpha=.6,label='Wrong tail removed');axes[1].set(title='Actual vs exact same-transient wrong tail-erased cue',xlabel='Seconds',ylabel='Decoded FS');axes[1].legend();fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
