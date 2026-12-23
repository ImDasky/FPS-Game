"""Original fictional quiet interior/exterior passage-transition air. Two art-filter shapes on one source; no real weather, airflow, acoustic passage or equipment model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=26;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(426017)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
def P(c,s):return np.exp(-.5*(((t-c+D/2)%D-D/2)/s)**2)
src=B(140,1250,-.55);undertone=B(100,360,-.3);Z=np.fft.rfft(src)
# Two alternate broad spectral depressions on exactly the same source, slowly blended; no modeled physical passage.
filterA=1-.83*np.exp(-.5*((f-300)/90)**2);filterB=1-.86*np.exp(-.5*((f-800)/160)**2)
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
A=np.fft.irfft(Z*filterA,n);B2=np.fft.irfft(Z*filterB,n);A/=rms(A);B2/=rms(B2)
weight=.07+.84*P(7.4,2.3)+.76*P(19.0,2.1);base=.12*undertone
y=base+.37*(weight*A+(1-weight)*B2);gain=10**(-34/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_PassageAir_005.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong keeps same source, both filtered variants and gain, replaces blend motion by a fixed mean weighting.
wrongq=np.rint((base+.37*(weight.mean()*A+(1-weight.mean())*B2))*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(z):
    pw=abs(np.fft.rfft(z))**2;pw/=pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'150_1000_pct':float(100*pw[(f>=150)&(f<1000)].sum()),'below80_pct':float(100*pw[f<80].sum()),'above1500_pct':float(100*pw[f>1500].sum()),'largest_bin_pct':float(100*pw.max())}
wi=weight.reshape(D,sr).mean(axis=1);hi=wi>.65;lo=wi<.20;hz=np.fft.rfftfreq(sr,1/sr)
def timing(z):
    blocks=z.reshape(D,sr);pw=abs(np.fft.rfft(blocks,axis=1))**2;ratio=10*np.log10(pw[:,(hz>=250)&(hz<350)].sum(axis=1)/pw[:,(hz>=700)&(hz<900)].sum(axis=1));wins=np.sqrt(np.mean(blocks*blocks,axis=1))
    return {'high_A_weight_1s_mean_low_high_bandratio_db':float(ratio[hi].mean()),'low_A_weight_1s_mean_low_high_bandratio_db':float(ratio[lo].mean()),'bandratio_reversal_db':float(ratio[lo].mean()-ratio[hi].mean()),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10))}
a=spectrum(x);b=spectrum(wrong);am=timing(x);bm=timing(wrong);bad=x.copy();bad[n//2:n//2+960]=0
receipt={'source':'original deterministic fictional localized passage air seed426017, same base source filtered into two broad alternate spectral contour shapes under gentle blend; no recording, meteorological/physical passage or equipment model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'actual_spectrum':a,'wrong_fixed_spectrum':b,'high_A_weight_window_ids':np.flatnonzero(hi).tolist(),'low_A_weight_window_ids':np.flatnonzero(lo).tolist(),'actual_contour_motion':am,'wrong_fixed_contour':bm,'wrong_fixed_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_fixed_residual_db':db(rms(x-wrong)/rms(x)),'artistic_weight_range':[float(weight.min()),float(weight.max())],'seam_LSB':abs(int(q[0])-int(q[-1])),'adjacent_p99_LSB':float(np.percentile(abs(np.diff(q.astype(int))),99)),'actual_20ms_RMS':rms(x[n//2:n//2+960]),'wrong_gap_RMS':rms(bad[n//2:n//2+960])}
print(json.dumps(receipt),flush=True)
assert -35<receipt['rms_dbfs']<-33 and receipt['peak_dbfs']<=-18 and receipt['clip_count']==0 and 250<a['median_Hz']<340 and a['150_1000_pct']>78 and a['below80_pct']<1 and a['above1500_pct']<1 and a['largest_bin_pct']<.5
assert int(hi.sum())==8 and int(lo.sum())==9 and 12<am['bandratio_reversal_db']<18 and am['high_A_weight_1s_mean_low_high_bandratio_db']<0 and am['low_A_weight_1s_mean_low_high_bandratio_db']>10 and am['1s_dynamic_db']<1 and abs(bm['bandratio_reversal_db'])<.7 and bm['1s_dynamic_db']<1
assert -19<receipt['wrong_fixed_residual_db']<-12 and receipt['seam_LSB']<=receipt['adjacent_p99_LSB'] and receipt['actual_20ms_RMS']>.001 and receipt['wrong_gap_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
ax[0].plot(t[::25],x[::25],lw=.42,color='#70cfdb');ax[0].set(title='Actual original passage air, quiet continuous loop',ylabel='Decoded FS')
for k in np.flatnonzero(hi):ax[0].axvspan(k,k+1,color='cyan',alpha=.10)
for k in np.flatnonzero(lo):ax[0].axvspan(k,k+1,color='#e6b677',alpha=.08)
ax[1].plot(f[f<1500],filterA[f<1500],lw=1.0,color='#70cfdb',label='Authored contour A');ax[1].plot(f[f<1500],filterB[f<1500],lw=1.0,color='#e6b677',label='Authored contour B');ax[1].set(title='Source spectral art contours, not real acoustic measurement',xlabel='Hz',ylabel='Relative magnitude');ax[1].legend()
ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:],x[:960]],lw=.75,color='#70cfdb');ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded loop seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
