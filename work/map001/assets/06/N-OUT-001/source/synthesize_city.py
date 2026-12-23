from pathlib import Path
import hashlib,json,wave,numpy as np
from matplotlib import pyplot as plt
root=Path(__file__).resolve().parents[1];sr=48000;duration=32;n=sr*duration;t=np.arange(n)/sr
rng=np.random.default_rng(182071);f=np.fft.rfftfreq(n,1/sr)
def noise(low,high,slope=0):
 # Circular, deterministic band-limited noise; avoids splices and isolated recognizable recordings.
 spec=(rng.normal(size=len(f))+1j*rng.normal(size=len(f)))
 env=(1-np.exp(-(f/max(low,1))**4))*np.exp(-(f/high)**3)*(np.maximum(f,1)/max(low,1))**slope
 spec*=env;spec[0]=0;spec[-1]=0
 x=np.fft.irfft(spec,n);return x/np.sqrt(np.mean(x*x))
common_lo=noise(27,135,-2);common_mid=noise(70,430,-.6);common_air=noise(320,2300,-.8);sides=[noise(110,1600,-.65),noise(110,1600,-.65)]
# Soft, non-identifiable environmental wash, no voices, weapons, alarms or instrument samples.
wash=(.91+.14*np.sin(2*np.pi*t/duration+.9)+.075*np.sin(4*np.pi*t/duration-1.2))
bed=.58*common_lo*wash+.40*common_mid+.105*common_air
def pulse(center,width):
 d=((t-center+duration/2)%duration)-duration/2
 return np.exp(-.5*(d/width)**2)
# Three differently shaped distant city-like broadband swells; not imitations of specific real vehicles.
events=[(5.4,2.2,.17,-.30),(17.5,3.1,.22,.35),(27.4,1.6,.13,-.1)]
lr=np.stack([bed+.16*sides[0],bed+.16*sides[1]],axis=1)
for center,width,loud,pan in events:
 evt=(.8*noise(60,265,-1.1)+.28*noise(220,680,-.45))*pulse(center,width)*loud
 lr[:,0]+=evt*np.sqrt(1-pan);lr[:,1]+=evt*np.sqrt(1+pan)
# Slowly turning airflow with independent high-frequency channels.
lr[:,0]+=.045*noise(650,2600,-1.3)*(1+.28*np.sin(2*np.pi*t/duration))
lr[:,1]+=.045*noise(650,2600,-1.3)*(1+.28*np.cos(2*np.pi*t/duration))
lr*=10**(-28/20)/np.sqrt(np.mean(lr**2));q=np.clip(np.rint(lr*32767),-32768,32767).astype('<i2')
dest=root/'production/audio/SFX_URB_QuietCityBed_001.wav'
with wave.open(str(dest),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(dest),'rb') as w:assert w.getnframes()==n and w.getnchannels()==2 and w.getframerate()==sr;y=np.frombuffer(w.readframes(n),'<i2').reshape(n,2).astype(float)/32768
rms=lambda a:np.sqrt(np.mean(a*a,axis=0))
db=lambda a:20*np.log10(np.maximum(a,1e-9))
seam=np.abs(y[0]-y[-1]);adj=np.percentile(np.abs(np.diff(y,axis=0)),99,axis=0)
neg=y.copy();neg[n//2:n//2+960]=0
receipt={'sample_rate':sr,'duration_s':duration,'channels':2,'bits':16,'frames':n,'wav_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'pcm_payload_sha256':hashlib.sha256(q.tobytes()).hexdigest(),'rms_dbfs':db(rms(y)).tolist(),'peak_dbfs':db(np.max(abs(y),axis=0)).tolist(),'clipped_samples':int(np.sum(abs(q.astype(int))>=32767)),'stereo_correlation':float(np.corrcoef(y.T)[0,1]),'seam_steps':seam.tolist(),'normal_adjacent_p99':adj.tolist(),'baseline_20ms_window_rms':rms(y[n//2:n//2+960]).tolist(),'planted_silent_splice_20ms_rms':rms(neg[n//2:n//2+960]).tolist(),'source':'Original synthesized fictional diffuse urban environmental bed, seed182071, no samples, voices, operational sounds or third-party recordings.','scope':'Digital loop and source checks, not actual audio device audition.'}
assert receipt['clipped_samples']==0 and np.all(seam<=adj) and .4<receipt['stereo_correlation']<.995 and np.all(rms(y[n//2:n//2+960])>.004)
(root/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2))
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(11,6.5),dpi=125)
for i in range(2):
 ax[i].plot(t[::32],y[::32,i],lw=.4,color=['#70cfdb','#e6b677'][i]);ax[i].set(ylabel='FS amp',title=['Left','Right'][i]);ax[i].grid(alpha=.2)
N=960
for i in range(2):ax[2].plot(np.arange(-N,N)/sr*1000,np.r_[y[-N:,i],y[:N,i]],lw=.7,color=['#70cfdb','#e6b677'][i])
ax[2].axvline(0,color='white',ls=':');ax[2].set(title='Actual loop join (decoded left/right)',xlabel='ms relative to wrap');ax[2].grid(alpha=.2)
fig.tight_layout();fig.savefig(root/'evidence/waveform.png')
print(json.dumps(receipt))
