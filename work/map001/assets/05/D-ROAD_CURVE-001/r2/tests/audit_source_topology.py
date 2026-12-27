"""Independent direct GLB readback. Weld by coincident physical position only; material boundaries are kept separate unless they are continuous surface phases."""
from pathlib import Path
import struct,math,argparse,hashlib,json
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--production',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--foundation',required=True,type=Path);k=p.parse_args();reg=json.loads((k.production/'geometry-register.json').read_text());result={'tiers':{}};phi=2*math.atan(.5/4);rad=16.25
def touching_contact_predict(tier,role):
 b=(k.foundation/('D-CURB-001-'+tier+'.glb')).read_bytes();assert hashlib.sha256(b).hexdigest()==reg['inputs']['D-CURB-001-'+tier+'.glb'];n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);off=28+n;P=[];F=[];u=0
 def read(i,nc):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']];return np.frombuffer(b,dt,count=a['count']*nc,offset=off+v['byteOffset']).reshape(-1,nc)
 for pr in j['meshes'][0]['primitives']:
  pos=read(pr['attributes']['POSITION'],3);ix=read(pr['indices'],1).reshape(-1,3).astype(np.int64);P.append(pos);F.append(ix+u);u+=len(pos)
 zz,id=np.unique(np.rint(np.vstack(P).astype(np.float64)*1e7).astype(np.int64),axis=0,return_inverse=True);ff=id[np.vstack(F)];ee=np.sort(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1);edges,c=np.unique(ee,axis=0,return_counts=True)
 pred=zz[edges[c>2]].mean(axis=1)/1e7;x=pred[:,0].copy();t=-pred[:,2].copy()
 if role=='InnerCurb':x=8+x
 else:x=-x;t=4-t
 az=phi*t/4;pred[:,0]=4+rad*(1-np.cos(az))+(x-4)*np.cos(az);pred[:,2]=-(rad-(x-4))*np.sin(az);assert len(pred)==8;return pred
for f0 in sorted(k.production.glob('PalmerTurn-*.glb')):
 tier=f0.stem.split('-')[-1];b=f0.read_bytes();sz=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+sz]);off=28+sz;rows={}
 def a(i):
  ac=j['accessors'][i];v=j['bufferViews'][ac['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[ac['type']];kind={5126:'<f4',5125:'<u4',5123:'<u2'}[ac['componentType']];return np.frombuffer(b,kind,count=ac['count']*n,offset=off+v['byteOffset']+ac.get('byteOffset',0)).reshape(-1,n)
 for node in j['nodes']:
  name=node['name'];part=j['meshes'][node['mesh']]['primitives'];P=[];F=[];V=[];N=[];of=0;tex_min=5.;individual=[]
  for pr in part:
   pts=a(pr['attributes']['POSITION']);tx=a(pr['attributes']['TEXCOORD_1']);idx=a(pr['indices']).reshape(-1,3);nz=np.unique(np.rint(pts.astype(np.float64)*1e7).astype(np.int64),axis=0,return_inverse=True)[1][idx];ed=np.sort(np.vstack([nz[:,[0,1]],nz[:,[1,2]],nz[:,[2,0]]]),axis=1);ct=np.unique(ed,axis=0,return_counts=True)[1];individual.append({'open_edges':int(sum(ct==1)),'nonmanifold_edges':int(sum(ct>2))});assert not np.any(ct>2);ar=tx[idx[:,1]]-tx[idx[:,0]];br=tx[idx[:,2]]-tx[idx[:,0]];uvmin=float(abs(ar[:,0]*br[:,1]-ar[:,1]*br[:,0]).min());assert uvmin>0;tex_min=min(tex_min,uvmin);P.append(pts);F.append(idx.astype(np.int64)+of);of+=len(pts);V.append(tx);N.append(a(pr['attributes']['NORMAL']))
  vs=np.vstack(P).astype(np.float64);faces=np.vstack(F);xyz,ids=np.unique(np.rint(vs*1.e7).astype(np.int64),axis=0,return_inverse=True);ii=ids[faces]
  ee=np.sort(np.vstack([ii[:,[0,1]],ii[:,[1,2]],ii[:,[2,0]]]),axis=1);e,c=np.unique(ee,axis=0,return_counts=True);open_n=int(sum(c==1));nonman=int(sum(c>2));pairerr=0.
  if name.endswith('Curb'):
   assert all(it['open_edges']==0 for it in individual)
   expected=touching_contact_predict(tier,name);actual=xyz[e[c>2]].mean(axis=1)/1e7
   assert len(actual)==8;pairwise=np.linalg.norm(actual[:,None,:]-expected[None,:,:],axis=2);pairerr=float(max(pairwise.min(axis=0).max(),pairwise.min(axis=1).max()));assert pairerr<2e-6,('unexplained shared interface',pairerr)
  else:assert nonman==0
  q=vs[faces[:,1]]-vs[faces[:,0]];w=vs[faces[:,2]]-vs[faces[:,0]];area=np.linalg.norm(np.cross(q,w),axis=1);assert np.all(area>0)
  if name=='Road':
   mid=xyz[e[c==1]].mean(axis=1)/1e7;rr=np.hypot(4+rad-mid[:,0],mid[:,2]);theta=np.arctan2(-mid[:,2],4+rad-mid[:,0]);at_end=(abs(theta)<1.e-6)|(abs(theta-phi)<1.e-6)
   # Straight chord midpoints of true curved boundaries differ from their precise radii only by the controlled angular tessellation sag.
   nearest=np.minimum(abs(rr-(rad-4)),abs(rr-(rad+4)));interior=int(sum(~at_end & (nearest>.001)));assert interior==0,('interior cracks',interior)
  else:assert open_n==0,('open raised part',name,open_n);interior=0
  rows[name]={'triangles':len(faces),'open_boundary_edges':open_n,'welded_interfaces_between_closed_material_parts':nonman,'max_deviation_from_exact_donor_contact_edge_prediction_m':pairerr,'individual_material_parts':individual,'unexpected_interior_edges':interior,'min_double_uv2_area':tex_min,'physical_minimum_triangle_area_m2':float(area.min()/2)}
 result['tiers'][tier]={'sha256':hashlib.sha256(b).hexdigest(),'roles':rows}
k.out.parent.mkdir(exist_ok=True,parents=True);k.out.write_text(json.dumps(result,indent=2)+'\n');print({t:{k:(x['triangles'],x['open_boundary_edges'])for k,x in row['roles'].items()}for t,row in result['tiers'].items()})
