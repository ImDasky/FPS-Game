"""Original quiet fictional hollow sliding interior panel-like audio; nonfunctional sonic art, no recording or mechanism/physical operation model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=1.9;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(559317)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
def smooth(a,b,v):
    h=np.clip((v-a)/(b-a),0.,1.);return h*h*(3-2*h)
low=B(115,480,-.35);mid=B(280,1000,-.4);edge=B(850,2100,-.5);settle=B(75,350,-.35);x=np.zeros(n);base=np.zeros(n);start=.18;L=1.42;j=np.arange(int(L*sr));u=j/(len(j)-1);dt=j/sr;i=int(start*sr)+j
# Broad, gentle single movement texture, with a rounded integrated low tail. No modeled actual door mechanics.
E=smooth(0,.13,u)*(1-smooth(.76,1.,u));E[0]=E[-1]=0;grain=.86+.09*np.sin(2*np.pi*3.2*dt+.7)+.05*np.sin(2*np.pi*5.7*dt-1.);accent=np.exp(-.5*((u-.83)/.095)**2);term=.16*np.sin(2*np.pi*(145*dt-27*dt*dt/(2*L))+.5)
base[i]=E*grain*(.43*low[i]+.33*mid[i]+.105*edge[i]+term);x[i]=E*(grain*(.43*low[i]+.33*mid[i]+.105*edge[i]+term)+.40*accent*settle[i]);mask=np.zeros(n,bool);mask[i]=True
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15));gain=10**(-33/20)/rms(x);q=np.rint(x*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_HollowSlideCue_002.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
y=np.frombuffer(raw,'<i2').astype(float)/32768;negq=np.rint(base*gain*32767).astype('<i2');neg=negq.astype(float)/32768

def spectrum(z):
    freq=np.fft.rfftfreq(len(z),1/sr);pw=abs(np.fft.rfft(z))**2;pw/=pw.sum();return freq,pw,float(freq[np.searchsorted(np.cumsum(pw),.5)])
f,pw,med=spectrum(y);parts=[i[(u>=.12)&(u<.40)],i[(u>=.40)&(u<.68)],i[(u>=.76)&(u<.94)]];rows=[]
for ix in parts:
    fr,po,m=spectrum(y[ix]);rows.append({'start_frame':int(ix[0]),'end_frame_exclusive':int(ix[-1])+1,'rms_dbfs':db(rms(y[ix])),'median_Hz':m,'below300_pct':float(100*po[fr<300].sum())})
erased=y.copy();erased[parts[1]]=0.;tail=parts[2]
receipt={'source':'original deterministic fictional hollow sliding cue seed559317; no recording, modeled panel or real door operation','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(y)),'peak_dbfs':db(abs(y).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'median_Hz':med,'below80_pct':float(100*pw[f<80].sum()),'80_750_pct':float(100*pw[(f>=80)&(f<750)].sum()),'above1500_pct':float(100*pw[f>1500].sum()),'largest_bin_pct':float(100*pw.max()),'event_region_samples':[int(i[0]),int(i[-1])+1],'active_dbfs':db(rms(y[mask])),'event_windows':rows,'outside_exact_zero':bool(np.all(y[~mask]==0)),'event_endpoints_zero':bool(y[i[0]]==0 and y[i[-1]]==0),'tail_accent_contrast_db':db(rms(y[tail])/rms(neg[tail])),'tail_accent_residual_db':db(rms(y-neg)/rms(y)),'wrong_accent_disabled_pcm_sha256':hashlib.sha256(negq.tobytes()).hexdigest(),'wrong_accent_disabled_contrast_db':db(rms(neg[tail])/rms(neg[tail])),'wrong_erased_middle_rms':rms(erased[parts[1]]),'wrong_erased_middle_other_windows_preserved':bool(np.array_equal(erased[parts[0]],y[parts[0]]) and np.array_equal(erased[parts[2]],y[parts[2]]))}
print(json.dumps(receipt),flush=True)
assert -34<receipt['rms_dbfs']<-32 and receipt['peak_dbfs']<=-14 and receipt['clip_count']==0 and 220<med<350 and receipt['80_750_pct']>=80 and receipt['below80_pct']<4 and receipt['above1500_pct']<3 and receipt['largest_bin_pct']<1.5
assert all(-35<v['rms_dbfs']<-27 for v in rows) and rows[2]['median_Hz']<.9*rows[0]['median_Hz'] and rows[2]['below300_pct']>=55 and receipt['outside_exact_zero'] and receipt['event_endpoints_zero']
assert 1.0<receipt['tail_accent_contrast_db']<4.5 and -17<receipt['tail_accent_residual_db']<-8 and receipt['wrong_accent_disabled_contrast_db']==0 and receipt['wrong_erased_middle_rms']==0 and receipt['wrong_erased_middle_other_windows_preserved']
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(figsize=(10,3.4),dpi=120);ax.plot(t[::4],y[::4],lw=.45);ax.axvspan(.18,1.60,alpha=.11,color='cyan');ax.axvspan(tail[0]/sr,(tail[-1]+1)/sr,alpha=.13,color='orange');ax.set(title='Actual original 1.9 s hollow sliding-like cue, non-looping',xlabel='Seconds',ylabel='Decoded FS');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
