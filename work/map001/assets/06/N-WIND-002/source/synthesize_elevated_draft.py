"""Original fictional elevated intermittent alley draft sound, no recording or meteorological model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=28;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(245719)
def B(lo,hi,r):
 w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r;z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
base=.14*B(100,470,-.3)+.60*B(270,1350,-.25)+.28*B(650,2800,-.35)
def pulse(c,s):return np.exp(-.5*(((t-c+14)%28-14)/s)**2)
env=.32+.55*pulse(5.5,2.5)+.68*pulse(18.9,3.1)+.19*pulse(25.5,1.5);y=base*env
rms=lambda x:np.sqrt(np.mean(x*x));db=lambda x:20*np.log10(max(x,1e-12));gain=10**(-31/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_ElevatedAlleyDraft_002.wav'
with wave.open(str(out),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:assert w.getnframes()==n and w.getframerate()==sr and w.getnchannels()==1;x=np.frombuffer(w.readframes(n),'<i2').astype(float)/32768
pd=abs(np.fft.rfft(x))**2;pd/=pd.sum();wins=[rms(x[i:i+sr]) for i in range(0,n,sr)];steady=(base*gain*np.mean(env));sw=[rms(steady[i:i+sr]) for i in range(0,n,sr)];bad=x.copy();bad[n//2:n//2+960]=0
res={'source':'original deterministic fictional elevated alley draft texture seed245719; no weather model or recording','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(q.tobytes()).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.sum(abs(q.astype('i4'))>=32767)),'median_Hz':float(f[np.searchsorted(np.cumsum(pd),.5)]),'below80_pct':float(100*pd[f<80].sum()),'350_1600_pct':float(100*pd[(f>=350)&(f<1600)].sum()),'above1500_pct':float(100*pd[f>1500].sum()),'1s_dynamic_dB':db(np.percentile(wins,90)/np.percentile(wins,10)),'wrong_steady_dynamic_dB':db(np.percentile(sw,90)/np.percentile(sw,10)),'min_1s_RMS':float(min(wins)),'boundary_LSB':float(abs(x[0]-x[-1])*32768),'adjacent_p99_LSB':float(np.percentile(abs(np.diff(x)),99)*32768),'real_20ms_RMS':float(rms(x[n//2:n//2+960])),'wrong_gap_RMS':float(rms(bad[n//2:n//2+960]))}
print(json.dumps(res),flush=True);assert -32<res['rms_dbfs']<-30 and res['peak_dbfs']<-12 and res['clip_count']==0 and 550<res['median_Hz']<800 and res['350_1600_pct']>=65 and res['below80_pct']<2 and 2<=res['above1500_pct']<=12 and 5<res['1s_dynamic_dB']<10 and res['wrong_steady_dynamic_dB']<1 and res['boundary_LSB']<=res['adjacent_p99_LSB'] and res['real_20ms_RMS']>0 and res['wrong_gap_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(res,indent=2));plt.style.use('dark_background');fig,ax=plt.subplots(2,1,figsize=(10,5),dpi=120);ax[0].plot(t[::50],x[::50],lw=.4);ax[0].set(title='Actual 28s original elevated alley-draft audio');ax[1].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:],x[:960]],lw=.6);ax[1].axvline(0,ls=':');ax[1].set(title='Actual loop seam decoded PCM');fig.tight_layout();fig.savefig(p/'evidence/waveform.png')
