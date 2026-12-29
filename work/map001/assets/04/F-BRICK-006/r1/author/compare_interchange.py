"""Compare each recovered source mesh to the separately stored GLB. Resolve GLB node quaternion; join the split GLB vertices by position to the authored indexed OBJ; compare oriented triangle identity and its UV/normal values, not just an AABB or number of faces."""
import json,struct,hashlib,os
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
p=Path(__file__).resolve().parents[1];gb=Path(os.environ.get('WYNDLEY_GLB_DIR',p/'production/interchange'));report={}
def read_obj(path):
 d={'v':[],'vt':[],'vn':[],'f':[]}
 for l in path.read_text().splitlines():
  a=l.split()
  if not a or a[0]not in d:continue
  d[a[0]].append([[int(y)-1 for y in x.split('/')]for x in a[1:]]if a[0]=='f'else list(map(float,a[1:])))
 return {k:np.array(v) for k,v in d.items()}
def glb(path):
 data=path.read_bytes();n=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+n]);bt=data[28+n:];node=doc['nodes'][0];prim=doc['meshes'][node['mesh']]['primitives'][0];assert len(doc['meshes'][node['mesh']]['primitives'])==1
 def get(ii):
  a=doc['accessors'][ii];b=doc['bufferViews'][a['bufferView']];ty={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];size=np.dtype(ty).itemsize
  return np.ndarray((a['count'],m),dtype=ty,buffer=bt,offset=a.get('byteOffset',0)+b.get('byteOffset',0),strides=(b.get('byteStride',size*m),size)).copy()
 A=prim['attributes'];R=Rotation.from_quat(node.get('rotation',[0,0,0,1]));assert 'matrix'not in node
 return R.apply(get(A['POSITION'])*node.get('scale',[1,1,1]))+node.get('translation',[0,0,0]),R.apply(get(A['NORMAL'])),get(A['TEXCOORD_0']),get(prim['indices']).reshape(-1,3)
for k in ['Near','Far']:
 stem='SM_URB_Thornebay_'+k;d=read_obj(p/'production/meshes'/(stem+'.obj'));q,n,t,ix=glb(gb/(stem+'.glb'));t[:,1]=1-t[:,1]
 dt,remap=cKDTree(d['v']).query(q);assert np.max(dt)<2e-7 and len(set(remap))==len(d['v']),np.max(dt)
 raw=d['f'];indexed=remap[ix]
 def ordered(f):
  i=np.argmin(f);return tuple(np.roll(f,-i)),i
 src={ordered(face[:,0])[0]:(j,ordered(face[:,0])[1])for j,face in enumerate(raw)}
 assert len(src)==len(raw)==len(ix) and len(src)==len({ordered(a)[0]for a in indexed})
 uv_err=0;norm_err=0
 for jf,face in enumerate(indexed):
  key,ir=ordered(face);j,i=src[key];a=np.roll(raw[j],-i,axis=0);b=np.roll(ix[jf],-ir)
  uv_err=max(uv_err,float(np.abs(d['vt'][a[:,1]]-t[b]).max()));dots=np.sum(d['vn'][a[:,2]]*n[b],axis=1);norm_err=max(norm_err,float(np.rad2deg(np.arccos(np.clip(dots,-1,1))).max()))
 tolerance_met=uv_err<3e-6 and norm_err<.25
 report[k]={'strict_0p25deg_and_uv_gate':tolerance_met,'input_glb_sha256':hashlib.sha256((gb/(stem+'.glb')).read_bytes()).hexdigest(),'original_glb_indexed_vertices':len(q),'original_leaf_vertices_recovered':len(d['v']),'oriented_triangle_matches':len(ix),'max_position_error_m':float(dt.max()),'max_uv_error':uv_err,'max_corner_normal_angle_degrees':norm_err}
(p/'proof/independent-glb-parity.json').write_text(json.dumps(report,indent=2)+'\n');print(report);assert all(x["strict_0p25deg_and_uv_gate"]for x in report.values()),"Source OBJ-to-GLB custom normal tolerance missed; retain the receipt and hold this revision."
