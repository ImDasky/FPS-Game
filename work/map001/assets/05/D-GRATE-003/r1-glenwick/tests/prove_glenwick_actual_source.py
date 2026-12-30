from pathlib import Path
import json,struct,hashlib,sys,math
import numpy as np
from scipy.spatial import cKDTree
r,foundation=map(Path,sys.argv[1:3]);reg=json.loads((r/'production/Glenwick-physical-register.json').read_text())
def read(p):
 b=p.read_bytes();sz=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+sz]);raw=b[sz+28:]
 def ac(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*d,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
 return {n['name']:[({k:ac(i)for k,i in q['attributes'].items()},ac(q['indices']).reshape(-1,3).astype(int))for q in j['meshes'][n['mesh']]['primitives']]for n in j['nodes']}
def tri(parts):return np.concatenate([a['POSITION'][f]for a,f in parts]).astype(float)
def verts(parts):return np.concatenate([a['POSITION']for a,f in parts]).astype(float)
def ray(t,o,d,hi=.5):
 o=np.asarray(o);d=np.asarray(d);e=t[:,1]-t[:,0];f=t[:,2]-t[:,0];p=np.cross(d,f);den=np.sum(e*p,axis=1);m=abs(den)>1.e-11;t,e,f,p,den=t[m],e[m],f[m],p[m],den[m];a=o-t[:,0];q=np.cross(a,e);u=np.sum(a*p,axis=1)/den;v=q@d/den;z=np.sum(f*q,axis=1)/den
 g=(u>=-2e-6)&(v>=-2e-6)&(u+v<=1.000002)&(z>=-1.e-8)&(z<=hi);return np.unique(np.round(z[g],8))
def top(t):
 v=t[:,:,[0,2]];a=v[:,1]-v[:,0];b=v[:,2]-v[:,0];d=a[:,0]*b[:,1]-a[:,1]*b[:,0];g=abs(d)>1e-12;t,v,a,b,d=t[g],v[g],a[g],b[g],d[g]
 def f(p):
  q=np.asarray(p)-v[:,0];u=(q[:,0]*b[:,1]-q[:,1]*b[:,0])/d;w=(a[:,0]*q[:,1]-a[:,1]*q[:,0])/d;m=(u>=-1.e-6)&(w>=-1.e-6)&(u+w<=1.000001)
  y=t[:,0,1]+(t[:,1,1]-t[:,0,1])*u+(t[:,2,1]-t[:,0,1])*w;return float(max(y[m]))if m.any()else None
 return f
def shapes(p):
 m=read(p);return {name.split('.')[0]:parts for name,parts in m.items()}
def actual_top(t,point):return top(t)(point)
def up(t,x,z,lo=-.1):
 hit=ray(t,(x,lo,z),(0,1,0),.4);return None if len(hit)==0 else lo+float(min(hit))
def down(t,x,z,hi=.30):
 hit=ray(t,(x,hi,z),(0,-1,0),.4);return None if len(hit)==0 else hi-float(min(hit))
R={};S={};results={};allUV=[]
for tier in ['Near','Far']:
 p=r/'production'/('Glenwick-'+tier+'.glb');assert hashlib.sha256(p.read_bytes()).hexdigest()==reg['native_tiers'][tier]['native_glb']['sha256'];m=shapes(p);assert set(m)=={'ReceiverCastSlab','ReceiverWalkJoint','ClosedRecessPocket','GrilleZinc'};R[tier]=m
 source=foundation/('D-SIDEWALK-001-'+tier+'.glb');assert hashlib.sha256(source.read_bytes()).hexdigest()==reg['native_tiers'][tier]['original_stock_source_sha256'];stock=list(read(source).values())[0];S[tier]=tri(stock)
 meshq={};deg=[]
 for role,parts in m.items():
  assert len(parts)==1;a,f=parts[0];v=a['POSITION'].astype(float);t=v[f];c=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);assert min(c)>1e-12,(tier,role,'triangle',float(min(c)));p,ix=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);F=ix[f];e=np.sort(np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]])),axis=1);_,nc=np.unique(e,axis=0,return_counts=True);edge_hist={int(a):int(b)for a,b in zip(*np.unique(nc,return_counts=True))};assert set(nc)=={2},(tier,role,'actual source closed edges',edge_hist)
  no=a['NORMAL'];ta=a['TANGENT'];assert np.isfinite(no).all()and np.isfinite(ta).all() and max(abs(np.linalg.norm(no,axis=1)-1))<.00002;uvs={}
  for k in ['TEXCOORD_0','TEXCOORD_1']:
   u=a[k][f];x=u[:,1]-u[:,0];z=u[:,2]-u[:,0];d=abs(x[:,0]*z[:,1]-x[:,1]*z[:,0]);uvs[k]={'minimum_double_area':float(min(d)),'zero_or_tiny_triangles':int(sum(d<1e-12))};
   if sum(d<1e-12):deg.append({'role':role,'map':k,'count':int(sum(d<1e-12))})
  meshq[role]={'actual_triangles':len(f),'actual_closed_welded_edges':edge_hist,'minimum_double_triangle_area_m2':float(min(c)),'actual_uv_info':uvs,'actual_normal_tangent_max_abs_dot':float(max(abs(np.sum(no*ta[:,:3],axis=1))))}
 receiver=np.concatenate((tri(m['ReceiverCastSlab']),tri(m['ReceiverWalkJoint'])));basin=tri(m['ClosedRecessPocket']);metal=tri(m['GrilleZinc']);assembled=np.concatenate((receiver,basin,metal));original=top(S[tier]);changed=top(receiver);new=top(assembled);grate=top(metal);pit=top(basin);slots=[];ribs=[];neg=[]
 for a in reg['actual_open_slot_samples_and_rib_controls']:
  x,z=a['actual_probe_x'],a['actual_probe_z'];rh=changed((x,z));mh=grate((x,z));hit=new((x,z));old=original((x,z));assert rh is None and mh is None and hit is not None and abs(hit+.025)<.00002,(tier,'slot',a,rh,mh,hit);assert old is not None and old>.099,(tier,'actual original uncut negative control',old);slots.append([x,z,hit]);neg.append([x,z,old])
  x,z=a['rib_x'],a['rib_z'];h=grate((x,z));assert h is not None and abs(h-.0965)<.0001,(tier,'rib',a,h);assert abs(new((x,z))-h)<.00001;ribs.append([x,z,h])
 # Full real actual opening floor sampled only at registered clear slots. Seat actual metal bottom physically contacts concrete pocket ledge at sampled frame locations, no ray fake.
 seat=[]
 for z in np.linspace(-1.17,-.83,9):
  for x in [.540,1.660]:
   a=pit((x,z));b=up(metal,x,z,.041);assert a is not None and b is not None and abs(a-.055)<.00002 and abs(a-b)<.00003,(tier,'actual side seat',x,z,a,b);seat.append([x,float(z),a,b,abs(a-b)])
 for x in np.linspace(.60,1.60,11):
  for z in [-1.219,-.781]:
   a=pit((x,z));b=up(metal,x,z,.041);assert a is not None and b is not None and abs(a-.055)<.00002 and abs(a-b)<.00003,(tier,'actual cross seat',x,z,a,b);seat.append([float(x),z,a,b,abs(a-b)])
 # Original stock exact surface preservation away from the new cavity; actual prior uncut mesh is the control.
 grades=[]
 for x in np.linspace(.215,1.985,25):
  for z in np.linspace(-3.985,-.015,41):
   if .510<x<1.690 and -1.250<z<-.750:continue
   a=original((x,z));b=changed((x,z));assert a is not None and b is not None,(tier,'original outside missing',x,z,a,b);err=abs(a-b);assert err<.000025,(tier,'actual old grade preserved',x,z,a,b);grades.append(err)
 # Actual far/near external stock receiver profile, no apparent gap or duplicate uncut original sheet.
 outside=[]
 for x,z in [(.1,-1),(2.1,-1),(1.1,.02),(1.1,-4.02)]:assert new((x,z))is None;outside.append([x,z])
 results[tier]={'actual_source_mesh_quality':meshq,'actual_degenerate_UV_failures_unaltered':deg,'actual_open_floor_ray_samples':slots,'actual_physical_rib_ray_controls':ribs,'actual_uncut_original_wrong_filled_controls':neg,'actual_seat_support_pairs':seat,'max_actual_seat_gap_m':max(i[-1]for i in seat),'actual_original_outside_cut_grade_samples':len(grades),'actual_original_outside_cut_max_grade_error_m':max(grades),'actual_absent_outside_stock_negative_samples':outside}
mixed=[]
for A in ['Near','Far']:
 for B in ['Near','Far']:
  t=top(np.concatenate((tri(R[A]['ReceiverCastSlab']),tri(R[A]['ReceiverWalkJoint']))));s=top(S[B]);
  for z in [-.001,-3.999]:
   for x in np.linspace(.22,1.98,33):
    a,b=t((x,z)),s((x,z));assert a is not None and b is not None;err=abs(a-b);assert err<.0008,(A,B,x,z,err);mixed.append(err)
report={'status':'PASS' if all(not j['actual_degenerate_UV_failures_unaltered']for j in results.values())else 'SCOPED_HOLD_UV','bodies':results,'actual_mixed_LOD_external_stock_terminal_grade_pairs':len(mixed),'actual_mixed_LOD_max_grade_difference_m':max(mixed),'scope':'Actual rendered-source open recess, ribs, seat, original stock outer grade and real wrong uncut stock negative, no structural/real drainage/performance claim.'};(r/'evidence/actual-independent-source-geometry.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'],[(tier,len(j['actual_open_floor_ray_samples']),len(j['actual_seat_support_pairs']),j['actual_original_outside_cut_grade_samples'],j['actual_original_outside_cut_max_grade_error_m'],j['actual_degenerate_UV_failures_unaltered'])for tier,j in results.items()],len(mixed),max(mixed))
