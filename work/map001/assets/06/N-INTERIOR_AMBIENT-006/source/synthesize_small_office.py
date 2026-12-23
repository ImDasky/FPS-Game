"""Original fictional quiet small office diffuse stereo ambience. Two complementary softly balanced fields; no identifiable voice, recording, real device or acoustic room model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=32;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(912463)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
l0=B(220,610,-.4);ll=B(210,760,-.35);lr=B(210,760,-.35)
h0=B(630,1460,-.38);hl=B(520,1750,-.4);hr=B(520,1750,-.4)
lower=np.stack((.85*l0+.38*ll,.85*l0+.38*lr),axis=-1);upper=np.stack((.95*h0+.29*hl,.95*h0+.29*hr),axis=-1)
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
lower/=rms(lower);upper/=rms(upper)
# Complementary energy-weighted spectral blend, near steady total level; no identifiable event or machinery.
w=.37+.19*np.sin(2*np.pi*t/D+.4)+.085*np.sin(6*np.pi*t/D-1.1)
y=lower*np.sqrt(w[:,None])+upper*np.sqrt(1-w[:,None]);gain=10**(-34/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_SmallOfficeBed_006.wav'
with wave.open(str(out),'wb') as dst:
    dst.setnchannels(2);dst.setsampwidth(2);dst.setframerate(sr);dst.writeframes(q.tobytes())
with wave.open(str(out),'rb') as src:
    assert src.getparams()[:4]==(2,2,sr,n);raw=src.readframes(n)
x=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768;mid=x.mean(axis=1)
# Wrong keeps both normalized fields and exact gain, replacing only complementary crossfade movement with fixed mean weighting.
wrongq=np.rint((lower*np.sqrt(w.mean())+upper*np.sqrt(1-w.mean()))*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(pw):
    pw=pw/pw.sum()
    return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'200_550_pct':float(100*pw[(f>=200)&(f<550)].sum()),'650_1550_pct':float(100*pw[(f>=650)&(f<1550)].sum()),'above1800_pct':float(100*pw[f>1800].sum()),'largest_bin_pct':float(100*pw.max())}
mono_metrics=spectrum(abs(np.fft.rfft(mid))**2);sum_metrics=spectrum(np.sum(abs(np.fft.rfft(x,axis=0))**2,axis=1))
weightwin=w.reshape(D,sr).mean(axis=1);hi=weightwin>=np.percentile(weightwin,75);lo=weightwin<=np.percentile(weightwin,25);hz=np.fft.rfftfreq(sr,1/sr)
def measure(z):
    blocks=z.mean(axis=1).reshape(D,sr);pw=abs(np.fft.rfft(blocks,axis=1))**2;ratio=10*np.log10(pw[:,(hz>=200)&(hz<550)].sum(axis=1)/pw[:,(hz>=650)&(hz<1550)].sum(axis=1));wins=np.sqrt(np.mean(z.reshape(D,sr,2)**2,axis=(1,2)))
    return {'lower_weight_high_1s_mean_bandratio_db':float(ratio[hi].mean()),'lower_weight_low_1s_mean_bandratio_db':float(ratio[lo].mean()),'bandratio_contrast_db':float(ratio[hi].mean()-ratio[lo].mean()),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'high_low_total_rms_contrast_db':db(wins[hi].mean()/wins[lo].mean())}
a=measure(x);b=measure(wrong);bad=x.copy();bad[n//2:n//2+960]=0;same=np.column_stack([x[:,0],x[:,0]]);anti=np.column_stack([x[:,0],-x[:,0]])
receipt={'source':'original deterministic fictional quiet small office seed912463, two diffuse nonidentifying normalized spectral fields under complementary square-root blend, no recording/voice/device or acoustic room model','duration_s':D,'rate':sr,'bits':16,'channels':2,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'channel_rms_dbfs':[db(rms(x[:,i])) for i in range(2)],'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'spectral_mono_mid':mono_metrics,'spectral_stereo_sum':sum_metrics,'stereo_correlation':float(np.corrcoef(x.T)[0,1]),'mono_fold_loss_db':db(rms(mid)/rms(x)),'artistic_lower_weight_range':[float(w.min()),float(w.max())],'lower_weight_high_window_ids':np.flatnonzero(hi).tolist(),'lower_weight_low_window_ids':np.flatnonzero(lo).tolist(),'actual_complementary_blend':a,'wrong_fixed_blend':b,'wrong_fixed_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_fixed_residual_db':db(rms(x-wrong)/rms(x)),'seam_LSB':abs(q[0].astype(int)-q[-1].astype(int)).tolist(),'adjacent_p99_LSB':np.percentile(abs(np.diff(q.astype(int),axis=0)),99,axis=0).tolist(),'actual_20ms_RMS':[rms(x[n//2:n//2+960,i]) for i in range(2)],'wrong_gap_RMS':rms(bad[n//2:n//2+960]),'wrong_duplicated_mono_correlation':float(np.corrcoef(same.T)[0,1]),'wrong_inverted_mono_fold_RMS':rms(anti.mean(axis=1))}
print(json.dumps(receipt),flush=True)
assert -35<receipt['rms_dbfs']<-33 and receipt['peak_dbfs']<=-18 and receipt['clip_count']==0
assert all(640<m['median_Hz']<780 and 30<m['200_550_pct']<40 and 49<m['650_1550_pct']<60 and m['below80_pct']<1 and m['above1800_pct']<2 for m in [mono_metrics,sum_metrics])
assert .83<receipt['stereo_correlation']<.93 and receipt['mono_fold_loss_db']>-.5
assert 5.5<a['bandratio_contrast_db']<8.5 and a['1s_dynamic_db']<.6 and abs(a['high_low_total_rms_contrast_db'])<.25 and abs(b['bandratio_contrast_db'])<.7 and b['1s_dynamic_db']<.7 and -20<receipt['wrong_fixed_residual_db']<-12
assert np.all(np.array(receipt['seam_LSB'])<=np.array(receipt['adjacent_p99_LSB'])) and min(receipt['actual_20ms_RMS'])>.001 and receipt['wrong_gap_RMS']==0 and receipt['wrong_duplicated_mono_correlation']>.99 and receipt['wrong_inverted_mono_fold_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
for j in range(2):
    ax[j].plot(t[::50],x[::50,j],lw=.42,color=['#70cfdb','#e6b677'][j]);ax[j].set(title=['Actual original small office L','Actual original small office R'][j],ylabel='Decoded FS')
    for k in np.flatnonzero(hi):ax[j].axvspan(k,k+1,color='cyan',alpha=.10)
for j in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:,j],x[:960,j]],lw=.75,color=['#70cfdb','#e6b677'][j])
ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded stereo loop seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
