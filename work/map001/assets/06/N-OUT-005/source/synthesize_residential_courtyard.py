"""Original fictional quiet residential courtyard diffuse sound; gentle foliage-air-like swells, no recording, identified people/animals/vehicles or physical model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=32;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(761293)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
def P(c,s):return np.exp(-.5*(((t-c+D/2)%D-D/2)/s)**2)
# Original soft urban background and distinct higher-air field, with broad quiet changes rather than discrete events.
common=.18*B(85,340,-.35)+.44*B(180,780,-.35)+.10*B(500,1400,-.5);L=B(210,1300,-.35);R=B(210,1300,-.35);bed=np.column_stack([common+.17*L,common+.17*R]);leaf=.22*B(950,3800,-.25);leafL=B(700,3300,-.35);leafR=B(700,3300,-.35);fol=np.column_stack([leaf+.24*leafL,leaf+.24*leafR]);env=.12+.75*P(6.1,2.2)+.65*P(17.3,2.8)+.46*P(27.5,1.9)
y=bed+fol*env[:,None];rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15));gain=10**(-32/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_ResidentialCourtyard_005.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(2,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768;mid=x.mean(axis=1)
# Same-gain, same stereo fields/noise; wrong flattened high-air envelope, no changes to underlying layer.
wrongq=np.rint((bed+fol*env.mean())*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768

def spectrum(pw):
    pw=pw/pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'150_800_pct':float(100*pw[(f>=150)&(f<800)].sum()),'above1000_pct':float(100*pw[f>1000].sum()),'above1500_pct':float(100*pw[f>1500].sum()),'largest_bin_pct':float(100*pw.max())}
mono_metrics=spectrum(abs(np.fft.rfft(mid))**2);sum_metrics=spectrum(np.sum(abs(np.fft.rfft(x,axis=0))**2,axis=1));wins=np.sqrt(np.mean(x.reshape(D,sr,2)**2,axis=(1,2)));bad=x.copy();bad[n//2:n//2+960]=0
em=env.reshape(D,sr).mean(axis=1);hi=em>=np.percentile(em,75);lo=em<=np.percentile(em,25);hz=np.fft.rfftfreq(sr,1/sr)
def high_fractions(z):
    blocks=z.mean(axis=1).reshape(D,sr);pw=abs(np.fft.rfft(blocks,axis=1))**2;fractions=np.sum(pw[:,hz>=1000],axis=1)/np.sum(pw,axis=1);return {'high_1s_windows_fraction_mean':float(fractions[hi].mean()),'low_1s_windows_fraction_mean':float(fractions[lo].mean()),'contrast_db':float(10*np.log10(fractions[hi].mean()/fractions[lo].mean()))}
same=np.column_stack([x[:,0],x[:,0]]);anti=np.column_stack([x[:,0],-x[:,0]])
receipt={'source':'original deterministic fictional quiet residential courtyard, seed761293, warm independent stereo urban bed and higher-air foliage-like swells; no recordings or physical/location model','duration_s':D,'rate':sr,'bits':16,'channels':2,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'channel_rms_dbfs':[db(rms(x[:,i])) for i in range(2)],'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'spectral_mono_mid':mono_metrics,'spectral_stereo_sum':sum_metrics,'stereo_correlation':float(np.corrcoef(x.T)[0,1]),'mono_fold_loss_db':db(rms(mid)/rms(x)),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'high_air_1s_window_ids':np.flatnonzero(hi).tolist(),'low_air_1s_window_ids':np.flatnonzero(lo).tolist(),'actual_air_highband':high_fractions(x),'wrong_flat_air_highband':high_fractions(wrong),'wrong_flat_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_flat_residual_db':db(rms(x-wrong)/rms(x)),'seam_LSB':abs(q[0].astype(int)-q[-1].astype(int)).tolist(),'adjacent_p99_LSB':np.percentile(abs(np.diff(q.astype(int),axis=0)),99,axis=0).tolist(),'actual_20ms_RMS':[rms(x[n//2:n//2+960,i]) for i in range(2)],'wrong_gap_RMS':rms(bad[n//2:n//2+960]),'wrong_duplicated_mono_correlation':float(np.corrcoef(same.T)[0,1]),'wrong_inverted_mono_fold_RMS':rms(anti.mean(axis=1))}
print(json.dumps(receipt),flush=True)
assert -33<receipt['rms_dbfs']<-31 and receipt['peak_dbfs']<=-14 and receipt['clip_count']==0
assert all(280<m['median_Hz']<390 and m['150_800_pct']>=70 and m['below80_pct']<3 and 4<m['above1000_pct']<14 and 2<m['above1500_pct']<8 for m in [mono_metrics,sum_metrics])
assert .80<receipt['stereo_correlation']<.90 and receipt['mono_fold_loss_db']>-.65 and .5<receipt['1s_dynamic_db']<1.6
assert 6<receipt['actual_air_highband']['contrast_db']<10 and abs(receipt['wrong_flat_air_highband']['contrast_db'])<1.5 and -23<receipt['wrong_flat_residual_db']<-14
assert np.all(np.array(receipt['seam_LSB'])<=np.array(receipt['adjacent_p99_LSB'])) and min(receipt['actual_20ms_RMS'])>.001 and receipt['wrong_gap_RMS']==0 and receipt['wrong_duplicated_mono_correlation']>.99 and receipt['wrong_inverted_mono_fold_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
for i in range(2):
    ax[i].plot(t[::50],x[::50,i],lw=.42,color=['#70cfdb','#e6b677'][i]);ax[i].set(title=['Actual original courtyard L','Actual original courtyard R'][i],ylabel='Decoded FS')
    for k in np.flatnonzero(hi):ax[i].axvspan(k,k+1,color='cyan',alpha=.10)
for i in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:,i],x[:960,i]],lw=.75,color=['#70cfdb','#e6b677'][i])
ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded stereo loop seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
