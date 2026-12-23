"""Original fictional quiet apartment diffuse sound art. Soft warm room-tone-like field and restrained nonidentifying soft textures; no voices, recordings, real occupancies or equipment/acoustic model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=30;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(247109)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
common=.20*B(170,430,-.25)+.22*B(230,680,-.35)+.065*B(520,1250,-.5)
l=B(160,900,-.35);r=B(160,900,-.35);bed=np.stack([common+.09*l,common+.09*r],axis=-1)
s=B(680,2000,-.2);sl=B(850,2200,-.2);sr_field=B(850,2200,-.2)
spec=[(3.2,.52,.48),(7.75,.68,.57),(14.35,.42,.43),(19.1,.63,.59),(26.55,.56,.48)]
# Five diffuse rounded short textures suggest a furnished everyday space without representing any person/operation.
accents=np.zeros_like(bed);mask=np.zeros(n,bool);inds=[]
for start,L,amp in spec:
    j=np.arange(round(L*sr));u=j/(len(j)-1);i=round(start*sr)+j
    E=np.sin(np.pi*u)**2*(.80+.20*np.cos(2*np.pi*u-.8));E[0]=E[-1]=0
    accents[i,0]=amp*E*(.7*s[i]+.30*sl[i]);accents[i,1]=amp*E*(.7*s[i]+.30*sr_field[i]);mask[i]=True;inds.append(i)
y=bed+accents;rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-35/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_ApartmentBed_005.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(2,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)/32768;mid=x.mean(axis=1)
# Wrong removes only five rounded textures, keeping exact source fields and overall gain.
wrongq=np.rint(bed*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(pw):
    pw=pw/pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'150_680_pct':float(100*pw[(f>=150)&(f<680)].sum()),'above1000_pct':float(100*pw[f>1000].sum()),'largest_bin_pct':float(100*pw.max())}
mono_metrics=spectrum(abs(np.fft.rfft(mid))**2);sum_metrics=spectrum(np.sum(abs(np.fft.rfft(x,axis=0))**2,axis=1))
def high_energy(z,i):
    seg=z[i].mean(axis=1);freq=np.fft.rfftfreq(len(i),1/sr);pw=abs(np.fft.rfft(seg*np.hanning(len(i))))**2
    return pw[(freq>=850)&(freq<2300)].sum()
event_window_contrasts=[db(rms(x[i])/rms(wrong[i])) for i in inds]
event_upper_contrasts=[float(10*np.log10(high_energy(x,i)/high_energy(wrong,i))) for i in inds]
wrong_upper_contrasts=[float(10*np.log10(high_energy(wrong,i)/high_energy(wrong,i))) for i in inds]
wins=np.sqrt(np.mean(x.reshape(D,sr,2)**2,axis=(1,2)));gap=x.copy();gap[n//2:n//2+960]=0;same=np.column_stack([x[:,0],x[:,0]]);anti=np.column_stack([x[:,0],-x[:,0]])
receipt={'source':'original deterministic fictional furnished apartment ambience seed247109, muted warm continuous field with five nonidentifying soft diffuse upper texture swells; no voices, recordings, actual residents or equipment/acoustic model','duration_s':D,'rate':sr,'bits':16,'channels':2,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'channel_rms_dbfs':[db(rms(x[:,i])) for i in range(2)],'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'spectral_mono_mid':mono_metrics,'spectral_stereo_sum':sum_metrics,'stereo_correlation':float(np.corrcoef(x.T)[0,1]),'mono_fold_loss_db':db(rms(mid)/rms(x)),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'texture_regions_samples':[[int(i[0]),int(i[-1])+1] for i in inds],'texture_fraction_pct':float(100*mask.mean()),'actual_event_rms_contrast_db':db(rms(x[mask])/rms(wrong[mask])),'actual_each_event_rms_contrast_db':event_window_contrasts,'actual_each_event_850_2300Hz_hann_energy_contrast_db':event_upper_contrasts,'wrong_absent_each_event_upper_contrast_db':wrong_upper_contrasts,'wrong_absent_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_absent_residual_db':db(rms(x-wrong)/rms(x)),'outside_texture_pcm_equal':bool(np.array_equal(q[~mask],wrongq[~mask])),'all_texture_endpoints_equal':bool(all(np.array_equal(q[i[0]],wrongq[i[0]]) and np.array_equal(q[i[-1]],wrongq[i[-1]]) for i in inds)),'seam_LSB':abs(q[0].astype(int)-q[-1].astype(int)).tolist(),'adjacent_p99_LSB':np.percentile(abs(np.diff(q.astype(int),axis=0)),99,axis=0).tolist(),'actual_20ms_RMS':[rms(x[n//2:n//2+960,i]) for i in range(2)],'wrong_gap_RMS':rms(gap[n//2:n//2+960]),'wrong_duplicated_mono_correlation':float(np.corrcoef(same.T)[0,1]),'wrong_inverted_mono_fold_RMS':rms(anti.mean(axis=1))}
print(json.dumps(receipt),flush=True)
assert -36<receipt['rms_dbfs']<-34 and receipt['peak_dbfs']<=-19 and receipt['clip_count']==0
assert all(285<m['median_Hz']<360 and m['150_680_pct']>=85 and m['below80_pct']<1 and 1<m['above1000_pct']<6 for m in [mono_metrics,sum_metrics])
assert .88<receipt['stereo_correlation']<.95 and receipt['mono_fold_loss_db']>-.35 and .4<receipt['1s_dynamic_db']<1.3
assert 8<receipt['texture_fraction_pct']<11 and .8<receipt['actual_event_rms_contrast_db']<2 and min(event_window_contrasts)>.65 and min(event_upper_contrasts)>10 and max(wrong_upper_contrasts)==0 and -20<receipt['wrong_absent_residual_db']<-12
assert receipt['outside_texture_pcm_equal'] and receipt['all_texture_endpoints_equal'] and np.all(np.array(receipt['seam_LSB'])<=np.array(receipt['adjacent_p99_LSB'])) and min(receipt['actual_20ms_RMS'])>.001 and receipt['wrong_gap_RMS']==0 and receipt['wrong_duplicated_mono_correlation']>.99 and receipt['wrong_inverted_mono_fold_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,6.5),dpi=120)
for j in range(2):
    ax[j].plot(t[::50],x[::50,j],lw=.42,color=['#70cfdb','#e6b677'][j]);ax[j].set(title=['Actual original apartment ambience L','Actual original apartment ambience R'][j],ylabel='Decoded FS')
    for i in inds:ax[j].axvspan(i[0]/sr,(i[-1]+1)/sr,color='cyan',alpha=.10)
for j in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[x[-960:,j],x[:960,j]],lw=.75,color=['#70cfdb','#e6b677'][j])
ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded stereo loop seam',xlabel='ms relative to loop boundary');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
