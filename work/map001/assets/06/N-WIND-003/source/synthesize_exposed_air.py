"""Original fictional exposed rooftop-like diffuse air ambience; no real recordings or weather model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=32;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(920147)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
def pulse(c,s):
    d=(t-c+D/2)%D-D/2;return np.exp(-.5*(d/s)**2)
# Shared open-air midrange plus broader independently drawn diffuse channels, not a local gust recording.
base=.14*B(110,520,-.35)+.49*B(400,1700,-.35)+.30*B(850,3400,-.4)
e=.58+.29*pulse(7,3.8)+.42*pulse(22,4.5)
L=B(350,2400,-.22);R=B(350,2400,-.22)
y=np.column_stack([base*e+.27*L*(.55+.27*pulse(12,3.5)),base*e+.27*R*(.55+.27*pulse(28,4.1))])
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15));y*=10**(-30/20)/rms(y);q=np.rint(y*32767).astype('<i2');out=p/'production/audio/SFX_URB_ExposedRoofAir_003.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(2,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768;mid=x.mean(axis=1)
def metrics(pw):
    pw=pw/pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'400_1800_pct':float(100*pw[(f>=400)&(f<1800)].sum()),'above1500_pct':float(100*pw[f>1500].sum()),'largest_bin_pct':float(100*pw.max())}
mono_metrics=metrics(abs(np.fft.rfft(mid))**2);sum_metrics=metrics(np.sum(abs(np.fft.rfft(x,axis=0))**2,axis=1));wins=np.sqrt(np.mean(x.reshape(D,sr,2)**2,axis=(1,2)));bad=x.copy();bad[n//2:n//2+960]=0
same=np.column_stack([x[:,0],x[:,0]]);anti=np.column_stack([x[:,0],-x[:,0]])
receipt={'source':'original deterministic fictional exposed roof diffuse stereo air, independent channel draws seed920147; no recordings or meteorological model','duration_s':D,'rate':sr,'bits':16,'channels':2,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'channel_rms_dbfs':[db(rms(x[:,i])) for i in range(2)],'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'spectral_mono_mid':mono_metrics,'spectral_stereo_sum':sum_metrics,'stereo_correlation':float(np.corrcoef(x.T)[0,1]),'mono_fold_loss_db':db(rms(mid)/rms(x)),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'seam_LSB':abs(q[0].astype(int)-q[-1].astype(int)).tolist(),'adjacent_p99_LSB':np.percentile(abs(np.diff(q.astype(int),axis=0)),99,axis=0).tolist(),'actual_20ms_RMS':[rms(x[n//2:n//2+960,i]) for i in range(2)],'wrong_gap_RMS':rms(bad[n//2:n//2+960]),'wrong_duplicated_mono_correlation':float(np.corrcoef(same.T)[0,1]),'wrong_inverted_mono_fold_RMS':rms(anti.mean(axis=1))}
print(json.dumps(receipt),flush=True)
assert -31<receipt['rms_dbfs']<-29 and receipt['peak_dbfs']<=-12 and receipt['clip_count']==0
assert all(750<m['median_Hz']<1050 and m['400_1800_pct']>=70 and m['below80_pct']<3 and 10<m['above1500_pct']<24 for m in [mono_metrics,sum_metrics])
assert .80<receipt['stereo_correlation']<.93 and receipt['mono_fold_loss_db']>-.6 and 1.6<receipt['1s_dynamic_db']<4.5
assert np.all(np.array(receipt['seam_LSB'])<=np.array(receipt['adjacent_p99_LSB'])) and min(receipt['actual_20ms_RMS'])>.001 and receipt['wrong_gap_RMS']==0 and receipt['wrong_duplicated_mono_correlation']>.99 and receipt['wrong_inverted_mono_fold_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
for i in range(2):ax[i].plot(t[::55],x[::55,i],lw=.4,color=['#70cfdb','#e6b677'][i]);ax[i].set(title=['Actual original exposed-air L','Actual original exposed-air R'][i],ylabel='Decoded FS')
for i in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:,i],x[:960,i]],lw=.75,color=['#70cfdb','#e6b677'][i])
ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded stereo seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
