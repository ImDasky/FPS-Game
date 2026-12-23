"""Original fictional gentle trickle-like sound texture, continuous and quiet, no real fluid, drain, fluid mechanics or equipment model/recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=24;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(719635)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
base=.16*B(320,1100,-.25)+.14*B(650,2200,-.2)
fine=B(1550,4700,-.33);shimmer=B(2200,5600,-.2)
m=B(8,27,0.);m2=B(11,39,-.1)
# Bounded continuous positive artistic short-scale textures, not discrete isolated drip/splash triggers.
env=.25+.95*(.5+.5*np.tanh(1.05*m));env2=.18+.72*(.5+.5*np.tanh(.83*m2))
layer=.40*fine*env+.10*shimmer*env2;y=base+layer
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-33/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_GentleTrickle_003.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Actual same-gain wrong controls: remove fine moving upper texture altogether, or preserve fields but flatten only motion.
absentq=np.rint(base*gain*32767).astype('<i2');absent=absentq.astype(float)/32768
flatq=np.rint((base+.40*fine*env.mean()+.10*shimmer*env2.mean())*gain*32767).astype('<i2');flat=flatq.astype(float)/32768
def measure(z):
    Z=np.fft.rfft(z);pw=abs(Z)**2;pw/=pw.sum();wins=np.sqrt(np.mean(z.reshape(D,sr)**2,axis=1));w25=np.sqrt(np.mean(z.reshape(-1,1200)**2,axis=1))
    high=np.fft.irfft(Z*((f>=1700)&(f<4800)),n);h25=np.sqrt(np.mean(high.reshape(-1,1200)**2,axis=1))
    return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'1600_4800_pct':float(100*pw[(f>=1600)&(f<4800)].sum()),'below150_pct':float(100*pw[f<150].sum()),'above5200_pct':float(100*pw[f>5200].sum()),'largest_bin_pct':float(100*pw.max()),'rms_dbfs':db(rms(z)),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'25ms_dynamic_db':db(np.percentile(w25,95)/np.percentile(w25,5)),'upper_1700_4800_25ms_dynamic_db':db(np.percentile(h25,95)/np.percentile(h25,5)),'upper_1700_4800_rms':float(rms(high)),'minimum_25ms_rms':float(w25.min()),'zero_25ms_windows':int((w25==0).sum())}
a=measure(x);b=measure(absent);c=measure(flat);bad=x.copy();bad[n//2:n//2+960]=0
receipt={'source':'original deterministic fictional gentle trickle-like continuous texture, seed719635, positive bounded fine stochastic amplitude gestures; no recording, actual fluid/drain or equipment model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'actual':a,'wrong_absent_layer':b,'wrong_flat_motion':c,'wrong_absent_pcm_sha256':hashlib.sha256(absentq.tobytes()).hexdigest(),'wrong_flat_pcm_sha256':hashlib.sha256(flatq.tobytes()).hexdigest(),'wrong_absent_residual_db':db(rms(x-absent)/rms(x)),'wrong_flat_residual_db':db(rms(x-flat)/rms(x)),'artistic_motion_envelope_ranges':[[float(env.min()),float(env.max())],[float(env2.min()),float(env2.max())]],'seam_LSB':abs(int(q[0])-int(q[-1])),'adjacent_p99_LSB':float(np.percentile(abs(np.diff(q.astype(int))),99)),'actual_20ms_RMS':rms(x[n//2:n//2+960]),'wrong_gap_RMS':rms(bad[n//2:n//2+960])}
print(json.dumps(receipt),flush=True)
assert -34<receipt['rms_dbfs']<-32 and receipt['peak_dbfs']<=-15 and receipt['clip_count']==0
assert 1750<a['median_Hz']<2400 and 56<a['1600_4800_pct']<72 and a['below150_pct']<1 and a['above5200_pct']<3 and a['largest_bin_pct']<.5
assert a['1s_dynamic_db']<1 and 4<a['25ms_dynamic_db']<7 and 7<a['upper_1700_4800_25ms_dynamic_db']<10 and a['minimum_25ms_rms']>.006 and a['zero_25ms_windows']==0
assert b['median_Hz']<1000 and b['1600_4800_pct']<12 and b['upper_1700_4800_rms']<a['upper_1700_4800_rms']*.25 and -4<receipt['wrong_absent_residual_db']<0
assert 50<c['1600_4800_pct']<72 and c['upper_1700_4800_25ms_dynamic_db']<3 and c['25ms_dynamic_db']<3 and -13<receipt['wrong_flat_residual_db']<-7
assert receipt['seam_LSB']<=receipt['adjacent_p99_LSB'] and receipt['actual_20ms_RMS']>.001 and receipt['wrong_gap_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
ax[0].plot(t[::25],x[::25],lw=.40,color='#70cfdb');ax[0].set(title='Actual original gentle trickle — continuous quiet loop',ylabel='Decoded FS')
i=round(6.2*sr);j=i+round(.4*sr)
ax[1].plot(t[i:j],x[i:j],lw=.55,color='#70cfdb');ax[1].plot(t[i:j],flat[i:j],lw=.55,color='#e6b677',alpha=.6);ax[1].set(title='Actual fine modulation (cyan) vs same fields flattened (amber)',ylabel='Decoded FS')
ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:],x[:960]],lw=.75,color='#70cfdb');ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded loop boundary',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
