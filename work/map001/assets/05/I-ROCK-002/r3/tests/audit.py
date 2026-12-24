from pathlib import Path
import json,collections,itertools,hashlib
from scipy.spatial import ConvexHull
import numpy as np
r=Path(__file__).resolve().parents[1];data=(r/'runtime/native-meshes.json').read_bytes();d=json.loads(data);out={}
for key,z in d.items():
    m={};rem=[];p=[];V=np.array(z['p'])
    for v in V:
        k=tuple(np.rint(v*1e6).astype('int'))
        if k not in m:m[k]=len(m);p.append(v)
        rem.append(m[k])
    parents=list(range(len(p)));edges=collections.Counter();signed=collections.Counter();faces=[]
    def top(i):
        while i!=parents[i]:parents[i]=parents[parents[i]];i=parents[i]
        return i
    for i in range(0,len(z['idx']),3):
        a,b,c=[rem[j] for j in z['idx'][i:i+3]]
        faces.append((a,b,c))
        for v,w in [(a,b),(b,c),(c,a)]:
            edge=tuple(sorted([v,w]));edges[edge]+=1;signed[edge]+=1 if v<w else -1;parents[top(w)]=top(v)
    by=collections.defaultdict(list);ff=collections.defaultdict(list)
    for i,v in enumerate(p):by[top(i)].append(v)
    for f in faces:ff[top(f[0])].append(f)
    shells=[];volumes=[];bounds=[]
    for k,g in by.items():
        vv=np.array(g);xz=vv[:,[0,2]];shells.append(xz[ConvexHull(xz).vertices])
        vertices=np.array(p)[ff[k]]
        volume=-np.einsum('ij,ij->i',vertices[:,0],np.cross(vertices[:,1],vertices[:,2])).sum()/6
        volumes.append(float(volume));bounds.append([vv.min(0).tolist(),vv.max(0).tolist()])
    separations=[]
    for i,j in itertools.combinations(range(len(shells)),2):
        a,b=shells[i],shells[j];axes=np.concatenate([np.roll(a,-1,axis=0)-a,np.roll(b,-1,axis=0)-b])
        axes=axes[:,::-1]*np.array([-1,1]);axes/=np.linalg.norm(axes,axis=1)[:,None]
        ap,bp=a@axes.T,b@axes.T;gap=float(np.maximum(ap.min(0)-bp.max(0),bp.min(0)-ap.max(0)).max())
        separations.append({'shells':[i,j],'convex_hull_projected_positive_separating_gap_m':gap})
    result={'components':len(shells),'edge_counts':dict(collections.Counter(edges.values())),'opposing_pair_errors':sum(v!=0 for v in signed.values()),'signed_outward_volumes':volumes,'bounds':bounds,'projected_nonoverlap':separations}
    result['pass']=len(shells)==3 and set(edges.values())=={2} and result['opposing_pair_errors']==0 and min(volumes)>0 and all(a['convex_hull_projected_positive_separating_gap_m']>.002 for a in separations)
    out[key]=result
proof={'asset':'I-ROCK-002 R3 narrow wedge candidate','exact_native_readback_sha256':hashlib.sha256(data).hexdigest(),'scope':'Actual native visual closed vertex topology after 1um positional weld and conservative convex XY separation. Separation of projected convex hulls rules out interpenetrating different rock components; no real geology/structural simulation or detector of within-shell self intersections claimed.','lods':out,'pass':all(i['pass'] for i in out.values())}
(r/'evidence/topology.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps({k:(v['edge_counts'],v['opposing_pair_errors'],[round(a['convex_hull_projected_positive_separating_gap_m'],4) for a in v['projected_nonoverlap']],v['signed_outward_volumes'],v['pass']) for k,v in out.items()}));raise SystemExit(0 if proof['pass'] else 1)
