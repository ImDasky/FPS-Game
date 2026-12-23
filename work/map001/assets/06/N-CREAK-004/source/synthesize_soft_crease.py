"""Original fictional low quiet textile/wood-like creasing sound art; no recognizable person, recording, real material-mechanism or operation model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=1.32;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(210637)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
body=B(145,600,-.25);crease=B(470,1700,-.35);fine=B(850,2400,-.35);m=B(12,31,0.)
N=round(.83*sr);j=np.arange(N);u=j/(N-1);i=round(.19*sr)+j
# Single continuously shaped short texture, no pitch oscillator or discrete impact grains.
E=np.sin(np.pi*u)**1.65*(.72+.20*np.exp(-.5*((u-.34)/.13)**2)+.14*np.exp(-.5*((u-.69)/.10)**2));E[0]=E[-1]=0
micro=.30+1.05*(.5+.5*np.tanh(1.2*m[i]))
base=E*(.38*body[i]+.12*fine[i]);layer=E*.44*crease[i]*micro
y=np.zeros(n);y[i]=base+layer;wrong=np.zeros(n);wrong[i]=base+E*.44*crease[i]*micro.mean()
mask=np.zeros(n,bool);mask[i]=True
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-34/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_SoftCrease_004.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Negative retains same fields, same broad envelope and gain, removes only short-scale modulation.
wrongq=np.rint(wrong*gain*32767).astype('<i2');bad=wrongq.astype(float)/32768
def spectral(z):
    pw=abs(np.fft.rfft(z))**2;pw/=pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'150_1600_pct':float(100*pw[(f>=150)&(f<1600)].sum()),'above1500_pct':float(100*pw[f>1500].sum()),'largest_bin_pct':float(100*pw.max())}
local=np.arange(round(.20*sr),round(.64*sr));idx=i[local];assert float(E[local].min())>.35
def fine_motion(z):
    # Remove known broad envelope only in well-supported interior; measure actual local decoded upper texture, not synthetic env alone.
    v=z[idx]/E[local];hz=np.fft.rfftfreq(len(v),1/sr);b=np.fft.irfft(np.fft.rfft(v)*((hz>=550)&(hz<1700)),len(v))
    ws=np.sqrt(np.mean(b.reshape(-1,960)**2,axis=1))
    return {'window_count_20ms':len(ws),'upper_550_1700_20ms_dynamic_db':db(np.percentile(ws,90)/np.percentile(ws,10)),'upper_band_rms':rms(b)}
a=spectral(x);b=spectral(bad);am=fine_motion(x);bm=fine_motion(bad);erase=x.copy();erase[i]=0
receipt={'source':'original deterministic fictional soft creasing/settling cue seed210637, single finite broadband texture, continuous shaped event, no pitch oscillator, recording, person or modeled material mechanism/operation','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'actual_spectrum':a,'wrong_flat_motion_spectrum':b,'active_dbfs':db(rms(x[mask])),'event_region_samples':[int(i[0]),int(i[-1])+1],'outside_exact_zero':bool(np.all(q[~mask]==0)),'event_endpoints_zero':bool(q[i[0]]==0 and q[i[-1]]==0),'central_measure_region_samples':[int(idx[0]),int(idx[-1])+1],'central_known_envelope_min':float(E[local].min()),'actual_fine_motion':am,'wrong_flat_fine_motion':bm,'wrong_flat_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_flat_residual_db':db(rms(x-bad)/rms(x)),'wrong_erased_event_rms':rms(erase[i])}
print(json.dumps(receipt),flush=True)
assert -35<receipt['rms_dbfs']<-33 and receipt['peak_dbfs']<=-16 and receipt['clip_count']==0 and 450<a['median_Hz']<610 and a['150_1600_pct']>90 and a['largest_bin_pct']<1.25 and a['above1500_pct']<8 and -34<receipt['active_dbfs']<-30
assert am['window_count_20ms']==22 and 5.5<am['upper_550_1700_20ms_dynamic_db']<9 and bm['upper_550_1700_20ms_dynamic_db']<3.5 and b['150_1600_pct']>90 and -15<receipt['wrong_flat_residual_db']<-8
assert receipt['outside_exact_zero'] and receipt['event_endpoints_zero'] and receipt['wrong_erased_event_rms']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,axes=plt.subplots(2,1,figsize=(10,5),dpi=120)
axes[0].plot(t,x,lw=.55,color='#70cfdb');axes[0].axvspan(i[0]/sr,(i[-1]+1)/sr,color='cyan',alpha=.09);axes[0].set(title='Actual original soft creasing cue, finite 1.32 s',ylabel='Decoded FS')
axes[1].plot(t[idx],x[idx],lw=.55,color='#70cfdb',label='Actual');axes[1].plot(t[idx],bad[idx],lw=.55,color='#e6b677',alpha=.6,label='Wrong microtexture flattened');axes[1].set(title='Actual central texture vs same broad envelope, flat motion',xlabel='Seconds',ylabel='Decoded FS');axes[1].legend();fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
