extends SceneTree
const P="res://Map001/Props/B-MAILBOX-001/B-MAILBOX-001.tscn"
var checks=0
var errs=[]
func ok(q:bool,k:String):checks+=1;if not q:errs.append(k)
func _initialize():call_deferred("run")
func geom(f:PackedVector3Array)->TriangleMesh:
 var du=f.duplicate()
 for i in range(du.size()):du[i]*=1000
 var ts=TriangleMesh.new();ok(ts.create_from_faces(du),"native triangle mesh decodes");return ts
func hit(ts:TriangleMesh,x:float,y:float,z0:float,z1:float)->float:
 var r=ts.intersect_segment(Vector3(x,y,z0),Vector3(x,y,z1))
 if r.is_empty():return INF
 return r.position.z
func run():
 var asset=load(P);ok(asset is PackedScene,"packed native scene loads")
 var holder=asset.instantiate();root.add_child(holder);var measures={};var stable_mat=holder.get_node("Near").get_active_material(0)
 var decoded={}
 for role in {"base":stable_mat.albedo_texture,"roughness":stable_mat.roughness_texture,"normal":stable_mat.normal_texture,"metal":stable_mat.metallic_texture}:
  var tx={"base":stable_mat.albedo_texture,"roughness":stable_mat.roughness_texture,"normal":stable_mat.normal_texture,"metal":stable_mat.metallic_texture}[role];var raw=Image.new();raw.load_png_from_buffer(FileAccess.get_file_as_bytes(tx.resource_path));var cooked:Image=tx.get_image()
  if cooked.is_compressed():cooked.decompress()
  if cooked.has_mipmaps():cooked.clear_mipmaps()
  raw.convert(Image.FORMAT_RGB8);cooked.convert(Image.FORMAT_RGB8)
  var bb=raw.get_data();var cc=cooked.get_data();var matches=bb==cc;ok(matches and bb.size()==1024*1024*3,"actual compiled base-level RGB matches PNG, "+role);decoded[role]={"source_bytes":bb.size(),"native_bytes":cc.size(),"equal":matches}
 var shapes=holder.find_children("*","CollisionShape3D");ok(shapes.size()==1 and shapes[0].shape is BoxShape3D and shapes[0].position.z-shapes[0].shape.size.z/2.>.0,"single broad near-wall envelope, never gameplay interaction")
 ok(holder.find_children("*","AnimationPlayer").size()==0 and holder.get_script()==null,"pure static dressing with no moving lock/door/collection or game script")
 for lod in ["Near","Far"]:
  var node=holder.get_node(lod);var mesh=node.mesh;var arr=mesh.surface_get_arrays(0)
  ok(mesh.get_surface_count()==1,"one native draw surface "+lod)
  ok(arr[Mesh.ARRAY_INDEX].size()/3==(5428 if lod=="Near" else 2324),"original triangle inventory "+lod)
  var settings=ConfigFile.new();ok(settings.load(mesh.resource_path+".import")==OK and settings.get_value("params","generate_lods",true)==false,"only explicit manually authored LOD steps "+lod)
  var vv=arr[Mesh.ARRAY_VERTEX];var nn=arr[Mesh.ARRAY_NORMAL];var tt=arr[Mesh.ARRAY_TANGENT];var uv=arr[Mesh.ARRAY_TEX_UV]
  ok(vv.size()==nn.size() and vv.size()==uv.size() and tt.size()==vv.size()*4,"position normals tangents UVs "+lod)
  var material=node.get_active_material(0);ok(material==stable_mat and material.normal_enabled and material.metallic==1,"one shared native PBR material "+lod)
  var sizes=[]
  for tx in [material.albedo_texture,material.roughness_texture,material.normal_texture,material.metallic_texture]:
   var co=ConfigFile.new();ok(co.load(tx.resource_path+".import")==OK and co.get_value("params","mipmaps/generate",false) and tx.get_size()==Vector2(1024,1024),"import texture role mipped "+lod)
   sizes.append(str(tx.get_size()))
  var mt=material.metallic_texture.get_image();ok(mt.get_pixel(872,570).r8>=246 and mt.get_pixel(142,570).r8==0,"metal on real hardware, dielectric on coating "+lod)
  var bb=mesh.get_aabb();ok(abs(bb.size.x-.376)<.00002 and abs(bb.size.y-.3573)<.0001 and abs(bb.position.z)<.000005 and abs(bb.size.z-.1515)<.00002,"overall bounds/wall seat "+lod)
  var tri=geom(mesh.get_faces());var holes=[]
  for x in [-98.,-61.,0.,61.,98.]:holes.append(hit(tri,x,300.,172.,-12.))
  var leak_dirs=[Vector3(-0.5138608,-0.136701,-0.846912), Vector3(-0.5137421,-0.1395289,-0.8465227), Vector3(-0.5127816,-0.1473237,-0.8457843)]
  var seam_results=[]
  for side in [-1.,1.]:
   for dr in leak_dirs:
    var cam=Vector3(350.*side,425.,870.);var dir=Vector3(dr.x*side,dr.y,dr.z);var hh=tri.intersect_segment(cam,cam+dir*1600.)
    var zz=-999. if hh.is_empty() else float(hh.position.z);seam_results.append(zz);ok(zz>3.4 and zz<11.2,"oblique cheek-back join closes at original body, not the backdrop "+lod)
  var left=hit(tri,-162.,300.,172.,-12.);var right=hit(tri,162.,300.,172.,-12.)
  var seated=[]
  for pos in [Vector2(-143,59),Vector2(143,59),Vector2(-143,310),Vector2(143,310)]:seated.append(hit(tri,pos.x,pos.y,-13.,32.))
  var back=hit(tri,3.7,181.2,-13.,35.);var centre=hit(tri,0.,145.,172.,18.);var edge=hit(tri,0.,260.,172.,18.);var seam=hit(tri,0.,266.2,172.,8.)
  ok(holes.all(func(v):return is_finite(v) and v>32 and v<83),"all five real through-mouth rays reach recessed baffle "+lod)
  ok(left>122 and left<126 and right>122 and right<126,"solid neighboring painted face "+lod)
  ok(seated.all(func(z):return abs(z)<.045) and back>4.5 and back<5.3,"four independently seated rear pads vs recessed back pan "+lod)
  ok(centre>119 and centre<121 and edge>122 and edge<124 and seam>111 and seam<114,"depressed access face with real framed seam "+lod)
  # Native true negative for a fake solid-printed mouth instead of the legitimate cavity.
  var wrong=BoxMesh.new();wrong.size=Vector3(.274,.027,.002);var fw=wrong.get_faces()
  for i in range(fw.size()):fw[i]+=Vector3(0,.300,.124)
  var filled=geom(fw);var b=hit(filled,0.,300.,172.,-12.);ok(b>124.5 and holes[2]+35.<b,"deliberately capped mouth rejects recessed acceptance "+lod)
  var lifted=mesh.get_faces();for i in range(lifted.size()):lifted[i].z+=.005
  var gap=hit(geom(lifted),143.,59.,-13.,32.);ok(abs(gap-5.)<.055 and abs(seated[0])<.045,"deliberately floating 5mm rear seat rejected "+lod)
  measures[lod]={"mouth_depth_hits_z_mm":holes,"flanking_plate_z_mm":[left,right],"backpad_z_mm":seated,"recessed_backplane_z_mm":back,"door_front_rim_true_seam_z_mm":[centre,edge,seam],"rear_pan_seam_six_oblique_hits_z_mm":seam_results,"blocked_control_z_mm":b,"wrong_seat_control_z_mm":gap,"triangles":arr[Mesh.ARRAY_INDEX].size()/3,"native_vertices":vv.size()}
 ok(holder.get_node("Near").visibility_range_end==5.5 and holder.get_node("Far").visibility_range_begin==5.5 and holder.get_node("Far").visibility_range_end==37.,"explicit LOD / cull")
 await physics_frame;await physics_frame
 var world=holder.get_world_3d().direct_space_state
 var supported=world.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(0,.18,.225),Vector3(0,.18,-.02),1))
 var trim=world.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(.184,.34,.225),Vector3(.184,.34,-.02),1))
 ok(not supported.is_empty() and supported.collider==holder.get_node("StaticEnvelope") and abs(supported.position.z-.123)<.001,"Jolt contact on bounded backing centre, not on mail-slot interior")
 ok(trim.is_empty(),"no gameplay collision from the outermost overhanging drip edge")
 measures["native_static_collider"]={"front_z_m":supported.get("position",Vector3.ZERO).z,"overhang_clear":trim.is_empty()}
 print(JSON.stringify({"asset":"B-MAILBOX-001","pass":errs.is_empty(),"checks":checks,"errors":errs,"data":measures,"four_decoded_base_levels":decoded,"scope":"Local native Godot headless mesh and compiled PBR; not target-GPU/AI/player interaction or native rendered pixel proof."}))
 holder.free();quit(0 if errs.is_empty() else 1)
