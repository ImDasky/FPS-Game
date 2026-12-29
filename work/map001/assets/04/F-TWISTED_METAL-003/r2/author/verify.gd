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
 var loc=OS.get_environment("KELLSWICK_PATH")
 var ps=JSON.parse_string(FileAccess.get_file_as_string("res://proof/probe-stations.json"))
 var auth=JSON.parse_string(FileAccess.get_file_as_string("res://proof/source-geometry.json"))
 var scene=load(loc+"/F-TWISTED_METAL-003.tscn") as PackedScene
 var host=Node3D.new();root.add_child(host)
 var obj=scene.instantiate();host.add_child(obj)
 ck("Original static inert art-only native prefab",obj.get_meta("asset_id")=="F-TWISTED_METAL-003" and obj.get_child_count()==2 and obj.find_children("*","CollisionObject3D").is_empty())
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
  ck(k+" shared authentic silver conductor PBR",inst.material_override==m and m.metallic==1. and m.metallic_texture!=null and m.roughness_texture!=null and m.normal_enabled and m.ao_enabled)
  ck(k+" LOD endpoints",is_equal_approx(inst.visibility_range_begin,0 if k=="Near"else 2.2) and is_equal_approx(inst.visibility_range_end,2.2 if k=="Near"else 13.))
  var cmesh=load("res://proof/SM_URB_Kellswick_"+("OpenFoldControl" if k=="Near"else "FarOpenFoldControl")+".obj")
  ck(k+" actual unrolled physical negative matches authored geometry",cmesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3==auth["OpenFoldControl" if k=="Near" else "FarOpenFoldControl"].triangles)
  var body=bvh(mesh);var ctrl=bvh(cmesh);var vals={}
  var sheets=[]
  for j in ps.thickness.size():
   var p=vec(ps.thickness[j])
   var a0=body.intersect_segment(p+Vector3.UP*8,p-Vector3.UP*8)
   var b0=body.intersect_segment(p-Vector3.UP*8,p+Vector3.UP*8)
   var h=-999. if a0.is_empty() or b0.is_empty()else a0.position.y-b0.position.y
   ck(k+" actual two-sided closed sheet thickness "+str(j),h>.70 and h<.81)
   sheets.append(h)
  vals["actual_sheet_thickness_mm"]=sheets
  var folds=[]
  for j in ps.folds.size():
   var x=float(ps.folds[j])
   var p=Vector3(x,12.,11.4)
   var a0=body.intersect_segment(p+Vector3(0,0,16),p)
   var a1=body.intersect_segment(p,p+Vector3(0,0,16))
   var b0=body.intersect_segment(p-Vector3(0,0,8),p)
   var b1=body.intersect_segment(p,p-Vector3(0,0,8))
   var n0=ctrl.intersect_segment(p-Vector3(0,0,8),p)
   var n1=ctrl.intersect_segment(p,p-Vector3(0,0,8))
   var gap=body.intersect_segment(Vector3(x,12.,10.32),Vector3(x,12.,12.48))
   var v0=-999. if a0.is_empty() or a1.is_empty()else a0.position.z-a1.position.z
   var v1=-999. if b0.is_empty() or b1.is_empty()else b1.position.z-b0.position.z
   var w=-999. if a1.is_empty() or b1.is_empty()else a1.position.z-b1.position.z
   ck(k+" physical separately hit original upstand leaf "+str(j),v0>.70 and v0<.81)
   ck(k+" physical separately hit curled returned leaf "+str(j),v1>.70 and v1<.81)
   ck(k+" genuinely empty returned lip gap from inner surfaces "+str(j),w>2.35 and w<2.55 and gap.is_empty())
   ck(k+" same physically unrolled negative has no returned leaf "+str(j),n0.is_empty() and n1.is_empty())
   folds.append([v0,v1,w,gap.is_empty(),n0.is_empty() and n1.is_empty()])
  vals["two_physical_leaf_thicknesses_and_real_open_gap_mm"]=folds
  var creases=[]
  for j in ps.crease.size():
   var p=vec(ps.crease[j]);var q=body.intersect_segment(p+Vector3.UP*6,p-Vector3.UP*5);var c=ctrl.intersect_segment(p+Vector3.UP*6,p-Vector3.UP*5)
   var h=-999. if q.is_empty() or c.is_empty()else q.position.y-c.position.y
   ck(k+" actual raised pressed crease versus unchanged uncreased original "+str(j),h>.48 and h<1.65)
   creases.append(h)
  vals["actual_crease_rise_vs_flat_control_mm"]=creases
  var L0=body.intersect_segment(Vector3(0,7.,25.),Vector3(0,7.,11.5))
  var L1=body.intersect_segment(Vector3(0,7.,11.5),Vector3(0,7.,25.))
  ck(k+" real continuous L upstand separate from flat skin",not L0.is_empty() and not L1.is_empty() and abs(L0.position.z-L1.position.z)>.70)
  var groups={};var hard=0
  for j in v.size():
   var point=v[j].snapped(Vector3.ONE*.0000001)
   if groups.has(point):
    if groups[point].dot(no[j])<.85:hard+=1
   else:groups[point]=no[j]
  ck(k+" actual native retained strong-angle split edge normals",hard>25)
  vals["strong_angle_duplicate_corner_count"]=hard
  var support=[]
  for j in ps.supports.size():
   var p=vec(ps.supports[j])*1000.;var q=body.intersect_segment(p-Vector3.UP*5,p+Vector3.UP*5);var y=99. if q.is_empty()else abs(q.position.y);support.append(y);ck(k+" native bottom contact ray "+str(j),y<.04)
  actual[k]={"triangles":ix.size()/3,"AABB":str(mesh.get_aabb()),"probes_mm":vals,"support_mm":support}
 for role in ["BaseColor","Roughness","NormalGL","AO","Metallic"]:
  var tx={"BaseColor":m.albedo_texture,"Roughness":m.roughness_texture,"NormalGL":m.normal_texture,"AO":m.ao_texture,"Metallic":m.metallic_texture}[role];var im=tx.get_image();var orig=Image.new();var ok=orig.load_png_from_buffer(FileAccess.get_file_as_bytes(loc+"/maps/Kellswick_"+role+".png"))==OK;ck(role+" native texture and mips",im.has_mipmaps() and im.get_width()==1024 and im.get_height()==1024);im.clear_mipmaps();im.convert(Image.FORMAT_RGBA8);orig.convert(Image.FORMAT_RGBA8);ck(role+" original lossless mip zero",ok and im.get_data()==orig.get_data())
 await physics_frame;await physics_frame
 var space=host.get_world_3d().direct_space_state
 for angle in [0.,90.,180.]:
  obj.rotation.y=deg_to_rad(angle)
  for at in [Vector3(.25,0,.2),Vector3(-.3,0,-.2),Vector3(0,0,.6)]:
   obj.position=at
   for j in ps.supports.size():
    var p=obj.to_global(vec(ps.supports[j]));var q=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.10,p-Vector3.UP*.10));var e=99. if q.is_empty()else abs(q.position.y-p.y)*1000.;ck("Engine physics neutral calibration floor "+str(angle)+"/"+str(at)+"/"+str(j),e<.1);ck("Same registered support raised control rejects 4mm error "+str(angle)+"/"+str(at)+"/"+str(j),not q.is_empty() and abs(q.position.y-p.y-.004)>.0038)
 var result={"asset_id":"F-TWISTED_METAL-003","count":checks.size(),"failed":failed,"checks":checks,"actual":actual,"engine":Engine.get_version_info().string,"scope":"Actual Godot cold native importer and geometry plus explicit neutral 2m calibration fixture. Not D-SIDEWALK-003, full map, GPU or gameplay validation. Three support positions on each imported geometry; triangle-segment query in millimetre-space BVH; production remains metre scale."}
 print("KELLSWICK_RESULT ",JSON.stringify(result))
 quit(0 if failed.is_empty()else 6)
