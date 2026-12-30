"""Direct actual GLB triangle, exact rounded boundary contact, original stock terminal and mixed-Lod visual grade proof. No assumed authored plan alone."""
from pathlib import Path
import json,struct,hashlib,sys,math
import numpy as np
from scipy.spatial import cKDTree
r,foundation,r2=map(Path,sys.argv[1:4]);sys.path.insert(0,str(r/'source'));from redmarsh_layout import NORTH,SOUTH,D,N,PORT,ANGLE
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
# Direct actual R1 and new R2 body checks, not analytic plan alone. Original R1 remains byte-identical.
r2reg=json.loads((r2/'production/RedmarshR2-mortar-interface-register.json').read_text());new=r2/'production/RedmarshR2-SouthMortarToes.glb';assert hashlib.sha256(new.read_bytes()).hexdigest()==r2reg['native_overlay_mesh']['actual_source_sha256'];overlay=read(new);assert list(overlay)==['SouthMortarToe'];parts=overlay['SouthMortarToe'];assert len(parts)==1;ov=tri(parts);a,f=parts[0];assert len(ov)==84;P,ix=np.unique(np.rint(a['POSITION'].astype(float)*1.e7).astype(np.int64),axis=0,return_inverse=True);F=ix[f];ee=np.sort(np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]])),axis=1);_,nc=np.unique(ee,axis=0,return_counts=True);assert set(nc)=={2};assert len(P)==56
vol=[];mins=[]
for i in range(7):
 t=ov[i*12:(i+1)*12];center=t.reshape(-1,3).mean(0);tt=t-center;v=np.einsum('ij,ij->i',tt[:,0],np.cross(tt[:,1],tt[:,2])).sum()/6.;assert v>0;vol.append(float(v));mins.append(float(np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).min()))
assert min(mins)>1e-10
nor=a['NORMAL'];tan=a['TANGENT'];assert max(abs(np.linalg.norm(nor,axis=1)-1))<1.e-6 and max(abs(np.sum(nor*tan[:,:3],axis=1)))<1.e-6
uv_area={}
for k in ['TEXCOORD_0','TEXCOORD_1']:
 u=a[k][f];x=u[:,1]-u[:,0];z=u[:,2]-u[:,0];d=abs(x[:,0]*z[:,1]-x[:,1]*z[:,0]);assert min(d)>1.e-10;uv_area[k]=float(min(d))
assert hashlib.sha256((r/'production/PF_URB_Redmarsh_ObliqueT.tscn').read_bytes()).hexdigest()==r2reg['original_r1_unchanged_native_collision_sha256'];assert hashlib.sha256((r/'production/PF_Map001_Redmarsh_Actual_Stock_Fixture.tscn').read_bytes()).hexdigest()==r2reg['original_r1_unchanged_native_receiver_sha256']
M={};stock={};results={};negative=[]
for T in ['Near','Far']:
 p=r/'production'/('RedmarshOblique-'+T+'.glb');assert hashlib.sha256(p.read_bytes()).hexdigest()==r2reg['original_r1_exact_native_meshes'][T]['actual_native_glb_sha256'];m=read(p);M[T]=m;rb=boundary(m['StreetAsphalt'])[:,:,[0,2]];baseline={};repaired={};old_bad=[];new_bad=[];allstations=[];alljoint=[];upper=[];wrong=[];raw_full=[]
 for label,chain in [('North',NORTH),('South',SOUTH)]:
  curb=tri(m[label+'Curb']);combined=np.concatenate((curb,ov))if label=='South'else curb
  for s in np.linspace(.035,chain.total-.035,84):
   p,t,n,_=chain.frame(s);o=p-.06*n;road=dist_on_boundary(rb,o,n);x=ray(curb,(o[0],.012,o[1]),(n[0],0,n[1]),.15);y=ray(combined,(o[0],.012,o[1]),(n[0],0,n[1]),.15);assert len(road) and len(x) and len(y);g0=float(min(x)-min(road));g1=float(min(y)-min(road));allstations.append([label,float(s),g0,g1]);raw_full.append(abs(g1))
   if abs(g0)>=.002:old_bad.append([label,float(s),g0])
   if abs(g1)>=.002:new_bad.append([label,float(s),g1])
   if label=='North':assert g0==g1
 assert len(old_bad)==2 and not new_bad,(T,old_bad,new_bad)
 curb=tri(m['SouthCurb']);combined=np.concatenate((curb,ov))
 for piece in r2reg['actual_formed_mortar_joint_toe_pieces']:
  lo,hi=piece['actual_stock_stone_gap_s_m'];c=(lo+hi)*.5
  for s in [lo+.00015,c,hi-.00015]:
   p,t,n,_=SOUTH.frame(s);o=p-.06*n;road=dist_on_boundary(rb,o,n);assert len(road)
   for level in [.0005,.002,.004,.008,.012,.025,.05]:
    x=ray(curb,(o[0],level,o[1]),(n[0],0,n[1]),.15);y=ray(combined,(o[0],level,o[1]),(n[0],0,n[1]),.15);z=ray(ov,(o[0],level,o[1]),(n[0],0,n[1]),.15);assert len(x) and len(y) and len(z);g0=float(min(x)-min(road));g1=float(min(y)-min(road));assert g0>.005 and abs(g1)<.002,(T,piece['joint_index'],s,level,g0,g1);alljoint.append([piece['joint_index'],s,level,g0,g1])
   for level in [.06,.065]:
    x=ray(curb,(o[0],level,o[1]),(n[0],0,n[1]),.15);y=ray(combined,(o[0],level,o[1]),(n[0],0,n[1]),.15);z=ray(ov,(o[0],level,o[1]),(n[0],0,n[1]),.15);assert len(x) and len(y) and not len(z) and min(x)==min(y);upper.append([piece['joint_index'],s,level,float(min(y)-min(road))])
  for s in [lo-.001,hi+.001]:
   p,t,n,_=SOUTH.frame(s);o=p-.06*n;z=ray(ov,(o[0],.012,o[1]),(n[0],0,n[1]),.15);assert not len(z);wrong.append(float(s))
 for s in [0.,.002,SOUTH.total-.002,SOUTH.total]:
  p,t,n,_=SOUTH.frame(s);o=p-.06*n;z=ray(ov,(o[0],.012,o[1]),(n[0],0,n[1]),.15);assert not len(z);wrong.append(float(s))
 results[T]={'original_RAW_r1_rejected_168_station_contact_points':old_bad,'actual_R2_raw_rejected_168_station_contact_points':new_bad,'actual_168_station_before_after':allstations,'actual_R2_max_abs_gap_m_all_168':max(raw_full),'actual_internal_joint_multilevel_before_after':alljoint,'actual_internal_joint_max_abs_R2_gap_m':max(abs(i[-1])for i in alljoint),'actual_preserved_upper_recess_controls':upper,'actual_outside_joint_and_external_terminal_negative_controls':wrong}
 for asset in ['D-ROAD-001','D-CURB-001','D-SIDEWALK-001']:
  fp=foundation/(asset+'-'+T+'.glb');assert hashlib.sha256(fp.read_bytes()).hexdigest()==reg['existing_true_stock_source_glb_sha'][fp.name];stock[asset,T]=list(read(fp).values())[0]
multi=[]
for A in ['Near','Far']:
 for B in ['Near','Far']:
  aa=top(tri(M[A]['StreetAsphalt']));ss=top(tri(stock['D-ROAD-001',B]))
  for label,c,t,n in [('Entry',np.array([4.,0.]),np.array([0.,-1.]),np.array([1.,0.])),('Exit',np.array([4.,-16.]),np.array([0.,1.]),np.array([1.,0.])),('Oblique',PORT,-D,N)]:
   for q in np.linspace(-3.8,3.8,17):
    p=c+q*n+.003*t;g=aa(p);o=ss((4.+q,-.003 if label!='Entry'else -3.997));assert g is not None and o is not None;err=abs(g-o);assert err<.0008;multi.append(err)
  assert aa((12.,-8.))is not None and aa((-1.,-8.))is None and aa((17.,-1.))is None and aa((17.,-16.))is None
  negative.append({'curve_tier':A,'stock_tier':B,'actual_unchanged_oblique_positive_three_absent_parcel_negatives':True})
report={'status':'PASS_LOCAL_PHYSICAL_CONTACT_ONLY','source_exact_original_R1_mesh_and_native_collision_unchanged':True,'actual_closed_solid_7_piece_volume_m3':vol,'actual_closed_welded_edges_all_paired':len(nc),'actual_min_double_triangle_area':min(mins),'actual_min_uv_double_triangle_area':uv_area,'both_original_LODs_actual_unchanged_road_and_stone':results,'mixed_LOD_original_native_mesh_road_grade_pairs':len(multi),'mixed_LOD_max_actual_grade_error_m':max(multi),'mixed_LOD_actual_road_shape_negative_controls':negative,'scope':'Raw original R1 failures independently reproduced; corrected true lower mortar toe front. Upper original recessed mortar remains at y>60mm. Visible mesh contact not collision proxy. No whole art or performance claim.'}
(r2/'evidence/actual-r1-r2-mortar-contact-proof.json').write_text(json.dumps(report,indent=2)+'\n');print('ACTUAL DIRECT R2',len(ov),'closed tris',len(multi),'mixed pairs',max(multi));print([(t,len(z['original_RAW_r1_rejected_168_station_contact_points']),len(z['actual_R2_raw_rejected_168_station_contact_points']),z['actual_R2_max_abs_gap_m_all_168'],len(z['actual_internal_joint_multilevel_before_after']),z['actual_internal_joint_max_abs_R2_gap_m'],len(z['actual_preserved_upper_recess_controls']),len(z['actual_outside_joint_and_external_terminal_negative_controls']))for t,z in results.items()])
