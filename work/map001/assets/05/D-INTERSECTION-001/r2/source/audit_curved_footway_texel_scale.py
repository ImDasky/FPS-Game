"""Audit actual native U/V densities facing upward on the original straight footway and two curved returns. Does not infer a photographed close-up or change any asset."""
from pathlib import Path
import argparse,struct,json,hashlib
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--straight',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();data={}
def samples(f,role):
 b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);src=b[28+n:]
 def array(i):
  a=j['accessors'][i];bv=j['bufferViews'][a['bufferView']];cols={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];return np.frombuffer(src,dtype=dt,offset=bv['byteOffset']+a.get('byteOffset',0),count=a['count']*cols).reshape(-1,cols)
 idx=next((x['mesh']for x in j['nodes']if x.get('name')==role),0);pr=j['meshes'][idx]['primitives'][0];at=pr['attributes'];ix=array(pr['indices']).reshape(-1,3);xyz=array(at['POSITION'])[ix].astype(float);norm=array(at['NORMAL'])[ix].astype(float);uv=array(at['TEXCOORD_0'])[ix].astype(float);xy=xyz[:,:,[0,2]];center=xyz.mean(1);gx=xy[:,1:]-xy[:,:1];area=np.abs(np.linalg.det(gx))*.5;keep=(norm[:,:,1].min(1)>.90)&(center[:,1]>.075)&(area>2.e-7);g=gx[keep];u=uv[keep,1:]-uv[keep,:1];sv=np.linalg.svd(np.linalg.solve(g,u*2048),compute_uv=False);pos=center[keep];weight=area[keep]
 return pos,sv,weight
def stat(vals,w,p):
 ii=np.argsort(vals);vs=vals[ii];cum=np.cumsum(w[ii]);return float(vs[np.searchsorted(cum,cum[-1]*p)])
def summarize(pos,sv,w,role):
 if role=='straight':u=pos[:,0]
 else:
  z0= -1.5 if role=='SouthWalkBody'else -14.5;u=2.5-np.hypot(pos[:,0]-10.5,pos[:,2]-z0)
 ret=[]
 for lo,hi in [(.20,.60),(.60,1.40),(1.40,1.75),(1.75,2.001)]:
  sel=(u>lo)&(u<=hi);ww=w[sel];hiS=sv[sel,0];loS=sv[sel,1]
  assert len(ww)>20 and ww.sum()>.03
  ret.append({'lateral_strip_m':[lo,hi],'surface_triangles_tested':int(sel.sum()),'top_area_m2':float(ww.sum()),'area_weighted_major_px_m':stat(hiS,ww,.5),'area_weighted_minor_px_m':stat(loS,ww,.5),'median_stretch_ratio':stat(hiS/loS,ww,.5),'p95_stretch_ratio':stat(hiS/loS,ww,.95)})
 return ret
for tier in ['Near','Far']:
 d={}
 for group,name,base in [('original_straight','straight',a.straight/('D-SIDEWALK-001-'+tier+'.glb')),('south','SouthWalkBody',a.core/('CalverYard-'+tier+'.glb')),('north','NorthWalkBody',a.core/('CalverYard-'+tier+'.glb'))]:
  pos,sv,w=samples(base,name);d[group]=summarize(pos,sv,w,name)
 data[tier]=d
q={'asset':'D-INTERSECTION-001, physically measured native photo metric, not a visual grade','real_2048px_Concrete040':'Compute singular values of each actual UV Jacobian (texels/metre) for nonvertical upward stone/donor triangles, area weighted. Recessed/seam triangles and near-zero triangles excluded. Unrelated material untouched.','by_tier':data};a.out.write_text(json.dumps(q,indent=2)+'\n');print([(k,[round(r['median_stretch_ratio'],2)for r in rows])for k,rows in data['Near'].items()])
