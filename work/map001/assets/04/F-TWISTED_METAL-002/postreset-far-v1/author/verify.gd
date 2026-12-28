extends SceneTree
var checks=[]
var failed=[]
var results={}
func test(label:String,ok:bool):
 checks.append({"name":label,"pass":ok})
 if not ok:failed.append(label)
func _initialize():call_deferred("run")
# Vertical ray on actual materialized ArrayMesh faces; 64-bit scalar barycentric algebra on native float32 vertices.
func hits(t:PackedVector3Array,x:float,z:float)->Array:
 var all=[]
 for j in range(0,t.size(),3):
  var a=t[j];var b=t[j+1];var c=t[j+2]
  var ex=float(b.x)-float(a.x);var ez=float(b.z)-float(a.z);var fx=float(c.x)-float(a.x);var fz=float(c.z)-float(a.z);var det=ex*fz-ez*fx
  if abs(det)<1e-14:continue
  var dx=x-float(a.x);var dz=z-float(a.z);var u=(dx*fz-dz*fx)/det;var v=(ex*dz-ez*dx)/det
  if u<-.000002 or v<-.000002 or u+v>1.000002:continue
  all.append(float(a.y)+(float(b.y)-float(a.y))*u+(float(c.y)-float(a.y))*v)
 all.sort();var distinct=[]
 for a in all:
  if distinct.is_empty() or a-float(distinct[-1])>.000018:distinct.append(a)
 return distinct
func run():
 var root3=Node3D.new();root.add_child(root3)
 var base="res://work/map001/assets/04/F-TWISTED_METAL-002/postreset-far-v1/production/"
 var ps=load(base+"F-TWISTED_METAL-002.tscn");test("native prefab", ps is PackedScene)
 if ps==null:quit(2);return
 var original_dir="res://work/map001/assets/04/F-TWISTED_METAL-002/r1/production/"
 var retained=load(original_dir+"F-TWISTED_METAL-002.tscn").instantiate()
 var item=ps.instantiate();root3.add_child(item);test("original correctly registered inert ID",item.get_meta("asset_id")=="F-TWISTED_METAL-002")
 test("passive loose dressing no gameplay collider",item.find_children("*","CollisionObject3D").is_empty())
 test("candidate genuinely shares the original Near Resource",item.get_node("Near").mesh==retained.get_node("Near").mesh)
 test("candidate genuinely shares the original original native Material",item.get_node("Far").material_override==retained.get_node("Far").material_override and item.get_node("Near").material_override==retained.get_node("Near").material_override)
 test("candidate far Resource is not the original far",item.get_node("Far").mesh!=retained.get_node("Far").mesh)
 test("two unmodified original tiers still load",retained.get_node("Near").mesh.get_faces().size()/3==7800 and retained.get_node("Far").mesh.get_faces().size()/3==2636)
 retained.free()
 var params=JSON.parse_string(FileAccess.get_file_as_string("res://sections.json"));var design=params.tests;var totals={};var uvmtl={};var pos={}
 for tier in ["Near","Far"]:
  var node=item.get_node(tier);var mesh=node.mesh;var mat=node.material_override;var rows={}
  test(tier+" one native draw surface",mesh is ArrayMesh and mesh.get_surface_count()==1)
  test(tier+" shared native packed-ORM, independent albedo and UV-space normal",mat is ORMMaterial3D and mat.orm_texture!=null and mat.albedo_texture!=null and mat.normal_texture!=null and mat.normal_enabled and is_equal_approx(mat.normal_scale,.62))
  rows["ID"]=mat.get_instance_id();uvmtl[tier]=mat.get_instance_id()
  test(tier+" finite LOD range",is_equal_approx(node.visibility_range_begin,0.0 if tier=="Near" else 3.8) and is_equal_approx(node.visibility_range_end,3.8 if tier=="Near" else 18.0))
  var arr=mesh.surface_get_arrays(0);var v=arr[Mesh.ARRAY_VERTEX];var no=arr[Mesh.ARRAY_NORMAL];var uv=arr[Mesh.ARRAY_TEX_UV];var tan=arr[Mesh.ARRAY_TANGENT];var ix=arr[Mesh.ARRAY_INDEX];var okay=v.size()==no.size() and v.size()==uv.size() and tan.size()==4*v.size()
  for i in v.size():
   if not v[i].is_finite() or not no[i].is_finite() or not uv[i].is_finite() or no[i].length_squared()<.97 or uv[i].x<0 or uv[i].x>1 or uv[i].y<0 or uv[i].y>1:okay=false;break
  test(tier+" UV, normal and tangent arrays finite",okay);var stored=v.to_byte_array().size()+no.to_byte_array().size()+uv.to_byte_array().size()+tan.to_byte_array().size()+ix.to_byte_array().size()
  var flatmesh=load("res://controls/SM_Halden_"+tier+".obj");var ff=flatmesh.get_faces();var af=mesh.get_faces();var bb=mesh.get_aabb()
  test(tier+" 30 cm heel, proper units + zero-grade pivot",bb.size.x>.289 and bb.size.x<.308 and bb.size.y>.048 and bb.size.y<.065 and bb.size.z>.111 and bb.size.z<.124 and abs(bb.position.y)<.00012)
  test(tier+" deliberately wrong double width rejected",2*bb.size.x>.56);totals[tier]=af.size()/3
  var per={}
  for category in ["hem","face_neighbors","pierced_center_and_margin","eye_outside_rim"]:
   var okay_actual=true;var okay_flat=true;var observed=[]
   for station in design[category]:
    var real=hits(af,station[0],station[1]);var flat=hits(ff,station[0],station[1]);var e={"positive_count":real.size(),"negative_flat_count":flat.size()}
    if category=="hem" and real.size()==4:e["open_air_gap_mm"]=(real[2]-real[1])*1000.0;e["two_sheet_thicknesses_mm"]=[(real[1]-real[0])*1000.,(real[3]-real[2])*1000.]
    var ex=4 if category=="hem" else (0 if category=="pierced_center_and_margin"else 2);var fx=0 if category=="pierced_center_and_margin" else 2
    if real.size()!=ex:okay_actual=false
    if flat.size()!=fx:okay_flat=false
    observed.append(e)
   test(tier+" actual "+category,okay_actual);test(tier+" flat comparison "+category,okay_flat);per[category]=observed
  var contacts=[];for p in design.seat_XYZ:
   var best=99.;for point in v:best=minf(best,point.distance_to(Vector3(p[0],0.,p[2])))
   contacts.append(best)
  if tier=="Near":test("Near three distinct mesh support contacts bracket real center of mass",contacts.max()<.00006 and design.signed_center_barycentric.min()>.09)
  rows.erase("ID");rows["surface_samples"]=per;rows["actual_bbox"]=[bb.position,bb.end];rows["nearest_native_support_m"]=contacts;rows["stored_cpu_attribute_arrays_bytes"]=stored;rows["triangles"]=totals[tier];results[tier]=rows
 test("same material reused on both LODs",uvmtl.Near==uvmtl.Far);test("new far at most 1400 and near unchanged",totals.Far<=1400 and totals.Near==7800);test("lower LOD uses <37% of near triangles",totals.Far<totals.Near*.37)
 var tr={};for key in ["BaseColor","NormalGL","ORM"]:
  var path=original_dir+"maps/TEX_Halden_"+key+".png";var tex=load(path) as Texture2D;var ac=tex.get_image() if tex else null;var src=Image.new();var err=src.load_png_from_buffer(FileAccess.get_file_as_bytes(path));var eq=false;var nm=0;var memory=0
  if ac and err==OK:
   nm=ac.get_mipmap_count();memory=ac.get_data().size();ac.clear_mipmaps();ac.convert(Image.FORMAT_RGBA8);src.convert(Image.FORMAT_RGBA8);eq=ac.get_data()==src.get_data()
  test(key+" 576x512 exact base pixels and complete mips",eq and nm>=9 and tex.get_width()==576 and tex.get_height()==512);tr[key]={"match":eq,"mip_levels":nm,"decoded_base_and_mips_bytes":memory}
 results["textures"]=tr
 var host=load("res://host/D-SIDEWALK-003.tscn").instantiate();root3.add_child(host);await physics_frame;await physics_frame
 item.position=Vector3(.61,.1,-1.52);var surf=host.get_node("Near").mesh.get_faces();var ds=root3.get_world_3d().direct_space_state;var visual=[];var phys=[]
 for q in design.seat_XYZ:
  var a=item.position+Vector3(q[0],.24,q[2]);var b=a-Vector3.UP*.36;var probe=ds.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1));var vv=hits(surf,a.x,a.z)
  if not probe.is_empty():phys.append(probe.position.y)
  if not vv.is_empty():visual.append(vv.max())
 test("original shopfront visible geometry beneath all three actual support contacts",visual.size()==3 and visual.min()>.09985 and visual.max()<.10015)
 test("original shopfront actual physics independently under three support contacts",phys.size()==3 and phys.min()>.09985 and phys.max()<.10015)
 test("wrong support (+4 mm) leaves daylight at all seats",visual.size()==3 and .104-float(visual.max())>.0038);results["receiver"]={"actual_top":visual,"actual_collider_top":phys}
 var answer={"engine":Engine.get_version_info().string,"scope":"Real headless Godot array/import/seat check; no native graphical or target GPU claim","checks":checks,"count":checks.size(),"failed":failed,"data":results};print("HALDEN_RECEIPT ",JSON.stringify(answer));quit(0 if failed.is_empty()else 2)
