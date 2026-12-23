"""Original fictional muted metallic-like tap for passive decor, single art noise texture. No real equipment, material mechanics, operation, weapon or recording."""
from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=.66;n=round(sr*D);t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(276531)
def B(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
body=B(250,1000,-.35);low=B(130,520,-.3);bright=B(1200,3500,-.3)
# One short rounded art noise gesture with diminishing upper color; no sustained pitched ring or simulated material response.
i=round(.14*sr)+np.arange(round(.145*sr));u=np.linspace(0,1,len(i));E=np.sin(np.pi*u)**1.1*np.exp(-2*u);E[[0,-1]]=0;H=.03+1.45*np.exp(-5.5*u)
a=E*(.46*body[i]+.24*low[i]);b=E*.68*bright[i]
y=np.zeros(n);bad=np.zeros(n);y[i]=a+b*H;bad[i]=a+b*H.mean();mask=np.zeros(n,bool);mask[i]=True
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15))
gain=10**(-35/20)/rms(y);q=np.rint(y*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_MutedTap_002.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
x=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong preserves same source, broad envelope, gain and finite event; replaces only receding upper color with a static mean.
wrongq=np.rint(bad*gain*32767).astype('<i2');wrong=wrongq.astype(float)/32768
def spectrum(z):
    pw=abs(np.fft.rfft(z))**2;pw/=pw.sum();return {'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'200_1300_pct':float(100*pw[(f>=200)&(f<1300)].sum()),'largest_bin_pct':float(100*pw.max())}
def measure(z,start,end):
    seg=z[round(start*sr):round(end*sr)];hz=np.fft.rfftfreq(len(seg),1/sr);pw=abs(np.fft.rfft(seg*np.hanning(len(seg))))**2;pw/=pw.sum()
    return {'median_Hz':float(hz[np.searchsorted(np.cumsum(pw),.5)]),'upper_1200_3500_vs_200_1000_db':float(10*np.log10(pw[(hz>=1200)&(hz<3500)].sum()/pw[(hz>=200)&(hz<1000)].sum())),'rms_dbfs':db(rms(seg))}
a=spectrum(x);b=spectrum(wrong);a1=measure(x,.159,.198);a2=measure(x,.231,.270);b1=measure(wrong,.159,.198);b2=measure(wrong,.231,.270);erase=x.copy();erase[i]=0
receipt={'source':'original deterministic fictional muted metallic-like passive decor tap seed276531, single softly rounded broadband texture with receding upper color; no recording, actual equipment/material/weapon/operation model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop':False,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(x)),'peak_dbfs':db(abs(x).max()),'clip_count':int(np.count_nonzero(abs(q.astype('i4'))>=32767)),'actual_spectrum':a,'wrong_flat_color_spectrum':b,'active_dbfs':db(rms(x[mask])),'event_region_samples':[int(i[0]),int(i[-1])+1],'actual_early_window':a1,'actual_late_window':a2,'wrong_early_window':b1,'wrong_late_window':b2,'actual_early_late_bandratio_drop_db':a1['upper_1200_3500_vs_200_1000_db']-a2['upper_1200_3500_vs_200_1000_db'],'wrong_early_late_bandratio_drop_db':b1['upper_1200_3500_vs_200_1000_db']-b2['upper_1200_3500_vs_200_1000_db'],'actual_early_late_rms_drop_db':a1['rms_dbfs']-a2['rms_dbfs'],'wrong_early_late_rms_drop_db':b1['rms_dbfs']-b2['rms_dbfs'],'wrong_flat_color_pcm_sha256':hashlib.sha256(wrongq.tobytes()).hexdigest(),'wrong_flat_color_residual_db':db(rms(x-wrong)/rms(x)),'outside_event_exact_zero':bool(np.all(q[~mask]==0) and np.all(wrongq[~mask]==0)),'event_endpoints_zero':bool(q[i[0]]==0 and q[i[-1]]==0),'wrong_erased_event_rms':rms(erase[i])}
print(json.dumps(receipt),flush=True)
assert -36<receipt['rms_dbfs']<-34 and receipt['peak_dbfs']<=-14 and receipt['clip_count']==0 and 430<a['median_Hz']<600 and a['200_1300_pct']>73 and a['largest_bin_pct']<2.5 and -30<receipt['active_dbfs']<-26
assert 10<receipt['actual_early_late_bandratio_drop_db']<16 and abs(receipt['wrong_early_late_bandratio_drop_db'])<2 and 6<receipt['actual_early_late_rms_drop_db']<11 and 5<receipt['wrong_early_late_rms_drop_db']<11 and -16<receipt['wrong_flat_color_residual_db']<-9
assert receipt['outside_event_exact_zero'] and receipt['event_endpoints_zero'] and receipt['wrong_erased_event_rms']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,axes=plt.subplots(2,1,figsize=(10,5),dpi=120)
axes[0].plot(t,x,lw=.55,color='#70cfdb');axes[0].axvspan(.14,.285,color='cyan',alpha=.12);axes[0].set(title='Actual original muted tap, one finite broadband gesture',ylabel='Decoded FS')
idx=np.arange(i[0]-960,i[-1]+961);axes[1].plot((idx-i[0])/sr*1000,x[idx],lw=.55,color='#70cfdb',label='Actual');axes[1].plot((idx-i[0])/sr*1000,wrong[idx],lw=.55,color='#e6b677',alpha=.6,label='Wrong static upper color');axes[1].set(title='Actual tap vs same-source static-color wrong',xlabel='Milliseconds relative to gesture start',ylabel='Decoded FS');axes[1].legend();fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
