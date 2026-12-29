extends SceneTree
var checks=[]
var failed=[]
func ck(n:String,yes:bool):
 checks.append({"name":n,"pass":yes})
 if not yes:failed.append(n)
func vec(q):
 return Vector3(float(q[0]),float(q[1]),float(q[2]))
func hit(world,from:Vector3,to:Vector3,layers:int):
 return world.intersect_ray(PhysicsRayQueryParameters3D.create(from,to,layers))
func inspection_bvh(mesh:Mesh):
 # Submillimetre faces in metre coordinates fall below Godot TriangleMesh segment epsilon here. Work in millimetres for the temporary inspection BVH only; production vertex positions and physics receiver remain in metres.
 var a=mesh.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX].duplicate()
 for j in v.size():v[j]=v[j]*1000.0
 a[Mesh.ARRAY_VERTEX]=v
 var fixture=ArrayMesh.new();fixture.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
 return fixture.generate_triangle_mesh()
func _initialize():call_deferred("run")
func run():
 var path=OS.get_environment("WYNDLEY_PATH")
 var ps=JSON.parse_string(FileAccess.get_file_as_string("res://proof/probe-stations.json"))
 var authored=JSON.parse_string(FileAccess.get_file_as_string("res://proof/source-geometry.json"))
 var scene=load(path+"/F-BRICK-004.tscn") as PackedScene
 var stage=Node3D.new();root.add_child(stage)
 var obj=scene.instantiate();stage.add_child(obj)
 ck("original passive native prefab; no components unrelated to static art",obj.get_meta("asset_id")=="F-BRICK-004" and obj.get_child_count()==2 and obj.find_children("*","CollisionObject3D").is_empty())
 var floor0=load("res://host/D-SIDEWALK-003.tscn").instantiate();stage.add_child(floor0)
 var near=obj.get_node("Near");var far=obj.get_node("Far");var m0=near.material_override;var info={};var tri_bvhs={}
 for k in ["Near","Far"]:
  var inst=obj.get_node(k) as MeshInstance3D;var mesh=inst.mesh;var arrays=mesh.surface_get_arrays(0);var v=arrays[Mesh.ARRAY_VERTEX];var n=arrays[Mesh.ARRAY_NORMAL];var uv=arrays[Mesh.ARRAY_TEX_UV];var tg=arrays[Mesh.ARRAY_TANGENT];var ix=arrays[Mesh.ARRAY_INDEX];var valid=true;var vmin=INF
  for j in v.size():
   vmin=min(v[j].y,vmin)
   if not v[j].is_finite() or not n[j].is_finite() or abs(n[j].length()-1)>.005 or not uv[j].is_finite() or uv[j].x<0 or uv[j].x>1 or uv[j].y<0 or uv[j].y>1:valid=false
  var dims=mesh.get_aabb().size
  ck(k+": one surface and exact native triangle count",mesh.get_surface_count()==1 and ix.size()/3==(12416 if k=="Near"else 2048))
  ck(k+": true native metre footprint and contact plane",dims.x>.130 and dims.x<.137 and dims.z>.062 and dims.z<.070 and dims.y>.045 and dims.y<.048 and abs(vmin)<.00001 and dims.distance_to(vec(authored[k].solid_bounds_m[1])-vec(authored[k].solid_bounds_m[0]))<.000035)
  ck(k+": complete finite native shading coordinates",valid and tg.size()==4*v.size() and uv.size()==v.size() and n.size()==v.size())
  ck(k+": original one-slot fully registered nonmetal material",inst.material_override==m0 and m0 is StandardMaterial3D and m0.metallic==0. and m0.roughness_texture!=null and m0.normal_enabled and m0.ao_enabled)
  ck(k+": correct visibility interval",is_equal_approx(inst.visibility_range_begin,0 if k=="Near"else 2.2) and is_equal_approx(inst.visibility_range_end,2.2 if k=="Near"else 13.))
  var normal_control=load("res://proof/SM_URB_Wyndley_"+("NoMortarControl" if k=="Near"else "FarNoMortarControl")+".obj")
  var bytes_ix=normal_control.surface_get_arrays(0)[Mesh.ARRAY_INDEX]
  ck(k+": no-mortar fixture actually removes the bedding geometry",bytes_ix.size()/3==(8576 if k=="Near"else 1280) and bytes_ix.size()<ix.size())
  tri_bvhs[k]=[inspection_bvh(inst.mesh),inspection_bvh(normal_control)]
  info[k]={"vertices":v.size(),"triangles":ix.size()/3,"AABB":str(mesh.get_aabb()),"removed_with_mortar":(ix.size()-bytes_ix.size())/3}
  for pt in ps.supports:
   var a=vec(pt);var ds=INF
   for vtx in v:ds=min(ds,vtx.distance_to(a))
   ck(k+": actual source support vertex present "+str(a.x),ds<.000014)
 for role in {"BaseColor":m0.albedo_texture,"Roughness":m0.roughness_texture,"NormalGL":m0.normal_texture,"AO":m0.ao_texture}:
  var tex={"BaseColor":m0.albedo_texture,"Roughness":m0.roughness_texture,"NormalGL":m0.normal_texture,"AO":m0.ao_texture}[role];var img=tex.get_image();var orig=Image.new();var ok=orig.load_png_from_buffer(FileAccess.get_file_as_bytes(path+"/maps/Wyndley_"+role+".png"))==OK
  ck(role+": native mips and actual atlas dimension",img.has_mipmaps() and img.get_width()==768 and img.get_height()==768)
  img.clear_mipmaps();img.convert(Image.FORMAT_RGBA8);orig.convert(Image.FORMAT_RGBA8)
  ck(role+": exact lossless input mip zero",ok and img.get_data()==orig.get_data())
 await physics_frame;await physics_frame
 var ds=stage.get_world_3d().direct_space_state;var tissue={};var contact_records=[]
 for k in ["Near","Far"]:
  var rays={"under_mortar":[],"outside_mortar":[],"through_loss":[]};var mask=8 if k=="Near"else 32
  for phase in ["under_mortar","outside_mortar","through_loss"]:
   for j in ps[phase].size():
    var q=vec(ps[phase][j]);var anchor=Vector3(q.x*1000,0,q.z*1000);var h=tri_bvhs[k][0].intersect_segment(anchor+Vector3.UP*120,anchor-Vector3.UP*20);var c=tri_bvhs[k][1].intersect_segment(anchor+Vector3.UP*120,anchor-Vector3.UP*20)
    var delta=-999. if h.is_empty() or c.is_empty()else(h.position.y-c.position.y)
    rays[phase].append(delta)
    ck(k+": actual "+phase+" ray pair "+str(j),delta>1.0 and delta<7.0 if phase=="under_mortar"else abs(delta)<.018)
  tissue[k]=rays
 for angle in [0.,90.,180.]:
  obj.rotation.y=deg_to_rad(angle)
  for loc in [Vector3(.75,.1,-1.48),Vector3(1.25,.1,-2.38),Vector3(.45,.1,-2.85)]:
   obj.position=loc
   for j in ps.supports.size():
    var q=obj.to_global(vec(ps.supports[j]));var h=hit(ds,q+Vector3.UP*.15,q-Vector3.UP*.15,1)
    var delta=999. if h.is_empty() else 1000*abs(h.position.y-q.y)
    ck("actual sidewalk receives support "+str(loc.x)+"/"+str(angle)+"/"+str(j),delta<.15)
    ck("same ray rejects +4mm hovering support "+str(loc.x)+"/"+str(angle)+"/"+str(j),not h.is_empty() and 1000*abs(h.position.y-(q.y+.004))>3.7)
    contact_records.append(delta)
 var result={"asset_id":"F-BRICK-004","checks":checks,"failed":failed,"count":checks.size(),"tiers":info,"actual_native_mortar_against_no_mortar_mm":tissue,"actual_support_gaps_mm":contact_records,"engine":Engine.get_version_info().string,"scope":"Actual Godot cold native geom/resource/physics queries; three non-collinear support points at 3 real walk locations × 3 rotations; original D-SIDEWALK-003 R2 receiver. Actual imported triangle arrays measured in a millimetre-unit inspection BVH for tiny facets, independent global physics rays against original sidewalk. No simulated debris shape. No native-GPU pixels, full-map integration or FPS claim."}
 print("WYNDLEY_RESULT ",JSON.stringify(result))
 quit(0 if failed.is_empty() else 6)
