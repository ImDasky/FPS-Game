"""Static producer checks. Reassemble original component arrays and extract pulse timing on delivered PCM.
Does not attest to perceptual quality, and is not an independent review."""
from pathlib import Path
import sys;sys.dont_write_bytecode=True
import hashlib,json,wave,numpy as np
from scipy.signal import butter,sosfilt,find_peaks
from synthesize_plate_flutter import layers,SR,N
p=Path(__file__).resolve().parents[1];wav=next((p/'production/audio').glob('*.wav'))
with wave.open(str(wav),'rb') as w:assert w.getparams()[:4]==(1,2,SR,N);raw=w.readframes(N)
q=np.frombuffer(raw,'<i2');base,edge,fl,flat,valid=layers()
mix=base.copy();mix+=np.multiply(edge,fl);gain=10**(-11/20)/np.max(np.abs(mix))
expect=np.rint(mix*gain*32767).astype('<i2');bad=np.rint((base+flat*edge)*gain*32767).astype('<i2')
assert np.array_equal(expect,q)
def analyze(z):
    sig=sosfilt(butter(6,[1900,6600],btype='bandpass',fs=SR,output='sos'),z.astype(float)/32768)
    # 1 ms block energy; 5 ms smoothing removes waveform-period peaks. Normalize the sustained
    # window with a 41 ms moving floor so radial decay doesn't masquerade as pulse variation.
    e=np.mean(sig.reshape(-1,48)**2,axis=1);short=np.convolve(e,np.ones(5)/5,mode='same')
    base=np.convolve(e,np.ones(41)/41,mode='same');window=(np.arange(len(e))>=45)&(np.arange(len(e))<=430)
    v=short/np.maximum(base,1e-12);peaks=find_peaks(v[45:431],distance=22,prominence=1.25,height=1.65)[0]+45
    return {'actual_detected_peak_times_s':(peaks/1000).tolist(),'prominent_peak_count':len(peaks),'envelope_contrast_q90_q10_db':float(10*np.log10(np.quantile(v[window],.9)/np.quantile(v[window],.1)))}
real=analyze(q);wrong=analyze(bad)
assert 7<=real['prominent_peak_count']<=13 and wrong['prominent_peak_count'] <= real['prominent_peak_count']-4
assert real['envelope_contrast_q90_q10_db']>16 and wrong['envelope_contrast_q90_q10_db']<6
r={'method':'exact source-layer reassembly plus separately coded analysis without source flutter phase: corrected for coarse decay, detect high-band pulse envelope in actual PCM and same-source fixed-weight control','samples_exact':N,'max_abs_sample_delta':int(np.max(np.abs(q.astype(int)-expect.astype(int)))),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'wav_sha256':hashlib.sha256(wav.read_bytes()).hexdigest(),'actual':real,'wrong_static':wrong,'wrong_static_pcm_sha256':hashlib.sha256(bad.tobytes()).hexdigest(),'independent_review':'root required'}
(p/'evidence/raw-reconstruction.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
