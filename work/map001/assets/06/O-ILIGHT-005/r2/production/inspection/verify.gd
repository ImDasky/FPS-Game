extends SceneTree
var count=0;var failed=[];var details={}
func ck(x:bool,n:String):
 count+=1
 if not x:failed.append(n)
func _initialize():call_deferred("run")
# Intersect vertical probe with actual cold native triangle stream in XZ. Preserve stable projected tolerance on mm-scale seats.
func yhits(arr:PackedVector3Array,x:float,z:float,lo:float,hi:float)->Array:
 var ys=[]
 for i in range(0,arr.size(),3):
  var a=arr[i];var b=arr[i+1];var c=arr[i+2]
  var xb=b.x-a.x;var xc=c.x-a.x;var zb=b.z-a.z;var zc=c.z-a.z;var det=xb*zc-xc*zb
  if abs(det)<1e-12:continue
  var dx=x-a.x;var dz=z-a.z;var u=(dx*zc-xc*dz)/det;var v=(xb*dz-dx*zb)/det
  if u<-.000001 or v<-.000001 or u+v>1.000001:continue
  var y=a.y+u*(b.y-a.y)+v*(c.y-a.y);if y>=lo and y<=hi:ys.append(y)
 return ys
func emit_donor(obj:MeshInstance3D,filename:String):
 var ar=obj.mesh.surface_get_arrays(0);var vs:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var ns:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var uvs:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
 var f=FileAccess.open(filename,FileAccess.WRITE);f.store_line("# Actual cold Godot evaluated A-INT-003 geometry; local diagnostic source only.")
 for v in vs:f.store_line("v %.8f %.8f %.8f"%[v.x,v.y,v.z])
 for u in uvs:f.store_line("vt %.8f %.8f"%[u.x,1.-u.y])
 for n in ns:f.store_line("vn %.8f %.8f %.8f"%[n.x,n.y,n.z])
 var n:int=ix.size()if ix.size()else vs.size()
 for i in range(0,n,3):
  var a:int=ix[i]if ix.size()else i;var b:int=ix[i+1]if ix.size()else i+1;var c:int=ix[i+2]if ix.size()else i+2
  if (vs[b]-vs[a]).cross(vs[c]-vs[a]).dot(ns[a]+ns[b]+ns[c])<0:
   var tmp=b;b=c;c=tmp
  f.store_line("f %d/%d/%d %d/%d/%d %d/%d/%d"%[a+1,a+1,a+1,b+1,b+1,b+1,c+1,c+1,c+1])
 f.close()
func run():
 var base=OS.get_environment("SHELF_DIR");var receiver=OS.get_environment("RECESS_SCENE")
 var p=load(base+"/O-ILIGHT-005.tscn") as PackedScene;var wallp=load(receiver) as PackedScene
 if p==null or wallp==null:push_error("missing real fixture, shared material or donor wall");quit(3);return
 var lamp=p.instantiate() as Node3D;var wall=wallp.instantiate() as Node3D;root.add_child(wall);root.add_child(lamp)
 lamp.position=Vector3(1.04,1.8293+(.105-.055)*(.0007/.073),.105);lamp.rotation.x=-atan(.0007/.073)
 await process_frame;await physics_frame;await physics_frame
 var nt={};var roles={};var pads={}
 for tier in ["Near","Far"]:
  var list=lamp.get_node(tier).get_children();var total=0
  ck(list.size()==(5 if tier=="Near" else 4),"expected actual material groups "+tier)
  for o in list:
   var mesh=o.mesh as Mesh;var faces:PackedVector3Array=mesh.get_faces();total+=int(faces.size()/3)
   var b=o.get_aabb();ck(mesh.get_surface_count()==1 and faces.size()>15 and b.size.length()>.04,"nonempty actual native part bounds "+tier+"/"+o.name)
   var ar=mesh.surface_get_arrays(0);ck(ar[Mesh.ARRAY_NORMAL].size()==ar[Mesh.ARRAY_VERTEX].size() and ar[Mesh.ARRAY_TEX_UV].size()==ar[Mesh.ARRAY_VERTEX].size(),"native valid normal/UV stream "+tier+"/"+o.name)
   if String(o.name).begins_with("01"):
    var mat=o.material_override as ShaderMaterial;ck(mat!=null and mat.resource_path.ends_with("K-PAINTED_SURFACE-004/production/MAT_URB_ArchitecturalPowder_UV0_004.tres") and mat.get_shader_parameter("field_normal")!=null and mat.get_shader_parameter("field_color")!=null and mat.get_shader_parameter("field_roughness")!=null,"real existing three-map powder rather than new flat tint")
   elif String(o.name).begins_with("02"):
    var mat=o.material_override as StandardMaterial3D;ck(mat!=null and mat.resource_path.ends_with("K-PLASTIC-003/production/MAT_URB_MouldLayIvory_003.tres") and mat.normal_texture!=null and mat.albedo_texture!=null and mat.roughness_texture!=null,"real three existing molded ivory fields resolved")
   elif String(o.name).begins_with("03"):pads[tier]=faces
   elif String(o.name).begins_with("04"):
    var opal=o.material_override as StandardMaterial3D;ck(opal.emission_enabled and opal.emission_energy_multiplier<.5 and opal.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"bounded opal emission no alpha overdraw layer")
  nt[tier]=total
 ck(nt.Near==1304 and nt.Far==396,"exact native two tier face counts")
 var seating={};var gaps={}
 for tier in ["Near","Far"]:
  var donor=wall.get_node(tier+"/NicheLiner") as MeshInstance3D;var arr=donor.mesh.get_faces();var worst=0.;var worst_float=-999.;var worst_enter=-999.;var n=0
  for center in [-.213,.213]:
   for ax in 9:
    for zi in 7:
     var xx=center+lerpf(-.023,.023,float(ax)/8.);var zz=lerpf(-.011,.011,float(zi)/6.)
     var near_seat=yhits(pads[tier],xx,zz,-.001,.001)
     if not near_seat.size():continue
     var w:Vector3=lamp.to_global(Vector3(xx,near_seat.max(),zz));var wh=yhits(arr,w.x,w.z,1.8280,1.831)
     if not wh.size():continue
     var gap:float=wh.min()-w.y;worst=maxf(worst,abs(gap));worst_float=maxf(worst_float,gap-.003);worst_enter=maxf(worst_enter,-gap-.003);n+=1
  ck(n==126 and worst<.000125,"actual "+tier+" visible soles against exact donor alcove underside")
  ck(worst_float<-.00285 and worst_enter<-.00285,"wrong +3mm / −3mm placements fail seat gate "+tier)
  seating[tier]={"total_samples":n,"worst_absolute_gap_mm":worst*1000.}
 var src=lamp.get_node("BiasedShelfWash") as AreaLight3D;var aim:Vector3=-src.global_basis.z.normalized()
 ck(not src.shadow_enabled and src.area_range<1. and src.area_size.is_equal_approx(Vector2(.565,.014)) and src.area_normalize_energy and src.distance_fade_enabled and src.light_cull_mask==0,"actual narrow linear native emitting area, bounded and unbound by default; no Compatibility shadow claim")
 ck(src.get_parent()==lamp and lamp.find_children("*","Light3D",true,false).size()==1,"one light, no cloned world light or loop")
 ck(aim.y<-.96 and aim.z<-.19 and aim.z>-.24,"one-sided rear-biased downward wash")
 var to_back=(Vector3(1.04,1.49,.0423)-src.global_position).normalized();var to_front=(Vector3(1.04,1.49,.25)-src.global_position).normalized()
 ck(aim.dot(to_back)>aim.dot(to_front)+.12,"backplane is preferentially aligned over open front at matched height")
 var sill=(Vector3(1.04,1.134,.10)-src.global_position);ck(sill.length()<src.area_range and aim.dot(sill.normalized())>.95,"actual project sill inside local range and below real area")
 var up=(Vector3(1.04,2.7,.105)-src.global_position).normalized();ck(up.dot(aim)<-.94,"room above behind one-sided emitting plane")
 var q=PhysicsRayQueryParameters3D.create(src.global_position,Vector3(1.04,1.45,.009));q.collision_mask=1;var h=root.world_3d.direct_space_state.intersect_ray(q);ck(h.has("position") and abs(h.position.z-.0423)<.0002,"real original backplane hit in native physics")
 var helper=load(base+"/ScopeShelfWash.gd") as Script
 var recipients=[wall.get_node("Near/NicheLiner"),wall.get_node("Near/ClosedBack"),wall.get_node("Near/CastSill"),wall.get_node("Far/NicheLiner"),wall.get_node("Far/ClosedBack"),wall.get_node("Far/CastSill")]
 var shell=wall.get_node("Near/RearBoard") as GeometryInstance3D
 var initial_masks=[]
 for node in recipients:initial_masks.append(node.layers)
 ck(helper.call("bind",src,0,recipients).is_empty() and helper.call("bind",src,21,recipients).is_empty() and helper.call("bind",src,12,[]).is_empty() and src.light_cull_mask==0,"invalid/unallocated scope and empty list do NOT silently light the world")
 ck(helper.call("bind",src,12,[recipients[0],null]).is_empty() and recipients[0].layers==initial_masks[0],"malformed selection rejected atomically")
 # Bit 12 is free IN THIS ISOLATED TEST ONLY. It is NOT a shipped project layer assignment.
 var bit=1<<11
 ck(helper.call("bind",src,12,recipients).is_empty() and src.light_cull_mask==0,"unconfigured shared receiving category fails closed")
 # The local demo host configures its own mesh categories; runtime helper never writes to a receiver.
 for node in recipients:node.layers=node.layers|bit
 var outside=[shell,wall.get_node("Near/FrontBoard"),wall.get_node("Far/FrontBoard")]
 ck(helper.call("bind",src,12,recipients,[recipients[0]]).is_empty() and src.light_cull_mask==0,"unexpected inclusion outside intended receiver mask rejects rig activation")
 var hands=helper.call("bind",src,12,recipients,outside)
 var look=true
 for node in recipients:look=look and (src.light_cull_mask&node.layers)!=0
 ck(src.light_cull_mask==bit and look and (src.light_cull_mask&shell.layers)==0 and (src.light_cull_mask&wall.get_node("Near/FrontBoard").layers)==0,"exact selected original insides eligible; exterior/backs outside category")
 ck(helper.call("bind",src,12,recipients).is_empty(),"bound light cannot be bound a second time")
 var other=AreaLight3D.new();other.light_cull_mask=0;root.add_child(other);var second=helper.call("bind",other,12,recipients,outside)
 ck(not second.is_empty() and other.light_cull_mask==bit,"different lamp can safely share the same receiver category")
 ck(helper.call("restore",hands) and src.light_cull_mask==0 and hands.is_empty() and other.light_cull_mask==bit,"restoring first lamp does not turn a second lamp or any surface off")
 ck(helper.call("restore",second) and other.light_cull_mask==0,"other lamp restores independently")
 other.queue_free()
 for q0 in recipients.size():
  ck(recipients[q0].layers==(int(initial_masks[q0])|bit),"receiving mesh not edited by either bind/unbind")
  recipients[q0].layers=initial_masks[q0] # Detached host cleans its own test-only category.
 var proxy=lamp.get_node("OptionalQueryBody") as StaticBody3D;ck(proxy.collision_layer==0 and proxy.collision_mask==0 and proxy.get_node("Envelope").shape is BoxShape3D,"optional simple unassigned query body does not obstruct player")
 var out=OS.get_environment("SHELF_DONOR_OBJ");if out!="":
  DirAccess.make_dir_recursive_absolute(out)
  for o in wall.get_node("Near").get_children():emit_donor(o,out+"/"+o.name+".obj")
 var benchp=load(base+"/inspection/real_service_recess.tscn") as PackedScene
 if benchp!=null:
  var bench=benchp.instantiate();root.add_child(bench);await process_frame
  var bl=bench.get_node("DetachedBatten/BiasedShelfWash") as AreaLight3D;var cam=bench.get_node("InspectionCamera") as Camera3D
  ck(bl.light_cull_mask==(1<<11) and bench.get_node("LogbookWall/Near/NicheLiner").layers==(1|(1<<11)) and bench.get_node("LogbookWall/Near/RearBoard").layers==1,"actual delivered demo prefab opts in on original interior meshes only")
  ck(bench.call("set_local_wash",false) and bl.light_cull_mask==0 and bench.call("set_local_wash",true) and bl.light_cull_mask==(1<<11),"actual shipped showcase on/off/on function")
  ck(cam.is_position_in_frustum(bl.global_position) and cam.is_position_in_frustum(Vector3(1.04,1.135,.106)),"native first-person-scale camera includes practical and real sill")
  bench.queue_free()
 else:ck(false,"actual receiving showcase can instantiate")
 details={"actual_tris":nt,"geometry_seat":seating,"native_aim":[aim.x,aim.y,aim.z],"native_real_backplane_hit":h.get("position",Vector3.ZERO).z,"camera_free_depth_control":"No camera or shipping game altered","rear_front_alignment_cosines":[aim.dot(to_back),aim.dot(to_front)],"host_origin_m":[lamp.position.x,lamp.position.y,lamp.position.z],"pitch_degrees":rad_to_deg(lamp.rotation.x),"donor_native_filepath":receiver,"no_runtime_graphical_pixels":true}
 var result={"asset":"O-ILIGHT-005","checks":count,"failed":failed,"result":"PASS_NATIVE_RECEIVING_AND_GEOMETRY"if failed.is_empty()else"FAILED","engine":Engine.get_version_info().string,"display_driver":DisplayServer.get_name(),"measurements":details}
 var f=FileAccess.open(OS.get_environment("SHELF_RESULT"),FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print("SHELF_NATIVE ",JSON.stringify(result));lamp.queue_free();wall.queue_free();quit(0 if failed.is_empty() else 1)
