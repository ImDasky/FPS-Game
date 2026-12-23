"""Original fictional covered service-alley ambience after rain: restrained air plus eight distant drip-like accents. No recording, location or hydraulic/weather simulation."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=30;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(472981)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
a=2*np.pi*t/D;base=.16*B(110,470,-.4)+.48*B(230,1000,-.35)+.20*B(700,2200,-.5)
L=B(250,1500,-.4);R=B(250,1500,-.4);en=.93+.06*np.sin(a+.4)+.04*np.sin(2*a-1.2)
bed=np.column_stack([base*en+.17*L,base*en+.17*R]);drip=B(700,2900,-.15);x=bed.copy();mask=np.zeros(n,bool);events=[]
# Original sparse fictional overhang-drip-like sonic details, not a measured water/room model.
for center in [2.4,6.7,10.3,13.4,17.8,22.7,26.2,29.1]:
    c=center+rng.uniform(-.25,.25);length=rng.uniform(.070,.140);amp=rng.uniform(3.2,5.2);freq=rng.uniform(950,1550);ph=rng.uniform(0,2*np.pi);pan=rng.uniform(-.15,.15)
    nn=int(length*sr);j=np.arange(nn);dt=j/sr;u=j/(nn-1);i=(int(c*sr)+j)%n
    env=(1-np.exp(-dt/.0035))*np.exp(-dt/(length*.22))*np.sin(np.pi*u)**.45;env[0]=env[-1]=0;term=np.sin(2*np.pi*(freq*dt-.16*freq/length*dt*dt)+ph);v=amp*env*(.55*drip[i]+.65*term)
    x[i,0]+=v*(1-pan);x[i,1]+=v*(1+pan);mask[i]=True;events.append({'start_frame':int(i[0]),'length_frames':int(nn),'nominal_center_s':float(c)})
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15));gain=10**(-31/20)/rms(x);q=np.rint(x*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_CoveredAlleyAfterRain_003.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(2,2,sr,n);raw=w.readframes(n)
y=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768;mid=y.mean(axis=1);negq=np.rint(bed*gain*32767).astype('<i2');neg=negq.astype(float)/32768

def spectrum(pw):
    pw=pw/pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'250_1800_pct':float(100*pw[(f>=250)&(f<1800)].sum()),'above1500_pct':float(100*pw[f>1500].sum()),'largest_bin_pct':float(100*pw.max())}
mono_metrics=spectrum(abs(np.fft.rfft(mid))**2);sum_metrics=spectrum(np.sum(abs(np.fft.rfft(y,axis=0))**2,axis=1));wins=np.sqrt(np.mean(y.reshape(D,sr,2)**2,axis=(1,2)));bad=y.copy();bad[n//2:n//2+960]=0
same=np.column_stack([y[:,0],y[:,0]]);anti=np.column_stack([y[:,0],-y[:,0]])
receipt={'source':'original deterministic fictional covered service alley after-rain sonic art, seed472981, independently drawn stereo air plus eight irregular soft drip-like accents; no recordings, identifiable people or physical model','duration_s':D,'rate':sr,'bits':16,'channels':2,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(y)),'peak_dbfs':db(abs(y).max()),'channel_rms_dbfs':[db(rms(y[:,i])) for i in range(2)],'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'spectral_mono_mid':mono_metrics,'spectral_stereo_sum':sum_metrics,'stereo_correlation':float(np.corrcoef(y.T)[0,1]),'mono_fold_loss_db':db(rms(mid)/rms(y)),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'event_count':len(events),'event_regions':events,'event_mask_pct':float(100*mask.mean()),'event_local_contrast_db':db(rms(y[mask])/rms(neg[mask])),'event_residual_db':db(rms(y-neg)/rms(y)),'outside_event_exact_pcm':bool(np.array_equal(q[~mask],negq[~mask])),'event_disabled_wrong_pcm_sha256':hashlib.sha256(negq.tobytes()).hexdigest(),'wrong_event_disabled_contrast_db':db(rms(neg[mask])/rms(neg[mask])),'seam_LSB':abs(q[0].astype(int)-q[-1].astype(int)).tolist(),'adjacent_p99_LSB':np.percentile(abs(np.diff(q.astype(int),axis=0)),99,axis=0).tolist(),'actual_20ms_RMS':[rms(y[n//2:n//2+960,i]) for i in range(2)],'wrong_gap_RMS':rms(bad[n//2:n//2+960]),'wrong_duplicated_mono_correlation':float(np.corrcoef(same.T)[0,1]),'wrong_inverted_mono_fold_RMS':rms(anti.mean(axis=1))}
print(json.dumps(receipt),flush=True)
assert -32<receipt['rms_dbfs']<-30 and receipt['peak_dbfs']<=-12 and receipt['clip_count']==0
assert all(350<m['median_Hz']<600 and m['250_1800_pct']>=80 and m['below80_pct']<2 and 1<m['above1500_pct']<8 for m in [mono_metrics,sum_metrics])
assert .86<receipt['stereo_correlation']<.95 and receipt['mono_fold_loss_db']>-.5 and .4<receipt['1s_dynamic_db']<2.5
assert receipt['event_count']==8 and 1.5<receipt['event_mask_pct']<4.0 and 1.8<receipt['event_local_contrast_db']<5 and -22<receipt['event_residual_db']<-12 and receipt['outside_event_exact_pcm'] and receipt['wrong_event_disabled_contrast_db']==0
assert np.all(np.array(receipt['seam_LSB'])<=np.array(receipt['adjacent_p99_LSB'])) and min(receipt['actual_20ms_RMS'])>.001 and receipt['wrong_gap_RMS']==0 and receipt['wrong_duplicated_mono_correlation']>.99 and receipt['wrong_inverted_mono_fold_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
for i in range(2):
    ax[i].plot(t[::45],y[::45,i],lw=.4,color=['#70cfdb','#e6b677'][i]);ax[i].set(title=['Actual original covered alley L','Actual original covered alley R'][i],ylabel='Decoded FS')
    for event in events:ax[i].axvspan(event['start_frame']/sr,(event['start_frame']+event['length_frames'])/sr,color='cyan',alpha=.12)
for i in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[y[-960:,i],y[:960,i]],lw=.75,color=['#70cfdb','#e6b677'][i])
ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded stereo loop seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
