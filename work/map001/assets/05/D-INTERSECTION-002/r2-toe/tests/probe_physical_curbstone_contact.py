"""Independent native GLB vertical ray check around actual flush curb edge. Measurements of render geometry, distinct from simplified continuous gameplay collision."""
from pathlib import Path
import struct,json,sys
import numpy as np
r=Path(sys.argv[1]);result={}
def glb(f):
 b=f.read_bytes();L=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+L]);data=b[28+L:]
 def fetch(k,n):
  a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];return np.frombuffer(data,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n).astype(float if n>1 else int)
 tris=[]
 for mesh in j['meshes']:
  for p in mesh['primitives']:tris.append(fetch(p['attributes']['POSITION'],3)[fetch(p['indices'],1).ravel().reshape(-1,3)])
 return np.concatenate(tris)
def top(tri,xz):
 uv=tri[:,:,[0,2]];a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0];p=xz-uv[:,0];det=a[:,0]*b[:,1]-a[:,1]*b[:,0];take=np.abs(det)>1.e-10
 a,b,p,det,ts=a[take],b[take],p[take],det[take],tri[take];u=(p[:,0]*b[:,1]-p[:,1]*b[:,0])/det;v=(a[:,0]*p[:,1]-a[:,1]*p[:,0])/det;good=(np.minimum(u,v)>=-1.e-7)&(u+v<=1.+1.e-7)
 if not good.any():return None
 y=ts[:,0,1]+(ts[:,1,1]-ts[:,0,1])*u+(ts[:,2,1]-ts[:,0,1])*v;return float(max(y[good]))
for tier in ['Near','Far']:
 t=glb(r/'production'/f'HenshawCorner-{tier}.glb');rows=[]
 for f in np.linspace(.20,.8,19):
  x=np.array([4+2*f,6-2*f]);m=np.array([1-(2-np.sqrt(2))*.5*f*2, np.sqrt(2)-1+(2-np.sqrt(2))*f]);# exact north-east diagonal interpolation in artist mesh
  m=np.array([1+f*(np.sqrt(2)-2),np.sqrt(2)-1+f*(2-np.sqrt(2))])
  for q in [.001,.004,.008,.015,.027,.054,.115]:
   h=top(t,x+q*m);rows.append({'diag_fraction':float(f),'curb_depth_m':q,'visible_highest_surface_m':h})
 lows=[v for v in rows if v['visible_highest_surface_m'] is not None];none=sum(v['visible_highest_surface_m']is None for v in rows);under=sum(v['visible_highest_surface_m']<-.003 for v in lows);result[tier]={'sample_count':len(rows),'missed_visible_top':none,'more_than_3mm_negative_top':under,'minimum_top_m':min(v['visible_highest_surface_m']for v in lows),'samples':rows}
p=r/'evidence/independent-physical-visual-curb-toe.json';p.write_text(json.dumps(result,indent=2)+'\n');print({k:{s:v for s,v in x.items()if s!='samples'}for k,x in result.items()})
