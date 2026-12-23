"""Original fictional quiet intermittent ember-like sonic art, six rounded color-fading noise gestures. No recording, ignition, actual fire/combustion, material behavior or operation model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=22;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(550193)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
base=B(280,960,-.35);fine=B(900,2850,-.25);grain=B(520,1600,-.3);m=B(12,39,-.1)
events=[(.91,.42,.86),(4.1,.53,1.),(7.95,.34,.73),(11.78,.47,.94),(15.7,.38,.77),(19.34,.55,1.)]
# Six separated quiet rounded broadband textures with artistic upper color receding, not fine crackle clusters, physical operation or ignition.
y=np.zeros(n);bad=np.zeros(n);mask=np.zeros(n,bool);inds=[]
for st,L,amp in events:
    j=np.arange(round(L*sr));u=j/(len(j)-1);i=round(st*sr)+j
    E=np.sin(np.pi*u)**1.5*(.9+.1*np.cos(2*np.pi*u-.6));E[0]=E[-1]=0;H=.11+.90*np.exp(-3.8*u)
    mod=.65+.65*(.5+.5*np.tanh(m[i]));a=amp*E*(.41*base[i]+.12*grain[i]);b=amp*E*.93*fine[i]*mod
    y[i]=a+b*H;bad[i]=a+b*H.mean();mask[i]=True;inds.append(i)
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-41/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_QuietEmberArt_003.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong retains exact fields, event durations, broad envelope and stochastic fine variation; fixes only the upper-color contour at mean.
wrongq=np.rint(bad*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(z):
    pw=abs(np.fft.rfft(z))**2;pw/=pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'250_2200_pct':float(100*pw[(f>=250)&(f<2200)].sum()),'below150_pct':float(100*pw[f<150].sum()),'above3500_pct':float(100*pw[f>3500].sum()),'largest_bin_pct':float(100*pw.max())}
def early_late(z):
    rows=[]
    for i in inds:
        L=len(i);v=[]
        for a0,b0 in [(.18,.42),(.58,.82)]:
            seg=z[i[int(a0*L):int(b0*L)]];hz=np.fft.rfftfreq(len(seg),1/sr);pw=abs(np.fft.rfft(seg*np.hanning(len(seg))))**2
            v.append(float(10*np.log10(pw[(hz>=1050)&(hz<2800)].sum()/pw[(hz>=280)&(hz<850)].sum())))
        rows.append({'early_db':v[0],'late_db':v[1],'early_minus_late_db':v[0]-v[1]})
    return {'each_event':rows,'mean_early_minus_late_db':float(np.mean([r['early_minus_late_db'] for r in rows]))}
s=spectrum(x);bad_s=spectrum(wrong);a=early_late(x);b=early_late(wrong)
gaps=np.array([inds[k+1][0]-inds[k][-1]-1 for k in range(len(inds)-1)]+[n+inds[0][0]-inds[-1][-1]-1])/sr
filled=q.copy();filled[~mask]=np.rint(.002*base[~mask]*32767).astype('<i2');wrong_fill=filled.astype(float)/32768
receipt={'source':'original deterministic fictional intermittent ember-like environmental cue seed550193, six rounded noise-color gestures separated by exact silent gaps, no physical fire/ignition/combustion/material model or recording','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'actual_spectrum':s,'wrong_flat_spectrum':bad_s,'active_dbfs':db(rms(x[mask])),'event_count':len(inds),'event_mask_pct':float(100*mask.mean()),'event_regions_samples':[[int(i[0]),int(i[-1])+1] for i in inds],'event_rms_dbfs':[db(rms(x[i])) for i in inds],'event_endpoints_zero':bool(all(q[i[0]]==0 and q[i[-1]]==0 for i in inds)),'circular_gap_s_min_max':[float(gaps.min()),float(gaps.max())],'actual_color_fade':a,'wrong_flat_color':b,'wrong_flat_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_flat_residual_db':db(rms(x-wrong)/rms(x)),'exact_zero_outside_events':bool(np.all(q[~mask]==0) and np.all(wrongq[~mask]==0)),'boundary_LSB':abs(int(q[0])-int(q[-1])),'wrong_continuous_fill_outside_rms':rms(wrong_fill[~mask]),'wrong_continuous_fill_violates_silence':bool(np.any(filled[~mask]!=0))}
print(json.dumps(receipt),flush=True)
assert -42<receipt['rms_dbfs']<-40 and receipt['peak_dbfs']<=-14 and receipt['clip_count']==0 and 520<s['median_Hz']<740 and s['250_2200_pct']>90 and s['below150_pct']<1 and s['above3500_pct']<1 and s['largest_bin_pct']<.5
assert -34<receipt['active_dbfs']<-30 and receipt['event_count']==6 and 10<receipt['event_mask_pct']<15 and min(r['early_minus_late_db'] for r in a['each_event'])>1 and 4.5<a['mean_early_minus_late_db']<7.5 and abs(b['mean_early_minus_late_db'])<1 and -16<receipt['wrong_flat_residual_db']<-10
assert gaps.min()>2.5 and receipt['event_endpoints_zero'] and receipt['exact_zero_outside_events'] and receipt['boundary_LSB']==0 and receipt['wrong_continuous_fill_violates_silence'] and receipt['wrong_continuous_fill_outside_rms']>.001
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(2,1,figsize=(10,5),dpi=120)
ax[0].plot(t[::15],x[::15],lw=.45,color='#70cfdb');ax[0].set(title='Actual original fictional intermittent ember-like cue (22 s)',ylabel='Decoded FS')
i=inds[0];idx=np.arange(i[0]-2400,i[-1]+2401);ax[1].plot((idx-i[0])/sr*1000,x[idx],lw=.55,color='#70cfdb',label='Actual');ax[1].plot((idx-i[0])/sr*1000,wrong[idx],lw=.5,color='#e6b677',alpha=.6,label='Wrong color flattened');ax[1].set(title='Actual first rounded texture vs same-field static-color wrong control',xlabel='ms relative to event start',ylabel='Decoded FS');ax[1].legend();fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
