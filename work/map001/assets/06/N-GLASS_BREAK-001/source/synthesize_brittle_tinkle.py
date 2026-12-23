"""Original fictional delicate brittle glass-like environmental sonic cue. Art noise and inharmonic tones only; no actual breaking method, instrument/material simulation, fracture/destruction model or recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=1.28;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(340718)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
body=B(1350,4300,-.2);edge=B(2900,7800,-.25);soft=B(600,2200,-.35)
y=np.zeros(n);mask=np.zeros(n,bool)
# Artfully rounded initial high texture plus five increasingly quiet separate resonant gestures, not physical fracture.
i=round(.13*sr)+np.arange(round(.09*sr));u=np.linspace(0,1,len(i));E=np.sin(np.pi*u)**.65*np.exp(-3.5*u);E[[0,-1]]=0
y[i]=.82*E*(.65*body[i]+.37*edge[i]+.15*soft[i]);mask[i]=True;initial=i
spec=[(.245,.09,.64,2420.),(.344,.064,.55,3070.),(.438,.08,.43,2180.),(.554,.052,.32,3580.),(.682,.072,.25,2710.)];tails=[]
for k,(st,L,amp,fc) in enumerate(spec):
    j=np.arange(round(L*sr));u=j/(len(j)-1);dt=j/sr;i=round(st*sr)+j;env=np.sin(np.pi*u)**.65*np.exp(-3.1*u);env[[0,-1]]=0
    phase=2*np.pi*fc*dt;y[i]=amp*env*(.38*body[i]+.19*edge[i]+.43*np.sin(phase+.3*k)+.14*np.sin(1.63*phase+.8));mask[i]=True;tails.append(i)
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-36/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_BrittleTinkle_001.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong remove all following gestures, preserving first exactly; separate wrong makes every following gesture equal in RMS, removing taper.
wrongq=q.copy();flatq=q.copy()
for i in tails:
    wrongq[i]=0
    flatq[i]=np.rint(q[i].astype(float)*rms(x[tails[0]])/rms(x[i])).astype('<i2')
wrong=wrongq.astype(float)/32768;flat=flatq.astype(float)/32768
def measure(z):
    ff=np.fft.rfftfreq(len(z),1/sr);pw=abs(np.fft.rfft(z))**2;pw/=pw.sum()
    return {'median_Hz':float(ff[np.searchsorted(np.cumsum(pw),.5)]),'1200_6500_pct':float(100*pw[(ff>=1200)&(ff<6500)].sum()),'above8000_pct':float(100*pw[ff>8000].sum()),'largest_bin_pct':float(100*pw.max()),'rms_dbfs':db(rms(z))}
whole=measure(x);first=measure(x[initial]);tail_metrics=[measure(x[i]) for i in tails];tail_db=[r['rms_dbfs'] for r in tail_metrics];flat_db=[db(rms(flat[i])) for i in tails]
receipt={'source':'original deterministic fictional delicate brittle glass-like environmental cue seed340718; initial rounded upper noise and five descending-level inharmonic art gestures, no recording, real breaking method, instrument/material fracture or actual destruction model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'whole_spectrum':whole,'initial_texture':first,'tail_textures':tail_metrics,'initial_region_samples':[int(initial[0]),int(initial[-1])+1],'tail_regions_samples':[[int(i[0]),int(i[-1])+1] for i in tails],'active_dbfs':db(rms(x[mask])),'tail_first_last_rms_drop_db':tail_db[0]-tail_db[-1],'tail_energy_fraction_pct':float(100*np.sum((x-wrong)**2)/np.sum(x*x)),'wrong_tail_removed_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_equal_tail_pcm_sha256':hashlib.sha256(flatq.tobytes()).hexdigest(),'wrong_tail_removed_residual_db':db(rms(x-wrong)/rms(x)),'wrong_equal_tail_each_rms_dbfs':flat_db,'wrong_equal_tail_first_last_rms_drop_db':flat_db[0]-flat_db[-1],'wrong_initial_preserved':bool(np.array_equal(wrongq[initial],q[initial]) and np.array_equal(flatq[initial],q[initial])),'wrong_all_tail_rms_zero':bool(all(rms(wrong[i])==0 for i in tails)),'outside_exact_zero':bool(np.all(q[~mask]==0) and np.all(wrongq[~mask]==0) and np.all(flatq[~mask]==0)),'all_event_endpoints_zero':bool(all(q[i[0]]==0 and q[i[-1]]==0 for i in [initial]+tails))}
print(json.dumps(receipt),flush=True)
assert -37<receipt['rms_dbfs']<-35 and receipt['peak_dbfs']<=-12 and receipt['clip_count']==0 and 2200<whole['median_Hz']<3200 and whole['1200_6500_pct']>90 and whole['above8000_pct']<2 and -33<receipt['active_dbfs']<-29
assert -29<first['rms_dbfs']<-25 and len(tails)==5 and all(tail_db[k]>tail_db[k+1] for k in range(4)) and 7<receipt['tail_first_last_rms_drop_db']<11 and 38<receipt['tail_energy_fraction_pct']<52 and abs(receipt['wrong_equal_tail_first_last_rms_drop_db'])<.05
assert receipt['wrong_initial_preserved'] and receipt['wrong_all_tail_rms_zero'] and receipt['outside_exact_zero'] and receipt['all_event_endpoints_zero']
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,axes=plt.subplots(2,1,figsize=(10,5),dpi=120)
axes[0].plot(t,x,lw=.55,color='#70cfdb');axes[0].axvspan(initial[0]/sr,(initial[-1]+1)/sr,color='cyan',alpha=.10)
for i in tails:axes[0].axvspan(i[0]/sr,(i[-1]+1)/sr,color='#e6b677',alpha=.14)
axes[0].set(title='Actual original delicate brittle-tinkle cue — finite six textures',ylabel='Decoded FS')
axes[1].plot(t,x,lw=.55,color='#70cfdb',label='Actual');axes[1].plot(t,flat,lw=.5,color='#e6b677',alpha=.6,label='Wrong equal-level tails');axes[1].set(title='Actual taper vs same-source wrong equal-level tails',xlabel='Seconds',ylabel='Decoded FS');axes[1].legend();fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
