"""Production topology and scan registration QA. Reads actual source OBJ faces; not GUI or performance evidence."""
from pathlib import Path
from collections import Counter
import hashlib,json,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Delaunay
root=Path(__file__).resolve().parents[1];dirs=root/'native';expected=json.loads((dirs/'source-dimensions.json').read_text())['roles'];info={}
for k,z in expected.items():
 p=dirs/z['file'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==z['sha256'];v=[];uv=[];f=[];ft=[]
 for line in b.decode().splitlines():
  s=line.split()
  if not s:continue
  if s[0]=='v':v.append(tuple(float(x) for x in s[1:]))
  elif s[0]=='vt':uv.append(tuple(float(x) for x in s[1:]))
  elif s[0]=='f':
   f.append(tuple(int(x.split('/')[0])-1 for x in s[1:]));ft.append(tuple(int(x.split('/')[1])-1 for x in s[1:]))
 v=np.asarray(v);uv=np.asarray(uv);f=np.asarray(f);ft=np.asarray(ft)
 pairs=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);cc=Counter(map(tuple,np.sort(pairs,axis=1)));orient=Counter(map(tuple,pairs));unpaired=sum(n!=2 for n in cc.values());unwound=sum(orient[e]!=1 or orient[(e[1],e[0])]!=1 for e in cc)
 surface=.5*np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)
 ua=uv[ft[:,1]]-uv[ft[:,0]];ub=uv[ft[:,2]]-uv[ft[:,0]];ua=np.abs(ua[:,0]*ub[:,1]-ua[:,1]*ub[:,0])/2
 h=coo_matrix((np.ones(len(pairs)),(pairs[:,0],pairs[:,1])),shape=(len(v),len(v)));nc,label=connected_components(h.tocsr(),directed=False)
 volume=[]
 for ci in range(nc):
  ff=f[np.all(label[f]==ci,axis=1)];vv=np.einsum('ij,ij->i',v[ff[:,0]],np.cross(v[ff[:,1]],v[ff[:,2]])).sum()/6;volume.append(round(float(vv),9))
 assert unpaired==0 and unwound==0 and min(volume)>0 and len(ua)==z['triangles'] and min(surface)>1e-10 and min(ua)>1e-12,(k,unpaired,unwound,min(volume),min(surface),min(ua))
 r=dict(closed_connected_parts=nc,positive_solid_volumes_m3=volume,unpaired_edges=unpaired,winding_disagreements=unwound,uv_degenerate_triangles=int((ua<1e-12).sum()),zero_area_3d_triangles=int((surface<1e-10).sum()),minimum_triangle_area_m2=float(surface.min()),minimum_uv_area=float(ua.min()))
 if k.startswith('Infill'):
  fc=z['front_faces'];src=np.unique(f[:fc]);arr=v[src,2];r.update(actual_registered_face_depth_quantiles_m=[round(float(t),6) for t in np.percentile(arr,[0,1,10,25,50,75,90,99,100])],scan_datum_m=-.83,visible_surface_triangles=fc,scan_gain_mm_per_normalized_unit=60)
 info[k]=r
rep={'asset':'A-WALL-009','roles':info,'criteria':'Closed orientable seams, consistently paired directed edges, positive independent component volumes, valid nondegenerate mapped faces; physical sampled height. Not vertex-accurate collision nor a GI/GPU/performance certification.'}
out=root/'checks/source-topology-physical.json';out.write_text(json.dumps(rep,indent=2)+'\n');print('8 meshes,',sum(x['closed_connected_parts'] for x in info.values()),'closed solids; every source edge paired, all UVs nondegenerate',hashlib.sha256(out.read_bytes()).hexdigest())
