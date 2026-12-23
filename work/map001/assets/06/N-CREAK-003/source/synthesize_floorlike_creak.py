"""Original fictional dry intermittent floor-board-like sound. Sonic art only, no structure, equipment, mechanism or actual operation model."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=1.85;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(451993)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
body=B(110,430,-.30);grain=B(280,1180,-.35);rough=B(13,48,0.)
events=[(.14,.24,.62,192.,138.,.50),(.49,.40,1.,315.,151.,.68),(1.10,.27,.44,168.,120.,.46)]
def make(flat):
    y=np.zeros(n);masks=[]
    for idx,(start,L,amp,f0,f1,modal) in enumerate(events):
        j=np.arange(round(L*sr));u=j/(len(j)-1);dt=j/sr;i=round(start*sr)+j
        env=np.sin(np.pi*u)**1.7*(.84+.16*np.cos(4*np.pi*u-.35*idx));env[0]=env[-1]=0
        fEnd=f0 if flat and idx==1 else f1
        phase=2*np.pi*(f0*dt+(fEnd-f0)*dt*dt/(2*L)+.05*np.sin(4*np.pi*u))
        modalfield=modal*(.48*np.sin(phase+.2*idx)+.13*np.sin(1.91*phase+.3))
        y[i]=amp*env*(.26*body[i]+.10*grain[i]+modalfield)*(1+.12*rough[i]);masks.append(i)
    return y,masks
# Three separated restrained short textures: a low initial sound, dominant descending center gesture, quiet low settling tail.
y,ms=make(False);bad,_=make(True);rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-34/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_FloorlikeCreak_003.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768;pw=abs(np.fft.rfft(x))**2;pw/=pw.sum()
# Wrong only removes middle-event downward sweep, same original noise/roughness/envelope/amplitude/gain.
badq=np.rint(bad*gain*32767).astype('<i2');wrong=badq.astype(float)/32768
mask=np.zeros(n,bool)
for i in ms:mask[i]=True
def central_windows(z):
    N=round(.11*sr);i=ms[1];results=[]
    for start in [.055,.235]:
        seg=z[i[round(start*sr):round(start*sr)+N]];spec=abs(np.fft.rfft(seg*np.hanning(len(seg))))**2;spec/=spec.sum();hz=np.fft.rfftfreq(len(seg),1/sr)
        results.append({'median_Hz':float(hz[np.searchsorted(np.cumsum(spec),.5)]),'centroid_Hz':float(np.sum(spec*hz)),'dominant_bin_Hz':float(hz[np.argmax(spec)])})
    return {'early_late':results,'median_drop_Hz':results[0]['median_Hz']-results[1]['median_Hz'],'centroid_drop_Hz':results[0]['centroid_Hz']-results[1]['centroid_Hz']}
a=central_windows(x);b=central_windows(wrong);erased=x.copy();erased[ms[1]]=0
receipt={'source':'original deterministic fictional floor-board-like intermittent creak, seed451993, three short separated art gestures, low-muted noise and descending tonal contour; no recording, real structure/equipment/mechanical or operation model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'below80_pct':float(100*pw[f<80].sum()),'100_450_pct':float(100*pw[(f>=100)&(f<450)].sum()),'above1500_pct':float(100*pw[f>1500].sum()),'largest_bin_pct':float(100*pw.max()),'event_regions_samples':[[int(i[0]),int(i[-1])+1] for i in ms],'event_dbfs':[db(rms(x[i])) for i in ms],'active_dbfs':db(rms(x[mask])),'outside_exact_zero':bool(np.all(x[~mask]==0)),'all_event_endpoints_zero':bool(all(x[i[0]]==0 and x[i[-1]]==0 for i in ms)),'actual_middle_sweep':a,'wrong_flat_middle_sweep':b,'wrong_flat_pcm_sha256':hashlib.sha256(badq.tobytes()).hexdigest(),'wrong_flat_residual_db':db(rms(x-wrong)/rms(x)),'wrong_other_events_preserved':bool(np.array_equal(q[ms[0]],badq[ms[0]]) and np.array_equal(q[ms[2]],badq[ms[2]])),'wrong_erased_middle_rms':rms(erased[ms[1]]),'wrong_erased_other_events_preserved':bool(np.array_equal(erased[ms[0]],x[ms[0]]) and np.array_equal(erased[ms[2]],x[ms[2]]))}
print(json.dumps(receipt),flush=True)
assert -35<receipt['rms_dbfs']<-33 and receipt['peak_dbfs']<=-13 and receipt['clip_count']==0 and 190<receipt['median_Hz']<270 and receipt['100_450_pct']>=80 and receipt['below80_pct']<2 and receipt['largest_bin_pct']<2
ev=receipt['event_dbfs'];assert -35<ev[0]<-30 and -31<ev[1]<-27 and -38<ev[2]<-33 and ev[1]-ev[0]>2 and ev[0]-ev[2]>2
assert a['median_drop_Hz']>45 and a['centroid_drop_Hz']>18 and abs(b['median_drop_Hz'])<15 and abs(b['centroid_drop_Hz'])<8 and receipt['wrong_other_events_preserved'] and receipt['wrong_flat_residual_db']>-8
assert receipt['outside_exact_zero'] and receipt['all_event_endpoints_zero'] and receipt['wrong_erased_middle_rms']==0 and receipt['wrong_erased_other_events_preserved']
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(figsize=(10,3.8),dpi=120);ax.plot(t[::5],x[::5],lw=.5,color='#70cfdb');colors=['#b2cd8a','#e6b677','#b2cd8a']
for i,c in zip(ms,colors):ax.axvspan(i[0]/sr,(i[-1]+1)/sr,alpha=.14,color=c)
ax.set(title='Actual 1.85 s original floor-like creak, three finite regions, non-looping',xlabel='Seconds',ylabel='Decoded FS');fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
