"""Producer-side static QA. Reconstruct exact PCM from untouched deterministic event source,
then measure decoded onset geometry using only the delivered WAV. Independent review is external.
"""
from pathlib import Path
import os,sys,hashlib,json,wave
import numpy as np
sys.dont_write_bytecode=True
from synthesize_settling_glass import SR,N,ONSETS,gestures,compose
p=Path(__file__).resolve().parents[1];path=next((p/'production/audio').glob('*.wav'))
with wave.open(str(path),'rb') as w:assert w.getparams()[:4]==(1,2,SR,N);raw=w.readframes(N)
q=np.frombuffer(raw,'<i2');parts=gestures()
# Deliberately separate direct slice placement, using same original gesture generator.
y=np.zeros(N);wrong=np.zeros(N);wrong_t=np.linspace(ONSETS[0],ONSETS[-1],len(ONSETS))
for idx,s in enumerate(parts):
    start=round(ONSETS[idx]*SR);end=start+s.size;assert np.count_nonzero(y[start:end])==0
    y[start:end]=s
    start=round(wrong_t[idx]*SR);wrong[start:start+s.size]+=s
gain=10**(-29/20)/np.sqrt(np.mean(y*y))
rebuild=np.rint(y*gain*32767).astype('<i2')
bad=np.rint(wrong*gain*32767).astype('<i2')
assert np.array_equal(q,rebuild)
# No source timestamps used in the following onset detector: join near-silences <1 ms,
# split seven full gestures on at least 2 ms of quantized silence; clipping is not assumed.
active=np.flatnonzero(q!=0);spl=np.split(active,np.flatnonzero(np.diff(active)>=.002*SR)+1)
assert len(spl)==7
onset=[];met=[]
for r in spl:
    segment=q[r[0]:r[-1]+1].astype(float)/32768;delta=int(np.flatnonzero(np.abs(segment)>.1*np.abs(segment).max())[0])
    onset.append(int(r[0]+delta));met.append({'first':int(r[0]),'last':int(r[-1]),'peak':float(abs(segment).max()),'energy':float(np.sum(segment**2))})
dt=np.diff(onset)/SR
assert np.all(np.diff(dt)<0) and dt[:2].mean()/dt[-2:].mean()>3.2
assert met[0]['peak']>3*met[-1]['peak'] and all(a['energy']>b['energy'] for a,b in zip(met,met[1:]))
rec={'method':'deterministic source-gesture rerender in memory, separate integer assembly; plus independent-of-onset-data analysis of delivered WAV. Producer validation, not independent reviewer.','samples_exact':N,'max_abs_sample_delta':int(np.max(np.abs(rebuild.astype(int)-q.astype(int)))),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'wav_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'wrong_equal_grid_pcm_sha256':hashlib.sha256(bad.tobytes()).hexdigest(),'decoded_event_peaks_and_energies':met,'decoded_intervals_ms':(1000*dt).tolist(),'decoded_interval_ratio':float(dt[:2].mean()/dt[-2:].mean()),'quantized_zero_count':int((q==0).sum()),'independent_review':'root required'}
(p/'evidence/raw-reconstruction.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec))
