"""Original quiet fictional tiled passage diffuse stereo texture. Short offset is an artistic blend, not a room/acoustics or equipment model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=30;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(807153)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
center=.24*B(105,245,-.25)+.36*B(170,440,-.3)
shared=B(390,980,-.25);L=B(270,740,-.3);R=B(270,740,-.3);sheen=B(610,1650,.02)
env=1+.08*np.sin(2*np.pi*3*t/D+.5)+.04*np.sin(2*np.pi*7*t/D)
# Center-weighted muted mid-low bed; subtly differentiated upper "sheen" with a circular short right offset.
bed=np.column_stack([center+.12*shared+.09*L,center+.12*shared+.09*R])
sheen_field=np.column_stack([sheen,np.roll(sheen,111)])*.17*env[:,None]
y=bed+sheen_field;rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-34/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_TiledPassage_004.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(2,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768;mid=x.mean(axis=1)
# Wrong: same gain, source fields and slight modulation, remove only the deliberate upper-layer offset.
wrongq=np.rint((bed+np.column_stack([sheen,sheen])*.17*env[:,None])*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(pw):
    pw=pw/pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'150_600_pct':float(100*pw[(f>=150)&(f<600)].sum()),'above1000_pct':float(100*pw[f>1000].sum()),'largest_bin_pct':float(100*pw.max())}
def band_lag(z):
    X=np.fft.rfft(z,axis=0);results={}
    for name,lo,hi in [('low_90_330',90,330),('upper_650_1450',650,1450)]:
        b=np.fft.irfft(X*((f>=lo)&(f<hi))[:,None],n,axis=0)
        results[name]={'zero_lag_correlation':float(np.corrcoef(b.T)[0,1]),'right_advanced_111_correlation':float(np.corrcoef(b[:,0],np.roll(b[:,1],-111))[0,1]),'right_delayed_111_correlation':float(np.corrcoef(b[:,0],np.roll(b[:,1],111))[0,1])}
    return results
mono_metrics=spectrum(abs(np.fft.rfft(mid))**2);sum_metrics=spectrum(np.sum(abs(np.fft.rfft(x,axis=0))**2,axis=1))
actual_lag=band_lag(x);wrong_lag=band_lag(wrong)
wins=np.sqrt(np.mean(x.reshape(D,sr,2)**2,axis=(1,2)));bad=x.copy();bad[n//2:n//2+960]=0;same=np.column_stack([x[:,0],x[:,0]]);anti=np.column_stack([x[:,0],-x[:,0]])
receipt={'source':'original deterministic fictional tiled passage, seed807153, centered muted low-mid and subtly offset diffuse upper field; no recordings, voices, actual room/equipment model','duration_s':D,'rate':sr,'bits':16,'channels':2,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'channel_rms_dbfs':[db(rms(x[:,i])) for i in range(2)],'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'spectral_mono_mid':mono_metrics,'spectral_stereo_sum':sum_metrics,'stereo_correlation':float(np.corrcoef(x.T)[0,1]),'mono_fold_loss_db':db(rms(mid)/rms(x)),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'artistic_right_offset_samples':111,'actual_band_lag':actual_lag,'wrong_zero_offset_band_lag':wrong_lag,'wrong_zero_offset_correlation':float(np.corrcoef(wrong.T)[0,1]),'wrong_zero_offset_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_zero_offset_residual_db':db(rms(x-wrong)/rms(x)),'seam_LSB':abs(q[0].astype(int)-q[-1].astype(int)).tolist(),'adjacent_p99_LSB':np.percentile(abs(np.diff(q.astype(int),axis=0)),99,axis=0).tolist(),'actual_20ms_RMS':[rms(x[n//2:n//2+960,i]) for i in range(2)],'wrong_gap_RMS':rms(bad[n//2:n//2+960]),'wrong_duplicated_mono_correlation':float(np.corrcoef(same.T)[0,1]),'wrong_inverted_mono_fold_RMS':rms(anti.mean(axis=1))}
print(json.dumps(receipt),flush=True)
assert -35<receipt['rms_dbfs']<-33 and receipt['peak_dbfs']<=-17 and receipt['clip_count']==0
assert all(210<m['median_Hz']<295 and m['150_600_pct']>=65 and m['below80_pct']<2 and 1<m['above1000_pct']<10 for m in [mono_metrics,sum_metrics])
assert .78<receipt['stereo_correlation']<.90 and receipt['mono_fold_loss_db']>-.60 and .2<receipt['1s_dynamic_db']<1.0
a=actual_lag['upper_650_1450'];b=wrong_lag['upper_650_1450']
assert actual_lag['low_90_330']['zero_lag_correlation']>.96 and a['zero_lag_correlation']<.40 and a['right_advanced_111_correlation']>.70 and a['right_delayed_111_correlation']<.15
assert b['zero_lag_correlation']>.94 and abs(b['right_advanced_111_correlation'])<.20 and receipt['wrong_zero_offset_correlation']>.95 and -20<receipt['wrong_zero_offset_residual_db']<-8
assert np.all(np.array(receipt['seam_LSB'])<=np.array(receipt['adjacent_p99_LSB'])) and min(receipt['actual_20ms_RMS'])>.001 and receipt['wrong_gap_RMS']==0 and receipt['wrong_duplicated_mono_correlation']>.99 and receipt['wrong_inverted_mono_fold_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
for i in range(2):
    ax[i].plot(t[::50],x[::50,i],lw=.42,color=['#70cfdb','#e6b677'][i]);ax[i].set(title=['Actual original tiled passage L','Actual original tiled passage R'][i],ylabel='Decoded FS')
for i in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:,i],x[:960,i]],lw=.75,color=['#70cfdb','#e6b677'][i])
ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded stereo loop seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
