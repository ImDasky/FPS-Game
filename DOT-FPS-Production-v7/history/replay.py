"""Order-sensitive masks in the [0,1] domain. Transport and material shading have their own solvers."""
import numpy as np
from quality import require
def run(events,fields,protected,omit=()):
    require(protected.dtype.kind=='b' and protected.ndim==2,'Bad protection plane')
    seen=set();absent=set(omit);outputs={};last=-1
    for e in events:
        k=e['id'];t=e['tick']
        require(k and k not in seen and type(t) is int and t>last and set(e['parents'])<=seen,'Invalid chronology')
        seen.add(k);last=t
        if k in absent or absent.intersection(e['parents']):
            absent.add(k);continue
        layer=e['layer'];op=e['op']
        require(op in ('add','remove','set'),'Unknown operation')
        a=fields[e['field']]
        require(a.shape==protected.shape and a.dtype.kind=='f' and np.isfinite(a).all() and a.min()>=0 and a.max()<=1,'Invalid field')
        require(not a[protected].any(),'Forbidden change')
        prev=outputs.get(layer,np.zeros_like(a))
        outputs[layer]=prev+(1-prev)*a if op=='add' else prev*(1-a) if op=='remove' else a.copy()
    require(absent<=seen,'Unknown disabled event')
    return outputs
def matches(patches):
    """Contrast-normalized, registered, equal-size scalar crops. Constant regions are uninformative."""
    keys=sorted(patches)
    a=np.stack([patches[k] for k in keys]).reshape(len(keys),-1).astype('d')
    require(len(keys)>1 and np.isfinite(a).all(),'Invalid crops')
    a-=a.mean(1,keepdims=True);scale=np.linalg.norm(a,axis=1,keepdims=True)
    require((scale>1e-8).all(),'Constant crop')
    a/=scale
    corr=a@a.T;corr[np.tril_indices(len(keys))]=-2
    i,j=np.unravel_index(corr.argmax(),corr.shape)
    return dict(pair=[keys[i],keys[j]],score=float(corr[i,j]),windows=len(keys))
