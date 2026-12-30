extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
 checks.append({"name":n,"pass":b})
 if not b:failed.append(n)
func _initialize():call_deferred("run")
func arr(v):return [v.x,v.y,v.z]
func run():
 var path=OS.get_environment("ORMS_PATH");var use=OS.get_environment("ORMS_RECEIVER")=="1"
 var h=Node3D.new();root.add_child(h);var asset=(load(path+"/F-LOOSE_CABLE-003.tscn")as PackedScene).instantiate();h.add_child(asset)
 var floor;var geom
 if use:
  floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();h.add_child(floor);geom=floor.get_node('Near').mesh.generate_triangle_mesh();asset.position=Vector3(1.646,.1,-1.563)
 else:
  floor=StaticBody3D.new();h.add_child(floor);var c=CollisionShape3D.new();floor.add_child(c);var b=BoxShape3D.new();b.size=Vector3(1,.1,1);c.shape=b;c.position.y=-.05
 await physics_frame;await physics_frame
 var space=h.get_world_3d().direct_space_state;ck('actual static decorative two-tier scene; no collider',asset.get_child_count()==2 and asset.find_children('*','CollisionObject3D').is_empty());var reports={};var mat=asset.get_node('Near').material_override
 ck('exact native shared shader no new textures',mat is ShaderMaterial and mat.shader.resource_path.ends_with('/Ormsgate_Surface.gdshader') and mat==asset.get_node('Far').material_override)
 for key in ['graphite','micro_skin','mould_rough','floor_dust']:
  var tx=mat.get_shader_parameter(key);ck('original shared donor '+key,tx is Texture2D and tx.resource_path.contains('/03/'))
 for i in 2:
  var tier='Near' if i==0 else 'Far';var n=asset.get_node(tier)as MeshInstance3D;var m=n.mesh;var q=m.surface_get_arrays(0);var vs=q[Mesh.ARRAY_VERTEX];var nor=q[Mesh.ARRAY_NORMAL];var ids=q[Mesh.ARRAY_INDEX];var uv=q[Mesh.ARRAY_TEX_UV];var foot=[];var all={};var normal_fail=0
  ck(tier+' real imported original triangles',m.get_surface_count()==1 and ids.size()/3==[12880,3888][i] and n.mesh.resource_path.ends_with('Ormsgate_'+tier+'.obj'))
  ck(tier+' explicit expected LOD range',abs(n.visibility_range_begin-[0.,2.5][i])<.00001 and abs(n.visibility_range_end-[2.5,12.][i])<.00001)
  ck(tier+' UV+normal channels present',nor.size()==vs.size() and uv.size()==vs.size())
  for k in vs.size():
   var v=vs[k];all[str(v)]=v
   if not v.is_finite()or not nor[k].is_finite() or abs(nor[k].length()-1.)>.001 or not uv[k].is_finite():normal_fail+=1
  ck(tier+' finite unit normals and UV data',normal_fail==0)
  ck(tier+' actual meter silhouette dimensions',abs(m.get_aabb().size.x-.216584)<.0003 and abs(m.get_aabb().size.z-.165112)<.0003)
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
  reports[tier]={"triangles":ids.size()/3,"unique_vertices":all.size(),"contacts":foot.size(),"below":below,"miss":miss,"relative_actual_receiver_clearance_mm":[min_d,max_d],"actual_move_restore":states,"mesh":n.mesh.resource_path}
 var report={"asset":"F-LOOSE_CABLE-003","engine":Engine.get_version_info().string,"original_receiver":use,"count":checks.size(),"failed":failed,"checks":checks,"actual":reports,"scope":"Native actual source, four clean hosts, physical raised and sunk negative controls; headless graphical/performance gate open."}
 print("ORMS_RESULT ",JSON.stringify(report));quit(0 if failed.is_empty()else 5)
