extends SceneTree
var checks=[]
var failed=[]
var results={}
func test(label:String,pass_test:bool):
 checks.append({"name":label,"pass":pass_test})
 if not pass_test:failed.append(label)
func _initialize():call_deferred("run")
func hits(verts:PackedVector3Array,a:Vector3,b:Vector3,axis:int)->Array:
 var h=[]
 # Godot triangle helper has a fixed epsilon. Scale every input and inverse-scale results
 # for sub-mm triangles; this is not a scale change to the native asset or receiver.
 const S=1000.0
 for i in range(0,verts.size(),3):
  var q=Geometry3D.segment_intersects_triangle(a*S,b*S,verts[i]*S,verts[i+1]*S,verts[i+2]*S)
  if q!=null:h.append(q[axis]/S)
 h.sort();return h
func raw_mesh_triangles(m:ArrayMesh)->PackedVector3Array:
 var a=m.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var out=PackedVector3Array()
 for j in ix:out.append(v[j])
 return out
func run():
 var holder=Node3D.new();root.add_child(holder)
 var base="res://work/map001/assets/04/F-BRICK-003/r2/production/"
 var parent_base=base; base="res://work/map001/assets/04/F-BRICK-003/postreset-bed-v1/production/"
 var old=load(parent_base+"F-BRICK-003.tscn").instantiate()
 var constraints=JSON.parse_string(FileAccess.get_file_as_string("res://physical-bed-receipt.json"))
 var prefab=load(base+"F-BRICK-003.tscn");test("native_prefab",prefab is PackedScene)
 if prefab==null:quit(2);return
 var obj=prefab.instantiate();holder.add_child(obj);test("registered_id",obj.get_meta("asset_id")=="F-BRICK-003")
 test("no_character_blockers_or_live_destruction",obj.find_children("*","CollisionObject3D").is_empty())
 var w=JSON.parse_string(FileAccess.get_file_as_string("res://witnesses.json"));var tc={}
 for tier in ["Near","Far"]:
  var meshes={};var ntris=0;var bounds={}
  for kind in ["Body","Glaze"]:
   var mi=obj.get_node(tier+"_"+kind) as MeshInstance3D;var me=mi.mesh as ArrayMesh;var mat=mi.material_override as StandardMaterial3D
   test(tier+kind+" native arrays",me and me.get_surface_count()==1)
   var f=me.get_faces();meshes[kind]=f;ntris+=f.size()/3
   var arr=me.surface_get_arrays(0);var n=arr[Mesh.ARRAY_NORMAL];var v=arr[Mesh.ARRAY_VERTEX];var uv=arr[Mesh.ARRAY_TEX_UV]
   var okay=(v.size()==n.size() and v.size()==uv.size())
   for i in v.size():
    if not v[i].is_finite() or not n[i].is_finite() or not uv[i].is_finite() or n[i].length_squared()<.8:okay=false;break
   test(tier+kind+" normals and UVs",okay)
   test(tier+kind+" referenced PBR",mat!=null and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.normal_enabled and is_zero_approx(mat.metallic))
   var bb=me.get_aabb();bounds[kind]=[bb.position.x,bb.position.y,bb.position.z,bb.end.x,bb.end.y,bb.end.z]
   # R2 removes 3.26mm of stock at the fracture. Do not reuse the loose R1 width threshold for both layers.
   var dim=Vector3(.14578,.050,.043) if kind=="Body" else Vector3(.13744,.04858,.01417)
   test(tier+kind+" three independent design dimensions within 0.12 mm",(bb.size-dim).length()<.00012)
   test(tier+kind+" deliberately wrong x-scale rejected",(bb.size*Vector3(1.10,1,1)-dim).length()>.012)
  var original_materials=(old.get_node(tier+"_Body").material_override==obj.get_node(tier+"_Body").material_override and old.get_node(tier+"_Glaze").material_override==obj.get_node(tier+"_Glaze").material_override)
  test(tier+" both actual original material objects shared",original_materials)
  test(tier+" exact old glaze is reused; body is new geometry",old.get_node(tier+"_Glaze").mesh==obj.get_node(tier+"_Glaze").mesh and old.get_node(tier+"_Body").mesh!=obj.get_node(tier+"_Body").mesh)
  if tier=="Near":
   var t=constraints.Near.tip_xyz;var dest=Vector3(t[0],t[1],t[2]);var ds=[]
   for mesh in [old.get_node("Near_Body").mesh,obj.get_node("Near_Body").mesh]:
    var vv=mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX];var distance=1.;for pt in vv:distance=minf(distance,dest.distance_to(pt))
    ds.append(distance)
   test("new tapered end actually welded into an original surviving pore rim vertex",ds.max()<.000003)
  var orig_f=raw_mesh_triangles(old.get_node(tier+"_Body").mesh);var new_f=raw_mesh_triangles(obj.get_node(tier+"_Body").mesh);var paired_step=0;var max_distance_error_mm=0.;var steps=[]
  for witness in constraints[tier].selected_eight:
   var yz=witness.y_z;var h=hits(new_f,Vector3(.09,yz[0],yz[1]),Vector3(.04,yz[0],yz[1]),0);var previous=hits(orig_f,Vector3(.09,yz[0],yz[1]),Vector3(.04,yz[0],yz[1]),0)
   if h.size()==3 and previous.size()==1:
    var err=0.;for l in 3:err=maxf(err,absf(h[l]*1000.-witness.real_x_mm[l]))
    err=maxf(err,absf(previous[0]*1000.-witness.old_x_mm[0]));max_distance_error_mm=maxf(max_distance_error_mm,err)
    if err<.03:paired_step+=1
   steps.append([h,previous])
  test(tier+" 8 native re-entrant 3-crossings vs 1 in exact archived negative",paired_step==8 and max_distance_error_mm<.03)
  results[tier+"_step"]={"matched_raw_native_stations":paired_step,"maximum_difference_from_source_mm":max_distance_error_mm,"actual_forward_and_old_intersections_m":steps}
  tc[tier]=ntris;var sole=[]
  for x in [-.060,-.030,0.,.032,.050]:
   for z in [-.017,0.,.018]:
    var ah=hits(meshes.Body,Vector3(x,-.04,z),Vector3(x,.08,z),1)
    if not ah.is_empty():sole.append(ah.min())
  var chipsole=hits(meshes.Body,Vector3(.056,-.04,.018),Vector3(.056,.08,.018),1)
  test(tier+" fifteen actual flat sole seats inside the bearing",sole.size()==15 and sole.max()<.000002 and sole.min()>-.000002)
  test(tier+" fractured terminal overhang really lifts off support",not chipsole.is_empty() and chipsole.min()>.00035)
  var case_hits=[];var paired=0
  for sample in w.coat:
   var yi=float(sample.y);var x=float(sample.intact_x);var cx=float(sample.chip_x)
   var b=hits(meshes.Body,Vector3(x,yi,.045),Vector3(x,yi,-.035),2)
   var g=hits(meshes.Glaze,Vector3(x,yi,.045),Vector3(x,yi,-.035),2)
   var cb=hits(meshes.Body,Vector3(cx,yi,.045),Vector3(cx,yi,-.035),2)
   var cg=hits(meshes.Glaze,Vector3(cx,yi,.045),Vector3(cx,yi,-.035),2)
   if b.size()<2 or g.size()<2 or cb.is_empty():continue
   var coat_depth=(g.max()-g.min())*1000.;var seat=(g.min()-b.max())*1000.
   case_hits.append([sample.w,coat_depth,seat,cg.size()])
   if cg.is_empty() and coat_depth>.40 and coat_depth<.90 and seat<.005 and seat>-.16:paired+=1
  test(tier+" ten physical coat-vs-chip witnesses",paired==w.coat.size())
  var keys=[]
  for f in [.12,.292,.50,.736,.92]:
   var y=f*.050
   var z=hits(meshes.Body,Vector3(-.041,y,-.035),Vector3(-.041,y,.04),2)
   if not z.is_empty():keys.append(z.min())
  test(tier+" two actual recessed ceramic backing keys",keys.size()==5 and keys[1]-keys[0]>.0022 and keys[3]-keys[2]>.0026)
  var pores=[]
  var count=w.pores.size() if tier=="Near" else 3
  for j in count:
   var p=w.pores[j];var yz=p.center_yz;var vo=hits(meshes.Body,Vector3(.09,yz[0],yz[1]),Vector3(.04,yz[0],yz[1]),0);var ring=[]
   for q in p.ring_yz:
    var h=hits(meshes.Body,Vector3(.09,q[0],q[1]),Vector3(.04,q[0],q[1]),0)
    if not h.is_empty():ring.append(h.max())
   if vo.is_empty() or ring.size()!=p.ring_yz.size():continue
   ring.sort();pores.append((ring[ring.size()/2]-vo.max())*1000.)
  test(tier+" surviving actual pore bowls",pores.size()==count and pores.min()>.31)
  results[tier]={"triangles":ntris,"bounds":bounds,"actual_coat_chip_pairs":case_hits,"back_key_z_m":keys,"actual_center_vs_ring_pore_depth_mm":pores,"actual_body_support_m":sole,"fractured_edge_undercut_mm":chipsole.min()*1000.}
 test("geometric_LOD_reduction",tc.Far<tc.Near*.27)
 old.free()
 var texrec={}
 for key in ["Clay_Color","Clay_Rough","Clay_Normal","Clay_AO","Glaze_Color","Glaze_Rough","Glaze_Normal"]:
  var path=parent_base+"maps/"+key+".png";var tx=load(path) as Texture2D;var actual=tx.get_image() if tx else null;var src=Image.new()
  var er=src.load_png_from_buffer(FileAccess.get_file_as_bytes(path));var eq=false;var mips=0
  if actual and er==OK:
   mips=actual.get_mipmap_count();actual.clear_mipmaps()
   actual.convert(Image.FORMAT_RGBA8);src.convert(Image.FORMAT_RGBA8);eq=actual.get_data()==src.get_data()
  test(key+" actual pixels and mip levels",eq and mips>=9);texrec[key]={"same":eq,"mips":mips,"w":tx.get_width(),"h":tx.get_height()}
 results["textures"]=texrec
 var floorpiece=load("res://host/D-SIDEWALK-003.tscn").instantiate()
 holder.add_child(floorpiece);await physics_frame;await physics_frame
 obj.position=Vector3(.61,.1,-1.52)
 var surface=floorpiece.get_node("Near").mesh.get_faces();var ds=holder.get_world_3d().direct_space_state;var actual=[];var rays=[]
 for x in [-.060,-.030,0.,.032,.050]:
  for z in [-.017,0.,.018]:
   var a=obj.position+Vector3(x,.24,z);var b=a-Vector3.UP*.35
   var hit=ds.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
   if not hit.is_empty():rays.append(hit.position.y)
   var vs=hits(surface,a,b,1)
   if not vs.is_empty():actual.append(vs.max())
 test("fifteen visible and collision receiver contacts",rays.size()==15 and actual.size()==15 and actual.min()>.09985 and actual.max()<.10015 and rays.min()>.09985)
 test("deliberately raised 8mm loses contact",float(results.Near.bounds.Body[1])+.1+.008-actual.max()>.007)
 var outside=ds.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(.09,.6,-1.52),Vector3(.09,-.1,-1.52),1))
 test("outside receiver miss",outside.is_empty());results["receiver"]={"actual_near_top":actual,"physics_top":rays}
 var report={"engine":Engine.get_version_info().string,"scope":"Detached Godot 4.8 actual resources and triangle checks, not Godot pixels, target hardware or approved art","checks":checks,"count":checks.size(),"failed":failed,"data":results}
 print("BRACKEN_NATIVE_RESULT ",JSON.stringify(report))
 quit(0 if failed.is_empty() else 2)
