"""Calver R2: two actual radial stone footing joints, using the correct end-face geometry. Preserve all unaffected authored game-mesh arrays verbatim."""
from pathlib import Path
import numpy as np,struct,json,hashlib,argparse
from math import pi
sha=lambda b:hashlib.sha256(b).hexdigest()
def sm(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2*x)
def parameter(xyz):
 x,y,z=xyz.T;dx=10.5-x;dy=-z-1.5;return 2.5-np.hypot(dx,dy),y,np.arctan2(dy,dx)*8./pi
def cart(u,y,t):
 a=t*pi/8;r=2.5-u;return np.column_stack([10.5-r*np.cos(a),y,-(1.5+r*np.sin(a))])
def deform(xyz,mortar):
 u,y,t=parameter(xyz);du=np.zeros(len(y));dy=du.copy();dt=du.copy()
 for joint,a,b,nib,flip in [(1.,.0034,.0092,.0027,-1.),(3.,.0078,.0041,.0038,1.)]:
  e=t-joint;d=abs(e);front=sm((.19-u)/.165);upper=sm((y+.016)/.103)
  if mortar:
   applies=d<.014
   # Widen its actual bedding sector to the two new end faces, not a dark line painted on a solid nose.
   fac=np.clip((e+.003)/.006,0.,1.);splay=(-a*(1.-fac)+b*fac)*(.39+.61*front)*(.53+.47*upper)
   dt+=applies*splay;du+=applies*(.0095 if joint==1. else .0082)*front*sm((y+.065)/.095)
   dy-=applies*(.0034 if joint==1. else .0028)*(.15+.85*front)*sm((y-.044)/.049)
  else:
   proximity=sm((.065-d)/.062);side=np.where(e<0,-a,b);dt+=side*proximity*(.39+.61*front)*(.53+.47*upper)
   # One outside shoulder at each joint was heeled off; the opposite stone keeps its real round factory edge.
   peak=proximity*(e*flip>0)*sm((.115-u)/.105)*sm((y-.028)/.063)
   du+=nib*peak;dy-=(.0031 if joint==1. else .0024)*peak
 m=(abs(du)+abs(dy)+abs(dt))>1.e-13;out=xyz.copy();out[m]=cart(u[m]+du[m],y[m]+dy[m],t[m]+dt[m]);return out
def native(src,tier):
 raw=src.read_bytes();lens=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+lens]);data=bytearray(raw[28+lens:]);after={};diff={}
 def arr(i):
  a=j['accessors'][i];bv=j['bufferViews'][a['bufferView']];sz={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];return np.frombuffer(data,dtype=dt,count=a['count']*sz,offset=bv.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,sz)
 untouched={}
 for ni,nd in enumerate(j['nodes']):
  name=nd['name'];me=j['meshes'][nd['mesh']];pr=me['primitives'][0];attr=pr['attributes']
  before={n:sha(arr(i).tobytes())for n,i in dict(attr,indices=pr['indices']).items()}
  if name not in ['SouthCurbBody','SouthCurbJoint']:
   untouched[name]=before;continue
  m=name=='SouthCurbJoint';v=arr(attr['POSITION']);n=arr(attr['NORMAL']);tan=arr(attr['TANGENT']);v0=v.astype(float);moved=deform(v0,m);distance=np.linalg.norm(moved-v0,axis=1);active=distance>1e-8
  assert active.sum()>10 and distance.max()>.006
  # Work in assembled Godot axes, applying inverse-transpose to the actual authored split normal and transforming its tangent.
  q=v0[active];step=.000001;off=np.eye(3)*step;J=np.stack([(deform(q+a,m)-deform(q-a,m))/(2*step)for a in off],axis=2);det=np.linalg.det(J)
  assert det.min()>.18,(tier,name,float(det.min()))
  norm=np.einsum('bij,bj->bi',np.linalg.inv(J).transpose(0,2,1),n[active]);norm/=np.linalg.norm(norm,axis=1)[:,None];ta=np.einsum('bij,bj->bi',J,tan[active,:3]);ta-=norm*np.sum(norm*ta,axis=1)[:,None];ta/=np.linalg.norm(ta,axis=1)[:,None]
  n[active]=norm;tan[active,:3]=ta;v[active]=moved[active];ac=j['accessors'][attr['POSITION']];ac['min']=v.min(0).astype(float).tolist();ac['max']=v.max(0).astype(float).tolist()
  now={k:sha(arr(i).tobytes())for k,i in dict(attr,indices=pr['indices']).items()};change=sorted(k for k in before if before[k]!=now[k]);assert change==['NORMAL','POSITION','TANGENT']
  f=arr(pr['indices']).reshape(-1,3);a=v[f].astype(float);b=v0[f];da=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);db=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);l=np.linalg.norm(da,axis=1)*np.linalg.norm(db,axis=1);good=l>1e-18;dots=(da*db).sum(1)[good]/l[good];assert dots.min()>.48,(name,float(dots.min()))
  diff[name]={'changed_only':change,'moved_vertices':int(active.sum()),'max_actual_displacement_mm':float(distance.max()*1000),'min_jacobian_det':float(det.min()),'min_compared_triangle_normal_cos':float(dots.min()),'unchanged_index_UV0_UV1_hashes':{k:now[k]for k in ['indices','TEXCOORD_0','TEXCOORD_1']}}
 j['asset']['generator']='Original Map001 Calver R2, two relieved radial limestone footing ends';jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);out=struct.pack('<III',0x46546c67,2,28+len(jb)+len(data))+struct.pack('<II',len(jb),0x4e4f534a)+jb+struct.pack('<II',len(data),0x004e4942)+data;assert len(untouched)==7 and len(diff)==2;return out,{'old_sha256':sha(raw),'sha256':sha(out),'bytes':len(out),'modified_physical_roles':diff,'unchanged_array_digests_for_all_seven_other_roles':untouched}
def go():
 p=argparse.ArgumentParser();p.add_argument('--r1',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True);meta=json.loads((a.r1/'geometry-register.json').read_bytes());report={'asset':'D-INTERSECTION-001 R2','description':'South arc at original 1m and 3m end joints only: flare opposing actual stone ends and recess their real mortar. No recolor, material/UV edit, extra triangles, collision edits or route changes. North arc and center joint remain corresponding original controls.','tiers':{}}
 for tier in ['Near','Far']:
  nm='CalverYard-'+tier+'.glb';src=a.r1/nm;assert sha(src.read_bytes())==meta['tiers'][tier]['sha256'];body,rr=native(src,tier);dest=a.out/nm;dest.write_bytes(body);meta['tiers'][tier].update(bytes=len(body),sha256=sha(body));report['tiers'][tier]=rr;print(tier,len(body),sha(body),{k:[v['moved_vertices'],round(v['max_actual_displacement_mm'],2)] for k,v in rr['modified_physical_roles'].items()})
 meta['revision']='R2 on two original south return joints; preserve curved grade and all other units';(a.out/'geometry-register.json').write_text(json.dumps(meta,indent=2)+'\n');(a.out/'revision-geometry-audit.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':go()
