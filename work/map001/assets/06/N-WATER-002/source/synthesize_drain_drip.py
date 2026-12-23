"""Original fictional localized gentle intermittent drain-drip audio, no recordings, fluid model or real drain design."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=18;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(572941)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
noise=B(650,3300,-.35);soft=B(400,1800,-.4);x=np.zeros(n);mask=np.zeros(n,bool);events=[]
# Sparse rounded pulses surrounded by actual silence, not a continuous flow or simulation.
for nominal in [.73,2.58,4.87,6.43,9.45,12.32,15.08,17.07]:
    c=nominal+rng.uniform(-.16,.16);length=rng.uniform(.09,.155);amp=rng.uniform(.8,1.25);freq=rng.uniform(760,1300);phase=rng.uniform(0,2*np.pi);nn=int(length*sr);j=np.arange(nn);u=j/(nn-1);dt=j/sr;i=(int(c*sr)+j)%n
    env=(1-np.exp(-dt/.005))*np.exp(-dt/(length*.28))*np.sin(np.pi*u)**.45;env[0]=env[-1]=0;phi=2*np.pi*(freq*dt-.17*freq/length*dt*dt)+phase
    x[i]=amp*env*(.47*noise[i]+.16*soft[i]+.68*np.sin(phi)+.16*np.sin(1.61*phi+.4));mask[i]=True;events.append([int(i[0]),int(nn)])
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15));gain=10**(-42/20)/rms(x);q=np.rint(x*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_IntermittentDrainDrip_002.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
y=np.frombuffer(raw,'<i2').astype(float)/32768;pw=abs(np.fft.rfft(y))**2;pw/=pw.sum();intervals=np.array([events[i+1][0]-sum(events[i]) for i in range(len(events)-1)]+[n+events[0][0]-sum(events[-1])])/sr
rows=[]
for start,length in events:rows.append({'start_frame':start,'length_frames':length,'rms_dbfs':db(rms(y[start:start+length])),'peak_dbfs':db(abs(y[start:start+length]).max()),'endpoints_zero':bool(y[start]==0 and y[start+length-1]==0)})
wrong=y.copy();a,b=events[3];wrong[a:a+b]=0.;other=mask.copy();other[a:a+b]=False
# Wrong continuous fill violates intended silent intervals; actual silence is not treated as a defect.
filled=q.copy();filled[~mask]=np.rint(.002*noise[~mask]*32767).astype('<i2');wrong_fill=filled.astype(float)/32768
receipt={'source':'original deterministic fictional localized intermittent drain-drip art seed572941, eight sparse rounded synthetic pulses with exact silence; no recording, actual fluid or equipment model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(y)),'peak_dbfs':db(abs(y).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below150_pct':float(100*pw[f<150].sum()),'500_2500_pct':float(100*pw[(f>=500)&(f<2500)].sum()),'above4000_pct':float(100*pw[f>4000].sum()),'largest_bin_pct':float(100*pw.max()),'active_dbfs':db(rms(y[mask])),'event_count':len(events),'event_mask_pct':float(100*mask.mean()),'event_regions':rows,'gap_s_min_max':[float(intervals.min()),float(intervals.max())],'exact_zero_outside_events':bool(np.all(q[~mask]==0)),'pre_silence_s':events[0][0]/sr,'post_silence_s':(n-sum(events[-1]))/sr,'boundary_LSB':int(abs(int(q[0])-int(q[-1]))),'wrong_erased_event_rms':rms(wrong[a:a+b]),'wrong_erased_event_other_pulses_unchanged':bool(np.array_equal(wrong[other],y[other])),'wrong_continuous_fill_outside_rms':rms(wrong_fill[~mask]),'wrong_continuous_fill_violates_silence':bool(np.any(filled[~mask]!=0))}
print(json.dumps(receipt),flush=True)
assert -43<receipt['rms_dbfs']<-41 and receipt['peak_dbfs']<=-12 and receipt['clip_count']==0 and 800<receipt['median_Hz']<1400 and receipt['500_2500_pct']>=85 and receipt['below150_pct']<1 and receipt['above4000_pct']<2 and receipt['largest_bin_pct']<.5
assert -31<receipt['active_dbfs']<-27 and receipt['event_count']==8 and 4<receipt['event_mask_pct']<8 and all(-33<v['rms_dbfs']<-27 and v['endpoints_zero'] for v in rows) and receipt['gap_s_min_max'][0]>1.2
assert receipt['exact_zero_outside_events'] and receipt['pre_silence_s']>.5 and receipt['post_silence_s']>.5 and receipt['boundary_LSB']==0 and receipt['wrong_erased_event_rms']==0 and receipt['wrong_erased_event_other_pulses_unchanged'] and receipt['wrong_continuous_fill_violates_silence'] and receipt['wrong_continuous_fill_outside_rms']>.001
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n');plt.style.use('dark_background');fig,ax=plt.subplots(2,1,figsize=(10,5),dpi=120)
ax[0].plot(t[::15],y[::15],lw=.45);ax[0].set(title='Actual sparse original 18 s fictional drip-like ambience',ylabel='Decoded FS')
first,ln=events[0];dx=np.arange(first-2400,first+ln+2400);ax[1].plot((dx-first)/sr*1000,y[dx],lw=.6);ax[1].axvline(0,ls=':');ax[1].set(title='Actual first rounded pulse and surrounding exact silence',xlabel='ms relative to original pulse start',ylabel='Decoded FS');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
