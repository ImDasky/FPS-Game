"""Recompute topology and float32 vertices and compare against the reopened Blender file."""
from pathlib import Path
import numpy as np, json, hashlib
from collections import Counter
if __package__:from .terrain import *
else:from terrain import *
R=Path(__file__).resolve().parent/'records'
def mesh(v,f):
    h=hashlib.sha256()
    for a in (np.asarray(v,'f')*.001,np.asarray(f,'i'),np.arange(len(f),dtype='i')*4):h.update(a.tobytes())
    return h.hexdigest()
def run():
    doc=json.loads((R/'candidate.json').read_text());r=doc['records']
    opening=Counter();films=Counter();missing=[];counts=Counter();flat=0;slabs=0
    for i in range(MIN,MAX):
        for j in range(ROWS):
            x,d,z,cut=sample(i,j);w=z.shape[1]
            v=np.stack([x,-d,z],2).reshape(-1,3)
            a=np.arange(x.size,dtype='i').reshape(x.shape)[:-1,:-1]
            ids=np.stack([a,a+w,a+w+1,a+1],2)
            mx=(x[1:,1:]+x[:-1,:-1])/2;md=(d[1:,1:]+d[:-1,:-1])/2
            keep=np.ones_like(mx,bool)
            for cx in SINKS:
                hole=(abs(mx-cx)<500)&(abs(md-2020)<100)
                if hole.any():opening[cx]+=int(hole.sum())
                keep&=~hole
            k=f'Paving {i} {j}';slabs+=1
            if mesh(v,ids[keep])!=r[k]['shape']:missing.append(k)
            for m,l in water(x,d,z):
                if (m&~keep).any():raise ValueError('Water crossed an opening')
                idx,inv=np.unique(ids[m].ravel(),return_inverse=True);p=v[idx].copy();p[:,2]=l
                films[mesh(p,inv.reshape(-1,4))]+=1;counts[l]+=int(m.sum())
            flat+=sum(int(m.sum()) for m,l in water(x,d,np.full(z.shape,-18.)))
    assert not missing,missing[:3]
    assert opening==Counter({x:2000 for x in SINKS})
    assert films==Counter(o['shape'] for n,o in r.items() if n.startswith('Basin film'))
    assert len(counts)==6 and flat==0 and slabs==190
    return dict(scene=doc['scene'],paving_hashes=slabs,openings=len(opening),water_objects=sum(films.values()),faces_per_level_mm=dict(sorted(counts.items())),water_faces=sum(counts.values()),flat_control_faces=flat)
if __name__=='__main__':
    a=run();print(a);(R/'ground.json').write_text(json.dumps(a,indent=2))
