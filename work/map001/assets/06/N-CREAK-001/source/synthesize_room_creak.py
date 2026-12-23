"""Original fictional quiet room settling one-shot, no recording, structural or physical model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=4.2;n=int(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(370829)
def B(lo,hi,r):
 w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r;z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
low=B(130,850,-.3);fric=B(380,2100,-.45);y=np.zeros(n);regions=[]
for start,L,amp,fA,fB,m in [(.35,1.15,.90,168,124,12),(2.18,1.38,.70,142,177,9)]:
 nn=int(L*sr);j=np.arange(nn);dt=j/sr;u=j/(nn-1);i=int(start*sr)+j;e=np.sin(np.pi*u)**1.8;e[0]=e[-1]=0;phi=2*np.pi*(fA*dt+(fB-fA)*dt*dt/(2*L)+.4*np.sin(2*np.pi*dt/L));modal=.20*np.sin(phi+.6)+.13*np.sin(2.13*phi-1.2)+.065*np.sin(3.31*phi+.3);grain=.82+.13*np.sin(2*np.pi*m*dt+2*u)+.05*np.sin(2*np.pi*m*1.61*dt-.7);y[i]=amp*e*grain*(.52*low[i]+.28*fric[i]+modal);regions.append(i)
rms=lambda x:np.sqrt(np.mean(x*x));db=lambda x:20*np.log10(max(x,1e-12));y*=10**(-34/20)/rms(y);q=np.rint(y*32767).astype('<i2');out=p/'production/audio/SFX_URB_RoomSettlingCreak_001.wav'
with wave.open(str(out),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:assert w.getnframes()==n and w.getframerate()==sr and w.getnchannels()==1;x=np.frombuffer(w.readframes(n),'<i2').astype(float)/32768
pd=abs(np.fft.rfft(x))**2;pd/=pd.sum();mask=np.zeros(n,bool)
for i in regions:mask[i]=True
wrong=x.copy();wrong[regions[1]]=0
res={'source':'original deterministic fictional 4.2s interior room settling creak one-shot seed370829, no recording or structural model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(q.tobytes()).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(np.max(abs(x))),'clip_count':int(np.sum(abs(q.astype('i4'))>=32767)),'median_Hz':float(f[np.searchsorted(np.cumsum(pd),.5)]),'below80_pct':float(100*pd[f<80].sum()),'80_1200_pct':float(100*pd[(f>=80)&(f<1200)].sum()),'above2500_pct':float(100*pd[f>2500].sum()),'largest_bin_pct':float(100*pd.max()),'actual_event_dbfs':[db(rms(x[i])) for i in regions],'outside_exact_zero':bool(np.all(x[~mask]==0)),'wrong_erased_event_rms':float(rms(wrong[regions[1]])),'pre_silence_ms':350,'post_silence_nominal_ms':640}
print(json.dumps(res),flush=True);assert -35<res['rms_dbfs']<-33 and res['peak_dbfs']<=-13 and res['clip_count']==0 and 280<res['median_Hz']<500 and res['80_1200_pct']>=85 and res['below80_pct']<2 and res['above2500_pct']<3 and res['largest_bin_pct']<1 and all(-34<v<-27 for v in res['actual_event_dbfs']) and res['outside_exact_zero'] and res['wrong_erased_event_rms']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(res,indent=2));plt.style.use('dark_background');fig,ax=plt.subplots(figsize=(10,3.2),dpi=120);ax.plot(t[::10],x[::10],lw=.4);ax.set(title='Actual 4.2s original non-looping room-settling cue');ax.axvspan(.35,1.50,alpha=.12,color='cyan');ax.axvspan(2.18,3.56,alpha=.12,color='cyan');fig.tight_layout();fig.savefig(p/'evidence/waveform.png')
