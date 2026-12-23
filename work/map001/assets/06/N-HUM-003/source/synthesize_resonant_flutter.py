"""Original quiet fictional tonal-flutter environmental audio, not an actual equipment model or recording."""
from pathlib import Path
import hashlib,json,wave
import numpy as np
from matplotlib import pyplot as plt
p=Path(__file__).resolve().parents[1];sr=48000;D=20;n=sr*D;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(710839)
def band(lo,hi,r):
    w=(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**3)*(np.maximum(f,1)/lo)**r
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*w;z[0]=0;z[-1]=0
    x=np.fft.irfft(z,n);return x/np.sqrt(np.mean(x*x))
def bump(c,r):
    d=abs((t-c+D/2)%D-D/2)
    return np.where(d<r,(1+np.cos(np.pi*d/r))/2,0.)
pulse=.85*bump(3.8,1.6)+.62*bump(10.5,2.15)+.7*bump(16.2,1.45)
a=2*np.pi*t/D;env=.79+.06*np.sin(a+.5)+.19*pulse
p1=.55*np.sin(2*np.pi*.35*t+.2)+(.35+.75*pulse)*np.sin(2*np.pi*1.15*t-.6)
p2=.39*np.sin(2*np.pi*.25*t-.3)+(.22+.44*pulse)*np.sin(2*np.pi*.95*t+.5)
p3=.22*np.sin(2*np.pi*.40*t+.5)
noise=band(125,560,-.55)
x=env*(.68*np.sin(2*np.pi*137*t+p1)+.22*np.sin(2*np.pi*274*t+p2+.75)+.13*np.sin(2*np.pi*211.5*t+p3-1.2))+.08*noise
rms=lambda z:np.sqrt(np.mean(z*z));db=lambda z:20*np.log10(max(z,1e-15));gain=10**(-33/20)/rms(x)
q=np.rint(x*gain*32767).astype('<i2');out=p/'production/audio/SFX_URB_ResonantFlutter_003.wav'
with wave.open(str(out),'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,sr,n);raw=w.readframes(n)
y=np.frombuffer(raw,'<i2').astype(float)/32768
# Wrong static control: same carriers, original noise, same gain; only amplitude/phase modulation absent.
wrong=(.79*(.68*np.sin(2*np.pi*137*t)+.22*np.sin(2*np.pi*274*t+.75)+.13*np.sin(2*np.pi*211.5*t-1.2))+.08*noise)*gain
wq=np.rint(wrong*32767).astype('<i2');ws=wq.astype(float)/32768
power=lambda z:(lambda v:v/v.sum())(abs(np.fft.rfft(z))**2)
pw=power(y);wp=power(ws);bins=(np.isclose(f,137)|np.isclose(f,274)|np.isclose(f,211.5));cluster=(abs(f-137)<=5)|(abs(f-274)<=5)|(abs(f-211.5)<=5)
side=lambda z:100*float(z[cluster&~bins].sum()/z[cluster].sum())
wins=np.sqrt(np.mean(y.reshape(D,sr)**2,axis=1));bad=y.copy();bad[n//2:n//2+960]=0
receipt={'source':'original deterministic fictional narrow tonal flutter, seed710839; no recordings or physical equipment model','duration_s':D,'rate':sr,'channels':1,'bits':16,'frames':n,'loop_end_exclusive':n,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(rms(y)),'peak_dbfs':db(abs(y).max()),'clip_count':int(np.sum(abs(q.astype('i4'))>=32767)),'below80_pct':float(100*pw[f<80].sum()),'100_300_pct':float(100*pw[(f>=100)&(f<300)].sum()),'median_Hz':float(f[np.searchsorted(np.cumsum(pw),.5)]),'largest_bin_pct':float(100*pw.max()),'largest_bin_Hz':float(f[np.argmax(pw)]),'cluster_5Hz_pct':float(100*pw[cluster].sum()),'in_cluster_sidebands_pct':side(pw),'wrong_static_sidebands_pct':side(wp),'pulse_idle_contrast_db':db(rms(y[pulse>.5])/rms(y[pulse==0])),'1s_dynamic_db':db(np.percentile(wins,90)/np.percentile(wins,10)),'boundary_LSB':int(abs(int(q[0])-int(q[-1]))),'adjacent_p99_LSB':float(np.percentile(abs(np.diff(q.astype('i4'))),99)),'real_20ms_RMS':float(rms(y[n//2:n//2+960])),'wrong_gap_RMS':float(rms(bad[n//2:n//2+960])),'wrong_static_scope':'independently quantized same source-noise/gain/static carrier control; not another asset'}
print(json.dumps(receipt),flush=True)
assert -34<receipt['rms_dbfs']<-32 and receipt['peak_dbfs']<=-17 and receipt['clip_count']==0 and receipt['below80_pct']<1 and receipt['100_300_pct']>=90 and receipt['cluster_5Hz_pct']>=90 and 15<receipt['in_cluster_sidebands_pct']<38 and receipt['wrong_static_sidebands_pct']<3 and receipt['pulse_idle_contrast_db']>=.7 and .8<receipt['1s_dynamic_db']<3 and receipt['boundary_LSB']<=receipt['adjacent_p99_LSB'] and receipt['real_20ms_RMS']>.001 and receipt['wrong_gap_RMS']==0
(p/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2)+'\n')
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(10,7),dpi=120)
ax[0].plot(t[::20],y[::20],lw=.4);ax[0].set(title='Actual 20 s original localized resonant-flutter PCM',ylabel='Decoded amplitude')
sel=abs(f-137)<=5;ax[1].plot(f[sel],10*np.log10(np.maximum(pw[sel],1e-15)),label='Actual modulated source');ax[1].plot(f[sel],10*np.log10(np.maximum(wp[sel],1e-15)),alpha=.75,label='Wrong static control');ax[1].set(title='Measured carrier and sidebands, same-noise control',ylabel='Relative power dB');ax[1].legend()
ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[y[-960:],y[:960]],lw=.8);ax[2].axvline(0,ls=':');ax[2].set(title='Actual decoded circular loop seam',xlabel='ms relative to boundary')
fig.tight_layout();fig.savefig(p/'evidence/waveform.png');plt.close(fig)
