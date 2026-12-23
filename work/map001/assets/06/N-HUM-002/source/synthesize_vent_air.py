"""Original non-tonal localized ventilation-like fictional ambience, not an equipment model or recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;dur=16;n=sr*dur;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(57203)
def band(lo,hi,slope):
 w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**slope;z=(rng.normal(size=len(f))+1j*rng.normal(size=len(f)))*w;z[0]=0;z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
# Continuous circulation with sparse slow amplitude motion; no tonal motor/53Hz or seasonal gust model.
low=band(70,300,-.4);core=band(145,650,-.6);air=band(430,1250,-.4)
env=1.0+.11*np.sin(2*np.pi*t/dur+.8)+.04*np.sin(4*np.pi*t/dur-1.2)
x=(.30*low+.57*core)*env+(.11+.015*np.sin(2*np.pi*t/dur-1.1))*air
x*=10**(-32/20)/np.sqrt(np.mean(x*x));q=np.clip(np.rint(x*32767),-32768,32767).astype('<i2');out=p/'production/audio/SFX_URB_VentCirculation_002.wav'
with wave.open(str(out),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:assert w.getnframes()==n and w.getframerate()==sr and w.getnchannels()==1;y=np.frombuffer(w.readframes(n),'<i2').astype(float)/32768.
rms=lambda x:np.sqrt(np.mean(x*x));db=lambda x:20*np.log10(max(x,1e-12));pwr=abs(np.fft.rfft(y))**2;pwr/=pwr.sum();wins=[rms(y[i:i+sr]) for i in range(0,n,sr)];seam=abs(y[0]-y[-1]);adj=float(np.percentile(abs(np.diff(y)),99));bad=y.copy();bad[n//2:n//2+960]=0
res={'source':'original deterministic circular synthesized localized non-tonal air ambience seed57203, no samples, no specific equipment model','duration_s':dur,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'rms_dbfs':db(rms(y)),'peak_dbfs':db(np.max(abs(y))),'clip_count':int(np.sum(np.abs(q.astype('i4'))>=32767)),'below80_pct':100*float(pwr[f<80].sum()),'band80_400_pct':100*float(pwr[(f>=80)&(f<400)].sum()),'above1500_pct':100*float(pwr[f>1500].sum()),'median_Hz':float(f[np.searchsorted(np.cumsum(pwr),.5)]),'largest_bin_pct':100*float(pwr.max()),'1s_dynamic_dB':db(np.percentile(wins,90)/np.percentile(wins,10)),'min_1s_rms':float(min(wins)),'seam_step':float(seam),'adjacent_p99':adj,'original_20ms_RMS':float(rms(y[n//2:n//2+960])),'wrong_silent_gap_RMS':float(rms(bad[n//2:n//2+960]))}
wrong=np.sin(2*np.pi*53*t);wrong*=rms(y)/rms(wrong);wrong_power=abs(np.fft.rfft(wrong))**2;res['wrong_tonal_largest_bin_pct']=100*float(wrong_power.max()/wrong_power.sum());print(json.dumps(res));assert res['clip_count']==0 and res['peak_dbfs']<=-14 and -33<res['rms_dbfs']<-31 and res['largest_bin_pct']<.5 and 1<res['below80_pct']<10 and res['band80_400_pct']>=65 and res['above1500_pct']<2 and 180<res['median_Hz']<320 and res['wrong_tonal_largest_bin_pct']>90 and seam<=adj and res['original_20ms_RMS']>.002 and 1<res['1s_dynamic_dB']<4
(p/'evidence/audio-samples.json').write_text(json.dumps(res,indent=2));print(json.dumps(res));plt.style.use('dark_background');fig,ax=plt.subplots(2,1,figsize=(10,5),dpi=120);ax[0].plot(t[::20],y[::20],lw=.4);ax[0].set(title='Actual 16s localized ventilation-like circulation');ax[1].plot(np.arange(-960,960)/sr*1000,np.r_[y[-960:],y[:960]],lw=.8);ax[1].axvline(0,ls=':');ax[1].set(title='Actual decoded loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png')
