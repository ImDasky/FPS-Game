"""Original fictional quiet decorative hearth-like audio texture; no actual fire/combustion model or recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=18;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(705143)
def B(lo,hi,r):
 w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r;z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
a=2*np.pi*t/D;bed=.30*B(135,920,-.5)*(1+.095*np.sin(a+.2)+.035*np.sin(3*a-1))+.115*B(550,1900,-.6);grain=B(1150,5900,-.25);secondary=B(2200,7200,-.45);y=bed.copy();centers=[];mask=np.zeros(n,bool)
for _ in range(10000):
 if len(centers)==54:break
 c=rng.uniform(0,D)
 if all(abs(((c-j+D/2)%D)-D/2)>=.065 for j in centers):centers.append(c)
assert len(centers)==54;centers.sort()
for c in centers:
 length=rng.uniform(.014,.036);amp=rng.uniform(1.2,2.7);attack=rng.uniform(.0012,.0036);nn=int(length*sr);j=np.arange(nn);u=j/(nn-1);dt=j/sr;i=(int(c*sr)+j)%n;env=(1-np.exp(-dt/attack))*np.exp(-dt/(length*.22))*np.sin(np.pi*u)**.45;env[0]=env[-1]=0;y[i]+=amp*env*(.90*grain[i]+.24*secondary[i]);mask[i]=True
rms=lambda x:np.sqrt(np.mean(x*x));db=lambda x:20*np.log10(max(x,1e-12));gain=10**(-31/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_DecorativeHearth_001.wav'
with wave.open(str(out),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:assert w.getnframes()==n and w.getframerate()==sr and w.getnchannels()==1;decoded=np.frombuffer(w.readframes(n),'<i2').astype(float)/32768
neg=np.rint(bed*gain*32767).astype('<i2').astype(float)/32768;pd=abs(np.fft.rfft(decoded))**2;pd/=pd.sum();wins1=[rms(decoded[i:i+sr]) for i in range(0,n,sr)];wins10=[rms(decoded[i:i+480]) for i in range(0,n,480)];bad=decoded.copy();bad[n//2:n//2+960]=0
res={'source':'original deterministic fictional sound texture seed705143, no recordings/combustion model','duration_s':D,'rate':sr,'bits':16,'channels':1,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(q.tobytes()).hexdigest(),'rms_dbfs':db(rms(decoded)),'peak_dbfs':db(np.max(abs(decoded))),'clip_count':int(np.sum(abs(q.astype('i4'))>=32767)),'median_Hz':float(f[np.searchsorted(np.cumsum(pd),.5)]),'below80_pct':float(100*pd[f<80].sum()),'1000_6000_pct':float(100*pd[(f>=1000)&(f<6000)].sum()),'above6000_pct':float(100*pd[f>6000].sum()),'largest_bin_pct':float(100*pd.max()),'1s_dynamic_dB':db(np.percentile(wins1,90)/np.percentile(wins1,10)),'10ms_dynamic_dB':db(np.percentile(wins10,95)/np.percentile(wins10,5)),'event_count':len(centers),'event_local_contrast_db':db(rms(decoded[mask])/rms(neg[mask])),'event_residual_db':db(rms(decoded-neg)/rms(decoded)),'outside_event_max_LSB':float(np.max(abs(decoded[~mask]-neg[~mask]))*32768),'wrong_event_disabled_contrast_db':db(rms(neg[mask])/rms(neg[mask])),'seam_LSB':float(abs(decoded[0]-decoded[-1])*32768),'adjacent_p99_LSB':float(np.percentile(abs(np.diff(decoded)),99)*32768),'real_20ms_RMS':float(rms(decoded[n//2:n//2+960])),'wrong_gap_RMS':float(rms(bad[n//2:n//2+960]))}
print(json.dumps(res),flush=True);assert -32<res['rms_dbfs']<-30 and res['peak_dbfs']<=-11 and res['clip_count']==0 and 280<res['median_Hz']<450 and 7<res['1000_6000_pct']<16 and res['below80_pct']<2 and res['above6000_pct']<2 and res['largest_bin_pct']<.5 and res['1s_dynamic_dB']<3 and 4<res['10ms_dynamic_dB']<9 and res['event_count']==54 and res['event_local_contrast_db']>=1.5 and -17<res['event_residual_db']<-8 and res['outside_event_max_LSB']<=1 and res['wrong_event_disabled_contrast_db']==0 and res['seam_LSB']<=res['adjacent_p99_LSB'] and res['real_20ms_RMS']>.001 and res['wrong_gap_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(res,indent=2));plt.style.use('dark_background');fig,ax=plt.subplots(2,1,figsize=(10,5),dpi=120);ax[0].plot(t[::30],decoded[::30],lw=.4);ax[0].set(title='Actual original 18s decorative hearth-like ambience');ax[1].plot(np.arange(-960,960)/sr*1000,np.r_[decoded[-960:],decoded[:960]],lw=.7);ax[1].axvline(0,ls=':');ax[1].set(title='Actual decoded loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png')
