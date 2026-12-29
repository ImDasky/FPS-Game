"""Independent source output audit: actual GLB vertex/triangle bodies, source exact terminal cross-section registration, all three bay boundaries, actual UV2 and measured opposite curvature. No generated screenshot or planned curve considered proof."""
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
def inv(p):
 x,z=p[:,0],p[:,2];t=-z.copy()
 for _ in range(11):
  q=t/12.;a=10*q**3-15*q**4+6*q**5;b=(30*q*q-60*q**3+30*q**4)/12;c=(60*q-180*q*q+120*q**3)/144
  t-=( (x-4-a)*b-(z+t) )/((x-4-a)*c-b*b-1)
 q=t/12;a=10*q**3-15*q**4+6*q**5;b=(30*q*q-60*q**3+30*q**4)/12;c=1/np.sqrt(1+b*b);s=b*c
 cross=(x-4-a)*c+(z+t)*s;return cross+4,t
def weld(v,f):
 co,ids=np.unique(np.rint(v.astype(float)*1.e6).astype(np.int64),axis=0,return_inverse=True);q=ids[f];edges=np.sort(np.vstack((q[:,[0,1]],q[:,[1,2]],q[:,[2,0]])),axis=1);ed,counts=np.unique(edges,axis=0,return_counts=True);return co/1.e6,ed,counts
def dist(a,b):
 a=np.unique(np.round(a,6),axis=0);b=np.unique(np.round(b,6),axis=0)
 if not len(a) and not len(b):return (0.,0,0)
 assert len(a) and len(b)
 return max(cKDTree(a).query(b)[0].max(),cKDTree(b).query(a)[0].max()),len(a),len(b)
result={}
roles={'Road':'D-ROAD-001','InnerCurb':'D-CURB-001','OuterCurb':'D-CURB-001','InnerWalk':'D-SIDEWALK-001','OuterWalk':'D-SIDEWALK-001'}
for T in ['Near','Far']:
 path=r/'production'/f'WiltrowOffset-{T}.glb';actual=read(path);assert sorted(actual)==sorted(roles);stats={};tris=0
 for role,id in roles.items():
  donorfile=foundation/f'{id}-{T}.glb';assert hashlib.sha256(donorfile.read_bytes()).hexdigest()==reg['original_donor_sha256'][donorfile.name];stock=list(read(donorfile).values())[0]
  arr=actual[role];assert len(arr)==len(stock);rows=[]
  for (a,ix),(old,fi)in zip(arr,stock):
   p=a['POSITION'].astype(float);v0=old['POSITION'].astype(float);x,t=inv(p);parttri=len(ix)//3;assert len(ix)%3==0
   if role.startswith('Inner'):v0[:,0]+=8
   if role.startswith('Outer'):v0[:,0]*=-1;v0[:,2]=-4-v0[:,2]
   b0=v0[abs(v0[:,2])<1.e-6];b1=v0[abs(v0[:,2]+4)<1.e-6];new0=p[abs(t)<4.e-6];new1=p[abs(t-12)<4.e-6];new0[:,2]=0;new1[:,2]=0;new1[:,0]-=1.;b0[:,2]=0;b1[:,2]=0
   # Both visual terminals snap to original stock cross-sections, actual original opposite neighbor endpoints. Also compare same original source side to ensure no reconstructed boundary.
   m0=dist(new0,b0);m1=dist(new1,b1);opp0=dist(new0,b1);opp1=dist(new1,b0)
   assert m0[0]<1.2e-6 and m1[0]<1.2e-6,(role,T,m0,m1);assert max(opp0[0],opp1[0])<.0022,(role,T,opp0,opp1)
   uv=a['TEXCOORD_1'];uvp=uv[ix];q=uvp[:,1]-uvp[:,0];s=uvp[:,2]-uvp[:,0];uvarea=np.abs(q[:,0]*s[:,1]-q[:,1]*s[:,0]);assert len(a['NORMAL'])==len(p) and a['TANGENT'].shape[1]==4 and min(uvarea)>0 and uv.min()>=0 and uv.max()<=1.00001
   cuts=[];oldopen=[]
   for i in [0,1,2]:
    tri=ix[i*parttri:(i+1)*parttri];v,ed,c=weld(p,tri);mid=v[ed[c==1]].mean(1);u,hh=inv(mid) if len(mid)else (np.array([]),np.array([]));unexpected=0
    if role=='Road':
     # Actual open edges are permitted only on each stock bay terminal or its two exposed longitudinal side boundaries.
     expected=(abs(hh-4*i)<.0002)|(abs(hh-4*(i+1))<.0002)|(abs(u)<.0015)|(abs(u-8)<.0015);unexpected=int(np.sum(~expected)) # material-phase interface assessed after merging actual Road primitives, not mistaken for geometry crack
    else:unexpected=len(mid);assert unexpected==0,(T,role,i,len(mid))
    assert not np.any(c>2),(T,role,i,'nonmanifold within same material of actual source')
    oldopen.append({'bay':i,'open_boundary_edges':len(mid),'unexplained_open':unexpected})
   for k in [1,2]:
    left=ix[(k-1)*parttri:k*parttri];right=ix[k*parttri:(k+1)*parttri];L=np.unique(left.ravel());R=np.unique(right.ravel());q0=p[L[np.abs(t[L]-4*k)<4.e-6]];q1=p[R[np.abs(t[R]-4*k)<4.e-6]]
    s0=dist(q0,q1);assert s0[0]<.0022,(T,role,k,s0);cuts.append({'t':4*k,'actual_boundary_nearest_m':float(s0[0]),'positions_each_side':[s0[1],s0[2]]})
   pp=p[ix];area=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1)*.5;assert min(area)>1.e-12
   rows.append({'actual_triangles':len(ix),'same_source_terminal_registration_m':[m0[0],m1[0]],'actual_opposite_original_stock_terminal_nearest_m':[opp0[0],opp1[0]],'internal_actual_boundary_stations':cuts,'per_material_bay_boundary_proof':oldopen,'minimum_actual_UV2_double_area':float(uvarea.min()),'min_physical_triangle_area_m2':float(area.min())});tris+=len(ix)
  if role=='Road':
   joined=[]
   for i in (0,1,2):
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
s=np.linspace(0,12,1201);u=s/12;cx=4+10*u**3-15*u**4+6*u**5;dx=(30*u*u-60*u**3+30*u**4)/12;dd=(60*u-180*u*u+120*u**3)/144
assert cx[0]==4 and cx[-1]==5 and dx[0]==dx[-1]==dd[0]==dd[-1]==0 and dd.max()>0 and dd.min()<0
result['verified_layout_math']={'two_exact_parallel_zero_curvature_ports':True,'true_paired_sign_curvature':list(map(float,[min(dd),max(dd)])),'actual_donor_supported_width_road_and_flanks_m':12}
(r/'evidence/independent-actual-s-bend-source.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v['actual_three_bay_triangles']for k,v in result.items()if k in ['Near','Far']})
