"""Original fictional gentle decorative crackle sound art. Soft microtexture clusters, no recording, actual fire, combustion, material behavior or operation model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=20;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(239715)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
a=B(700,3400,-.20);b=B(1600,5400,-.25);c=B(250,900,-.3)
groups=[(.82,[0,.044,.094,.152,.238]),(4.11,[0,.031,.086,.172]),(8.37,[0,.039,.082,.125,.201,.269]),(12.69,[0,.051,.102,.174,.212]),(17.26,[0,.034,.107,.184,.260])]
y=np.zeros(n);mask=np.zeros(n,bool);records=[];first=np.zeros(n,bool)
# Five separated tiny clusters of soft irregular tapered noise textures; intentional exact silence between clusters/grains.
for k,(center,offsets) in enumerate(groups):
    group=[]
    for i,off in enumerate(offsets):
        start=round((center+off)*sr);length=rng.uniform(.012,.021);nn=round(length*sr);j=np.arange(nn);u=j/(nn-1);idx=start+j
        amp=rng.uniform(.85,1.18)*(1 if i==0 else .83);E=np.sin(np.pi*u)**.8*np.exp(-2.8*u);E[0]=E[-1]=0
        y[idx]=amp*E*(.61*a[idx]+.26*b[idx]+.13*c[idx]);mask[idx]=True
        if i==0:first[idx]=True
        group.append((start,nn))
    records.append(group)
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-47/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_DecorativeCrackle_002.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768;pw=abs(np.fft.rfft(x))**2;pw/=pw.sum()
# Wrong preserves exact first grain of each cluster, deletes only the remaining little gestures. Separate wrong fills intended silence.
wrongq=q.copy();wrongq[mask&~first]=0;wrong=wrongq.astype(float)/32768
filled=q.copy();filled[~mask]=np.rint(.002*a[~mask]*32767).astype('<i2');wrong_fill=filled.astype(float)/32768
rows=[]
for group in records:
    start=group[0][0];end=sum(group[-1])
    rows.append({'start_frame':start,'end_exclusive_frame':end,'grain_regions_samples':[[s,s+ln] for s,ln in group],'grain_rms_dbfs':[db(rms(x[s:s+ln])) for s,ln in group],'grain_endpoints_zero':bool(all(q[s]==0 and q[s+ln-1]==0 for s,ln in group)),'wrong_first_only_retention_db':db(rms(wrong[start:end])/rms(x[start:end]))})
gaps=np.array([records[i+1][0][0]-sum(records[i][-1]) for i in range(len(records)-1)]+[n+records[0][0][0]-sum(records[-1][-1])])/sr
receipt={'source':'original deterministic fictional decorative quiet crackle seed239715, five sparse microtexture clusters; no recording, actual fire/combustion/material/operation model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below150_pct':float(100*pw[f<150].sum()),'800_4500_pct':float(100*pw[(f>=800)&(f<4500)].sum()),'above5000_pct':float(100*pw[f>5000].sum()),'largest_bin_pct':float(100*pw.max()),'active_dbfs':db(rms(x[mask])),'cluster_count':len(records),'grain_count':sum(map(len,records)),'grain_mask_pct':float(100*mask.mean()),'clusters':rows,'circular_intercluster_gap_s_min_max':[float(gaps.min()),float(gaps.max())],'exact_zero_outside_grains':bool(np.all(q[~mask]==0)),'pre_silence_s':records[0][0][0]/sr,'post_silence_s':(n-sum(records[-1][-1]))/sr,'boundary_LSB':abs(int(q[0])-int(q[-1])),'wrong_first_only_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_first_grains_exact':bool(np.array_equal(wrongq[first],q[first])),'wrong_discarded_grains_rms':rms(wrong[mask&~first]),'wrong_continuous_fill_outside_rms':rms(wrong_fill[~mask]),'wrong_continuous_fill_violates_silence':bool(np.any(filled[~mask]!=0))}
print(json.dumps(receipt),flush=True)
assert -48<receipt['rms_dbfs']<-46 and receipt['peak_dbfs']<=-13 and receipt['clip_count']==0 and 1350<receipt['median_Hz']<1900 and receipt['800_4500_pct']>=85 and receipt['below150_pct']<1 and receipt['above5000_pct']<2 and receipt['largest_bin_pct']<.5
assert -32<receipt['active_dbfs']<-28 and receipt['cluster_count']==5 and receipt['grain_count']==25 and 1.5<receipt['grain_mask_pct']<2.6 and all(all(-35<r<-25 for r in row['grain_rms_dbfs']) and row['grain_endpoints_zero'] and row['wrong_first_only_retention_db']<-3 for row in rows) and gaps.min()>2.5
assert receipt['exact_zero_outside_grains'] and receipt['pre_silence_s']>.5 and receipt['post_silence_s']>.5 and receipt['boundary_LSB']==0 and receipt['wrong_first_grains_exact'] and receipt['wrong_discarded_grains_rms']==0 and receipt['wrong_continuous_fill_violates_silence'] and receipt['wrong_continuous_fill_outside_rms']>.001
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(2,1,figsize=(10,5),dpi=120)
ax[0].plot(t[::15],x[::15],lw=.45,color='#70cfdb');ax[0].set(title='Actual original sparse quiet decorative crackle groups (20 s)',ylabel='Decoded FS')
st=records[0][0][0];end=sum(records[0][-1]);idx=np.arange(st-2400,end+2400);ax[1].plot((idx-st)/sr*1000,x[idx],lw=.6,color='#70cfdb')
for a0,ln in records[0]:ax[1].axvspan((a0-st)/sr*1000,(a0+ln-st)/sr*1000,color='cyan',alpha=.12)
ax[1].set(title='Actual first five-grain cluster and exact silence',xlabel='ms relative to original first grain start',ylabel='Decoded FS');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
