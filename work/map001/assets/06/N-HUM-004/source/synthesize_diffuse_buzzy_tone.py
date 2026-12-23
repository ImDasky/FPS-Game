"""Original quiet diffuse buzzy utility-like sonic art; no recordings, equipment, operations or physical model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=22;n=D*sr;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(624193)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
# Fictional distributed resonant texture. No carrier is sourced from actual equipment or its behavior.
noise=B(180,740,-.45);a=2*np.pi*t/D;env=1+.045*np.sin(a+.3)+.035*np.sin(2*a-.8)
parts=[(257.,.24,0.),(259.,.23,.9),(311.5,.20,.6),(314.,.19,-1.1),(397.5,.15,1.4),(486.,.11,-.4)]
ton=sum(amp*np.sin(2*np.pi*freq*t+ph) for freq,amp,ph in parts);x=env*ton+.29*noise
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15));gain=10**(-34/20)/rms(x)
raw_unshifted=np.rint(x*gain*32767).astype('<i2')
# Preserve circular source exactly; choose fixed 0.25 s phase origin instead of clipping/fading a seam.
shift=int(.25*sr);q=np.roll(raw_unshifted,-shift);out=p/'production/audio/SFX_URB_DiffuseUtilityBuzz_004.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
y=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong single-carrier control retains same noise and total original carrier weight; wrong broad-only removes carriers.
single=(env*np.sqrt(sum(amp*amp for _,amp,_ in parts))*np.sin(2*np.pi*257*t)+.29*noise)*gain
singleq=np.roll(np.rint(single*32767).astype('<i2'),-shift);broadq=np.roll(np.rint(.29*noise*gain*32767).astype('<i2'),-shift)
power=lambda z:(lambda v:v/v.sum())(abs(np.fft.rfft(z))**2)
pw=power(y);sw=power(singleq.astype(float));bw=power(broadq.astype(float));bins=np.array([np.argmin(abs(f-freq)) for freq,_,_ in parts]);cluster=np.zeros_like(f,bool)
for freq,_,_ in parts:cluster|=abs(f-freq)<=.5
def dyn(z,frames):
    a=np.sqrt(np.mean(z.reshape(-1,frames)**2,axis=1));return db(np.percentile(a,90)/np.percentile(a,10))
bad=y.copy();bad[n//2:n//2+960]=0
receipt={'source':'original deterministic fictional diffuse utility-like buzzy texture, seed624193; six nonharmonic synthetic carriers and independent noise; no recordings, equipment/operation model','duration_s':D,'rate':sr,'bits':16,'channels':1,'frames':n,'loop_end_exclusive':n,'source_circular_origin_shift_samples':shift,'unshifted_boundary_LSB':int(abs(int(raw_unshifted[0])-int(raw_unshifted[-1]))),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(y)),'peak_dbfs':db(abs(y).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'200_600_pct':float(100*pw[(f>=200)&(f<600)].sum()),'above1000_pct':float(100*pw[f>1000].sum()),'largest_bin_pct':float(100*pw.max()),'carrier_Hz':[freq for freq,_,_ in parts],'carrier_bin_power_pct':(100*pw[bins]).tolist(),'carrier_total_pct':float(100*pw[bins].sum()),'cluster_half_Hz_pct':float(100*pw[cluster].sum()),'wrong_single_largest_bin_pct':float(100*sw.max()),'wrong_single_pcm_sha256':hashlib.sha256(singleq.tobytes()).hexdigest(),'wrong_broad_only_cluster_pct':float(100*bw[cluster].sum()),'wrong_broad_only_pcm_sha256':hashlib.sha256(broadq.tobytes()).hexdigest(),'1s_dynamic_db':dyn(y,sr),'100ms_dynamic_db':dyn(y,4800),'boundary_LSB':int(abs(int(q[0])-int(q[-1]))),'adjacent_p99_LSB':float(np.percentile(abs(np.diff(q.astype('i4'))),99)),'real_20ms_RMS':float(rms(y[n//2:n//2+960])),'wrong_gap_RMS':float(rms(bad[n//2:n//2+960]))}
print(json.dumps(receipt),flush=True)
assert -35<receipt['rms_dbfs']<-33 and receipt['peak_dbfs']<=-16 and receipt['clip_count']==0 and 280<receipt['median_Hz']<350 and receipt['below80_pct']<1 and receipt['200_600_pct']>=85 and receipt['above1000_pct']<1
assert receipt['largest_bin_pct']<20 and 45<receipt['carrier_total_pct']<70 and all(v>2 for v in receipt['carrier_bin_power_pct']) and 50<receipt['cluster_half_Hz_pct']<70 and receipt['wrong_single_largest_bin_pct']>45 and receipt['wrong_broad_only_cluster_pct']<5
assert .3<receipt['1s_dynamic_db']<1.4 and 2<receipt['100ms_dynamic_db']<5.5 and receipt['boundary_LSB']<=receipt['adjacent_p99_LSB'] and receipt['real_20ms_RMS']>.001 and receipt['wrong_gap_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,7),dpi=120)
ax[0].plot(t[::20],y[::20],lw=.42);ax[0].set(title='Actual original 22 s diffuse utility-like buzz PCM',ylabel='Decoded FS')
sel=(f>=200)&(f<=580);ax[1].plot(f[sel],10*np.log10(np.maximum(pw[sel],1e-15)),label='Actual distributed carriers');ax[1].plot(f[sel],10*np.log10(np.maximum(sw[sel],1e-15)),alpha=.65,label='Wrong single-carrier');ax[1].plot(f[sel],10*np.log10(np.maximum(bw[sel],1e-15)),alpha=.5,label='Wrong broad-only');ax[1].set(title='Measured spectral distinction',ylabel='Relative power dB');ax[1].legend()
ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[y[-960:],y[:960]],lw=.75);ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded circular seam (fixed phase origin)',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
