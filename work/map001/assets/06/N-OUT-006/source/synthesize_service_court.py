"""Original fictional quiet paved service-court diffuse stereo ambience. Sparse distant low-mid swells under quiet diffuse air; no live source or location/acoustics model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=34;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(391027)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
def P(c,s):return np.exp(-.5*(((t-c+D/2)%D-D/2)/s)**2)
c=B(620,1180,-.45);l=B(500,1500,-.35);r=B(500,1500,-.35)
low=B(135,310,-.35);lowL=B(125,340,-.3);lowR=B(125,340,-.3)
# Continuous thin air, two occasional diffuse low-mid swells and intentionally sparse midband, no identifiable events.
airy=np.column_stack([.24*c+.10*l,.24*c+.10*r]);distant=np.column_stack([.34*low+.065*lowL,.34*low+.065*lowR])
env=.19+.84*P(8.1,1.85)+.76*P(23.6,2.10)
y=airy+distant*env[:,None];rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-33/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_PavedServiceCourt_006.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(2,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768;mid=x.mean(axis=1)
# Wrong uses exact same sources and gain, replaces only sparse distant low swell envelope with its average.
wrongq=np.rint((airy+distant*env.mean())*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(pw):
    pw=pw/pw.sum()
    return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'120_330_pct':float(100*pw[(f>=120)&(f<330)].sum()),'550_1500_pct':float(100*pw[(f>=550)&(f<1500)].sum()),'valley_370_510_pct':float(100*pw[(f>=370)&(f<510)].sum()),'largest_bin_pct':float(100*pw.max())}
mono_metrics=spectrum(abs(np.fft.rfft(mid))**2);sum_metrics=spectrum(np.sum(abs(np.fft.rfft(x,axis=0))**2,axis=1))
envwin=env.reshape(D,sr).mean(axis=1);high=envwin>=.65;low=envwin<.25;hz=np.fft.rfftfreq(sr,1/sr)
def temporal(z):
    blocks=z.mean(axis=1).reshape(D,sr);pw=abs(np.fft.rfft(blocks,axis=1))**2
    lo=pw[:,(hz>=120)&(hz<330)].sum(axis=1);hi=pw[:,(hz>=550)&(hz<1500)].sum(axis=1);ratio=10*np.log10(lo/hi)
    wins=np.sqrt(np.mean(z.reshape(D,sr,2)**2,axis=(1,2)))
    return {'high_lowband_1s_mean_db':float(ratio[high].mean()),'quiet_lowband_1s_mean_db':float(ratio[low].mean()),'contrast_db':float(ratio[high].mean()-ratio[low].mean()),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10))}
a=temporal(x);b=temporal(wrong);bad=x.copy();bad[n//2:n//2+960]=0;same=np.column_stack([x[:,0],x[:,0]]);anti=np.column_stack([x[:,0],-x[:,0]])
receipt={'source':'original deterministic fictional quiet exterior paved service court, seed391027, sparse diffuse low-mid swells and subdued stable airy bed; no identifiable live sources/device/weather or real location/acoustics model','duration_s':D,'rate':sr,'bits':16,'channels':2,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'channel_rms_dbfs':[db(rms(x[:,i])) for i in range(2)],'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'spectral_mono_mid':mono_metrics,'spectral_stereo_sum':sum_metrics,'stereo_correlation':float(np.corrcoef(x.T)[0,1]),'mono_fold_loss_db':db(rms(mid)/rms(x)),'high_lowband_1s_window_ids':np.flatnonzero(high).tolist(),'quiet_lowband_1s_window_ids':np.flatnonzero(low).tolist(),'actual_lowband_temporal':a,'wrong_flat_lowband_temporal':b,'wrong_flat_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_flat_residual_db':db(rms(x-wrong)/rms(x)),'seam_LSB':abs(q[0].astype(int)-q[-1].astype(int)).tolist(),'adjacent_p99_LSB':np.percentile(abs(np.diff(q.astype(int),axis=0)),99,axis=0).tolist(),'actual_20ms_RMS':[rms(x[n//2:n//2+960,i]) for i in range(2)],'wrong_gap_RMS':rms(bad[n//2:n//2+960]),'wrong_duplicated_mono_correlation':float(np.corrcoef(same.T)[0,1]),'wrong_inverted_mono_fold_RMS':rms(anti.mean(axis=1))}
print(json.dumps(receipt),flush=True)
assert -34<receipt['rms_dbfs']<-32 and receipt['peak_dbfs']<=-16 and receipt['clip_count']==0
assert all(610<m['median_Hz']<760 and 23<m['120_330_pct']<35 and 57<m['550_1500_pct']<71 and m['valley_370_510_pct']<5 and m['below80_pct']<1 for m in [mono_metrics,sum_metrics])
assert .83<receipt['stereo_correlation']<.93 and receipt['mono_fold_loss_db']>-.55 and 2.7<a['1s_dynamic_db']<4.5
assert int(high.sum())==9 and int(low.sum())==17 and 9<a['contrast_db']<15 and abs(b['contrast_db'])<1 and b['1s_dynamic_db']<.7 and -14<receipt['wrong_flat_residual_db']<-7
assert np.all(np.array(receipt['seam_LSB'])<=np.array(receipt['adjacent_p99_LSB'])) and min(receipt['actual_20ms_RMS'])>.001 and receipt['wrong_gap_RMS']==0 and receipt['wrong_duplicated_mono_correlation']>.99 and receipt['wrong_inverted_mono_fold_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
for i in range(2):
    ax[i].plot(t[::50],x[::50,i],lw=.42,color=['#70cfdb','#e6b677'][i]);ax[i].set(title=['Actual original service court L','Actual original service court R'][i],ylabel='Decoded FS')
    for k in np.flatnonzero(high):ax[i].axvspan(k,k+1,color='cyan',alpha=.10)
for i in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:,i],x[:960,i]],lw=.75,color=['#70cfdb','#e6b677'][i])
ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded stereo loop seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
