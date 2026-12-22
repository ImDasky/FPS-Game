"""A deliberately small direct-light model. See handbook for limits and units."""
from pathlib import Path
import json,sys,numpy as np
from scipy.optimize import least_squares
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]))
from response.signals import *
from response.bridge import unpack

def spec(n,r,f0,angle):
    # View normal to reference plane. Single unit white directional source. Single-scatter only.
    theta=np.radians(angle)
    nv=n[...,2];nl=sat(n[...,0]*np.sin(theta)+nv*np.cos(theta))
    nh=sat(n[...,0]*np.sin(theta/2)+nv*np.cos(theta/2))
    a2=np.maximum(r,.04)**4
    d=a2/(np.pi*(1+(a2-1)*nh**2)**2)
    g=lambda x:2*x/(x+np.sqrt(a2+(1-a2)*x**2))
    fres=f0+(1-f0)*(1-np.cos(theta/2))**5
    return d*g(nv)*g(nl)*fres/(4*np.maximum(nv,.0001))

def fit():
    axes=np.array([0.,0.,1.])
    angles=np.array([0,8,15,29,41,54,68,79]);mask=np.array([True,False,True,True,False,True,False,True])
    reference=spec(axes,.46,.042,angles)
    samples=reference*(1+.008*np.sin(angles*3.1))
    def residual(v):return (spec(axes,*v,angles)[mask]-samples[mask])/samples[mask]
    found=least_squares(residual,[.6,.03],bounds=([.1,.005],[.95,.18])).x
    # A second pair matches the normal-incidence peak exactly, diverges elsewhere.
    wrong=[.59,.042*(.59/.46)**4]
    run=lambda v:spec(axes,*v,angles)
    test=lambda v:float(np.max(abs((run(v)/samples-1)[~mask])))
    assert abs(run(wrong)[0]-reference[0])<1e-8 and test(found)<.025 and test(wrong)>.2
    return dict(scope='Generated one-channel dielectric response. Controlled fit check, never real material evidence.',source=[.46,.042],fit=found.tolist(),reject=wrong,held_out_max_relative_error=test(found),reject_held_out_max_relative_error=test(wrong),
        rows=[dict(deg=int(a),partition='fit' if m else 'held_out',observed=float(o),predicted=float(z),wrong=float(y)) for a,m,o,z,y in zip(angles,mask,samples,run(found),run(wrong))])
def filter_trial(f):
    # Fixed 512x512 patch chosen before testing. Compare mean shaded radiance to shading mip data.
    root=P/'inputs'/f
    a=unpack(dict(base_png=root/'color1.png',normal_png=root/'normal1.png',pack_png=root/'pack1.png'))
    y,x=(200,600) if f=='brick' else (80,100)
    series=[]
    for phase in [0,.5]:
        for level in (1,3,4):
            shift=int(2**level*phase)
            p={k:v[y+shift:y+512+shift,x+shift:x+512+shift] for k,v in a.items()}
            # Isolate the normal and roughness filter. Use a common dielectric lobe even on the metal control.
            for angle in [0,32,65]:
                truth=spec(p['normal'],p['roughness'],.04,angle)
                raw=p['roughness'];q=p
                for _ in range(level):
                    q=mip(q);truth=mean2(truth);raw=mean2(raw)
                baseline=spec(q['normal'],raw,.04,angle)
                amended=spec(q['normal'],q['roughness'],.04,angle)
                error=lambda a:float(abs(a-truth).mean())
                series.append(dict(level=level,offset_texels=shift,phase=phase,angle=angle,raw_mae=error(baseline),adjusted_mae=error(amended)))
    return dict(crop_xy=[x,y],scope='Local 512-pixel patches. Average absolute direct specular error for a constant dielectric F0. No diffuse, film, conductor or engine filtering.',
                wins=sum(v['adjusted_mae']<v['raw_mae'] for v in series),trials=len(series),rows=series)
if __name__=='__main__':print(json.dumps(dict(control=fit(),brick=filter_trial('brick'),metal=filter_trial('metal')),indent=2))
