"""Actual exported triangle proof, not theoretical author parameters: open tube axial rays, exact mixed-tier modeled sleeve seat, real saddle contact, pierced flange, separate hardware, open silhouette and original sidewalk support."""
import numpy as np,struct,json,sys,math,hashlib
from pathlib import Path
r,foundation=map(Path,sys.argv[1:3]);reg=json.loads((r/'evidence/Hollinwick-source-register.json').read_text())
def read(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);raw=b[n+28:]
 def ac(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*d,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
 return {node['name'].split('.')[0]:[({k:ac(i)for k,i in q['attributes'].items()},ac(q['indices']).reshape(-1,3).astype(int))for q in j['meshes'][node['mesh']]['primitives']]for node in j['nodes']if'mesh'in node}
def actual(mesh,role=None):
 arrays=mesh.values()if role is None else[mesh[role]]
 d=np.concatenate([a['POSITION'][ix]for arr in arrays for a,ix in arr]).astype(float)
 # native X,Y,Z -> Blender X,Y,Z (Y depth, Z up)
 z=d[:,:,1].copy();d[:,:,1]=-d[:,:,2];d[:,:,2]=z
 return d
def ray(tri,o,d,lo=0.,hi=3.):
 o=np.asarray(o);d=np.asarray(d);e=tri[:,1]-tri[:,0];f=tri[:,2]-tri[:,0];p=np.cross(d,f);den=np.sum(e*p,axis=1);good=np.abs(den)>1e-12
 e,f,tri,p,den=e[good],f[good],tri[good],p[good],den[good];a=o-tri[:,0];q=np.cross(a,e);u=np.sum(a*p,axis=1)/den;v=q@d/den;t=np.sum(f*q,axis=1)/den
 ok=(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001)&(t>=lo-1.e-8)&(t<=hi+1.e-8)
 return np.unique(np.round(t[ok],8))
def validate(mesh,part,t):
 result={}
 for role,arr in mesh.items():
  n=0;min_area=1e20;uvmin={};err=0.
  for a,f in arr:
   v=a['POSITION'][f];area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1);assert min(area)>1.e-12,(part,t,role,'geometry',min(area));min_area=min(min_area,min(area))
   normals=a['NORMAL'];tan=a['TANGENT'];assert np.all(np.isfinite(tan))and len(normals)==len(tan)and max(abs(np.linalg.norm(normals,axis=1)-1))<1.e-5
   err=max(err,float(max(abs(np.sum(normals*tan[:,:3],axis=1)))));assert err<.0003
   for k in ['TEXCOORD_0','TEXCOORD_1']:
    uv=a[k][f];q=uv[:,1]-uv[:,0];w=uv[:,2]-uv[:,0];ua=np.abs(q[:,0]*w[:,1]-q[:,1]*w[:,0]);assert min(ua)>1e-12,(part,t,role,k,min(ua));uvmin[k]=float(min(ua))
   n+=len(f)
  assert n==reg['all_actual_geometry_roles'][part+t]['actual_native'][role]['triangles'];result[role]={'triangles':n,'min_actual_triangle_double_area_m2':float(min_area),'minimum_UV_double_areas':uvmin,'max_normal_tangent_dot':err}
 return result
M={};rows={};Z=[.86,.48];angles=np.linspace(0,2*np.pi,48,endpoint=False)
for T in ['Near','Far']:
 rows[T]={}
 for part in ['Panel','Terminal','StartCaps']:
  n='Hollinwick'+part+'-'+T+'.glb';p=r/'production'/n;assert hashlib.sha256(p.read_bytes()).hexdigest()==reg['actual_native_GLBS'][n]['sha256']
  m=read(p);rows[T][part]=validate(m,part,T);M[(part,T)]={k:actual(m,k)for k in m}
 x=M['Panel',T];body=x['TubeZinc'];cast=x['CastFittingZinc'];hardware=x['HardwareZinc'];alltri=np.concatenate(list(x.values()));bore=0;ends=0;gap=0;bar=0;holes=0;seats=0;maxpostoverlap=0.
 for z in Z:
  for y in [0.,.004,-.006]:
   hits=ray(body,(.041,y,z),(1,0,0),0,1.92);assert not len(hits);bore+=1
  for y in [.017,-.017]:
   hits=ray(body,(.041,y,z),(1,0,0),0,1.92);assert len(hits)>=2;ends+=1
 for x0 in [.35,.68,1.,1.35,1.68]:
  for z in [.2,.33,.62,.73]:
   hits=ray(alltri,(x0,-.13,z),(0,1,0),0,.26);assert not len(hits);gap+=1
  for z in Z:
   hits=ray(body,(x0,-.13,z),(0,1,0),0,.26);assert len(hits)>=4;bar+=1
 for t0 in [0.,2*np.pi/3,4*np.pi/3]:
  h=(.054*np.cos(t0),.054*np.sin(t0));ray0=ray(cast,(h[0],h[1],-.006),(0,0,1),0,.021)
  assert not len(ray0),(T,'actual shoe bore closed?',h,ray0)
  p0=np.array(h)+.011*np.array([np.cos(t0),np.sin(t0)])
  assert len(ray(cast,(p0[0],p0[1],-.006),(0,0,1),0,.021))>=2
  assert len(ray(hardware,(h[0],h[1],-.006),(0,0,1),0,.04))>=2;holes+=1
 # Actual fitted saddle against upright surface: each sleeve's ring centre contacts real post cylindrical wall at all sampled angular physical rays.
 for z in Z:
  for sign in [-1,1]:
   for th in angles[::2]:
    y=.022*np.cos(th);zz=z+.022*np.sin(th);u=ray(body,(0,y,zz),(sign,0,0),0,.040);v=ray(cast,(0,y,zz),(sign,0,0),0,.055)
    assert len(u)>=2 and len(v)>=1,(T,z,sign,th,u,v);dist=float(max(u)-min(v));assert -0.00075<dist<.006,(T,z,sign,th,dist)
    maxpostoverlap=max(maxpostoverlap,abs(dist));seats+=1
 rows[T]['actual_open_axial_tube_cavity_ray_count']=bore;rows[T]['actual_axial_tube_end_annuli_count']=ends;rows[T]['actual_open_horizontal_silhouette_gap_rays']=gap;rows[T]['actual_round_rail_interceptions']=bar;rows[T]['actual_pierced_shoe_bores_and_separate_hardware']=holes;rows[T]['actual_saddle_joint_support_rays']=seats;rows[T]['worst_saddle_overlap_m']=maxpostoverlap
 # True round end closure, actual start cap and terminal cap render geometry.
 cap0=M['StartCaps',T]['HardwareZinc'];terminal=M['Terminal',T]['HardwareZinc']
 for z in Z:
  assert len(ray(cap0,(-.09,0,z),(1,0,0),0,.05))>=2
  assert len(ray(terminal,(.09,0,z),(-1,0,0),0,.05))>=2
 rows[T]['actual_separate_start_plug_and_terminal_end_closure_rays']=4
mixes={}
for a in ['Near','Far']:
 for b in ['Near','Far']:
  rail=M['Panel',a]['TubeZinc'];other=M['Terminal',b]['CastFittingZinc']+np.array([2.,0,0]);matched=0;bad=0;maxgap=0.
  wrong=other+np.array([.080,0,0])
  for z in Z:
   for t in angles:
    o=(1.939,0,z);direction=(0,np.cos(t),np.sin(t));u=ray(rail,o,direction,0,.044);v=ray(other,o,direction,0,.044)
    assert len(u)>=2 and len(v)>=2,(a,b,z,t,u,v);diff=float(min(v)-max(u));assert abs(diff)<.000003,(a,b,z,t,diff)
    maxgap=max(maxgap,abs(diff));matched+=1
    if not len(ray(wrong,o,direction,0,.044)):bad+=1
  assert bad==matched
  mixes[a+'To'+b]={'actual_mixed_tier_native_radial_terminal_seat_rays':matched,'max_actual_socket_bore_to_tube_outer_difference_m':maxgap,'rejected_translated_receiver_counterexample_rays':bad}
# Actual original sidewalk physical grade sample; stock GLB in native units converted above to source local Blender coordinates.
p=foundation/'D-SIDEWALK-001-Near.glb';m=read(p);stock=actual(m);support=[]
for zz in [-.25,-2.25,-4.25]:
 for dx in [-.055,0,.055]:
  for dz in [-.055,0,.055]:
   local_y=((-zz-dz)%4);hits=ray(stock,(1.65+dx,local_y,-.04),(0,0,1),0,.3);assert len(hits)
   support.append(float(max(hits)-.04-.1))
assert max(abs(x)for x in support)<.0015
out={'actual_tiers':rows,'actual_mixed_Lod_terminal_connections':mixes,'actual_original_stock_sidewalk_support':{'samples':len(support),'max_original_source_surface_seating_error_m':max(abs(x)for x in support)},'scope':'Independent actual exported native triangle measurements, not real-world structural or safety certification.'}
(r/'evidence/independent-actual-geometry-modular-fit.json').write_text(json.dumps(out,indent=2)+'\n');print('HOL REAL',mixes,max(abs(x)for x in support))
