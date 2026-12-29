"""Direct actual Godot imported index positions and ConcavePolygonShape3D.get_faces geometry audit.
Independent of native physics query length; true geometry and actual generated shape input, not internal backend implementation.
"""
from pathlib import Path
import sys,json
import numpy as np
D,P=map(Path,sys.argv[1:]);j=json.loads(P.read_text());arrays={};source_equal={}
for key in ['R11BrickNear','R11BrickFar','R11Mortar','R2BrickNear','R2BrickFar','R2Mortar']:
 v=np.fromfile(D/(key+'.xyz'),'<f4').reshape(-1,3);i=np.fromfile(D/(key+'.idx'),'<i4').reshape(-1,3);s=np.fromfile(D/(key+'.concave'),'<f4').reshape(-1,3,3);t=v[i]
 delta=float(np.max(np.abs(t-s)))*1000
 source_equal[key]={"same_triangle_count":len(t)==len(s),"identical_order_and_positions":bool(np.array_equal(t,s)),"corresponding_ordered_triangle_coordinate_max_delta_mm":delta,"same_order_geometry_within_0_051mm":delta<.051}
 assert len(t)==len(s) and delta<.051,key
 # Godot generated concave source data is slightly quantized (up to 0.0501mm); not bit-identical.
 arrays[key]=t.astype(float);arrays[key+"ShapeSource"]=s.astype(float)
class Ray:
 def __init__(self,tri,ax):
  self.ax=ax;self.dim=[i for i in range(3) if i!=ax];x=tri[:,:,self.dim];p=x[:,0];a=x[:,1]-p;b=x[:,2]-p;den=a[:,0]*b[:,1]-a[:,1]*b[:,0];m=abs(den)>1e-12
  self.p=p[m];self.a=a[m];self.b=b[m];self.de=den[m];self.xyz=tri[m][:,:,ax];self.low=x[m].min(1);self.high=x[m].max(1)
 def hits(self,pos):
  q=np.asarray(pos)[self.dim];m=((q>=self.low-1e-7)&(q<=self.high+1e-7)).all(1);w=q-self.p[m];a=self.a[m];b=self.b[m];de=self.de[m];s=(w[:,0]*b[:,1]-w[:,1]*b[:,0])/de;t=(a[:,0]*w[:,1]-a[:,1]*w[:,0])/de
  ok=(s>=-1e-5)&(t>=-1e-5)&(s+t<=1+1e-5);xyz=self.xyz[m]
  return (xyz[:,0]+s*(xyz[:,1]-xyz[:,0])+t*(xyz[:,2]-xyz[:,0]))[ok]
rays={(k,ax):Ray(v,ax) for k,v in arrays.items() for ax in [0,2]}
rows=[];raked=[];shape_raked=[]
for h in j['head_joints']:
 side=h[0]=='side';ax=0 if side else 2;s=(h[1]+h[2])/2;y=(h[3]+h[4])/2;q=h[5];p=[1+q,y,s] if side else [s,y,q];expected=h[6] in range(18,23)
 old=rays['R11Mortar',ax].hits(p).max();new=rays['R2Mortar',ax].hits(p).max();delta=(old-new)*1000
 assert abs(old-p[ax])<.0003
 assert 1.7<delta<3.3 if expected else abs(delta)<.3,(h,delta)
 sq1=rays['R11MortarShapeSource',ax].hits(p).max();sq2=rays['R2MortarShapeSource',ax].hits(p).max();sd=(sq1-sq2)*1000
 assert abs(sq1-p[ax])<.00035
 assert 1.65<sd<3.35 if expected else abs(sd)<.35
 if expected:raked.append(delta);shape_raked.append(sd)
 rows.append(dict(kind='head',selected=expected,depth_mm=float(delta),concave_source_depth_mm=float(sd)))
for h in j['bed_joints']:
 y=(h[0]+h[1])/2;q=h[2]
 for side in [False,True]:
  ax=0 if side else 2
  for s in ([-.07,-.18,-.31,-.40] if side else [.60,.72,.84,.95]):
   p=[1+q,y,s] if side else [s,y,q];expected=1.35<=y<=1.74
   old=rays['R11Mortar',ax].hits(p).max();new=rays['R2Mortar',ax].hits(p).max();delta=(old-new)*1000
   assert abs(old-p[ax])<.0003
   assert 1.7<delta<3.3 if expected else abs(delta)<.3,(h,side,s,delta)
   sq1=rays['R11MortarShapeSource',ax].hits(p).max();sq2=rays['R2MortarShapeSource',ax].hits(p).max();sd=(sq1-sq2)*1000
   assert abs(sq1-p[ax])<.00035
   assert 1.65<sd<3.35 if expected else abs(sd)<.35
   if expected:raked.append(delta);shape_raked.append(sd)
   rows.append(dict(kind='bed',selected=expected,depth_mm=float(delta),concave_source_depth_mm=float(sd)))
backs={}
for tier in ('Near','Far'):
 hits=0;errs=[]
 for b in j['layout']:
  lo=np.asarray(b['lo']);hi=np.asarray(b['hi']);p=(lo+hi)/2
  for ax,flag in [(2,'front'),(0,'side')]:
   if not b[flag]:continue
   q=p.copy();q[ax]=lo[ax];z=rays['R2Brick'+tier,ax].hits(q);z=z[abs(z-lo[ax])<.0015]
   assert len(z)>0,(tier,b['name'],flag);hits+=1;errs.append(float(abs(z-lo[ax]).min()*1000))
 backs[tier]=dict(actual_rear_face_stations=hits,max_rear_datum_error_mm=max(errs))
report={"scope":"Actual imported Godot index-position arrays and native generated concave source face arrays independently read back; direct orthogonal barycentric geometric contact. All native concave source ordered corresponding triangles present with slight quantization up to 0.0501mm, not byte-identical to imported index arrays. Physics internal query short-segment sensitivity separately documented.","source_face_arrays":source_equal,"actual_direct_mortar_stations":len(rows),"selected_real_raked_direct_array_stations":len(raked),"unaltered_original_mortar_stations":len(rows)-len(raked),"actual_native_rake_depth_mm_min_max":[min(raked),max(raked)],"actual_generated_concave_source_rake_depth_mm_min_max":[min(shape_raked),max(shape_raked)],"actual_native_rear_contact":backs,"mortar_measurements":rows}
print(json.dumps(report,indent=2))
