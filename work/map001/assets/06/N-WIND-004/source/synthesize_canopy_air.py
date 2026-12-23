"""Original fictional decorative urban-canopy air stereo audio. Artistic diffuse flutter and broad alternating swells, no real weather, species or physical foliage model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=28;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(183247)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
def P(c,s):return np.exp(-.5*(((t-c+D/2)%D-D/2)/s)**2)
low=.10*B(110,750,-.4)+.11*B(280,1150,-.5)
c=B(1000,3300,-.15);l=B(900,3600,-.1);r=B(900,3600,-.1);common=.19*B(760,2850,-.25)
e=.42+.72*P(4.4,1.28)+.60*P(10.6,1.58)+.85*P(18.1,1.16)+.45*P(24.5,1.23)
pan=.30*P(4.5,.95)-.32*P(10.7,1.1)+.31*P(18.2,.95)-.27*P(24.6,.95)
# Continuous stochastic fine amplitude texture under gradual broad opposite-side swells; no impact grains.
flutter=1+.11*B(2.2,12.,0.)
bed=np.column_stack([low+common,low+common]);fL=.26*c+.16*l;fR=.26*c+.16*r
y=bed+np.column_stack([fL*e*flutter*(1+pan),fR*e*flutter*(1-pan)])
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-32/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_CanopyAir_004.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(2,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768;mid=x.mean(axis=1)
# Wrong preserves all source fields, broad + fine gust envelope, gain, and stereo independence; removes only alternate-side swell bias.
wrongq=np.rint((bed+np.column_stack([fL*e*flutter,fR*e*flutter]))*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(pw):
    pw=pw/pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'700_3600_pct':float(100*pw[(f>=700)&(f<3600)].sum()),'above1000_pct':float(100*pw[f>=1000].sum()),'largest_bin_pct':float(100*pw.max())}
mono_metrics=spectrum(abs(np.fft.rfft(mid))**2);sum_metrics=spectrum(np.sum(abs(np.fft.rfft(x,axis=0))**2,axis=1))
wins=np.sqrt(np.mean(x.reshape(D,sr,2)**2,axis=(1,2)));win10ms=np.sqrt(np.mean(x.reshape(-1,480,2)**2,axis=(1,2)))
pwin=pan.reshape(D,sr).mean(axis=1);left=pwin>.20;right=pwin<-.20;f1=np.fft.rfftfreq(sr,1/sr)
def bias(z):
    blocks=z.reshape(D,sr,2);pw=np.sum(abs(np.fft.rfft(blocks,axis=1))[:,(f1>=1200)&(f1<3600)]**2,axis=1);ratio=10*np.log10(pw[:,0]/pw[:,1])
    return {'left_bias_windows_db':ratio[left].tolist(),'right_bias_windows_db':ratio[right].tolist(),'left_mean_db':float(ratio[left].mean()),'right_mean_db':float(ratio[right].mean()),'mean_contrast_db':float(ratio[left].mean()-ratio[right].mean())}
a=bias(x);b=bias(wrong);bad=x.copy();bad[n//2:n//2+960]=0;same=np.column_stack([x[:,0],x[:,0]]);anti=np.column_stack([x[:,0],-x[:,0]])
receipt={'source':'original deterministic fictional quiet urban canopy air, seed183247, continuous clustered broad and fine flutter-like fields with restrained alternate-side emphasis; no recordings, weather prediction, species or physical foliage model','duration_s':D,'rate':sr,'bits':16,'channels':2,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'channel_rms_dbfs':[db(rms(x[:,i])) for i in range(2)],'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'spectral_mono_mid':mono_metrics,'spectral_stereo_sum':sum_metrics,'stereo_correlation':float(np.corrcoef(x.T)[0,1]),'mono_fold_loss_db':db(rms(mid)/rms(x)),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'min_10ms_rms':float(win10ms.min()),'zero_10ms_windows':int((win10ms==0).sum()),'left_1s_window_ids':np.flatnonzero(left).tolist(),'right_1s_window_ids':np.flatnonzero(right).tolist(),'actual_upper_band_stereo_bias':a,'wrong_centered_upper_band_stereo_bias':b,'wrong_centered_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_centered_residual_db':db(rms(x-wrong)/rms(x)),'artistic_fine_flutter_envelope_range':[float(flutter.min()),float(flutter.max())],'seam_LSB':abs(q[0].astype(int)-q[-1].astype(int)).tolist(),'adjacent_p99_LSB':np.percentile(abs(np.diff(q.astype(int),axis=0)),99,axis=0).tolist(),'actual_20ms_RMS':[rms(x[n//2:n//2+960,i]) for i in range(2)],'wrong_gap_RMS':rms(bad[n//2:n//2+960]),'wrong_duplicated_mono_correlation':float(np.corrcoef(same.T)[0,1]),'wrong_inverted_mono_fold_RMS':rms(anti.mean(axis=1))}
print(json.dumps(receipt),flush=True)
assert -33<receipt['rms_dbfs']<-31 and receipt['peak_dbfs']<=-14 and receipt['clip_count']==0
assert all(1230<m['median_Hz']<1580 and m['700_3600_pct']>=74 and m['below80_pct']<2 and 60<m['above1000_pct']<80 for m in [mono_metrics,sum_metrics])
assert .78<receipt['stereo_correlation']<.90 and receipt['mono_fold_loss_db']>-.60 and 2.6<receipt['1s_dynamic_db']<4.5 and receipt['min_10ms_rms']>.003 and receipt['zero_10ms_windows']==0
assert len(a['left_bias_windows_db'])==3 and len(a['right_bias_windows_db'])==3 and min(a['left_bias_windows_db'])>2 and max(a['right_bias_windows_db'])<-2 and 6<a['mean_contrast_db']<10 and abs(b['mean_contrast_db'])<.6 and abs(b['left_mean_db'])<.4 and abs(b['right_mean_db'])<.4 and -21<receipt['wrong_centered_residual_db']<-14
assert np.all(np.array(receipt['seam_LSB'])<=np.array(receipt['adjacent_p99_LSB'])) and min(receipt['actual_20ms_RMS'])>.001 and receipt['wrong_gap_RMS']==0 and receipt['wrong_duplicated_mono_correlation']>.99 and receipt['wrong_inverted_mono_fold_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
for i in range(2):
    ax[i].plot(t[::50],x[::50,i],lw=.42,color=['#70cfdb','#e6b677'][i]);ax[i].set(title=['Actual original canopy air L','Actual original canopy air R'][i],ylabel='Decoded FS')
    for k in np.flatnonzero(left):ax[i].axvspan(k,k+1,color='#70cfdb',alpha=.10)
    for k in np.flatnonzero(right):ax[i].axvspan(k,k+1,color='#e6b677',alpha=.10)
for i in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:,i],x[:960,i]],lw=.75,color=['#70cfdb','#e6b677'][i])
ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded stereo loop seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
