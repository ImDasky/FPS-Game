from pathlib import Path
import numpy as np, wave, json, hashlib
from matplotlib import pyplot as plt
root=Path(__file__).resolve().parents[1]
sr=48000; seconds=12; n=sr*seconds; t=np.arange(n)/sr
# Original periodic tones chosen as a generic fictional indoor hum, not a recording or equipment model.
x=(.54*np.sin(2*np.pi*53*t)+.27*np.sin(2*np.pi*106*t+.7)+.21*np.sin(2*np.pi*159*t+1.4)+.16*np.sin(2*np.pi*212*t+.1)+.13*np.sin(2*np.pi*265*t+2.2)+.075*np.sin(2*np.pi*318*t-.5)+.04*np.sin(2*np.pi*371*t+1.1))
env=1+.07*np.sin(2*np.pi*.25*t)+.025*np.sin(2*np.pi*(1/12)*t+.6)
# Quiet deterministic periodic broadband modulation, not a hard-spliced sample.
rng=np.random.default_rng(9314);freq=np.fft.rfftfreq(n,1/sr)
spectrum=(rng.normal(size=len(freq))+1j*rng.normal(size=len(freq)))*np.exp(-((freq-155)/85)**4)*(freq>25)*(freq<400)
spectrum[0]=0;spectrum[-1]=0
noise=np.fft.irfft(spectrum,n);noise/=np.sqrt(np.mean(noise**2))
x=x*env+.055*noise
x*=10**(-29/20)/np.sqrt(np.mean(x*x));q=np.clip(np.rint(x*32767),-32768,32767).astype('<i2')
path=root/'production/audio/SFX_URB_Electrical_Hum_001.wav'
with wave.open(str(path),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(q.tobytes())
with wave.open(str(path),'rb') as f:
 assert f.getnframes()==n and f.getnchannels()==1 and f.getframerate()==sr
 y=np.frombuffer(f.readframes(n),'<i2').astype(float)/32768
seam=abs(y[0]-y[-1]);adj=np.abs(np.diff(y))
# Known wrong 20ms silent splice after midpoint, not a live artifact.
bad=y.copy();bad[n//2:n//2+960]=0
def rms(a): return float(np.sqrt(np.mean(a*a)))
def db(a):return float(20*np.log10(max(a,1e-12)))
receipt={'source':'original procedural fictional sound design, recipe seed 9314; no samples or third-party recordings','sample_rate':sr,'channels':1,'bits':16,'frame_count':n,'duration_s':seconds,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rms_dbfs':db(rms(y)),'peak_dbfs':db(np.max(np.abs(y))),'loop_begin_frame':0,'loop_end_frame_exclusive':n,'seam_sample_step':float(seam),'normal_adjacent_step_p99':float(np.percentile(adj,99)),'seam_within_p99_adjacent':bool(seam<=np.percentile(adj,99)),'intentional_silent_splice_zero_rms':rms(bad[n//2:n//2+960]),'original_same_window_rms':rms(y[n//2:n//2+960]),'clip_count':int(np.sum(np.abs(q.astype(int))>=32767))}
assert receipt['clip_count']==0 and -32<=receipt['rms_dbfs']<=-24 and receipt['peak_dbfs']<=-6 and receipt['seam_within_p99_adjacent'] and receipt['original_same_window_rms']>.005
(root/'evidence'/'audio-samples.json').write_text(json.dumps(receipt,indent=2))
# Actual WAV-decoded waveform, not a drawn proxy: whole asset and exact wrapped seam.
plt.style.use('dark_background');fig,axes=plt.subplots(2,1,figsize=(10,5),dpi=140)
skip=16;axes[0].plot(t[::skip],y[::skip],c='#76cfdd',lw=.45);axes[0].set(title='Original electrical ambience · 12 s · mono 48 kHz PCM16',ylabel='FS amplitude');axes[0].grid(alpha=.18)
N=960;tt=np.arange(-N,N)/sr*1000;axes[1].plot(tt,np.r_[y[-N:],y[:N]],c='#f0b47d',lw=.8);axes[1].axvline(0,c='white',ls=':',lw=.8);axes[1].set(title='Actual decoded loop join',xlabel='Milliseconds relative to wrap',ylabel='FS amplitude');axes[1].grid(alpha=.18)
fig.tight_layout();fig.savefig(root/'evidence'/'waveform.png')
print(json.dumps(receipt))
