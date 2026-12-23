"""Original fictional interior door-like audio cue, no door mechanism, physical model or real recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=1.4;n=int(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(813721)
def B(lo,hi,r):
 w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r;z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
fric=B(220,1500,-.5);air=B(700,2700,-.75);body=B(85,720,-.4);soft=B(380,1550,-.45);y=np.zeros(n);regions=[]
for start,L in [(.15,.57),(.78,.30)]:
 nn=int(L*sr);j=np.arange(nn);dt=j/sr;u=j/(nn-1);i=int(start*sr)+j
 if start==.15:
  e=np.sin(np.pi*u)**1.6;e[0]=e[-1]=0;phi=2*np.pi*(158*dt-24*dt*dt/(2*L)+.13*np.sin(2*np.pi*u));y[i]=.7*e*(.48*fric[i]+.16*air[i]+.12*np.sin(phi))
 else:
  e=(1-np.exp(-dt/.012))*np.exp(-dt/.078)*np.sin(np.pi*u)**.45;e[0]=e[-1]=0;y[i]=1.7*e*(.58*body[i]+.27*np.sin(2*np.pi*135*dt+.3)+.16*np.sin(2*np.pi*237*dt-.4)+.14*soft[i])
 regions.append(i)
rms=lambda x:np.sqrt(np.mean(x*x));db=lambda x:20*np.log10(max(x,1e-12));y*=10**(-30/20)/rms(y);q=np.rint(y*32767).astype('<i2');out=p/'production/audio/SFX_URB_WoodDoorMovement_001.wav'
with wave.open(str(out),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:assert w.getnframes()==n and w.getframerate()==sr and w.getnchannels()==1;x=np.frombuffer(w.readframes(n),'<i2').astype(float)/32768
def spectrum(a):
 pp=abs(np.fft.rfft(a))**2;pp/=pp.sum();ff=np.fft.rfftfreq(len(a),1/sr);return pp,ff,float(ff[np.searchsorted(np.cumsum(pp),.5)])
pd,f,med=spectrum(x);p0,f0,m0=spectrum(x[regions[0]]);p1,f1,m1=spectrum(x[regions[1]]);mask=np.zeros(n,bool)
for i in regions:mask[i]=True
wrong=x.copy();wrong[regions[1]]=0
res={'source':'original deterministic fictional door-like short cue seed813721, no recording or mechanism','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(q.tobytes()).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.sum(abs(q.astype('i4'))>=32767)),'median_Hz':med,'below80_pct':float(100*pd[f<80].sum()),'80_1000_pct':float(100*pd[(f>=80)&(f<1000)].sum()),'above2500_pct':float(100*pd[f>2500].sum()),'largest_bin_pct':float(100*pd.max()),'movement_dbfs':db(rms(x[regions[0]])),'settle_dbfs':db(rms(x[regions[1]])),'movement_median_Hz':m0,'settle_median_Hz':m1,'settle_below300_pct':float(100*p1[f1<300].sum()),'movement_below300_pct':float(100*p0[f0<300].sum()),'outside_exact_zero':bool(np.all(x[~mask]==0)),'wrong_erased_settle_rms':float(rms(wrong[regions[1]]))}
print(json.dumps(res),flush=True);assert -31<res['rms_dbfs']<-29 and res['peak_dbfs']<=-11 and res['clip_count']==0 and 300<med<600 and res['80_1000_pct']>=75 and res['below80_pct']<3 and res['above2500_pct']<3 and res['largest_bin_pct']<1.5 and all(-33<v<-23 for v in [res['movement_dbfs'],res['settle_dbfs']]) and 350<m0<650 and 150<m1<300 and m1<.65*m0 and res['settle_below300_pct']>=45 and res['outside_exact_zero'] and res['wrong_erased_settle_rms']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(res,indent=2));plt.style.use('dark_background');fig,ax=plt.subplots(figsize=(10,3.2),dpi=120);ax.plot(t[::5],x[::5],lw=.45);ax.set(title='Actual original 1.4s non-looping door-like audio cue');ax.axvspan(.15,.72,alpha=.1,color='cyan');ax.axvspan(.78,1.08,alpha=.12,color='orange');fig.tight_layout();fig.savefig(p/'evidence/waveform.png')
