extends SceneTree
var rows: Array=[]
var errs: Array=[]
var faces: Dictionary={}
const P="res://assets/map001/architecture/A-INT-006/"
func check(label:String,condition:bool,detail:Variant=null):
 rows.append({"check":label,"pass":condition,"details":detail})
 if not condition:errs.append(label)
func _initialize():run.call_deferred()
func run():
 var sc=load(P+"PF_URB_DovebankWashroomWall_006.tscn") as PackedScene
 if sc==null: quit(8);return
 var wall=sc.instantiate(); root.add_child(wall)
 var b:Node3D=wall.get_node("StaticWall")
 var plane=StaticBody3D.new();plane.collision_layer=4;plane.collision_mask=0
 var col=CollisionShape3D.new();var shp=BoxShape3D.new();shp.size=Vector3(4,3,.25);col.shape=shp;plane.position=Vector3(2,1.5,.125);plane.add_child(col);root.add_child(plane)
 await physics_frame;await physics_frame
 var roles={"BlindSanitaryWall":"Plaster","RolledTileEdgeTermination":"Powder","ThreeFiredReturnSills":"Ceramic","RecessedCeramicBeds":"Ceramic","PolishedMirrorFrontSheet":"Glazing","SealedBackSilver":"Silver","FourMirrorSupportPads":"Buffer"}
 var miny=10.0;var maxy=-10.0
 for lod in ["Near","Far"]:
  var group=wall.get_node(lod)
  check(lod+" contains 14 private mechanical or finish roles",group.get_child_count()==14)
  faces[lod]=0
  for nd in group.get_children():
   var obj=nd as MeshInstance3D;var mesh:Mesh=obj.mesh
   var ref=roles.get(str(obj.name),"Ceramic")
   check(lod+str(obj.name)+": material actually loaded",obj.material_override!=null and str(obj.material_override.resource_path).contains(ref))
   if mesh==null:check(lod+str(obj.name)+": native mesh imported",false);continue
   var a=mesh.surface_get_arrays(0);var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var norms:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var u0:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var u2:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2]
   var tn:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var inds:PackedInt32Array=a[Mesh.ARRAY_INDEX]
   check(lod+str(obj.name)+": native faces, vertex normals, tangents, both UV sets",pos.size()>0 and pos.size()==norms.size() and tn.size()==pos.size()*4 and u0.size()==pos.size() and u2.size()==pos.size() and inds.size()>0 and inds.size()%3==0)
   check(lod+str(obj.name)+": distinct LOD threshold",is_equal_approx(obj.visibility_range_end if lod=="Near" else obj.visibility_range_begin,12.0))
   faces[lod]+=int(inds.size()/3.0)
   for p in pos: miny=minf(miny,p.y);maxy=maxf(maxy,p.y)
 check("native 4 by 3 metre envelope",is_equal_approx(miny,0.) and is_equal_approx(maxy,3.) and (wall.get_node("Near/BlindSanitaryWall") as MeshInstance3D).get_aabb().size.is_equal_approx(Vector3(4,3,.237)))
 check("far actual triangle reduction",faces.Near>faces.Far*2.5,faces)
 check("native static shape, 468 proxy triangles",(b.get_child(0) as CollisionShape3D).shape is ConcavePolygonShape3D and ((b.get_child(0) as CollisionShape3D).shape as ConcavePolygonShape3D).get_faces().size()==468*3)
 var spa=wall.get_world_3d().direct_space_state
 var samples=[["painted outer core",.51,2.65,.237],["left wall",1.0,1.40,.237],["right wall",3.11,1.40,.237],["mirror centre",2.,1.40,.1173],["mirror upper",2.60,1.72,.1173],["mirror lower",1.4,1.10,.1173],["real projecting ceramic sill",2.13,.969,.269],["deep behind unattached mirror edge, not a fake flat obstruction",1.2815,1.42,.084]]
 for s in samples:
  var a=Vector3(s[1],s[2],.55);var z=Vector3(s[1],s[2],-.3);var hit=spa.intersect_ray(PhysicsRayQueryParameters3D.create(a,z,1))
  if hit.is_empty():check(str(s[0]),false,"no physical hit");continue
  var actual=(hit.position as Vector3).z;check(str(s[0]),abs(actual-float(s[3]))<.0018,actual)
  if float(s[3])<.15:
   var wrong=spa.intersect_ray(PhysicsRayQueryParameters3D.create(a,z,4));check("incorrect full-face proxy rejected at "+s[0],not wrong.is_empty() and (wrong.position as Vector3).z-actual>.11)
 var rib=(wall.get_node("Near/RolledTileEdgeTermination") as MeshInstance3D).get_aabb()
 check("rolled rim has actual depth and four-sided width",rib.size.z>.021 and rib.size.z<.025 and rib.size.x>1.49 and rib.size.y>.88)
 var g=wall.get_node("Near/PolishedMirrorFrontSheet") as MeshInstance3D
 check("actual 6.10mm glass",abs(g.get_aabb().size.z-.0061)<.00001,g.get_aabb().size.z)
 var mirror=wall.get_node("Near/SealedBackSilver").material_override as StandardMaterial3D
 check("opaque reflective silver is a separate material and mesh",mirror.metallic>.99 and mirror.roughness<.1 and mirror.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED)
 check("overlying glass translucent, no fake baked mirror image",(g.material_override as StandardMaterial3D).transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and (g.material_override as StandardMaterial3D).albedo_color.a<.10)
 var cer=wall.get_node("Near/DovebankCourse1").material_override as StandardMaterial3D
 var plt=wall.get_node("Far/BlindSanitaryWall").material_override as StandardMaterial3D
 for pair in [["ceramic",cer],["plaster",plt]]:
  var mat:StandardMaterial3D=pair[1]
  for tx in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture,mat.ao_texture]:
   check(str(pair[0])+": original two-kilopixel scan imported "+str(tx.resource_path if tx else "missing"),tx!=null and tx.get_size()==Vector2(2048,2048))
 var out_path=OS.get_environment("DOVEBANK_QA")
 var f=FileAccess.open(out_path,FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"A-INT-006 R4 made from original R1; not R3","scope":"Godot 4.8 Compatibility headless, no game/GPU or visual promotion","engine":Engine.get_version_info().string,"checks":rows,"failed":errs,"passed":rows.size()-errs.size(),"count":rows.size(),"triangle_faces":faces},"  ")+"\n");f.close()
 print("DOVEBANK_NATIVE_R4 ",rows.size()," FAILED ",errs, " FACES ",faces);quit(0 if errs.is_empty() else 4)
