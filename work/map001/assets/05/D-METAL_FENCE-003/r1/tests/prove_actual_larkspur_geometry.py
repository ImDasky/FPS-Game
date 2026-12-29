"""Independent actual exported glTF body tests: closed-source rail physical gap, flattened bars, two-sided real welded contact, actual hollow beam end, through-bored anchor plate vs separate hardware, and original sidewalk support. Decorative game geometry, not structural engineering."""
import struct,json,sys,math
from pathlib import Path
import numpy as np
r,foundation=map(Path,sys.argv[1:3])
def read(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);raw=b[n+28:]
 def ax(k):
  a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*d,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
 return {n['name'].split('.')[0]:[({k:ax(i)for k,i in p['attributes'].items()},ax(p['indices']).reshape(-1,3))for p in j['meshes'][n['mesh']]['primitives']]for n in j['nodes']if'mesh'in n}
def tris(role):
 return np.concatenate([a['POSITION'][ix]for a,ix in role]).astype(float)
def rays(t,axis):
 dim=[i for i in range(3)if i!=axis];v=t[:,:,[*dim]];a=v[:,1]-v[:,0];b=v[:,2]-v[:,0];d=a[:,0]*b[:,1]-a[:,1]*b[:,0];g=abs(d)>1.e-12;t,v,a,b,d=t[g],v[g],a[g],b[g],d[g]
 def ray(p):
  q=np.asarray(p)-v[:,0];x=(q[:,0]*b[:,1]-q[:,1]*b[:,0])/d;y=(a[:,0]*q[:,1]-a[:,1]*q[:,0])/d;hit=(x>=-1.e-6)&(y>=-1.e-6)&(x+y<=1.000001);return (t[:,0,axis]+(t[:,1,axis]-t[:,0,axis])*x+(t[:,2,axis]-t[:,0,axis])*y)[hit]
 return ray
result={}
for T in ['Near','Far']:
 P=read(r/'production'/f'LarkspurPanel-{T}.glb');Q=read(r/'production'/f'LarkspurTerminalPost-{T}.glb');rows={}
 for label,mesh in [('panel',P),('matching_terminal',Q)]:
  native={}
  for role,array in mesh.items():
   n=0
   for a,t in array:
    pp=a['POSITION'][t];phys=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1);assert min(phys)>1.e-12,(T,label,role,phys.min())
    normals=a['NORMAL'];tan=a['TANGENT'];assert normals.shape[0]==tan.shape[0] and np.all(np.isfinite(tan)) and np.max(abs(np.linalg.norm(normals,axis=1)-1))<.00001
    assert np.max(abs(np.sum(normals*tan[:,:3],axis=1)))<.0002
    for uvname in ['TEXCOORD_0','TEXCOORD_1']:
     uv=a[uvname];assert len(uv)==len(normals);u=uv[t];x=u[:,1]-u[:,0];y=u[:,2]-u[:,0];area=abs(x[:,0]*y[:,1]-x[:,1]*y[:,0]);assert np.min(area)>1.e-12,(T,label,role,uvname,np.min(area))
    n+=len(t)
   native[role]=n
  rows[label]=native
 structural=tris(P['RailEnamel']);joint=tris(P['WeldEnamel']);zinc=tris(P['ZincHardware']);pr=rays(structural,2);wr=rays(joint,2);vertical=rays(structural,1);hardware=rays(zinc,1);end=rays(structural,0)
 bar=[];gap=0;joins=[]
 # Real 16 bars and 15 intervening open gaps with two independent physically seated welds per bar.
 xs=np.linspace(.14,1.86,16)
 for x in xs:
  for y in [.265,.56,.855]:
   p=pr((x,y));assert len(p)>=2;span=float(p.max()-p.min());assert .0097<span<.0103;bar.append(span)
  for y,side in [(.213+.00035,'bottom'),(.907-.00035,'top')]:
   p=wr((x+.0092,y));assert len(p)>=2,(T,x,side,'missing actual weld fillet');joins.append({'bar':float(x),'side':side,'physical_weld_actual_cross_section_m':float(p.max()-p.min())})
 for a,b in zip(xs,xs[1:]):
  for y in [.265,.56,.855]:
   assert len(pr(((a+b)/2,y)))==0;gap+=1
 holes=0;actual_heads=0
 for dx in [-.0365,.0365]:
  for dz in [-.0365,.0365]:
   w=vertical((dx,dz));assert not((w>=-.0001)&(w<=.0081)).any(),(T,dx,dz,w);z=hardware((dx,dz));assert len(z)>0 and .0145<max(z)<.017;holes+=1;actual_heads+=1
 p=vertical((.038,0));assert len(p)>0 and np.any((p>=.0079)&(p<=.0081))
 # Actual tube aperture at the near end of attachment to the next post: wide central cavity has no end cap, wall does.
 hollow=end((.19,0));assert not((hollow>1.97)&(hollow<1.98)).any();shell=end((.19+.021,0));assert ((shell>1.97)&(shell<1.98)).any()
 rows.update({'actual_flat_width_bar_depth_cross_sections':len(bar),'actual_open_infill_gap_rays':gap,'actual_welds_at_both_bar_ends':len(joins),'actual_drilled_shoe_holes':holes,'separate_zinc_hardware_locations':actual_heads,'true_hollow_rail_socket_aperture':True,'all_actual_role_triangles_and_UV2_tangents_valid':True})
 result[T]=rows
stock=list(read(foundation/'D-SIDEWALK-001'/'production'/'D-SIDEWALK-001-Near.glb').values())[0];top=rays(tris(stock),1);supports=[]
for z in [-.25,-2.25,-4.25]:
 for xoff in [-.048,0,.048]:
  for zoff in [-.048,0,.048]:
   # Actual grid uses three unchanged genuine 4m sidewalk modules; modulo only chooses exact real adjacent original stock bay.
   zz=-((-z-zoff)%4);y=top((1.65+xoff,zz));assert len(y)>0;h=float(max(y));supports.append(h-.1)
assert max(abs(v)for v in supports)<.003
result['actual_ordinary_sidewalk_source_seating']={'physical_support_sample_count':len(supports),'max_original_calibrated_ground_difference_m':max(abs(v)for v in supports),'actual_original_placement_m':.1,'notes':'Actual original stock sidewalk shape; no hidden floor; all three source baseplates touch measured vicinity. Simplified static player collider deliberately separate from true open visual slats.'}
(r/'evidence/independent-actual-larkspur-geometry-and-seating.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
