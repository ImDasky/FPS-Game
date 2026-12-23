"""Urban Conflict 001 original SFX: a handful of tiny glassy contacts settles on a hard floor.
Editable sound-design composition; no field recordings, physical equipment or real fracture model.
Run with python3 and numpy, matplotlib; imported from a self-contained native Godot fixture.
"""
import hashlib,json,wave
from pathlib import Path
import numpy as np
SR=48000;D=.845;N=round(SR*D);SEED=611810
# Slots in a diminishing cascade. Each prerecorded-in-memory gesture keeps its own edit and mix.
ONSETS=np.array([.0025,.218,.389,.529,.619,.677,.72])
LENGTHS=[.179,.143,.114,.069,.045,.036,.103]
GAINS=[1.,.76,.61,.48,.355,.276,.176]
BODIES=[2420,3119,2180,2857,3229,2635,3518]
def gestures():
    rng=np.random.default_rng(SEED);result=[]
    for k,(dur,amp,root) in enumerate(zip(LENGTHS,GAINS,BODIES)):
        size=round(dur*SR);t=np.arange(size)/SR;u=t/dur
        f=np.fft.rfftfreq(size,1/SR)
        # Filtered keyed rough-edge chatter, not a continuous noise bed.
        edge=(1-np.exp(-(f/(850+95*k))**5))*np.exp(-(f/10700)**4)
        edge*=.28+np.exp(-((f-(4270-55*k))/2030)**2)+.43*np.exp(-((f-7400)/1500)**2)
        z=(rng.normal(size=len(f))+1j*rng.normal(size=len(f)))*edge;z[0]=0
        noise=np.fft.irfft(z,size);noise/=np.sqrt(np.mean(noise**2))
        grit=.34*noise*np.exp(-t/(.009+.0014*(k%3)))*(1+.36*np.sin(t*2*np.pi*(77+9*k)))
        if k==0:
            # A very short irregular scuff sits behind the first speck. It does not recur.
            grit+=.091*noise*np.sin(t*2*np.pi*48+.46*np.sin(t*2*np.pi*37))**2*np.exp(-((t-.027)/.018)**2)
        modal=np.zeros(size)
        for m,(r,g,l) in enumerate([(1,.46,.30),(1.477,.26,.187),(2.165,.15,.12),(2.876,.10,.099),(.528,.095,.105)]):
            detune=rng.uniform(-.014,.014);phase=rng.uniform(-np.pi,np.pi)
            modal+=g*np.sin(2*np.pi*(r*root*(1+detune)*t+.008*np.sin(2*np.pi*(11+k)*t))+phase)*np.exp(-u/l)
        attack=np.sin(.5*np.pi*np.clip(t/(.00095+.00006*k),0,1))**2
        tail=np.sin(.5*np.pi*np.clip((size-1-np.arange(size))/(SR*.004),0,1))**2
        s=amp*(grit+modal)*attack*tail;s[0]=s[-1]=0;result.append(s)
    return result
def compose(touch,times):
    y=np.zeros(N)
    for x,st in zip(touch,times):
        i=round(float(st)*SR);y[i:i+len(x)]+=x
    return y
def db(v):return float(20*np.log10(max(float(v),1e-15)))
def main():
    root=Path(__file__).resolve().parents[1];out=root/'production/audio/SFX_URB_SettlingGlass_003.wav'
    touch=gestures();y=compose(touch,ONSETS)
    # Wrong: same seven complete contact samples, amplitude, order and authored gain. Only time grid regular.
    wrong_onsets=np.linspace(ONSETS[0],ONSETS[-1],len(ONSETS))
    wrong=compose(touch,wrong_onsets)
    gain=10**(-29/20)/np.sqrt(np.mean(y*y))
    q=np.rint(y*gain*32767).astype('<i2');bad=np.rint(wrong*gain*32767).astype('<i2')
    assert abs(y*gain).max()<.93 and abs(wrong*gain).max()<.93
    with wave.open(str(out),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(q.tobytes())
    with wave.open(str(out),'rb') as w:
        assert w.getparams()[:4]==(1,2,SR,N);raw=w.readframes(N)
    a=np.frombuffer(raw,'<i2').astype(float)/32768
    # Inspect decoded attack clusters. Explicit windows encompass a whole isolated gesture each.
    rows=[];mask=np.zeros(N,bool);first_indices=[]
    for i,chunk in zip(np.rint(ONSETS*SR).astype(int),touch):
        segment=a[i:i+len(chunk)];mask[i:i+len(chunk)]=True
        peak=np.abs(segment).max();cross=int(np.flatnonzero(np.abs(segment)>peak*.1)[0])+i
        rows.append([int(i),len(chunk),int(cross),round(db(peak),4),round(db(np.sqrt(np.mean(segment**2))),4)])
        first_indices.append(cross)
    read_diffs=np.diff(first_indices)/SR
    f=np.fft.rfftfreq(N,1/SR);spec=np.abs(np.fft.rfft(a))**2;spec/=spec.sum()
    rect={'asset':'N-GLASS_BREAK-003','seed':SEED,'rate':SR,'bits':16,'channels':1,'frames':N,'duration_s':D,'loop':False,
      'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),
      'rms_dbfs':db(np.sqrt(np.mean(a*a))),'peak_dbfs':db(np.abs(a).max()),'clip_count':int(np.sum(abs(q.astype('i4'))>=32767)),
      'event_rows_start_frames_10pct_onset_peakdb_rmsdb':rows,'actual_onset_intervals_ms':(read_diffs*1000).tolist(),
      'wrong_equal_grid_intervals_ms':(np.diff(wrong_onsets)*1000).tolist(),'actual_early_late_interval_ratio':float(read_diffs[:2].mean()/read_diffs[-2:].mean()),
      'wrong_interval_ratio':1.,'actual_first_last_peak_drop_db':rows[0][3]-rows[-1][3],'exact_silent_samples_in_gaps':int((~mask).sum()),
      'outside_events_exact_zero':bool(np.all(q[~mask]==0)),'actual_centroid_Hz':float(np.sum(f*spec)),'1k_10k_percent':float(100*spec[(f>1000)&(f<10000)].sum()),
      'actual_body_sha256':[hashlib.sha256(np.rint(x*gain*32767).astype('<i2').tobytes()).hexdigest() for x in touch],
      'wrong_equal_grid_pcm_sha256':hashlib.sha256(bad.tobytes()).hexdigest(),'wrong_residual_db_rel':db(np.linalg.norm(q.astype(float)-bad)/np.linalg.norm(q)),
      'design':'Seven unequal finite gritty-and-glassy contacts; pitch, duration, bandwidth and level shaped per gesture. Wrong equal grid retains all seven exact authored gesture arrays; some overlap only in the wrong control.'}
    assert rect['outside_events_exact_zero'] and rect['exact_silent_samples_in_gaps']>5000 and rect['clip_count']==0 and abs(rect['rms_dbfs']+29)<.02
    assert rect['actual_early_late_interval_ratio']>3.2 and np.all(np.diff(read_diffs)<0) and rect['actual_first_last_peak_drop_db']>10 and rect['1k_10k_percent']>90
    (root/'evidence/audio-samples.json').write_text(json.dumps(rect,indent=2)+'\n')
    import matplotlib;matplotlib.use('Agg');from matplotlib import pyplot as plt
    tt=np.arange(N)/SR
    fig,ax=plt.subplots(2,1,figsize=(9,4.4),dpi=125,layout='constrained')
    fig.suptitle('N-GLASS_BREAK-003  |  actual PCM, seven settling contacts')
    ax[0].plot(tt,a,color='#315b77',lw=.6)
    ax[0].vlines(ONSETS,-.02,-.01,color='#b14932');ax[0].set_ylabel('PCM amplitude');ax[0].set_xlim(0,D)
    ax[1].semilogy(np.arange(1,7),read_diffs*1000,'o-',label='Decoded contact spacing',color='#315b77')
    ax[1].plot(np.arange(1,7),np.diff(wrong_onsets)*1000,'x--',label='Equal-grid counterexample',color='#b14932')
    ax[1].set(ylabel='Spacing (ms)',xlabel='Gap between successive contacts',xticks=range(1,7));ax[1].legend()
    fig.savefig(root/'evidence/waveform.png');plt.close(fig)
    print(json.dumps(rect))
if __name__=='__main__':main()
