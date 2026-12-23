"""Original fictional soft padded contact/whoosh sonic art. Overlapping smooth noise envelopes, no actual hardware, mechanism, door operation or recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=1.08;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(731825)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
air=B(210,760,-.30);soft=B(95,310,-.28);warm=B(135,430,-.25);a=np.zeros(n);b=np.zeros(n);mask=np.zeros(n,bool)
# Two smoothly overlapping soft art gestures, with no distinct hard click/separate gap or modeled physical operation.
i=round(.14*sr)+np.arange(round(.53*sr));u=np.linspace(0,1,len(i));e=np.sin(np.pi*u)**1.55*(.78+.22*np.sin(np.pi*u));e[[0,-1]]=0
a[i]=e*(.40*air[i]+.10*warm[i]);mask[i]=True
j=round(.52*sr)+np.arange(round(.26*sr));u=np.linspace(0,1,len(j));e=np.sin(np.pi*u)**1.6*np.exp(-1.5*u);e[[0,-1]]=0
b[j]=1.20*e*(.68*soft[j]+.18*warm[j]);mask[j]=True
y=a+b;rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-34/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_PaddedContact_004.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong retains exact whoosh field, timing, envelope and gain, removes only overlapping soft lower color.
wrongq=np.rint(a*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(z):
    pw=abs(np.fft.rfft(z))**2;pw/=pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'100_700_pct':float(100*pw[(f>=100)&(f<700)].sum()),'below80_pct':float(100*pw[f<80].sum()),'largest_bin_pct':float(100*pw.max())}
def region(z,start,end):
    seg=z[round(start*sr):round(end*sr)];freq=np.fft.rfftfreq(len(seg),1/sr);pw=abs(np.fft.rfft(seg*np.hanning(len(seg))))**2;pw/=pw.sum()
    return {'median_Hz':float(freq[np.searchsorted(np.cumsum(pw),.5)]),'100_320_pct':float(100*pw[(freq>=100)&(freq<320)].sum()),'rms_dbfs':db(rms(seg))}
actual=spectrum(x);bad=spectrum(wrong);a1=region(x,.24,.42);a2=region(x,.52,.67);w1=region(wrong,.24,.42);w2=region(wrong,.52,.67)
contact=np.zeros(n,bool);contact[j]=True;erase=x.copy();erase[mask]=0
receipt={'source':'original deterministic fictional padded contact/whoosh cue seed731825, overlapping smooth muted noise textures, no actual mechanism, door operation, hardware, person or recording','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'actual_spectrum':actual,'wrong_no_contact_spectrum':bad,'active_dbfs':db(rms(x[mask])),'whoosh_region_samples':[int(i[0]),int(i[-1])+1],'soft_contact_region_samples':[int(j[0]),int(j[-1])+1],'overlap_s':(i[-1]+1-j[0])/sr,'actual_early_region':a1,'actual_overlap_region':a2,'wrong_early_region':w1,'wrong_overlap_region':w2,'wrong_no_contact_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'contact_support_rms_contrast_db':db(rms(x[j])/rms(wrong[j])),'wrong_no_contact_residual_db':db(rms(x-wrong)/rms(x)),'pcm_equal_outside_contact':bool(np.array_equal(q[~contact],wrongq[~contact])),'outside_event_exact_zero':bool(np.all(q[~mask]==0)),'event_endpoints_zero':bool(q[i[0]]==0 and q[j[-1]]==0),'wrong_erased_event_rms':rms(erase[mask])}
print(json.dumps(receipt),flush=True)
assert -35<receipt['rms_dbfs']<-33 and receipt['peak_dbfs']<=-17 and receipt['clip_count']==0 and 240<actual['median_Hz']<330 and actual['100_700_pct']>90 and actual['below80_pct']<1 and actual['largest_bin_pct']<4 and -33<receipt['active_dbfs']<-30
assert .14<receipt['overlap_s']<.16 and 340<a1['median_Hz']<500 and 130<a2['median_Hz']<230 and a2['100_320_pct']>82 and w2['median_Hz']>300 and w2['100_320_pct']<40 and 6<receipt['contact_support_rms_contrast_db']<12 and -9<receipt['wrong_no_contact_residual_db']<-3
assert receipt['pcm_equal_outside_contact'] and receipt['outside_event_exact_zero'] and receipt['event_endpoints_zero'] and receipt['wrong_erased_event_rms']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,axes=plt.subplots(2,1,figsize=(10,5),dpi=120)
axes[0].plot(t,x,lw=.55,color='#70cfdb');axes[0].axvspan(.14,.67,color='cyan',alpha=.10);axes[0].axvspan(.52,.78,color='#e6b677',alpha=.14);axes[0].set(title='Actual original padded contact/whoosh cue — overlapping finite textures',ylabel='Decoded FS')
axes[1].plot(t,x,lw=.55,color='#70cfdb',label='Actual');axes[1].plot(t,wrong,lw=.55,color='#e6b677',alpha=.6,label='Wrong lower texture removed');axes[1].set(title='Actual decoded cue vs same-field wrong contact absent',xlabel='Seconds',ylabel='Decoded FS');axes[1].legend();fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
