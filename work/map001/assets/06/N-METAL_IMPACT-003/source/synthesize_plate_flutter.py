"""N-METAL_IMPACT-003. Original dry decorative plate flutter; edit timing and spectral layers here.
A settling sheet-like rattle, not a sample, modeled mechanism or sound from a commercial game.
"""
import json,wave,hashlib
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
SR=48000;D=.90;N=round(D*SR);SEED=276532;T=np.arange(N)/SR
def noise(rng,f,weight):
    z=(rng.normal(size=f.size)+1j*rng.normal(size=f.size))*weight;z[0]=z[-1]=0
    x=np.fft.irfft(z,N);return x/np.sqrt(np.mean(x*x))
def layers():
    rng=np.random.default_rng(SEED);f=np.fft.rfftfreq(N,1/SR)
    def bump(h,w):return np.exp(-.5*((f-h)/w)**2)
    edge=noise(rng,f,.6*bump(1650,520)+bump(3480,810)+.44*bump(5530,1230))
    warm=noise(rng,f,bump(330,130)+.55*bump(810,185)+.17*bump(1440,280))
    finish=noise(rng,f,bump(540,210)+.85*bump(2240,630)+.3*bump(4110,910))
    t=np.maximum(T-.003,0);u=t/.538
    a=np.sin(np.pi/2*np.clip(t/.0016,0,1))**2
    release=np.sin(np.pi/2*np.clip((.538-t)/.015,0,1))**2
    window=a*release*np.exp(-3.08*u)
    # A brief low-sheet 'knock', then a slowing, uneven sequence of bright skitters.
    body=np.zeros(N)
    for hz,g,dec,phase in [(219,.44,.103,1.2),(496.4,.28,.075,.11),(728.8,.15,.055,1.30),(1139,.09,.036,-.77)]:
        body+=g*np.sin(2*np.pi*hz*t+phase+.054*np.sin(t*2*np.pi*7.2))*np.exp(-t/dec)
    body=a*release*(body+.26*warm*np.exp(-t/.024))
    cycles=29.7*t-13.6*t*t+.040*np.sin(2*np.pi*8.7*t)+.025*np.sin(2*np.pi*13.8*t+.34)
    flutter=.055+1.10*np.maximum(0,np.cos(2*np.pi*cycles))**3.65
    # The tiny last contact belongs to one event, but not to the window used to validate flutter.
    z=np.maximum(T-.579,0);end=np.sin(np.pi/2*np.clip(z/.0012,0,1))**2*np.sin(np.pi/2*np.clip((.135-z)/.016,0,1))**2
    tick=end*(.155*finish*np.exp(-z/.012)+.17*np.sin(2*np.pi*659*z+.43)*np.exp(-z/.030)+.065*np.sin(2*np.pi*2048*z)*np.exp(-z/.021))
    static=np.average(flutter,weights=window**2)
    primary=.56*edge*window
    valid=(T>=.047)&(T<=.42)
    return body+tick,primary,flutter,float(static),valid
def build():
    fixed,edge,fl,stat,valid=layers()
    actual=fixed+edge*fl;wrong=fixed+edge*stat
    gain=10**(-11/20)/np.abs(actual).max()
    assert np.abs(wrong*gain).max()<.95
    return np.rint(actual*gain*32767).astype('<i2'),np.rint(wrong*gain*32767).astype('<i2'),fl,valid
def db(x):return float(20*np.log10(max(float(x),1e-15)))
def ratio(q,fl,valid):
    # Inspect on the delivered PCM. Select plate flutter at frequencies above the low body.
    xx=q.astype(float)/32768
    x=sosfilt(butter(5,[1750,6500],btype='bandpass',fs=SR,output='sos'),xx)
    hi=valid&(fl>.81);lo=valid&(fl<.057)
    return db(np.sqrt(np.mean(x[hi]**2)/np.mean(x[lo]**2)))
def main():
    p=Path(__file__).resolve().parents[1];q,bad,fl,valid=build()
    wav=p/'production/audio/SFX_URB_PlateFlutter_003.wav'
    with wave.open(str(wav),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(q.tobytes())
    with wave.open(str(wav),'rb') as w:assert w.getparams()[:4]==(1,2,SR,N);raw=w.readframes(N)
    x=np.frombuffer(raw,'<i2');a=x.astype(float)/32768
    stopgap=(T>.548)&(T<.574);after=T>.721;tail=(T>.579)&(T<.712)
    rec={'asset':'N-METAL_IMPACT-003','design':'A damped low knock carries an uneven slowing upper sheet buzz; a separate tiny settling touch follows. Wrong keeps the full lower knock, terminal touch, noise, gain and large envelope but pins the flutter to its weighted average.','seed':SEED,'rate':SR,'channels':1,'bits':16,'duration_s':D,'frames':N,'loop':False,'sha256':hashlib.sha256(wav.read_bytes()).hexdigest(),'pcm_sha256':hashlib.sha256(raw).hexdigest(),'rms_dbfs':db(np.sqrt(np.mean(a*a))),'peak_dbfs':db(np.abs(a).max()),'clip_count':int(np.sum(abs(x.astype('i4'))>=32767)),'flutter_plateau_vs_trough_db':ratio(x,fl,valid),'wrong_static_flutter_db':ratio(bad,fl,valid),'wrong_static_pcm_sha256':hashlib.sha256(bad.tobytes()).hexdigest(),'wrong_static_residual_db_rel':db(np.linalg.norm(q.astype(float)-bad)/np.linalg.norm(q.astype(float))),'true_gap_exact_zero':bool(np.all(q[stopgap]==0)),'true_tail_peak_dbfs':db(np.abs(a[tail]).max()),'tail_exact_against_wrong':bool(np.array_equal(q[tail],bad[tail])),'post_event_exact_zero_count':int(after.sum()),'post_event_exact_zero':bool(np.all(q[after]==0))}
    assert rec['clip_count']==0 and rec['true_gap_exact_zero'] and rec['tail_exact_against_wrong'] and rec['post_event_exact_zero'] and rec['true_tail_peak_dbfs']> -36
    assert rec['flutter_plateau_vs_trough_db']>15 and abs(rec['wrong_static_flutter_db'])<3
    (p/'evidence/audio-samples.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec))
    import matplotlib;matplotlib.use('Agg');from matplotlib import pyplot as plt
    fig,ax=plt.subplots(2,1,figsize=(9,4.4),dpi=125,layout='constrained');fig.suptitle('N-METAL_IMPACT-003  |  original sheet flutter, actual PCM')
    ax[0].plot(T,a,color='#365e77',lw=.52);ax[0].set(ylabel='PCM amplitude',xlim=(0,D))
    ax[1].plot(T,bad.astype(float)/32768,color='#bf9670',lw=.55,label='Static-color control')
    ax[1].plot(T,a,color='#245b78',lw=.53,alpha=.81,label='Actual');ax[1].set(xlim=(.09,.205),xlabel='Time (seconds)',ylabel='Flutter detail');ax[1].legend()
    fig.savefig(p/'evidence/waveform.png');plt.close(fig)
if __name__=='__main__':main()
