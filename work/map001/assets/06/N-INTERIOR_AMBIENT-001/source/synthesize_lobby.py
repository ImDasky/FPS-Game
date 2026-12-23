from pathlib import Path
import numpy as np,hashlib,json,wave
from matplotlib import pyplot as plt
root=Path(__file__).resolve().parents[1];sr=48000;n=24*sr;t=np.arange(n)/sr;f=np.fft.rfftfreq(n,1/sr);rng=np.random.default_rng(7229)
def band(lo,hi,r=0):
 spec=(rng.normal(size=len(f))+1j*rng.normal(size=len(f)))*(1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**4)*(np.maximum(f,1)/lo)**r
 spec[0]=0;spec[-1]=0;x=np.fft.irfft(spec,n);return x/np.sqrt(np.mean(x*x))
# Quiet diffuse air in a sheltered fictional room, not a machine/equipment recording.
common=.28*band(55,260,-.45)+.54*band(135,780,-.30)+.18*band(420,1850,-.18)
room_mod=1+.07*np.sin(2*np.pi*t/24+.3)+.04*np.sin(2*np.pi*t/8-1)
lr=np.stack([common*room_mod+.26*band(110,1250,-.2),common*room_mod+.26*band(110,1250,-.2)],axis=1)
# Two broad barely perceptible acoustic swells, with soft circular envelopes, no discrete clicks.
for center,width,p in [(7,2.4,-.15),(18,3.0,.12)]:
 dist=((t-center+12)%24)-12;evt=.07*band(180,950,-.35)*np.exp(-.5*(dist/width)**2)
 lr[:,0]+=evt*(1-p);lr[:,1]+=evt*(1+p)
lr*=10**(-31/20)/np.sqrt(np.mean(lr**2));q=np.clip(np.rint(lr*32767),-32768,32767).astype('<i2')
p=root/'production/audio/SFX_URB_QuietLobby_001.wav'
with wave.open(str(p),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(q.tobytes())
with wave.open(str(p),'rb') as w:y=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(n,2).astype(float)/32768
rms=lambda a:np.sqrt(np.mean(a*a,axis=0));db=lambda a:20*np.log10(np.maximum(a,1e-9));seam=abs(y[0]-y[-1]);adj=np.percentile(abs(np.diff(y,axis=0)),99,axis=0)
neg=y.copy();neg[n//2:n//2+960]=0
sp=np.abs(np.fft.rfft(y.mean(axis=1)))**2
receipt={'wav_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'pcm_payload_sha256':hashlib.sha256(q.tobytes()).hexdigest(),'sample_rate':sr,'channels':2,'bits':16,'frames':n,'seconds':24,'rms_dbfs':db(rms(y)).tolist(),'peak_dbfs':db(np.max(abs(y),axis=0)).tolist(),'stereo_corr':float(np.corrcoef(y.T)[0,1]),'energy_below80Hz':float(sp[f<80].sum()/sp.sum()),'seam':seam.tolist(),'p99_adjacent':adj.tolist(),'source_rms_20ms':rms(y[n//2:n//2+960]).tolist(),'negative_silent_splice':rms(neg[n//2:n//2+960]).tolist(),'clipped':int(np.sum(abs(q.astype(int))>=32767)),'source':'Original circular digital synthesis seed 7229, no sample/voice/recording. Fictional quiet room air. Test scope: actual PCM data, not audible acoustic validation.'}
assert receipt['clipped']==0 and np.all(seam<=adj) and .3<receipt['stereo_corr']<.98 and receipt['energy_below80Hz']<.35
(root/'evidence/audio-samples.json').write_text(json.dumps(receipt,indent=2))
plt.style.use('dark_background');fig,ax=plt.subplots(3,1,figsize=(11,6),dpi=120)
for i in range(2):ax[i].plot(t[::32],y[::32,i],lw=.4,color=['#70cfdb','#e6b677'][i]);ax[i].set_title(['Left','Right'][i])
for i in range(2):ax[2].plot(np.arange(-960,960)/sr*1000,np.r_[y[-960:,i],y[:960,i]],lw=.65,color=['#70cfdb','#e6b677'][i])
ax[2].set_title('Actual decoded 20ms each side of loop');ax[2].axvline(0,color='white',ls=':');fig.tight_layout();fig.savefig(root/'evidence/waveform.png')
print(json.dumps(receipt))
