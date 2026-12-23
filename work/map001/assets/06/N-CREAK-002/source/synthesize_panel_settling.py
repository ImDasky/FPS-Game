"""Original fictional thin metallic-like interior settling one-shot; no recording, equipment, mechanism or structural model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=2.1;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(872061)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
# One continuous softly shaped synthetic texture, unlike the two longer wooden room creaks.
body=B(330,1600,-.3);noise=B(650,2900,-.35);y=np.zeros(n);start=.24;L=1.35;j=np.arange(int(L*sr));u=j/(len(j)-1);dt=j/sr;i=int(start*sr)+j
E=np.sin(np.pi*u)**1.5*(.83+.17*np.cos(4*np.pi*u-.7));E[0]=E[-1]=0;phi=2*np.pi*(550*dt+160*dt*dt/(2*L)+.16*np.sin(2*np.pi*u));modal=.28*np.sin(phi+.3)+.14*np.sin(1.73*phi-1.1)
y[i]=E*(.42*body[i]+.19*noise[i]+modal);mask=np.zeros(n,bool);mask[i]=True
rms=lambda x:np.sqrt(np.mean(x*x));db=lambda x:20*np.log10(max(x,1e-15));y*=10**(-33/20)/rms(y);q=np.rint(y*32767).astype('<i2');out=p/'production/audio/SFX_URB_ThinPanelSettling_002.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768;pw=abs(np.fft.rfft(x))**2;pw/=pw.sum();first=i[:len(i)//2];second=i[len(i)//2:];wrong=x.copy();wrong[second]=0.;erased=x.copy();erased[i]=0.
receipt={'source':'original deterministic fictional thin metallic-like interior settling sound, seed872061; no recording or structural/equipment model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'400_1800_pct':float(100*pw[(f>=400)&(f<1800)].sum()),'above1500_pct':float(100*pw[f>1500].sum()),'largest_bin_pct':float(100*pw.max()),'event_region_samples':[int(i[0]),int(i[-1])+1],'active_dBFS':db(rms(x[mask])),'early_late_active_dBFS':[db(rms(x[first])),db(rms(x[second]))],'outside_exact_zero':bool(np.all(x[~mask]==0)),'event_endpoints_zero':bool(x[i[0]]==0 and x[i[-1]]==0),'wrong_erased_late_rms':rms(wrong[second]),'wrong_erased_late_early_preserved':bool(np.array_equal(wrong[first],x[first])),'wrong_erased_event_rms':rms(erased[i])}
print(json.dumps(receipt),flush=True)
assert -34<receipt['rms_dbfs']<-32 and receipt['peak_dbfs']<=-13 and receipt['clip_count']==0 and 550<receipt['median_Hz']<850 and receipt['400_1800_pct']>=75 and receipt['below80_pct']<1 and receipt['largest_bin_pct']<1
assert all(-35<v<-27 for v in receipt['early_late_active_dBFS']) and receipt['outside_exact_zero'] and receipt['event_endpoints_zero'] and receipt['wrong_erased_event_rms']==0 and receipt['wrong_erased_late_rms']==0 and receipt['wrong_erased_late_early_preserved']
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(figsize=(10,3.4),dpi=120);ax.plot(t[::5],x[::5],lw=.45);ax.axvspan(.24,1.59,alpha=.1,color='cyan');ax.axvline((i[0]+len(i)//2)/sr,ls=':',color='white',alpha=.6);ax.set(title='Actual 2.1 s original thin settling sound, non-looping',xlabel='Seconds',ylabel='Decoded FS');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
