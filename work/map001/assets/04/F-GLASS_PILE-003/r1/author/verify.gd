extends SceneTree
var checks=[]
var failed=[]
func ck(n:String,value:bool):
 checks.append({"name":n,"pass":value})
 if not value:failed.append(n)
func vec(q):return Vector3(float(q[0]),float(q[1]),float(q[2]))
func bvh(mesh:Mesh):
 var a=mesh.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX].duplicate()
 for i in v.size():v[i]=v[i]*1000.
 a[Mesh.ARRAY_VERTEX]=v
 var f=ArrayMesh.new();f.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
 return f.generate_triangle_mesh()
func depth(body,p:Vector3):
 var a=body.intersect_segment(p+Vector3.UP*12.,p-Vector3.UP*6.)
 var b=body.intersect_segment(p-Vector3.UP*6.,p+Vector3.UP*12.)
 return -99. if a.is_empty() or b.is_empty() else a.position.y-b.position.y
func exact_tex(tx:Texture2D,path:String,w:int):
 var im=tx.get_image();var orig=Image.new();var ok=orig.load_png_from_buffer(FileAccess.get_file_as_bytes(path))==OK
 ck(path+" actual import size/mips",im.get_width()==w and im.get_height()==w and im.has_mipmaps())
 im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8);orig.convert(Image.FORMAT_RGBA8)
 ck(path+" lossless actual mip zero",ok and im.get_data()==orig.get_data())
func _initialize():call_deferred("run")
func run():
 var loc=OS.get_environment("HARTHFEN_PATH")
 var dep=OS.get_environment("HARTHFEN_SHARED")
 var receiver=OS.get_environment("HARTHFEN_USE_RECEIVER")=="1"
 var src=JSON.parse_string(FileAccess.get_file_as_string("res://proof/source-geometry.json"))
 var md=JSON.parse_string(FileAccess.get_file_as_string("res://proof/caliper-from-real-mesh.json"))
 var host=Node3D.new();root.add_child(host)
 var scene=load(loc+"/F-GLASS_PILE-003.tscn") as PackedScene
 var obj=scene.instantiate();host.add_child(obj)
 ck("Actual original inert 7 Near and 7 Far glazing scene, no collision/gameplay",obj.get_meta("asset_id")=="F-GLASS_PILE-003" and obj.get_child_count()==14 and obj.find_children("*","CollisionObject3D").is_empty())
 if receiver:
  var floor0=load("res://host/D-SIDEWALK-003.tscn").instantiate();host.add_child(floor0)
 else:
  var fixture=StaticBody3D.new();host.add_child(fixture)
  var col=CollisionShape3D.new();fixture.add_child(col)
  var solid=BoxShape3D.new();solid.size=Vector3(2,.1,2);col.shape=solid;col.position.y=-.05
 var actual={}
 var shared_mask:Texture2D
 var shared_normal:Texture2D
 for k in src.keys():
  actual[k]={}
  for tier in ["Near","Far"]:
   var tag=tier+"_"+k;var data=src[k].tiers[tier];var ctrl=src[k].tiers["Flat"+tier];var inst=obj.get_node(tag) as MeshInstance3D
   var mesh=inst.mesh;var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var no=a[Mesh.ARRAY_NORMAL];var u=a[Mesh.ARRAY_TEX_UV];var ix=a[Mesh.ARRAY_INDEX];var tn=a[Mesh.ARRAY_TANGENT]
   var mn=INF;var good=true
   for i in v.size():
    mn=min(mn,v[i].y)
    if not v[i].is_finite() or not no[i].is_finite() or abs(no[i].length()-1)>.005 or not u[i].is_finite() or u[i].x<0 or u[i].x>1 or u[i].y<0 or u[i].y>1:good=false
   ck(tag+" actual native triangle and arrays",ix.size()/3==data.triangles and mesh.get_surface_count()==1 and no.size()==v.size() and tn.size()==v.size()*4 and good)
   var bb=mesh.get_aabb();ck(tag+" actual native metre dimensions and seat",bb.size.distance_to(vec(data.bounds_m[1])-vec(data.bounds_m[0]))<.000025 and abs(mn)<.000001)
   ck(tag+" proper native Near/Far optical boundaries and no shadow",inst.cast_shadow==0 and is_equal_approx(inst.visibility_range_begin,0. if tier=="Near"else 1.85) and is_equal_approx(inst.visibility_range_end,1.85 if tier=="Near"else 9.))
   var mat=inst.material_override as ShaderMaterial
   ck(tag+" existing authenticated shared optical shader role",mat.shader.resource_path==dep+"/materials/Comber_"+("CloseOptical"if tier=="Near"else "TumbledGlass")+".gdshader")
   var mask=mat.get_shader_parameter("surface_data") as Texture2D
   var norm=mat.get_shader_parameter("micro_normal") as Texture2D
   if shared_mask==null:shared_mask=mask;shared_normal=norm
   ck(tag+" actual identical shared map resources, no duplicate authored donor",mask==shared_mask and norm==shared_normal and mask.resource_path==dep+"/maps/Comber_Control.png" and norm.resource_path==dep+"/maps/Comber_MicroNormalGL.png")
   if tier=="Near":
    var th=mat.get_shader_parameter("mesh_caliper") as Texture2D
    ck(tag+" true per-shard actual caliper map sampler",th!=null and th.resource_path==loc+"/maps/"+k+"_actual_caliper.png")
    exact_tex(th,loc+"/maps/"+k+"_actual_caliper.png",128)
    var im=th.get_image();var gauge=im.get_pixel(60,82).r*8.
    ck(tag+" actual imported gauge of broad source within 0.02mm",abs(gauge-float(data.original_nominal_face_thickness_mm))<.021)
   var body=bvh(mesh)
   var neg_mesh=load("res://proof/controls/Flat"+tier+"_"+k+".obj") as ArrayMesh
   ck(tag+" real actual flattened closed negative",neg_mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==ctrl.triangles)
   var neg=bvh(neg_mesh);var broad=[];var flat=[];var support=[];var bevel=[]
   for j in data.support_mm.size():
    var z=vec(data.support_mm[j]);var a0=body.intersect_segment(z-Vector3.UP*5.,z+Vector3.UP*8.)
    var s=99. if a0.is_empty()else abs(a0.position.y)
    var hi=depth(body,z);var lo=depth(neg,z)
    ck(tag+" true planar pane thickness and actual flat negative "+str(j),abs(hi-float(data.original_nominal_face_thickness_mm))<.025 and abs(lo-.21)<.015)
    ck(tag+" actual native bottom support "+str(j),s<.015)
    broad.append(hi);flat.append(lo);support.append(s)
   for j in data.bevel_probe_mm.size():
    var p=vec(data.bevel_probe_mm[j]);var h=depth(body,p)
    ck(tag+" actual peripheral bevel physically thinner than broad "+str(j),h>float(data.original_nominal_face_thickness_mm)-1.4 and h<float(data.original_nominal_face_thickness_mm)-.065)
    bevel.append(h)
   var corners={};var hard=0
   for j in v.size():
    var pt=v[j].snapped(Vector3.ONE*.0000001)
    if corners.has(pt):
     if corners[pt].dot(no[j])<.85:hard+=1
    else:corners[pt]=no[j]
   ck(tag+" actual sharp-angle split fracture/bevel normals",hard>6)
   actual[k][tier]={"native_triangles":ix.size()/3,"broad_caliper_mm":broad,"flat_negative_mm":flat,"actual_bevel_caliper_mm":bevel,"support_mm":support,"strong-angle_split_corner_count":hard}
 exact_tex(shared_mask,dep+"/maps/Comber_Control.png",512)
 exact_tex(shared_normal,dep+"/maps/Comber_MicroNormalGL.png",512)
 await physics_frame;await physics_frame
 var space=host.get_world_3d().direct_space_state
 for angle in [0.,90.,180.]:
  obj.rotation.y=deg_to_rad(angle)
  var poses=[Vector3(.75,.1,-1.48),Vector3(1.25,.1,-2.38),Vector3(.45,.1,-2.85)] if receiver else [Vector3(.25,0,.2),Vector3(-.3,0,-.2),Vector3(0,0,.6)]
  for at in poses:
   obj.position=at
   for k in src.keys():
    for j in src[k].tiers.Near.support_mm.size():
     var p=obj.to_global(vec(src[k].tiers.Near.support_mm[j])*.001)
     var q=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.10,p-Vector3.UP*.10))
     var err=99. if q.is_empty()else abs(q.position.y-p.y)*1000.
     ck("Actual ground support at "+str(angle)+"/"+str(at)+"/"+k+"/"+str(j),err<.1)
     ck("Actual +4mm raised negative "+str(angle)+"/"+str(at)+"/"+k+"/"+str(j),not q.is_empty() and abs(q.position.y-p.y-.004)>.0038)
 var report={"asset_id":"F-GLASS_PILE-003","engine":Engine.get_version_info().string,"receiver_exact_original":receiver,"count":checks.size(),"failed":failed,"checks":checks,"actual":actual,"scope":"Actual Godot cold native import, mm-space BVH real physical closed shard thickness and bevel checks, exact original shared project GLSL/map identities, actual lossless image zero mip. Physical receiver test if receiver=true, otherwise neutral calibration floor. No native GPU pixel/caustics/frame-time or actual map integration."}
 print("HARTHFEN_RESULT ",JSON.stringify(report))
 quit(0 if failed.is_empty()else 6)
