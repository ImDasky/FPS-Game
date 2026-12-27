"""Bidirectional distances of every geometric vertex to genuine matched counterpart triangles. Candidate-set search gives conservative upper bounds, not falsely exhaustive nearest distances."""
import argparse,json,struct,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
a=argparse.ArgumentParser();a.add_argument('--dense',required=True,type=Path);a.add_argument('--chosen',required=True,type=Path);a.add_argument('--out',required=True,type=Path);k=a.parse_args()
def read(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);off=28+n
 def a(i):
  ac=j['accessors'][i];v=j['bufferViews'][ac['bufferView']];d={5126:'<f4',5125:'<u4',5123:'<u2'}[ac['componentType']];n={'SCALAR':1,'VEC3':3}[ac['type']];return np.frombuffer(b,d,count=ac['count']*n,offset=off+v['byteOffset']).reshape(-1,n)
 return {node['name']:[(a(p['attributes']['POSITION']).astype(np.float64),a(p['indices']).reshape(-1,3))for p in j['meshes'][node['mesh']]['primitives']]for node in j['nodes']}
def upper(vs,ref,idx):
 # Vertex-only distances miss flat retessellated regions. Include nearest triangle centroids AND all faces touching nearest actual geometric vertices.
 vs=np.unique(vs,axis=0);rf=ref[idx];ctr=rf.mean(axis=1);tree=cKDTree(ctr);uniq,iv=np.unique(ref,axis=0,return_inverse=True);vt=cKDTree(uniq);incident=[[]for q in uniq]
 for i,t in enumerate(iv[idx]):
  for ix in t:incident[ix].append(i)
 mx=0.;scores=[];worst=None;refined=0
 def calc(p,tri):
  A,B,C=tri[:,:,0],tri[:,:,1],tri[:,:,2];U=B-A;V=C-A;D=p[:,None,:]-A;W=np.cross(U,V);qn=(W*W).sum(axis=-1);t=((D*W).sum(axis=-1)/np.maximum(qn,1e-30));proj=D-t[:,:,None]*W
  ru=(np.cross(proj,V)*W).sum(axis=-1)/np.maximum(qn,1e-30);rv=(np.cross(U,proj)*W).sum(axis=-1)/np.maximum(qn,1e-30);inside=(ru>=-1e-10)&(rv>=-1e-10)&(ru+rv<=1+1e-10)
  sd=t*t*qn;sd[~inside]=np.inf
  for a,b in [(A,B),(B,C),(C,A)]:
   H=b-a;w=p[:,None,:]-a;tv=np.clip((H*w).sum(axis=-1)/np.maximum((H*H).sum(axis=-1),1e-30),0,1);delta=w-tv[:,:,None]*H;sd=np.minimum(sd,(delta*delta).sum(axis=-1))
  return np.sqrt(sd.min(axis=1))
 for i in range(0,len(vs),256):
  p=vs[i:i+256];ii=tree.query(p,k=min(16,len(ctr)))[1];_,vv=vt.query(p,k=min(3,len(uniq)));others=[sum([incident[int(x)]for x in v],[])for v in vv];w=max(len(q)for q in others)
  sheet=np.column_stack([ii,np.array([x+[x[0]]*(w-len(x))for x in others],int)]);dist=calc(p,rf[sheet])
  # Coarse centroids can overlook a long, coplanar underside triangle. Any preliminary bound >0.45 mm gets exhaustive all-triangle evaluation.
  for k0 in np.where(dist>.00045)[0]:dist[k0]=min(calc(p[k0:k0+1],section[None])[0]for section in np.array_split(rf,max(1,len(rf)//1800)));refined+=1
  scores.extend(dist.tolist())
  im=int(np.argmax(dist))
  if dist[im]>mx:mx=float(dist[im]);worst=p[im].tolist()
 return {'unique_points':len(vs),'exhaustive_rechecks_over_0.45mm':refined,'maximum_upper_distance_mm':mx*1000,'p99_mm':float(np.percentile(scores,99))*1000,'worst_point_m':worst}
out={'method':'For each actual unique position on each corresponding material, true point-to-triangle upper distance to a concrete point on the other mesh; all vertices in both directions, with exhaustive all-triangle evaluation of any provisional result larger than 0.45mm; not interpolated continuous Hausdorff or GPU proof.','tiers':{}}
for t in ['Near','Far']:
 a=read(k.dense/('PalmerTurn-'+t+'.glb'));b=read(k.chosen/('PalmerTurn-'+t+'.glb'));rows={}
 for role in a:
  li=[]
  for (aa,af),(bb,bf)in zip(a[role],b[role]):li.append({'original_to_optimized':upper(aa,bb,bf),'optimized_to_original':upper(bb,aa,af)})
  rows[role]=li
 out['tiers'][t]=rows;print(t,max(val['maximum_upper_distance_mm']for m in rows.values()for s in m for val in s.values()),flush=True)
k.out.write_text(json.dumps(out,indent=2)+'\n')
