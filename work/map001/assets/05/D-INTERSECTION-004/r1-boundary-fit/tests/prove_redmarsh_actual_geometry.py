"""Direct actual GLB triangle, exact rounded boundary contact, original stock terminal and mixed-Lod visual grade proof. No assumed authored plan alone."""
from pathlib import Path
import json,struct,hashlib,sys,math
import numpy as np
from scipy.spatial import cKDTree
r,foundation=map(Path,sys.argv[1:3]);sys.path.insert(0,str(r/'source'));from redmarsh_layout import NORTH,SOUTH,D,N,PORT,ANGLE
reg=json.loads((r/'production/Redmarsh-physical-register.json').read_text())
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
def nearest(a,b):
 a=np.unique(np.round(a,6),axis=0);b=np.unique(np.round(b,6),axis=0);assert len(a) and len(b)
 return float(max(cKDTree(a).query(b)[0].max(),cKDTree(b).query(a)[0].max()))
def boundary(parts):
 a,f=parts[0];v=a['POSITION'].astype(float);p,ids=np.unique(np.rint(v*1.e6).astype(np.int64),axis=0,return_inverse=True);ix=ids[f];e=np.sort(np.vstack((ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]])),axis=1);ed,c=np.unique(e,axis=0,return_counts=True);assert max(c)<=2
 return p[ed[c==1]]/1.e6
def dist_on_boundary(lines,o,d):
 v=lines[:,1]-lines[:,0];q=lines[:,0]-o;a=d[0]*v[:,1]-d[1]*v[:,0];m=abs(a)>1.e-10;v,q,a=v[m],q[m],a[m];s=(q[:,0]*v[:,1]-q[:,1]*v[:,0])/a;w=(q[:,0]*d[1]-q[:,1]*d[0])/a
 return s[(s>=0)&(w>=-1.e-6)&(w<=1+1.e-6)]
M={};stock={};results={}
for T in ['Near','Far']:
 p=r/'production'/('RedmarshOblique-'+T+'.glb');assert hashlib.sha256(p.read_bytes()).hexdigest()==reg['tiers'][T]['native']['actual_source_sha256'];m=read(p);M[T]=m;stats={}
 for role,parts in m.items():
  n=0;geo=1.;UV={}
  for a,f in parts:
   v=a['POSITION'][f];d=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1);assert min(d)>1e-12,(T,role,'triangle',d.min());geo=min(geo,float(min(d)))
   nor=a['NORMAL'];tan=a['TANGENT'];assert np.isfinite(nor).all() and np.isfinite(tan).all() and max(abs(np.linalg.norm(nor,axis=1)-1))<.00001
   assert max(abs(np.sum(nor*tan[:,:3],axis=1)))<.0003
   for k in ['TEXCOORD_0','TEXCOORD_1']:
    uv=a[k][f];u=uv[:,1]-uv[:,0];w=uv[:,2]-uv[:,0];ar=abs(u[:,0]*w[:,1]-u[:,1]*w[:,0]);assert min(ar)>1e-12,(T,role,k,min(ar));UV[k]=float(min(min(ar),UV.get(k,1.)))
   n+=len(f)
  assert n==reg['tiers'][T]['native']['actual_native_triangles_by_role'][role];stats[role]={'triangles':n,'minimum_real_double_triangle_area_m2':geo,'min_UV_double_area':UV}
 rb=boundary(m['StreetAsphalt']);assert len(rb)==reg['tiers'][T]['actual_road_geometry']['actual_constraint_edges']
 v=tri(m['StreetAsphalt']);u=v[:,1]-v[:,0];w=v[:,2]-v[:,0];area=.5*np.sum(np.cross(u,w)[:,1]);expected=reg['tiers'][T]['actual_road_geometry']['actual_polygon_area_m2'];assert abs(area-expected)<.0002
 expected_points=np.array(reg['tiers'][T]['actual_road_geometry']['actual_exact_boundary_points']);actual_points=np.unique(rb.reshape(-1,3),axis=0)[:,[0,2]];dist=nearest(actual_points,expected_points);assert dist<.000004,(T,'road exact constraint positions',dist)
 line=rb[:,:,[0,2]];gaps=[];touch=0;raw_reject=[];physical_levels=[]
 for label,chain in [('North',NORTH),('South',SOUTH)]:
  curb=tri(m[label+'Curb']);walk=top(tri(m[label+'Walk']));roadtop=top(v)
  for ss in np.linspace(.035,chain.total-.035,84):
   p,t,n,_=chain.frame(ss);o=p-.06*n;road_hit=dist_on_boundary(line,o,n);actual_curb=ray(curb,(o[0],.012,o[1]),(n[0],0,n[1]),.15)
   assert len(road_hit) and len(actual_curb),(T,label,ss,'missing actual physical border',road_hit,actual_curb)
   g=float(min(actual_curb)-min(road_hit));gaps.append(abs(g))
   if abs(g)>=.002:
    raw_reject.append({'chain':label,'station':float(ss),'signed_actual_gap_m':g})
    for level in [.0005,.002,.004,.008,.012,.025,.05]:
     h=ray(curb,(o[0],level,o[1]),(n[0],0,n[1]),.15);physical_levels.append({'chain':label,'station':float(ss),'y':level,'signed_gap_m':float(min(h)-min(road_hit)) if len(h) else None})
   assert roadtop(p-.025*n)is not None and walk(p+.8*n)is not None;touch+=1
 for asset in ['D-ROAD-001','D-CURB-001','D-SIDEWALK-001']:
  fp=foundation/(asset+'-'+T+'.glb');assert hashlib.sha256(fp.read_bytes()).hexdigest()==reg['existing_true_stock_source_glb_sha'][fp.name];stock[asset,T]=list(read(fp).values())[0]
 matches=[]
 for label,ch in [('North',NORTH),('South',SOUTH)]:
  for role,id in [('Curb','D-CURB-001'),('Walk','D-SIDEWALK-001')]:
   for i,s in enumerate([0.,ch.total]):
    p,t,n,_=ch.frame(s);base=verts(m[label+role]);pr=base[:,[0,2]]-p;q=pr@n;w=pr@t
    idx=(abs(w)<4e-6)&(q>=-.001)&(q<=2.002);new=np.column_stack((q[idx],base[idx,1],np.zeros(sum(idx))))
    old=verts(stock[id,T]);a=old[abs(old[:,2])<1.e-6].copy();b=old[abs(old[:,2]+4)<1.e-6].copy();a[:,2]=0;b[:,2]=0
    delta0=nearest(new,a);delta1=nearest(new,b)
    assert min(delta0,delta1)<.000005 and max(delta0,delta1)<.0022,(T,label,role,i,delta0,delta1)
    matches.append({'chain':label,'role':role,'endpoint':i,'same_or_opposite_true_stock_nearest_m':[delta0,delta1]})
 results[T]={'roles':stats,'actual_road_polygon_area_m2':float(area),'actual_boundary_edge_count_exact':len(rb),'max_actual_road_exact_constraint_position_error_m':dist,'actual_horizontal_curb_contact_comparisons':touch,'max_actual_road_vs_curb_contact_gap_m':max(gaps),'actual_true_stock_terminal_profile_registration':matches,'raw_contact_criterion_rejections':raw_reject,'true_curb_levels_at_rejected_locations':physical_levels}
multi=[];neg=[]
for A in ['Near','Far']:
 for B in ['Near','Far']:
  aa=top(tri(M[A]['StreetAsphalt']));ss=top(tri(stock['D-ROAD-001',B]))
  for label,c,t,n in [('Entry',np.array([4.,0.]),np.array([0.,-1.]),np.array([1.,0.])),('Exit',np.array([4.,-16.]),np.array([0.,1.]),np.array([1.,0.])),('Oblique',PORT,-D,N)]:
   for q in np.linspace(-3.8,3.8,17):
    # t points INTO new core from exact connector terminal. Both original stock donor end grades fade to zero.
    p=c+q*n+.003*t;g=aa(p);o=ss((4.+q,-.003 if label!='Entry'else -3.997));assert g is not None and o is not None
    err=abs(g-o);assert err<.0008,(A,B,label,q,err);multi.append(err)
  assert aa((12.,-8.))is not None and aa((-1.,-8.))is None and aa((17.,-1.))is None and aa((17.,-16.))is None
  neg.append({'new_tier':A,'stock_tier':B,'actual_oblique_road_present_no_straight_only':True,'three_actual_absent_parcel_or_fourth_arm_negative_controls':True})
out={'actual_source_tiers':results,'actual_mixed_Lod_original_stock_road_terminal_grade_pairs':len(multi),'actual_source_road_stock_terminal_worst_grade_difference_m':max(multi),'actual_absent_arm_and_straight_only_negative_controls':neg}
(r/'evidence/independent-actual-redmarsh-source-fit.json').write_text(json.dumps(out,indent=2)+'\n');print({t:{k:v for k,v in z.items()if not isinstance(v,(list,dict))}for t,z in results.items()},len(multi),max(multi))
