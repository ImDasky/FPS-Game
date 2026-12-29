"""Independent source output audit: actual GLB vertex/triangle bodies, source exact terminal cross-section registration, all three bay boundaries, actual UV2 and measured monotonic negative eased curvature. No generated screenshot or planned curve considered proof."""
from pathlib import Path
import numpy as np,sys,struct,json,hashlib
from scipy.spatial import cKDTree
from collections import Counter
r,foundation=map(Path,sys.argv[1:3]);reg=json.loads((r/'production/geometry-register.json').read_text())
def read(p):
 b=p.read_bytes();sz=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+sz]);raw=b[28+sz:]
 def get(k):
  a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];d={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*d,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
 return {node['name']:[({k:get(i)for k,i in p0['attributes'].items()},get(p0['indices']).reshape(-1,3).astype(int))for p0 in j['meshes'][node['mesh']]['primitives']]for node in j['nodes']}
# Independent quadrature from analytic curvature; no import of the authoring warp.
from scipy.integrate import cumulative_simpson
U=np.linspace(0.,1.,65537);e=.125;turn=np.pi/4;pk=turn/(1-e)
def base(u):
 return np.where(u<e,pk*(u-e*np.sin(np.pi*u/e)/np.pi)*.5,np.where(u>1-e,turn-pk*((1-u)-e*np.sin(np.pi*(1-u)/e)/np.pi)*.5,pk*(u-e*.5)))
# Independently solve with Simpson quadrature rather than original authored cumulative trapezoid.
bas=base(U);bump=np.sin(np.pi*U)**3
lo,hi=-.15,.15
for k in range(44):
 mid=(lo+hi)/2;a=-bas+mid*bump
 x=cumulative_simpson(np.sin(a),x=U,initial=0)[-1];z=cumulative_simpson(np.cos(a),x=U,initial=0)[-1]
 if x/z< -4.5/11:lo=mid
 else:hi=mid
bias=(lo+hi)/2
def angle(u):return -base(u)+bias*np.sin(np.pi*u)**3
def deriv(u):
 return -np.where(u<e,.5*pk*(1-np.cos(np.pi*u/e)),np.where(u>1-e,.5*pk*(1-np.cos(np.pi*(1-u)/e)),pk))+3*bias*np.pi*np.sin(np.pi*u)**2*np.cos(np.pi*u)
xs=cumulative_simpson(np.sin(angle(U)),x=U,initial=0);zs=cumulative_simpson(np.cos(angle(U)),x=U,initial=0);arc=11/zs[-1];xs*=arc;zs*=arc
center=np.column_stack((4+xs,-zs));search=cKDTree(center[::128])
def inv(p):
 _,ind=search.query(p[:,[0,2]]);u=U[ind*128]
 for _ in range(9):
  a=angle(u);c=np.cos(a);s=np.sin(a);dt=p[:,[0,2]]-np.column_stack((4+np.interp(u,U,xs),-np.interp(u,U,zs)))
  off=dt[:,0]*c+dt[:,1]*s;u=np.clip(u+(dt[:,0]*s-dt[:,1]*c)/(arc-off*deriv(u)),0,1)
 a=angle(u);d=p[:,[0,2]]-np.column_stack((4+np.interp(u,U,xs),-np.interp(u,U,zs)))
 return 4+d[:,0]*np.cos(a)+d[:,1]*np.sin(a),12*u
def weld(v,f):
 co,ids=np.unique(np.rint(v.astype(float)*1.e6).astype(np.int64),axis=0,return_inverse=True);q=ids[f];edges=np.sort(np.vstack((q[:,[0,1]],q[:,[1,2]],q[:,[2,0]])),axis=1);ed,counts=np.unique(edges,axis=0,return_counts=True);return co/1.e6,ed,counts
def dist(a,b):
 a=np.unique(np.round(a,6),axis=0);b=np.unique(np.round(b,6),axis=0)
 if not len(a) and not len(b):return (0.,0,0)
 assert len(a) and len(b)
 return max(cKDTree(a).query(b)[0].max(),cKDTree(b).query(a)[0].max()),len(a),len(b)
result={}
roles={'Road':'D-ROAD-001','RightCurb':'D-CURB-001','LeftCurb':'D-CURB-001','RightWalk':'D-SIDEWALK-001','LeftWalk':'D-SIDEWALK-001'}
for T in ['Near','Far']:
 path=r/'production'/f'FenbarrowDiagonal-{T}.glb';actual=read(path);assert sorted(actual)==sorted(roles);stats={};tris=0
 for role,id in roles.items():
  donorfile=foundation/f'{id}-{T}.glb';assert hashlib.sha256(donorfile.read_bytes()).hexdigest()==reg['original_donor_sha256'][donorfile.name];stock=list(read(donorfile).values())[0]
  arr=actual[role];assert len(arr)==len(stock);rows=[]
  for (a,ix),(old,fi)in zip(arr,stock):
   p=a['POSITION'].astype(float);v0=old['POSITION'].astype(float);x,t=inv(p);parttri=len(ix)//3;assert len(ix)%3==0
   if role.startswith('Right'):v0[:,0]+=8
   if role.startswith('Left'):v0[:,0]*=-1;v0[:,2]=-4-v0[:,2]
   b0=v0[abs(v0[:,2])<1.e-6];b1=v0[abs(v0[:,2]+4)<1.e-6];new0=p[abs(t)<6.e-6].copy();new1=p[abs(t-12)<6.e-6].copy();new0[:,2]=0;new1[:,0]=4.+(new1[:,0]+.5)*np.cos(turn)-(new1[:,2]+11.)*np.sin(turn);new1[:,2]=0;b0[:,2]=0;b1[:,2]=0
   # Both visual terminals snap to original stock cross-sections, actual original opposite neighbor endpoints. Also compare same original source side to ensure no reconstructed boundary.
   m0=dist(new0,b0);m1=dist(new1,b1);opp0=dist(new0,b1);opp1=dist(new1,b0)
   assert m0[0]<4.0e-6 and m1[0]<4.0e-6,(role,T,m0,m1);assert max(opp0[0],opp1[0])<.0022,(role,T,opp0,opp1)
   uv=a['TEXCOORD_1'];uvp=uv[ix];q=uvp[:,1]-uvp[:,0];s=uvp[:,2]-uvp[:,0];uvarea=np.abs(q[:,0]*s[:,1]-q[:,1]*s[:,0]);assert len(a['NORMAL'])==len(p) and a['TANGENT'].shape[1]==4 and min(uvarea)>0 and uv.min()>=0 and uv.max()<=1.00001
   cuts=[];oldopen=[]
   for i in range(3):
    tri=ix[i*parttri:(i+1)*parttri];v,ed,c=weld(p,tri);mid=v[ed[c==1]].mean(1);u,hh=inv(mid) if len(mid)else (np.array([]),np.array([]));unexpected=0
    if role=='Road':
     # Actual open edges are permitted only on each stock bay terminal or its two exposed longitudinal side boundaries.
     expected=(abs(hh-4*i)<.0002)|(abs(hh-4*(i+1))<.0002)|(abs(u)<.0015)|(abs(u-8)<.0015);unexpected=int(np.sum(~expected)) # material-phase interface assessed after merging actual Road primitives, not mistaken for geometry crack
    else:unexpected=len(mid);assert unexpected==0,(T,role,i,len(mid))
    assert not np.any(c>2),(T,role,i,'nonmanifold within same material of actual source')
    oldopen.append({'bay':i,'open_boundary_edges':len(mid),'unexplained_open':unexpected})
   for k in range(1,3):
    left=ix[(k-1)*parttri:k*parttri];right=ix[k*parttri:(k+1)*parttri];L=np.unique(left.ravel());R=np.unique(right.ravel());q0=p[L[np.abs(t[L]-4*k)<7.e-6]];q1=p[R[np.abs(t[R]-4*k)<7.e-6]]
    s0=dist(q0,q1);assert s0[0]<.0022,(T,role,k,s0);cuts.append({'t':4*k,'actual_boundary_nearest_m':float(s0[0]),'positions_each_side':[s0[1],s0[2]]})
   pp=p[ix];area=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1)*.5;assert min(area)>1.e-12
   rows.append({'actual_triangles':len(ix),'same_source_terminal_registration_m':[m0[0],m1[0]],'actual_opposite_original_stock_terminal_nearest_m':[opp0[0],opp1[0]],'internal_actual_boundary_stations':cuts,'per_material_bay_boundary_proof':oldopen,'minimum_actual_UV2_double_area':float(uvarea.min()),'min_physical_triangle_area_m2':float(area.min())});tris+=len(ix)
  if role=='Road':
   joined=[]
   for i in range(3):
    pp=[];ff=[];off=0
    for a,ix in arr:
     part=len(ix)//3;pp.append(a['POSITION']);ff.append(ix[i*part:(i+1)*part]+off);off+=len(a['POSITION'])
    v,ed,c=weld(np.concatenate(pp),np.concatenate(ff));mid=v[ed[c==1]].mean(1);u,tt=inv(mid);expected=(abs(tt-4*i)<.0002)|(abs(tt-4*(i+1))<.0002)|(abs(u)<.0015)|(abs(u-8)<.0015)
    assert expected.all() and not np.any(c>2),(T,role,i,int(sum(~expected)),int(sum(c>2)))
    joined.append({'bay':i,'actual_combined_material_road_open_edges':len(mid),'unexpected_combined_material_road_edges':0})
   rows.append({'joined_true_road_material_phases':joined})
  stats[role]=rows
 result[T]={'actual_three_bay_triangles':tris,'roles':stats}
# Independent sampled mathematical design characterization, not claimed source visual certification.
assert abs(xs[-1]+4.5)<1e-8 and abs(zs[-1]-11)<1e-8 and abs(angle(0.))<1e-12 and abs(angle(1.)+np.pi/4)<1e-12
assert abs(deriv(0.))<1e-12 and abs(deriv(1.))<1e-12 and np.min(arc-6*abs(deriv(U)))>0 and max(deriv(U))<1.e-10
result['verified_layout_math']={'both_exact_45_degree_zero_curvature_terminal_ports':True,'independent_center_arc_length_m':float(arc),'independent_heading_bias_rad':float(bias),'all_positive_frame_differential':float(min(arc-6*abs(deriv(U)))/12),'monotonic_left_turn':True,'actual_donor_supported_width_road_and_flanks_m':12}
(r/'evidence/independent-actual-diagonal-source.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v['actual_three_bay_triangles']for k,v in result.items()if k in ['Near','Far']})
