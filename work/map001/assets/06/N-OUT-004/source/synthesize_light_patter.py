"""Original fictional distant light-rain-like diffuse exterior ambience; no recordings or physical rain/weather model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=34;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(830521)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0;x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
a=2*np.pi*t/D;common=.30*B(400,1700,-.2)+.29*B(950,3500,-.20);L=B(800,4200,-.22);R=B(800,4200,-.22);e=1+.045*np.sin(a+.6)+.025*np.sin(2*a-.7)
base=np.column_stack([common*e+.26*L,common*e+.26*R]);grain=B(1100,6700,-.1);x=base.copy();mask=np.zeros(n,bool);events=[]
# Original fine, continuous stochastic patter-like texture; no sampled events or hydrological simulation.
for k in range(240):
    c=(k+.5+rng.uniform(-.35,.35))*D/240;length=rng.uniform(.014,.038);amp=rng.uniform(.65,1.3);pan=rng.uniform(-.6,.6);nn=int(length*sr);j=np.arange(nn);u=j/(nn-1);dt=j/sr;i=(int(c*sr)+j)%n
    env=np.sin(np.pi*u)**1.25*np.exp(-dt/(length*.55));env[0]=env[-1]=0;v=amp*env*grain[i]
    x[i,0]+=v*(1-pan);x[i,1]+=v*(1+pan);mask[i]=True;events.append([int(i[0]),int(nn)])
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15));gain=10**(-32/20)/rms(x);q=np.rint(x*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_DistantLightPatter_004.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(2,2,sr,n);raw=w.readframes(n)
y=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768;mid=y.mean(axis=1);negq=np.rint(base*gain*32767).astype('<i2');neg=negq.astype(float)/32768

def spectrum(pw):
    pw=pw/pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'700_4000_pct':float(100*pw[(f>=700)&(f<4000)].sum()),'above2500_pct':float(100*pw[f>2500].sum()),'above5000_pct':float(100*pw[f>5000].sum()),'largest_bin_pct':float(100*pw.max())}
mono_metrics=spectrum(abs(np.fft.rfft(mid))**2);sum_metrics=spectrum(np.sum(abs(np.fft.rfft(y,axis=0))**2,axis=1));wins=np.sqrt(np.mean(y.reshape(D,sr,2)**2,axis=(1,2)));wins20=np.sqrt(np.mean(y.reshape(-1,960,2)**2,axis=(1,2)));bad=y.copy();bad[n//2:n//2+960]=0
same=np.column_stack([y[:,0],y[:,0]]);anti=np.column_stack([y[:,0],-y[:,0]]);intervals=np.diff(np.r_[[e[0] for e in events],events[0][0]+n])/sr
receipt={'source':'original deterministic fictional light-rain-like diffuse stereo patter, seed830521, independent channels and 240 fine short grains; no recordings, location or physical weather model','duration_s':D,'rate':sr,'bits':16,'channels':2,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(y)),'peak_dbfs':db(abs(y).max()),'channel_rms_dbfs':[db(rms(y[:,i])) for i in range(2)],'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'spectral_mono_mid':mono_metrics,'spectral_stereo_sum':sum_metrics,'stereo_correlation':float(np.corrcoef(y.T)[0,1]),'mono_fold_loss_db':db(rms(mid)/rms(y)),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'20ms_dynamic_db':db(np.percentile(wins20,95)/np.percentile(wins20,5)),'grain_count':len(events),'grain_mask_pct':float(100*mask.mean()),'grain_duration_s_min_max':[min(e[1] for e in events)/sr,max(e[1] for e in events)/sr],'grain_interval_s_min_max':[float(intervals.min()),float(intervals.max())],'grain_local_contrast_db':db(rms(y[mask])/rms(neg[mask])),'grain_residual_db':db(rms(y-neg)/rms(y)),'outside_grains_exact_pcm':bool(np.array_equal(q[~mask],negq[~mask])),'grain_disabled_wrong_pcm_sha256':hashlib.sha256(negq.tobytes()).hexdigest(),'wrong_grain_disabled_contrast_db':db(rms(neg[mask])/rms(neg[mask])),'seam_LSB':abs(q[0].astype(int)-q[-1].astype(int)).tolist(),'adjacent_p99_LSB':np.percentile(abs(np.diff(q.astype(int),axis=0)),99,axis=0).tolist(),'actual_20ms_RMS':[rms(y[n//2:n//2+960,i]) for i in range(2)],'wrong_gap_RMS':rms(bad[n//2:n//2+960]),'wrong_duplicated_mono_correlation':float(np.corrcoef(same.T)[0,1]),'wrong_inverted_mono_fold_RMS':rms(anti.mean(axis=1))}
print(json.dumps(receipt),flush=True)
assert -33<receipt['rms_dbfs']<-31 and receipt['peak_dbfs']<=-12 and receipt['clip_count']==0
assert all(1100<m['median_Hz']<1700 and m['700_4000_pct']>=70 and m['below80_pct']<1 and 9<m['above2500_pct']<24 and m['above5000_pct']<5 for m in [mono_metrics,sum_metrics])
assert .60<receipt['stereo_correlation']<.85 and receipt['mono_fold_loss_db']>-.9 and .25<receipt['1s_dynamic_db']<1.5 and 1.8<receipt['20ms_dynamic_db']<4
assert receipt['grain_count']==240 and 14<receipt['grain_mask_pct']<23 and receipt['grain_interval_s_min_max'][1]<.25 and 1<receipt['grain_local_contrast_db']<4 and -16<receipt['grain_residual_db']<-8 and receipt['outside_grains_exact_pcm'] and receipt['wrong_grain_disabled_contrast_db']==0
assert np.all(np.array(receipt['seam_LSB'])<=np.array(receipt['adjacent_p99_LSB'])) and min(receipt['actual_20ms_RMS'])>.001 and receipt['wrong_gap_RMS']==0 and receipt['wrong_duplicated_mono_correlation']>.99 and receipt['wrong_inverted_mono_fold_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n');(p/'evidence/grain-regions.json').write_text(json.dumps({'frame_ranges_start_length':events,'scope':'original synthetic source envelopes, not actual detected weather/rain'},indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
for i in range(2):ax[i].plot(t[::65],y[::65,i],lw=.42,color=['#70cfdb','#e6b677'][i]);ax[i].set(title=['Actual original distant fine-patter L','Actual original distant fine-patter R'][i],ylabel='Decoded FS')
for i in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[y[-960:,i],y[:960,i]],lw=.75,color=['#70cfdb','#e6b677'][i])
ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded stereo loop seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
