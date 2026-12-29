"""Independent physical emitted GLB audit: actual metric UV2, exact real planar road extent, external original and matching narrow interfaces, source-continuous mortar crowns and mirrored side support. No planned screenshot counts as geometry."""
import numpy as np,json,struct,sys,hashlib
from pathlib import Path
from scipy.spatial import cKDTree
r,foundation=map(Path,sys.argv[1:3]);register=json.load(open(r/'production/Wrenwick-physical-register.json'))
def read(f):
 b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);raw=b[n+28:]
 def ax(k):
  a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],a['count']*d,v.get('byteOffset',0)).reshape(-1,d)
 return {m['name']:[({k:ax(i)for k,i in p['attributes'].items()},ax(p['indices']).reshape(-1,3))for p in m['primitives']]for m in j['meshes']}
def tri(role,p=None):
 if p is not None:role=[role[p]]
 return np.concatenate([a['POSITION'][i]for a,i in role]).astype(float)
def ray(t):
 A=t[:,1]-t[:,0];B=t[:,2]-t[:,0];a=A[:,[0,2]];b=B[:,[0,2]];d=a[:,0]*b[:,1]-a[:,1]*b[:,0];keep=abs(d)>1.e-10;t,a,b,d=t[keep],a[keep],b[keep],d[keep]
 def f(x,z):
  p=np.array([x,z])-t[:,0,[0,2]];u=(p[:,0]*b[:,1]-p[:,1]*b[:,0])/d;v=(a[:,0]*p[:,1]-a[:,1]*p[:,0])/d;good=(u>=-1.e-6)&(v>=-1.e-6)&(u+v<=1.000001);y=t[:,0,1]+(t[:,1,1]-t[:,0,1])*u+(t[:,2,1]-t[:,0,1])*v;return float(max(y[good]))if good.any()else None
 return f
def get_original(id,tier):
 f=foundation/id/'production'/f'{id}-{tier}.glb';return list(read(f).values())[0]
def chain(P,is_main):
 P=np.asarray(P,float);D=np.diff(P,axis=0);ell=np.linalg.norm(D,axis=1);s=np.r_[0,np.cumsum(ell)];e=D/ell[:,None];n=np.column_stack((-e[:,1],e[:,0]));M=[n[0]]
 for k in range(1,len(n)):
  a=n[k-1]+n[k];M.append(a/np.dot(a,n[k]))
 M=np.array(M+[n[-1]])
 def pos(q,t):
  u=np.clip(t/(2+np.sqrt(8)),0,1);w=2-u*u*(3-2*u) if is_main else 1.;Q=q if q<=.2 else .2+(q-.2)*(w-.2)/1.8;k=np.searchsorted(s[1:-1],t,side='right');f=(t-s[k])/ell[k];return P[k]+f*D[k]+Q*((1-f)*M[k]+f*M[k+1])
 return s,pos
s,pose=chain([[8,0],[8,-2],[10,-4],[16,-4]],True);fixture_s,fpose=chain([[16,-4],[20,-4]],False)
result={}
for T in ['Near','Far']:
 a=read(r/'production'/f'WrenwickAlley-{T}.glb');b=read(r/'production'/f'WrenwickMatchedAlleyFixture-{T}.glb');stats={}
 for group,body in [('junction',a),('matched_narrow_fixture_only',b)]:
  rows={}
  for name,role in body.items():
   c=0
   for at,ix in role:
    pos=at['POSITION'].astype(float);normal=at['NORMAL'];u=at['TEXCOORD_1'];p=pos[ix];A=p[:,1]-p[:,0];B=p[:,2]-p[:,0];f=np.linalg.norm(np.cross(A,B),axis=1);assert min(f)>1.e-12 and abs(np.linalg.norm(normal,axis=1)-1).max()<1.e-5
    uv=u[ix];v=uv[:,1]-uv[:,0];w=uv[:,2]-uv[:,0];net=abs(v[:,0]*w[:,1]-v[:,1]*w[:,0]);assert min(net)>0 and u.min()>=0 and u.max()<=1.00001;c+=len(ix)
   rows[name]={'actual_triangles':c,'actual_both_UVs_and_source_normals':True}
  for n,ns in [('NorthCurb','SouthCurb'),('NorthWalk','SouthWalk')] if group=='junction' else[('AlleyNorthCurb','AlleySouthCurb'),('AlleyNorthWalk','AlleySouthWalk')]:
   p=np.vstack([z['POSITION']for z,i in body[n]]).astype(float);p[:,2]=-12-p[:,2];q=np.vstack([z['POSITION']for z,i in body[ns]]).astype(float);err=max(cKDTree(p).query(q)[0].max(),cKDTree(q).query(p)[0].max());assert err<.000002
   rows[n]['mirrored_other_side_physical_max_m']=float(err)
  stats[group]=rows
 def area(role):
  p=tri(role);a=p[:,1]-p[:,0];b=p[:,2]-p[:,0];return float(.5*np.sum(abs(a[:,0]*b[:,2]-a[:,2]*b[:,0])))
 assert abs(area(a['StreetAsphalt'])-132.)<.00005 and abs(area(b['AlleyAsphalt'])-16.)<.00005
 main=ray(tri(a['StreetAsphalt']));mate=ray(tri(b['AlleyAsphalt']));stock=ray(tri(get_original('D-ROAD-001',T)));seams=[]
 for x in np.linspace(.035,7.965,65):
  for z0,z1 in [(-.0004,-3.9996),(-11.9996,-.0004)]:
   u,v=main(x,z0),stock(x,z1);assert u is not None and v is not None;seams.append(abs(u-v))
 for z in np.linspace(-7.965,-4.035,49):
  u,v=main(15.9996,z),mate(16.0004,z);assert u is not None and v is not None;seams.append(abs(u-v))
 assert max(seams)<.00015;assert main(12,-6)is not None and main(12,-2)is None and main(12,-10)is None
 mort=[];seams_s=[.0,1.,2.,2+np.sqrt(8)/3,2+2*np.sqrt(8)/3,s[2],*list(s[2]+np.arange(1,6)),s[-1]]
 for label,body,shape,cut in [('north',a,pose,seams_s),('fixture',b,fpose,[0.,1.,2.,3.,4.])]:
  role=body['NorthCurb' if label=='north'else'AlleyNorthCurb'];stone,mortar=ray(tri(role,0)),ray(tri(role,1));end=s[-1]if label=='north'else 4.
  for station in cut[1:-1]:
   for q in [.002,.004,.008,.012,.018,.026,.055,.12,.17,.19]:
    pos=shape(q,station+.00025);h=mortar(*pos);q0,q1=stone(*shape(q,station-.013)),stone(*shape(q,station+.013));assert None not in (h,q0,q1);mort.append(h-min(q0,q1))
 stats['actual_road_areas_m2']=[area(a['StreetAsphalt']),area(b['AlleyAsphalt'])];stats['actual_three_asphalt_terminal_mesh_pairs']=len(seams);stats['maximum_actual_visual_terminal_grade_gap_m']=float(max(seams));stats['actual_wrong_street_blank_plot_controls']=3;stats['adjacent_real_mortar_samples']=len(mort);stats['actual_mortar_over_lower_stone_rejected_count']=sum(v>.002 for v in mort);stats['actual_mortar_minmax_relative_m']=[float(min(mort)),float(max(mort))]
 assert max(mort)<.002,(T,max(mort))
 result[T]=stats
(r/'evidence/independent-emitted-wrenwick-source-proof.json').write_text(json.dumps(result,indent=2)+'\n');print({k:{v:x for v,x in d.items()if v.startswith('actual_')or v.startswith('maximum_')}for k,d in result.items()})
