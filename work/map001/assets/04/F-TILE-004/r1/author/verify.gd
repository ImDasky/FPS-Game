extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
 checks.append({"name":n,"pass":b})
 if not b:failed.append(n)
func exact_segment(vs,ids,a,b):
 # Independent two-sided finite-segment Moller test on the actual native imported triangle arrays. The shape witness avoids TriangleMesh API sidedness; original sidewalk contact still uses Godot triangle BVH and real physics rays.
 var vec=b-a;var best=INF;var result={}
 for i in range(0,ids.size(),3):
  var o=vs[ids[i]];var e1=vs[ids[i+1]]-o;var e2=vs[ids[i+2]]-o;var p=vec.cross(e2);var det=e1.dot(p)
  if abs(det)<1e-15:continue
  var inv=1./det;var s=a-o;var u=s.dot(p)*inv
  if u<-.000001 or u>1.000001:continue
  var q=s.cross(e1);var v=vec.dot(q)*inv
  if v<-.000001 or u+v>1.000001:continue
  var t=e2.dot(q)*inv
  if t>=0. and t<=1. and t<best:best=t;result={"position":a+vec*t}
 return result
func cove(t):
 var l=.026;var r=.027;var a=r*PI*.5;var s=t*(l+a+.035)
 if s<l:return [Vector3(0,.0088,-.056+s),Vector3.UP]
 if s<l+a:
  var v=(s-l)/r;return [Vector3(0,.0088+r*(1.-cos(v)),-.056+l+r*sin(v)),Vector3(0,cos(v),-sin(v))]
 return [Vector3(0,.0088+r+s-l-a,-.056+l+r),Vector3(0,0,-1)]
func _initialize():call_deferred("run")
func arr(v):return [v.x,v.y,v.z]
func run():
 var path=OS.get_environment("FARTHILL_PATH");var use=OS.get_environment("FARTHILL_RECEIVER")=="1"
 var h=Node3D.new();root.add_child(h);var asset=(load(path+"/F-TILE-004.tscn")as PackedScene).instantiate();h.add_child(asset)
 var floor;var geom
 if use:
  floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();h.add_child(floor);geom=floor.get_node('Near').mesh.generate_triangle_mesh();asset.position=Vector3(1.646,.1,-1.563)
 else:
  floor=StaticBody3D.new();h.add_child(floor);var c=CollisionShape3D.new();floor.add_child(c);var b=BoxShape3D.new();b.size=Vector3(1,.1,1);c.shape=b;c.position.y=-.05
 await physics_frame;await physics_frame
 var space=h.get_world_3d().direct_space_state;ck('actual static decorative two-tier scene; no collider',asset.get_child_count()==2 and asset.find_children('*','CollisionObject3D').is_empty());var reports={};var mat=asset.get_node('Near').material_override
 ck('exact native shared shader no new textures',mat is ShaderMaterial and mat.shader.resource_path.ends_with('/Farthill_QuarryCove.gdshader') and mat==asset.get_node('Far').material_override)
 for key in ['original_color','original_arm','original_normal']:
  var tx=mat.get_shader_parameter(key);ck('original shared donor '+key,tx is Texture2D and tx.resource_path.contains('/03/'))
 for i in 2:
  var tier='Near' if i==0 else 'Far';var n=asset.get_node(tier)as MeshInstance3D;var m=n.mesh;var q=m.surface_get_arrays(0);var vs=q[Mesh.ARRAY_VERTEX];var nor=q[Mesh.ARRAY_NORMAL];var ids=q[Mesh.ARRAY_INDEX];var uv=q[Mesh.ARRAY_TEX_UV];var foot=[];var all={};var normal_fail=0
  ck(tier+' real imported original triangles',m.get_surface_count()==1 and ids.size()/3==[4832,1536][i] and n.mesh.resource_path.ends_with('Farthill_'+tier+'.obj'))
  ck(tier+' explicit expected LOD range',abs(n.visibility_range_begin-[0.,2.4][i])<.00001 and abs(n.visibility_range_end-[2.4,12.][i])<.00001)
  ck(tier+' UV+normal channels present',nor.size()==vs.size() and uv.size()==vs.size())
  for k in vs.size():
   var v=vs[k];all[str(v)]=v
   if not v.is_finite()or not nor[k].is_finite() or abs(nor[k].length()-1.)>.001 or not uv[k].is_finite():normal_fail+=1
  ck(tier+' finite unit normals and UV data',normal_fail==0)
  ck(tier+' actual meter silhouette dimensions',abs(m.get_aabb().size.x-.138670)<.0004 and abs(m.get_aabb().size.z-.0630)<.0004 and abs(m.get_aabb().size.y-.0708)<.0004)
  var profile=[];var body=m.generate_triangle_mesh();var flat=PlaneMesh.new();flat.size=Vector2(.15,.15);var wrong=flat.generate_triangle_mesh();var failures=0
  for t in [.1,.25,.38,.51,.65,.76,.90]:
   var datum=cove(t);var pt=datum[0];var norm=datum[1];var front=exact_segment(vs,ids,pt+.025*norm,pt-.025*norm);var rear=exact_segment(vs,ids,pt-.025*norm,pt+.025*norm)
   var ok=not front.is_empty() and not rear.is_empty();var d=999.;var thickness=-999.
   if ok:d=(front.position-pt).dot(norm)*1000.;thickness=(front.position-rear.position).dot(norm)*1000.
   ck(tier+' actual cove profile and real ceramic body '+str(t),ok and abs(d)<1.4 and thickness>7.0 and thickness<11.4)
   var no=wrong.intersect_segment(pt+.025*norm,pt-.025*norm);if no.is_empty() or abs((no.position-pt).dot(norm)*1000.)>=1.4:failures+=1
   profile.append({"parameter":t,"actual_face_offset_mm":d,"actual_body_visual_thickness_mm":thickness})
  ck(tier+' actual deliberately flat negative cannot reproduce sculpted cove',failures>=5)
  var min_d=INF;var max_d=-INF;var below=0;var miss=0
  for v in all.values():
   var gp=n.to_global(v);var level=0.
   if use:
    var hit=geom.intersect_segment(gp+Vector3.UP*.15,gp-Vector3.UP*.15)
    if hit.is_empty():miss+=1;continue
    level=hit.position.y
   var dt=(gp.y-level)*1000.;min_d=min(min_d,dt);max_d=max(max_d,dt);if dt<-.025:below+=1
   if abs(dt)<.075:foot.append(v)
  ck(tier+' near/far real receiver all vertices no penetration',below==0 and miss==0 and foot.size()>=40)
  var original=asset.position;var states=[]
  for offset in [0.,4.,-2.,0.]:
   asset.position=original+Vector3.UP*offset*.001;asset.force_update_transform();n.force_update_transform();var actual=0;var lifted=0;var sunk=0;var misses=0
   for v in foot:
    var gp=n.to_global(v);var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(gp+Vector3.UP*.12,gp-Vector3.UP*.12));var val=0.
    if hit.is_empty():misses+=1;continue
    if use:
     var hit2=geom.intersect_segment(gp+Vector3.UP*.15,gp-Vector3.UP*.15)
     if hit2.is_empty():misses+=1;continue
     val=(gp.y-hit2.position.y)*1000.
    else:val=gp.y*1000.
    var physical=(gp.y-hit.position.y)*1000.
    if abs(val)<=.075 and abs(physical)<.12:actual+=1
    if val>3.9 and physical>3.85:lifted+=1
    if val< -1.9 and physical< -1.85:sunk+=1
   ck(tier+' actually moved +'+str(offset)+'mm expected foot support, lift or sink',misses==0 and ((offset==0. and actual==foot.size())or(offset==4. and lifted==foot.size() and actual==0)or(offset== -2. and sunk==foot.size() and actual==0)))
   states.append({"native_offset_mm":offset,"contact":actual,"lifted":lifted,"sunk":sunk,"miss":misses})
  asset.position=original;asset.force_update_transform();n.force_update_transform()
  reports[tier]={"triangles":ids.size()/3,"unique_vertices":all.size(),"contacts":foot.size(),"below":below,"miss":miss,"relative_actual_receiver_clearance_mm":[min_d,max_d],"actual_move_restore":states,"physical_profile":profile,"flat_negative_reject_count":failures,"mesh":n.mesh.resource_path}
 var report={"asset":"F-TILE-004","engine":Engine.get_version_info().string,"original_receiver":use,"count":checks.size(),"failed":failed,"checks":checks,"actual":reports,"scope":"Native actual source, four clean hosts, physical raised and sunk negative controls; headless graphical/performance gate open."}
 print("FARTHILL_RESULT ",JSON.stringify(report));quit(0 if failed.is_empty()else 5)
