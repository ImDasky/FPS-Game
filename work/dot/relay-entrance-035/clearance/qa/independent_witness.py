"""Independent Blender-native contact witness and AABB no-contact certificates.
No import of the producer's distance or witness code. Some boxes may be close; the test does not convert a lower bound into a contact claim.
"""
import hashlib,itertools,json,math,sys
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
d=Path(bpy.data.filepath)
expected='4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(d)==expected and bpy.app.version_string=='4.3.2'
s=bpy.context.scene; o=s.objects['Relay / Low screen'];prior=o.location.copy();out={}
def ab_dis(l,h,ql,qh):
 sep=np.maximum(0,np.maximum(l-qh,ql-h));return np.sum(sep*sep,axis=-1)
def aabb_counts(dg,sign):
 # radius and deliberate clearance to challenge: these are cases only, not a runtime body.
 query={ 'outer_narrow_r180':(sign*.6,.18), 'outer_narrow_limit_r1929':(sign*.6,.1929), 'center_wide_r300':(0.,.30)}
 data={nm:{'radius_or_bound_m':v,'eligible_triangle_aabbs':0,'eligible_mesh_instances':0,
            'potential_unconverted_visuals':[], 'eligible_hidden_render_meshes':0} for nm,(x,v) in query.items()}
 boxes={}
 for n,(x,v) in query.items():
  # The radius-expanded diagnostic is a regression guard with the SAME .18 spine, not a different profile.
  spine=.18 if n.startswith('outer') else .30
  boxes[n]=(np.array([x,-9.,.035+spine]),np.array([x,3.1,.035+1.7-spine]),v*v)
 for i in dg.object_instances:
  ob=i.object
  if not i.show_self or ob.type not in {'MESH','FONT','CURVE','SURFACE','META'}:continue
  B=np.array(i.matrix_world,dtype=np.float64);Q=np.array(ob.bound_box,dtype=np.float64)
  C=Q@B[:3,:3].T+B[:3,3]; lo=C.min(axis=0);hi=C.max(axis=0)
  hits=[k for k,(ql,qh,rr) in boxes.items() if np.all(Q==-1.) or ab_dis(lo,hi,ql,qh)<=rr+1e-12]
  if not hits:continue
  if ob.type!='MESH':
   for n in hits:data[n]['potential_unconverted_visuals'].append(ob.name)
   continue
  m=ob.data
  if not len(m.vertices):continue
  m.calc_loop_triangles()
  verts=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',verts)
  world=verts.reshape((-1,3)).astype(np.float64)@B[:3,:3].T+B[:3,3]
  inds=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',inds);inds=inds.reshape((-1,3))
  counts={k:0 for k in hits}
  for pos in range(0,len(inds),30000):
   TS=world[inds[pos:pos+30000]];l=TS.min(axis=1);h=TS.max(axis=1)
   for k in hits:
    ql,qh,rr=boxes[k];counts[k]+=int((ab_dis(l,h,ql,qh)<=rr+1e-12).sum())
  for k,c in counts.items():
   data[k]['eligible_triangle_aabbs']+=c
   data[k]['eligible_mesh_instances']+=int(bool(c))
   data[k]['eligible_hidden_render_meshes']+=int(ob.hide_render and c>0)
 return data
def trace(dg,start,vec):
 ok,p,n,f,ob,_=s.ray_cast(dg,Vector(start),Vector(vec),distance=.7)
 return {'name':ob.name,'point':list(p)} if ok else None
try:
 for sign in (1,-1):
  o.location.x=sign*1.47;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  eye=(sign*.60,-4.452,.338);direction=(sign,0.,0.)
  assert .035+.30<eye[2]<.035+1.70-.30
  near=trace(dg,eye,direction)
  assert near and near['name']=='01 • Core and cap.007'
  capdelta=abs(near['point'][0]-eye[0]);assert abs(capdelta-.193)<2e-5
  caps=[];cores=[]
  for inst in dg.object_instances:
   ob=inst.object
   if not inst.is_instance or not inst.parent or inst.parent.name!=o.name or ob.type!='MESH':continue
   if ob.name not in ('01 • Core and cap','01 • Core and cap.007'):continue
   MM=inst.matrix_world.copy();inv=MM.inverted()
   hit,v,n,idx=ob.ray_cast(inv@Vector(eye),(inv.to_3x3()@Vector(direction)).normalized(),distance=.7)
   assert hit
   w=MM@v
   t={'point':list(w),'render_margin_from_r300_m':(w-Vector(eye)).length-.3,
      'original_rigid_body':ob.original.rigid_body is not None,'original_collision_modifier':any(m.type=='COLLISION' for m in ob.original.modifiers)}
   (cores if ob.name.endswith('cap') else caps).append(t)
  assert len(cores)==len(caps)==1 and abs(cores[0]['render_margin_from_r300_m']+.0345)<2e-5
  cert=aabb_counts(dg,sign)
  out[str(sign)]={'tested_yz_inside_r300_spine':[eye[1],eye[2]],'first_native_hit':near,'original_screen_cap_instance':caps[0],'original_screen_core_only':cores[0],'aabb_no_contact_checks':cert}
finally:
 o.location=prior;bpy.context.view_layer.update()
assert sha(d)==expected
print('CLEARANCE_QA',json.dumps({'input_unchanged':True,'stock_sha256':expected,'checks':out,'scope':'static visual geometry only; no shape or engine acceptance'},sort_keys=True))
