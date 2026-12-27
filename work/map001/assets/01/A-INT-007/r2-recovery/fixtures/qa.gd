extends SceneTree
const P: String="res://assets/map001/architecture/A-INT-007/"
var checks: Array=[]
var failed: Array=[]
var faces: Dictionary={"Near":0,"Far":0}
func check(lab:String,ok:bool,info:Variant=null):
 checks.append({"check":lab,"pass":ok,"details":info})
 if not ok: failed.append(lab)
func ray(w:Node3D,x:float,y:float,layer:int=1,far_z:float=1.0)->Dictionary:
 return w.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,y,far_z),Vector3(x,y,-.1),layer))
func _initialize(): run.call_deferred()
func run():
 var sc:PackedScene=load(P+"PF_URB_AlderwickTileInspectionWall_007.tscn") as PackedScene
 if sc==null:quit(9);return
 var wall:Node3D=sc.instantiate();root.add_child(wall)
 var mate:Node3D=sc.instantiate();mate.position.x=2;root.add_child(mate)
 var flat=StaticBody3D.new();flat.collision_layer=4;flat.collision_mask=0
 var shape=BoxShape3D.new();shape.size=Vector3(2,3,.15)
 var c=CollisionShape3D.new();c.shape=shape;flat.add_child(c);flat.position=Vector3(1,1.5,.075);root.add_child(flat)
 await physics_frame;await physics_frame
 for role in ["Fixed","Panel"]:
  for tier in ["Near","Far"]:
   var group=wall.get_node(role+"/"+tier)
   check(role+" "+tier+" expected role count",group.get_child_count()==(3 if role=="Panel" else 12))
   for n in group.get_children():
    var item=n as MeshInstance3D
    var lab:String=str(n.name);var diag:String=role+" "+tier+" "+lab+" "
    var u:Mesh=item.mesh
    if u==null:check(diag+"real native import",false);continue
    var a=u.surface_get_arrays(0)
    var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
    var nv:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
    var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
    var u2:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2]
    var tang:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
    var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
    var mr:String="Ceramic"
    if lab=="SteppedBlindPartition":mr="Plaster"
    if lab in ["DrawnReceiverAndLedge","HemmedLiftoutCarrier"]:mr="Powder"
    if lab=="FourIsolatedSeats":mr="Buffer"
    check(diag+"original material loaded",item.material_override!=null and str(item.material_override.resource_path).contains(mr))
    check(diag+"real triangles, normals and tangents",v.size()>10 and nv.size()==v.size() and tang.size()==4*v.size() and ix.size()>=24)
    check(diag+"UV0 and native lightmap UV2",uv.size()==v.size() and u2.size()==v.size())
    check(diag+"explicit 9m LOD transition", abs((item.visibility_range_end if tier=="Near" else item.visibility_range_begin)-9.)<.00001)
    faces[tier]=int(faces[tier])+ix.size()/3
 check("authored Far substantially reduces triangles",int(faces.Far)<int(faces.Near)*.55,faces)
 for role in ["Fixed","Panel"]:
  var sh=wall.get_node(role+"/Contact/Shape").shape as ConcavePolygonShape3D
  check(role+" uses actual body with contact triangles",sh!=null and sh.get_faces().size()==(612 if role=="Fixed" else 242)*3)
 for tier in ["Near","Far"]:
  var core=wall.get_node("Fixed/"+tier+"/SteppedBlindPartition").get_aabb()
  check(tier+" true 2.0m x 3.0m shared pivot and back plane",core.position.length()<.0001 and abs(core.size.x-2)<.00003 and abs(core.size.y-3)<.00003 and abs(core.size.z-.134)<.00003,core)
  var nine=wall.get_node("Panel/"+tier+"/NineCarrierTiles").get_aabb()
  check(tier+" central removable nine-tile extent",nine.position.x>.604 and nine.end.x<1.196 and nine.position.y>.423 and nine.end.y<1.018,nine)
 for mat in [(wall.get_node("Fixed/Near/SteppedBlindPartition") as MeshInstance3D).material_override,(wall.get_node("Panel/Near/NineCarrierTiles") as MeshInstance3D).material_override]:
  for tx in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture,mat.ao_texture]:
   check("verified original native 2K channel "+str(tx.resource_path if tx else null),tx!=null and tx.get_size()==Vector2(2048,2048))
 for pts in [[.92,.71,.1484],[.43,.69,.1484],[.43,1.64,.134],[.60,.67,.127],[1.351,1.234,.1582],[.24,.006,.1545]]:
  var h=ray(wall,pts[0],pts[1])
  check("closed collision "+str(pts),not h.is_empty() and (abs((h.position as Vector3).z-pts[2])<.0025 if pts[0]!=.60 else (h.position as Vector3).z<.14),h.position if not h.is_empty() else null)
 var nseam=0
 for yy in [.015,.17,.57,1.23,1.5,2.76]:
  var aa=ray(wall,1.9995,yy);var bb=ray(wall,2.0005,yy)
  if not aa.is_empty() and not bb.is_empty() and abs((aa.position as Vector3).z-(bb.position as Vector3).z)<.00006:nseam+=1
 check("two 2m bays touch without a collision opening at six independent heights",nseam==6,nseam)
 var nd:Node3D=wall.get_node("Panel");nd.position=Vector3(.68,0,.238)
 await physics_frame;await physics_frame
 var panel_hits=0;var reject=0;var backing=0
 for xx in [.72,.9,1.08]:
  for yy in [.53,.72,.92]:
   var inside=ray(wall,xx,yy);var relocated=ray(wall,xx+.68,yy);var wrong=ray(wall,xx,yy,4)
   if not inside.is_empty() and abs((inside.position as Vector3).z-.0644)<.00015:backing+=1
   if not relocated.is_empty() and abs((relocated.position as Vector3).z-.3864)<.00015:panel_hits+=1
   if not wrong.is_empty() and not inside.is_empty() and (wrong.position as Vector3).z-(inside.position as Vector3).z>.08:reject+=1
 check("actual physical receiver 84mm behind ceramic, nine interior rays",backing==9,backing)
 check("all nine moved panel contacts follow the same modeled assembly",panel_hits==9,panel_hits)
 check("incorrect solid wall caught at all nine exposed receiver stations",reject==9,reject)
 var file=FileAccess.open(OS.get_environment("ALDER_QA"),FileAccess.WRITE)
 file.store_string(JSON.stringify({"asset":"A-INT-007 Alderwick R2 recovery","engine":Engine.get_version_info().string,"scope":"real Godot headless native/imports/QAs, no native GPU pixels or map placement","checks":checks,"failed":failed,"passed":checks.size()-failed.size(),"count":checks.size(),"triangles":faces},"  ")+"\n");file.close()
 print("ALDERWICK ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.size()==0 else 3)
