"""Original fictional sheltered-corner gust audio. No field recording, voices or real wind simulation."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;dur=24;n=sr*dur;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(76119)
def band(lo,hi,slope):
 env=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**slope
 s=(rng.normal(size=len(f))+1j*rng.normal(size=len(f)))*env;s[0]=0;s[-1]=0;x=np.fft.irfft(s,n);return x/np.sqrt(np.mean(x*x))
def pulse(c,w):
 x=(t-c+dur/2)%dur-dur/2;return np.exp(-.5*(x/w)**2)
g=.80*pulse(4.8,.9)+1.0*pulse(12.8,1.6)+.66*pulse(20.2,.95)
low=band(45,160,-.38);air=band(180,1250,-.45);edge=band(510,2300,-.28)
x=.060*low+(.065+.65*g)*air+(.025+.32*g**1.35)*edge
x*=10**(-30/20)/np.sqrt(np.mean(x*x));q=np.clip(np.rint(x*32767),-32768,32767).astype('<i2');out=p/'production/audio/SFX_URB_ShelteredWindGust_001.wav'
with wave.open(str(out),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:assert w.getnchannels()==1 and w.getframerate()==sr and w.getnframes()==n;y=np.frombuffer(w.readframes(n),'<i2').astype(float)/32768.
rms=lambda a:np.sqrt(np.mean(a*a));db=lambda a:20*np.log10(max(a,1e-12))
power=abs(np.fft.rfft(y))**2;spec=power/power.sum();wins=np.array([rms(y[i:i+sr]) for i in range(0,n,sr)]);contrast=db(np.percentile(wins,90)/np.percentile(wins,10));adj=np.percentile(np.abs(np.diff(y)),99);seam=abs(y[0]-y[-1]);bad=y.copy();bad[n//2:n//2+960]=0
# Intentional steady source using same component bands and normalized quiet level; fails gust dynamics.
steady=.06*low+.42*air+.20*edge;steady*=10**(-30/20)/rms(steady);sw=np.array([rms(steady[i:i+sr]) for i in range(0,n,sr)]);neg=db(np.percentile(sw,90)/np.percentile(sw,10))
res={'source':'original circular deterministic procedural gust, seed76119; no samples/voices or real meteorological model','duration_s':dur,'sample_rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'RMS_dbfs':db(rms(y)),'peak_dbfs':db(np.max(abs(y))),'clip_count':int(np.sum(abs(q.astype('i4'))>=32767)),'below80_percent':100*float(spec[f<80].sum()),'median_frequency_Hz':float(f[np.searchsorted(np.cumsum(spec),.5)]),'1s_p90_p10_RMS_contrast_dB':contrast,'steady_negative_dB':neg,'min_1sec_rms':float(wins.min()),'seam_step':float(seam),'adjacent_p99':float(adj),'original_20ms_RMS':float(rms(y[n//2:n//2+960])),'wrong_20ms_gap_RMS':float(rms(bad[n//2:n//2+960]))}
assert res['clip_count']==0 and -31<=res['RMS_dbfs']<=-29 and res['peak_dbfs']<=-10 and contrast>=9 and neg<3 and seam<=adj and res['original_20ms_RMS']>0.001
(p/'evidence/audio-samples.json').write_text(json.dumps(res,indent=2));print(json.dumps(res))
plt.style.use('dark_background');fig,ax=plt.subplots(2,1,figsize=(10,5),dpi=120);ax[0].plot(t[::20],y[::20],lw=.4);ax[0].set(title='Actual 24s mono gust / decoded waveform');ax[1].plot(np.arange(-960,960)/sr*1000,np.r_[y[-960:],y[:960]],lw=.8);ax[1].axvline(0,ls=':');ax[1].set(title='Actual loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png')
