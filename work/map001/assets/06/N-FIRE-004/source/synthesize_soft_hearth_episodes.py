"""Original fictional quiet decorative hearth-like intermittent sound art. Three soft longer textured episodes, no physical fire/ignition/combustion, materials/operation model or recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=24;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(391485)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
lo=B(110,440,-.30);mid=B(200,780,-.4);hi=B(640,2100,-.35);m=B(8,21,0.)
events=[(.87,1.52,.90),(8.17,1.92,1.),(16.63,1.68,.84)]
# Three soft sustained low-register episodes with gently irregular fine texture, no isolated snaps or continuous bed.
y=np.zeros(n);bad=np.zeros(n);mask=np.zeros(n,bool);inds=[];es=[]
for st,L,amp in events:
    j=np.arange(round(L*sr));u=j/(len(j)-1);i=round(st*sr)+j
    E=np.sin(np.pi*u)**1.4*(.80+.20*np.sin(np.pi*u));E[0]=E[-1]=0;motion=.22+1.13*(.5+.5*np.tanh(1.1*m[i]))
    base=amp*E*(.46*lo[i]+.16*mid[i]);layer=amp*E*.27*hi[i]
    y[i]=base+layer*motion;bad[i]=base+layer*motion.mean();mask[i]=True;inds.append(i);es.append(E)
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-40/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_SoftHearthEpisodes_004.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong preserves original fields, support, amplitude envelope and gain; removes only fine texture motion.
wrongq=np.rint(bad*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(z):
    pw=abs(np.fft.rfft(z))**2;pw/=pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'110_650_pct':float(100*pw[(f>=110)&(f<650)].sum()),'650_2000_pct':float(100*pw[(f>=650)&(f<2000)].sum()),'below80_pct':float(100*pw[f<80].sum()),'largest_bin_pct':float(100*pw.max())}
def motion_measure(z):
    rows=[]
    for i,E in zip(inds,es):
        # Actual upper band within central well-supported output, remove known broad contour only.
        cnt=(len(i)//2)//1920;st=(len(i)-cnt*1920)//2;local=np.arange(st,st+cnt*1920);v=z[i[local]]/E[local];hz=np.fft.rfftfreq(len(v),1/sr)
        zband=np.fft.irfft(np.fft.rfft(v)*((hz>=700)&(hz<2000)),len(v));ws=np.sqrt(np.mean(zband.reshape(-1,1920)**2,axis=1))
        rows.append({'central_region_samples':[int(i[local[0]]),int(i[local[-1]])+1],'envelope_min':float(E[local].min()),'40ms_window_count':len(ws),'upper_700_2000_40ms_dynamic_db':db(np.percentile(ws,90)/np.percentile(ws,10))})
    return {'episodes':rows,'mean_upper_40ms_dynamic_db':float(np.mean([r['upper_700_2000_40ms_dynamic_db'] for r in rows]))}
a=spectrum(x);b=spectrum(wrong);am=motion_measure(x);bm=motion_measure(wrong)
gaps=np.array([inds[k+1][0]-inds[k][-1]-1 for k in range(len(inds)-1)]+[n+inds[0][0]-inds[-1][-1]-1])/sr
filled=q.copy();filled[~mask]=np.rint(.002*mid[~mask]*32767).astype('<i2');wrong_fill=filled.astype(float)/32768
receipt={'source':'original deterministic fictional intermittent decorative hearth-like sound art seed391485, three sustained rounded low-register texture episodes with fine stochastic movement; no ignition, physical fire/combustion, material/operation model or recording','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'actual_spectrum':a,'wrong_flat_spectrum':b,'active_dbfs':db(rms(x[mask])),'event_count':len(inds),'event_mask_pct':float(100*mask.mean()),'event_regions_samples':[[int(i[0]),int(i[-1])+1] for i in inds],'event_rms_dbfs':[db(rms(x[i])) for i in inds],'event_endpoints_zero':bool(all(q[i[0]]==0 and q[i[-1]]==0 for i in inds)),'circular_gap_s_min_max':[float(gaps.min()),float(gaps.max())],'actual_fine_motion':am,'wrong_flat_motion':bm,'wrong_flat_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_flat_residual_db':db(rms(x-wrong)/rms(x)),'exact_zero_outside_events':bool(np.all(q[~mask]==0) and np.all(wrongq[~mask]==0)),'boundary_LSB':abs(int(q[0])-int(q[-1])),'wrong_continuous_fill_outside_rms':rms(wrong_fill[~mask]),'wrong_continuous_fill_violates_silence':bool(np.any(filled[~mask]!=0))}
print(json.dumps(receipt),flush=True)
assert -41<receipt['rms_dbfs']<-39 and receipt['peak_dbfs']<=-16 and receipt['clip_count']==0 and 210<a['median_Hz']<290 and 72<a['110_650_pct']<83 and 12<a['650_2000_pct']<24 and a['below80_pct']<1 and a['largest_bin_pct']<.5
assert -35<receipt['active_dbfs']<-31 and receipt['event_count']==3 and 19<receipt['event_mask_pct']<23 and min(r['upper_700_2000_40ms_dynamic_db'] for r in am['episodes'])>3 and 4<am['mean_upper_40ms_dynamic_db']<7 and max(r['upper_700_2000_40ms_dynamic_db'] for r in bm['episodes'])<2 and all(r['envelope_min']>.55 for r in am['episodes']) and -18<receipt['wrong_flat_residual_db']<-12
assert gaps.min()>5 and receipt['event_endpoints_zero'] and receipt['exact_zero_outside_events'] and receipt['boundary_LSB']==0 and receipt['wrong_continuous_fill_violates_silence'] and receipt['wrong_continuous_fill_outside_rms']>.001
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(2,1,figsize=(10,5),dpi=120)
ax[0].plot(t[::20],x[::20],lw=.45,color='#70cfdb');ax[0].set(title='Actual original fictional quiet intermittent hearth-like episodes (24 s)',ylabel='Decoded FS')
for i in inds:ax[0].axvspan(i[0]/sr,(i[-1]+1)/sr,color='cyan',alpha=.09)
i=inds[0];idx=np.arange(i[0]-2400,i[-1]+2401);step=3
ax[1].plot((idx[::step]-i[0])/sr,x[idx[::step]],lw=.55,color='#70cfdb',label='Actual');ax[1].plot((idx[::step]-i[0])/sr,wrong[idx[::step]],lw=.5,color='#e6b677',alpha=.6,label='Wrong fine motion flattened');ax[1].set(title='Actual first sustained episode vs same-field flattened texture',xlabel='Seconds relative to event start',ylabel='Decoded FS');ax[1].legend();fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
