extends SceneTree
var checks=[]
var failed=[]
func ck(n:String,yes:bool):
 checks.append({"name":n,"pass":yes})
 if not yes:failed.append(n)
func vec(q):return Vector3(float(q[0]),float(q[1]),float(q[2]))
func bvh(mesh:Mesh):
 var a=mesh.surface_get_arrays(0)
 var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX].duplicate()
 for i in v.size():v[i]=v[i]*1000.
 a[Mesh.ARRAY_VERTEX]=v
 var f=ArrayMesh.new();f.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
 return f.generate_triangle_mesh()
func _initialize():call_deferred("run")
func run():
 var loc=OS.get_environment("THORNEBAY_PATH")
 var ps=JSON.parse_string(FileAccess.get_file_as_string("res://proof/probe-stations.json"))
 var auth=JSON.parse_string(FileAccess.get_file_as_string("res://proof/source-geometry.json"))
 var scene=load(loc+"/F-BRICK-006.tscn") as PackedScene
 var host=Node3D.new();root.add_child(host)
 var obj=scene.instantiate();host.add_child(obj)
 ck("Original static inert art-only native prefab",obj.get_meta("asset_id")=="F-BRICK-006" and obj.get_child_count()==2 and obj.find_children("*","CollisionObject3D").is_empty())
 var fixture=StaticBody3D.new();host.add_child(fixture);var col=CollisionShape3D.new();fixture.add_child(col);var solid=BoxShape3D.new();solid.size=Vector3(2,.1,2);col.shape=solid;col.position.y=-.05
 var near=obj.get_node("Near");var m=near.material_override;var actual={}
 for k in ["Near","Far"]:
  var inst=obj.get_node(k) as MeshInstance3D;var mesh=inst.mesh;var a=mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var no=a[Mesh.ARRAY_NORMAL];var u=a[Mesh.ARRAY_TEX_UV];var ix=a[Mesh.ARRAY_INDEX];var tn=a[Mesh.ARRAY_TANGENT];var ok=true;var mn=INF
  for i in v.size():
   mn=min(mn,v[i].y)
   if not v[i].is_finite() or not no[i].is_finite() or abs(no[i].length()-1)>.005 or not u[i].is_finite() or u[i].x<0 or u[i].x>1 or u[i].y<0 or u[i].y>1:ok=false
  ck(k+" native original triangle count",mesh.get_surface_count()==1 and ix.size()/3==auth[k].triangles)
  var d=mesh.get_aabb().size
  ck(k+" actual metre scale and native ground seat",d.distance_to(vec(auth[k].solid_bounds_m[1])-vec(auth[k].solid_bounds_m[0]))<.000035 and abs(mn)<.000001)
  ck(k+" complete normalized arrays with tangents",ok and no.size()==v.size() and tn.size()==4*v.size())
  ck(k+" shared fired-clay tile PBR",inst.material_override==m and m.metallic==0. and m.roughness_texture!=null and m.normal_enabled and m.ao_enabled)
  ck(k+" LOD endpoints",is_equal_approx(inst.visibility_range_begin,0 if k=="Near"else 2.2) and is_equal_approx(inst.visibility_range_end,2.2 if k=="Near"else 13.))
  var cmesh=load("res://proof/SM_URB_Thornebay_"+("FilledControl" if k=="Near"else "FarFilledControl")+".obj")
  ck(k+" actual filled control has fewer triangles than authored hollow channel",cmesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==auth["FilledControl" if k=="Near" else "FarFilledControl"].triangles and cmesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()<ix.size())
  var body=bvh(mesh);var ctrl=bvh(cmesh);var vals={}
  var holes=[]
  for j in ps.hole.size():
   var p=vec(ps.hole[j]);var st=Vector3(-100.,p.y,p.z);var en=Vector3(100.,p.y,p.z)
   var q=body.intersect_segment(st,en);var false_body=ctrl.intersect_segment(st,en)
   ck(k+" native open longitudinal cavity and filled control "+str(j),q.is_empty() and not false_body.is_empty());holes.append({"actual_open":q.is_empty(),"filled_control_hit":not false_body.is_empty()})
  vals["void_rays"]=holes
  var walls=[]
  for j in ps.top_wall.size():
   var p=vec(ps.top_wall[j]);var mid=Vector3(p.x,p.y,p.z);var outside=Vector3(p.x,35.,p.z)
   var inside=body.intersect_segment(mid,outside);var ext=body.intersect_segment(outside,mid)
   var thick=-999. if inside.is_empty() or ext.is_empty() else ext.position.y-inside.position.y
   ck(k+" actual physical ceramic roof thickness "+str(j),thick>3.2 and thick<5.9);walls.append(thick)
  vals["top_wall_mm"]=walls
  var sides=[]
  for j in ps.side_wall.size():
   var p=vec(ps.side_wall[j])
   for sign0 in [-1.,1.]:
    var out=Vector3(p.x,p.y,35.*sign0);var inn=body.intersect_segment(p,out);var ex=body.intersect_segment(out,p)
    var thick=-999. if inn.is_empty() or ex.is_empty() else abs(ex.position.z-inn.position.z)
    ck(k+" native physical ceramic side thickness "+str(j)+"/"+str(sign0),thick>5.2 and thick<8.1);sides.append(thick)
  vals["side_wall_mm"]=sides
  var groups={};var hard=0
  for j in v.size():
   var point=v[j].snapped(Vector3.ONE*.0000001)
   if groups.has(point):
    if groups[point].dot(no[j])<.85:hard+=1
   else:groups[point]=no[j]
  ck(k+" actual native retained strong-angle split normals",hard>25)
  vals["strong_angle_duplicate_corner_count"]=hard
  var support=[]
  for j in ps.supports.size():
   var p=vec(ps.supports[j])*1000.;var q=body.intersect_segment(p-Vector3.UP*5,p+Vector3.UP*5);var y=99. if q.is_empty()else abs(q.position.y);support.append(y);ck(k+" native bottom contact ray "+str(j),y<.04)
  actual[k]={"triangles":ix.size()/3,"AABB":str(mesh.get_aabb()),"probes_mm":vals,"support_mm":support}
 for role in ["BaseColor","Roughness","NormalGL","AO"]:
  var tx={"BaseColor":m.albedo_texture,"Roughness":m.roughness_texture,"NormalGL":m.normal_texture,"AO":m.ao_texture}[role];var im=tx.get_image();var orig=Image.new();var ok=orig.load_png_from_buffer(FileAccess.get_file_as_bytes(loc+"/maps/Thornebay_"+role+".png"))==OK;ck(role+" native texture and mips",im.has_mipmaps() and im.get_width()==1024 and im.get_height()==1024);im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8);orig.convert(Image.FORMAT_RGBA8);ck(role+" original lossless mip zero",ok and im.get_data()==orig.get_data())
 await physics_frame;await physics_frame
 var space=host.get_world_3d().direct_space_state
 for angle in [0.,90.,180.]:
  obj.rotation.y=deg_to_rad(angle)
  for at in [Vector3(.25,0,.2),Vector3(-.3,0,-.2),Vector3(0,0,.6)]:
   obj.position=at
   for j in ps.supports.size():
    var p=obj.to_global(vec(ps.supports[j]));var q=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.10,p-Vector3.UP*.10));var e=99. if q.is_empty()else abs(q.position.y-p.y)*1000.;ck("Engine physics neutral calibration floor "+str(angle)+"/"+str(at)+"/"+str(j),e<.1);ck("Same registered support raised control rejects 4mm error "+str(angle)+"/"+str(at)+"/"+str(j),not q.is_empty() and abs(q.position.y-p.y-.004)>.0038)
 var result={"asset_id":"F-BRICK-006","count":checks.size(),"failed":failed,"checks":checks,"actual":actual,"engine":Engine.get_version_info().string,"scope":"Actual Godot cold native importer and geometry plus explicit neutral 2m calibration fixture. Not D-SIDEWALK-003, full map, GPU or gameplay validation. Three support positions on each imported geometry; triangle-segment query in millimetre-space BVH; production remains metre scale."}
 print("THORNEBAY_RESULT ",JSON.stringify(result))
 quit(0 if failed.is_empty()else 6)
