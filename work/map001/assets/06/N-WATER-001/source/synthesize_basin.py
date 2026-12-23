"""Original fictional decorative courtyard water-like sound; no actual physical model/recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=20;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(728061)
def B(lo,hi,r):
 w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r;z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
base=.30*B(300,1650,-.4)*(1+.10*np.sin(2*np.pi*t/D+.4))+.17*B(900,4200,-.35);spl=B(550,3500,-.15);y=base.copy();centers=[];mask=np.zeros(n,bool)
for _ in range(10000):
 if len(centers)==36:break
 c=rng.uniform(0,D)
 if all(abs(((c-j+D/2)%D)-D/2)>=.18 for j in centers):centers.append(c)
assert len(centers)==36;centers.sort()
for c in centers:
 length=rng.uniform(.045,.135);amp=rng.uniform(.90,1.60);frequency=rng.uniform(650,1300);ph=rng.uniform(0,2*np.pi);nn=int(length*sr);j=np.arange(nn);u=j/(nn-1);dt=j/sr;i=(int(c*sr)+j)%n;env=(1-np.exp(-dt/.004))*np.exp(-dt/(length*.25))*np.sin(np.pi*u)**.35;env[0]=env[-1]=0;term=np.sin(2*np.pi*(frequency*dt+(.22*frequency/length)*dt*dt)+ph);y[i]+=amp*env*(.85*spl[i]+.55*term);mask[i]=True
rms=lambda x:np.sqrt(np.mean(x*x));db=lambda x:20*np.log10(max(x,1e-12));gain=10**(-30/20)/rms(y);q=np.clip(np.rint(y*gain*32767),-32768,32767).astype('<i2');out=p/'production/audio/SFX_URB_DecorativeBasin_001.wav'
with wave.open(str(out),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:assert w.getnframes()==n and w.getframerate()==sr and w.getnchannels()==1;decoded=np.frombuffer(w.readframes(n),'<i2').astype(float)/32768
neg=base*gain;pd=abs(np.fft.rfft(decoded))**2;pd/=pd.sum();wins1=[rms(decoded[i:i+48000]) for i in range(0,n,48000)];wins50=[rms(decoded[i:i+2400]) for i in range(0,n,2400)];bad=decoded.copy();bad[n//2:n//2+960]=0
res={'source':'original deterministic simulated fictional sound texture seed728061, no recordings or hydraulic model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(q.tobytes()).hexdigest(),'rms_dbfs':db(rms(decoded)),'peak_dbfs':db(np.max(abs(decoded))),'clip_count':int(np.sum(abs(q.astype('i4'))>=32767)),'median_Hz':float(f[np.searchsorted(np.cumsum(pd),.5)]),'250_2500_pct':float(100*pd[(f>=250)&(f<2500)].sum()),'below150_pct':float(100*pd[f<150].sum()),'above3500_pct':float(100*pd[f>3500].sum()),'largest_bin_pct':float(100*pd.max()),'1s_dynamic_dB':db(np.percentile(wins1,90)/np.percentile(wins1,10)),'50ms_dynamic_dB':db(np.percentile(wins50,95)/np.percentile(wins50,5)),'event_count':len(centers),'event_local_contrast_db':db(rms(decoded[mask])/rms(neg[mask])),'event_residual_db':db(rms(decoded-neg)/rms(decoded)),'outside_event_max_LSB':float(np.max(abs(decoded[~mask]-neg[~mask]))*32768),'wrong_event_disabled_contrast_db':db(rms(neg[mask])/rms(neg[mask])),'seam_LSB':float(abs(decoded[0]-decoded[-1])*32768),'adjacent_p99_LSB':float(np.percentile(abs(np.diff(decoded)),99)*32768),'real_20ms_RMS':float(rms(decoded[n//2:n//2+960])),'wrong_gap_RMS':float(rms(bad[n//2:n//2+960]))}
print(json.dumps(res),flush=True)
assert -31<res['rms_dbfs']<-29 and res['peak_dbfs']<=-11 and res['clip_count']==0 and 600<res['median_Hz']<1100 and res['250_2500_pct']>=80 and res['below150_pct']<=2 and res['above3500_pct']<=6 and res['largest_bin_pct']<.5 and res['1s_dynamic_dB']<=3 and 2.5<res['50ms_dynamic_dB']<6 and res['event_count']==36 and res['event_local_contrast_db']>=1 and -16<res['event_residual_db']<-7 and res['outside_event_max_LSB']<=1 and res['wrong_event_disabled_contrast_db']==0 and res['seam_LSB']<=res['adjacent_p99_LSB'] and res['real_20ms_RMS']>.001 and res['wrong_gap_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(res,indent=2));plt.style.use('dark_background');fig,ax=plt.subplots(2,1,figsize=(10,5),dpi=120);ax[0].plot(t[::30],decoded[::30],lw=.4);ax[0].set(title='Actual 20s original decorative basin-like ambience');ax[1].plot(np.arange(-960,960)/sr*1000,np.r_[decoded[-960:],decoded[:960]],lw=.7);ax[1].axvline(0,ls=':');ax[1].set(title='Actual decoded loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png')
