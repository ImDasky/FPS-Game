"""Calver R3: the actual 1.4 m Concrete040 image was squeezed up to ~4x at the inside of the curved paving. Planar originals are cut at real slab joints and retain true physical image density. No silhouette, geometry, source photo, light map UV, triangle count or shader replacement."""
from pathlib import Path
import math,numpy as np,struct,json,argparse,hashlib
sha=lambda b:hashlib.sha256(b).hexdigest()
def sourceaxes(pos,south):
 x,y,z=pos.T
 if south:theta=np.arctan2(-z-1.5,10.5-x);u=2.5-np.hypot(10.5-x,-z-1.5)
 else:theta=np.arctan2(10.5-x,z+14.5);u=2.5-np.hypot(10.5-x,z+14.5)
 return u,y,theta*8/math.pi
def run(src,tier):
 raw=src.read_bytes();l=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+l]);buf=bytearray(raw[28+l:]);recs={};unused={}
 def arr(ix):
  q=j['accessors'][ix];bv=j['bufferViews'][q['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[q['componentType']];cs={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[q['type']];return np.frombuffer(buf,dtype=dt,count=q['count']*cs,offset=bv['byteOffset']+q.get('byteOffset',0)).reshape(-1,cs)
 for nd in j['nodes']:
  name=nd['name'];pr=j['meshes'][nd['mesh']]['primitives'][0];at=pr['attributes'];keys=dict(at,indices=pr['indices']);before={k:sha(arr(i).tobytes())for k,i in keys.items()}
  if name not in ['SouthWalkBody','NorthWalkBody']:unused[name]=before;continue
  south=name.startswith('South');v=arr(at['POSITION']).astype(float);n=arr(at['NORMAL']).astype(float);uv=arr(at['TEXCOORD_0']);tan=arr(at['TANGENT']);u,y,t=sourceaxes(v,south);base=uv.astype(float).copy();T0=np.where(t<2.,1.,3.);a=T0*np.pi/8.;ang=t*np.pi/8.;zero=np.zeros(len(t))
  if south:
   eu=np.stack([np.cos(a),zero,np.sin(a)],1);et=np.stack([np.sin(a),zero,-np.cos(a)],1);anch=np.stack([10.5-(2.5-.2)*np.cos(a),zero,-1.5-(2.5-.2)*np.sin(a)],1);current_et=np.stack([np.sin(ang),zero,-np.cos(ang)],1)
  else:
   eu=np.stack([np.sin(a),zero,-np.cos(a)],1);et=np.stack([-np.cos(a),zero,-np.sin(a)],1);anch=np.stack([10.5-(2.5-.2)*np.sin(a),zero,-14.5+(2.5-.2)*np.cos(a)],1);current_et=np.stack([-np.cos(ang),zero,-np.sin(ang)],1)
  # The GLB retained exact orientation of the donor's original Blender UV face classes.
  # Slight inverse-radius tolerance only covers linearly interpolated points on genuine curved chords; upward vertices must have exactly the roof/floor source chart.
  top=(abs(n[:,1])>.50)&(abs(base[:,0]-u/1.4)<.016)&(abs(base[:,1]-(1-t/1.4))<.016)
  assert ((n[:,1]>.91)&~top).sum()==0
  side=(~top)&(abs(base[:,0]-t/1.4)<.017)&(abs(base[:,1]-(1-y/1.4))<.01)
  horiz=v-anch;U=(.2+(horiz*eu).sum(1))/1.4;V=1-(T0+(horiz*et).sum(1))/1.4
  uv[top,0]=U[top];uv[top,1]=V[top];uu=T0+(t-T0)*(2.5-u)*np.pi/8.;uv[side,0]=uu[side]/1.4
  T=eu[top].copy();T[:,1]-=(T*n[top]).sum(1)/n[top,1];T/=np.linalg.norm(T,axis=1)[:,None];B=-et[top].copy();B[:,1]-=(B*n[top]).sum(1)/n[top,1];hand=np.sign((np.cross(n[top],T)*B).sum(1));assert np.all(abs(hand)==1);tan[top,:3]=T;tan[top,3]=hand
  Ta=current_et[side].copy();Ta-=n[side]*(Ta*n[side]).sum(1)[:,None];Ta/=np.linalg.norm(Ta,axis=1)[:,None];tan[side,:3]=Ta;tan[side,3]=np.sign(-np.cross(n[side],Ta)[:,1]);assert np.all(abs(tan[side,3])==1)
  faces=arr(pr['indices']).reshape(-1,3);oldUV=base[faces];newUV=uv[faces].astype(float);d0=np.linalg.det(oldUV[:,1:]-oldUV[:,:1]);d1=np.linalg.det(newUV[:,1:]-newUV[:,:1]);topfaces=np.all(top[faces],axis=1);signfail=int(((d0*d1<=0)&topfaces&(abs(d0)>1.e-10)).sum());assert signfail==0,(name,signfail)
  now={k:sha(arr(i).tobytes())for k,i in keys.items()};changed=sorted(k for k in keys if now[k]!=before[k]);assert changed==['TANGENT','TEXCOORD_0'];recs[name]={'changed_only':changed,'true_metric_top_and_soffit_chart_vertices':int(top.sum()),'physical_longitudinal_sidewall_chart_vertices':int(side.sum()),'original_radial_endcap_chart_vertices_preserved':int((~(side|top)).sum()),'inverted_processed_top_triangles':signfail,'same_original_position_normal_lightmap_uv_and_indices_sha256':{k:now[k]for k in ['POSITION','NORMAL','TEXCOORD_1','indices']}}
 j['asset']['generator']='Original Map001 Calver R3 direct metric paving re-registration';jj=json.dumps(j,separators=(',',':')).encode();jj+=b' '*((-len(jj))%4);out=struct.pack('<III',0x46546c67,2,28+len(jj)+len(buf))+struct.pack('<II',len(jj),0x4e4f534a)+jj+struct.pack('<II',len(buf),0x004e4942)+buf;return out,{'changed':recs,'untouched_roles_including_physically_relaxed_kerbs':unused,'original_input':sha(raw),'bytes':len(out),'sha256':sha(out)}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--r2',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();meta=json.loads((a.r2/'geometry-register.json').read_bytes());diag={'physical_photo_span_m':1.4,'source':'existing retained 2048px Concrete040. The actual image/PBR bytes are unchanged; the original kit cut every unit in real meters. Two separately laid wedge-shaped flags each use a planar local basis centered on the actual physical stone. Vertical faces use meters of circumference. The adjacent eicos walls and light map charts are unchanged.','tiers':{}}
 for t in ['Near','Far']:
  name='CalverYard-'+t+'.glb';s=a.r2/name;assert sha(s.read_bytes())==meta['tiers'][t]['sha256'];b,r=run(s,t);(a.out/name).write_bytes(b);diag['tiers'][t]=r;meta['tiers'][t].update(bytes=len(b),sha256=sha(b));print(t,r['sha256'],{k:v['true_metric_top_and_soffit_chart_vertices'] for k,v in r['changed'].items()})
 meta['revision']='R3 original physical photo-density repair on two curved footway body meshes only; R2 true kerfs and geometry unchanged.';(a.out/'geometry-register.json').write_text(json.dumps(meta,indent=2)+'\n');(a.out/'metric-curved-UV-audit.json').write_text(json.dumps(diag,indent=2)+'\n')
