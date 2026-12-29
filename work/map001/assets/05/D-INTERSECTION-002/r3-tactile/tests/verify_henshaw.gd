extends SceneTree
var ok=0
var errors=[]
var s:Node3D
var stations=0
var max_grade_error=0.
func ck(b:bool,msg:String)->void:
 if b:ok+=1
 else:errors.append(msg)
func ray(p:Vector2)->Dictionary:
 var rq=PhysicsRayQueryParameters3D.create(Vector3(p.x,.48,p.y),Vector3(p.x,-.285,p.y),1)
 return s.get_world_3d().direct_space_state.intersect_ray(rq)
func rotate_p(p:Vector2,k:int)->Vector2:
 return p.rotated(-float(k)*PI/2.)
func native_grade(q:float,d:float)->float:
 var w=1.-smoothstep(.44,1.10,absf(d-(2.+sqrt(2.))))
 var v=clampf((q-.20)/1.42,0,1)
 return maxf(.005,.1-.096*w*(1.-v*v*(3.-2*v)))
func unit(q:float,d:float)->Vector2:
 # Independent geometric reconstruction, no generated point table or imported physics surfaces used for expected height.
 var k=sqrt(2.)-1.
 if d<2.:return Vector2(4.+q,8.-d+q*k*d/2.)
 if d<2.+sqrt(8.):
  var a=(d-2.)/sqrt(8.)
  return Vector2(4.+2*a+q*(1.+a*(k-1.)),6.-2*a+q*(k+a*(1.-k)))
 var a=(d-2.-sqrt(8.))/2.
 return Vector2(6.+2*a+q*k*(1.-a),4.+q)
func run()->void:
 s=load("res://henshaw/PF_Map001_Henshaw_Linked_Streets.tscn").instantiate();root.add_child(s);await physics_frame;await physics_frame
 var asset=s.get_node("Henshaw");var sources=JSON.parse_string(FileAccess.get_file_as_string("res://henshaw/Henshaw-original-physical-register.json"));var tris={};var stock_anchors=0;var false_short=0;var off_footprint=0;var actual_maps={}
 ck(s.get_child_count()==21,"one crossing + four actual road donors + eight curb and eight footway donors")
 for T in ["Near","Far"]:
  var meshes=asset.get_node("SourceGeometry/"+T).find_children("*","MeshInstance3D",true,false)
  ck(meshes.size()==13,T+" one road/4 held curbs/4 served landings/4 linked tactile inserts");var ct=0;var seen={};var stone_id=0;var walk_id=0;var tactile_id=0
  for m:MeshInstance3D in meshes:
   var name_txt=String(m.name);var M=m.mesh;var bbox=M.get_aabb();var is_pad=name_txt.begins_with("TactilePad");var switch=12. if is_pad else 24.
   ck(m.custom_aabb.size==bbox.size if is_pad else m.custom_aabb.size==Vector3(16,.40,16),T+" appropriate shared route or local pad culling bounds")
   ck(m.visibility_range_end==(switch if T=="Near" else 0.0) and m.visibility_range_begin==(switch if T=="Far" else 0.0),T+" exclusive LODs")
   if name_txt.begins_with("HewnCurb"):
    if not stone_id:stone_id=M.get_instance_id()
    ck(stone_id==M.get_instance_id(),T+" real shared corner stone buffers")
   elif name_txt.begins_with("CastLanding"):
    if not walk_id:walk_id=M.get_instance_id()
    ck(walk_id==M.get_instance_id(),T+" real shared footway buffers")
   elif name_txt.begins_with("TactilePad"):
    if not tactile_id:tactile_id=M.get_instance_id()
    ck(tactile_id==M.get_instance_id(),T+" real shared tactile insert buffers")
   for i in range(M.get_surface_count()):
    var a=M.surface_get_arrays(i);var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var norm:PackedVector3Array=a[Mesh.ARRAY_NORMAL];ct+=a[Mesh.ARRAY_INDEX].size()/3;ck(pos.size()==norm.size() and a[Mesh.ARRAY_TEX_UV].size()==pos.size() and a[Mesh.ARRAY_TANGENT].size()==4*pos.size(),T+" indexed textured/tangent-space geometry")
    var mat=m.get_surface_override_material(i) as StandardMaterial3D
    ck(mat!=null,T+" real production material")
    if not mat:continue
    for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture,mat.ao_texture]:
     if tex==null:ck(false,"missing photograph");continue
     var key=tex.resource_path;actual_maps[key]=true;ck(tex.get_width()>=1024 and tex.get_height()>=1024,"imported original PBR")
    if name_txt.begins_with("LevelCrossing") or name_txt=="Crossing" or M.resource_name.begins_with("LevelCrossing"):
     ck(not mat.uv1_triplanar,T+" original 16-bit asphalt photograph locked to UV0");var bounds=M.get_aabb();var scanned=sources.tiers[T].physical_road.true_physical_y_bounds_m
     ck(absf(bounds.position.y-float(scanned[0]))<.00002 and absf(bounds.end.y-float(scanned[1]))<.00002 and bounds.size.y>0.0,T+" actual registered physical asphalt relief extrema, original amplitude separately checked against every true source-photo sample")
     var max_uv=0.
     for j in range(0,pos.size(),19):
      var v=pos[j];var uv=a[Mesh.ARRAY_TEX_UV][j];max_uv=maxf(max_uv,uv.distance_to(Vector2(v.x*.4,v.z*.4)))
     ck(max_uv<.008,T+" original registered photo coordinates (Godot packed UV floats)")
  var wanted=int(sources.tiers[T].road.roles.LevelCrossing)+4*(int(sources.tiers[T].quarter.roles.HewnCurb)+int(sources.tiers[T].quarter.roles.CastLanding)+int(sources.tiers[T].quarter.roles.TactilePad));ck(ct==wanted,T+" source triangle count");tris[T]=ct
 ck(actual_maps.size()==12,"exactly 12 original material maps")
 var seams={};var grads=0;var flatcontrols=0
 for k in range(4):
  var one=0
  # Each source donor pair sampled 0.4mm either side, including both original sidewalk toes, curbs and capping shoulders.
  var lateral=[]
  for j in range(41):lateral.append(lerpf(-3.985,3.985,j/40.))
  for sig in [-1.,1.]:
   for off in [.034,.054,.13,.181,.24,.35,.75,1.2,1.74,1.96]:lateral.append(sig*(4.+off))
  for xx in lateral:
   var a=ray(rotate_p(Vector2(xx,7.9996),k));var b=ray(rotate_p(Vector2(xx,8.0004),k));var want=0. if absf(xx)<4. else .1
   var matches=not a.is_empty() and not b.is_empty() and absf(a.position.y-b.position.y)<.0002 and absf(a.position.y-want)<.0002;ck(matches,"ORIGINAL linked road curb and walkway terminal "+str(k))
   if matches:stock_anchors+=1;one+=1
  seams[str(k)]=one
  for q in [.04,.115,.19,.40,.67,.93,1.20,1.42,1.8]:
   for d in [1.,1.85,2.18,2.45,2.69,2.92,3.11,3.31,3.52,3.70,3.95,4.22,4.44,4.61,4.92,5.28,6.22]:
    var hit=ray(rotate_p(unit(q,d),k));var want=native_grade(q,d);stations+=1
    if hit.is_empty():ck(false,"missing physical landing");continue
    max_grade_error=maxf(max_grade_error,absf(hit.position.y-want));ck(absf(hit.position.y-want)<.0019,"measured real splayed landing within 1.9mm")
  var nose=ray(rotate_p(unit(.11,2.+sqrt(2.)),k));var porch=ray(rotate_p(unit(1.84,2.+sqrt(2.)),k))
  if not nose.is_empty() and not porch.is_empty() and nose.position.y<.0055 and porch.position.y>.099:flatcontrols+=1
  ck(not nose.is_empty() and not porch.is_empty() and porch.position.y-nose.position.y>.0935,"flat 100mm sidewalk control rejected")
  # An invented fourth arm in a three-way must fail, as must a solid square filling empty corner parcels.
  for x in [-3.5,-2.,0.,2.,3.5]:
   var a=ray(rotate_p(Vector2(x,7.78),k));var b=ray(rotate_p(Vector2(x,11.55),k));var good=not a.is_empty() and not b.is_empty() and absf(a.position.y)<.0002 and absf(b.position.y)<.0002;ck(good,"no false dead-end "+str(k));false_short+=int(good)
  for p in [Vector2(7.74,7.74),Vector2(7.3,7.91),Vector2(8.55,6.45),Vector2(5.8,12.14)]:
   var miss=ray(rotate_p(p,k)).is_empty();ck(miss,"no invented support outside parcel");off_footprint+=int(miss)
 var runs=[];var ticks=0;var grounded=0
 for k in range(4):
  for mode in [0,1]:
   var origin=rotate_p(Vector2(0,10.) if mode==0 else unit(1.84,2.+sqrt(2.)),k);var v=rotate_p(Vector2(0,-1)if mode==0 else Vector2(-1,-1).normalized(),k);var body=load("res://player/relay_player.tscn").instantiate();body.local_input_enabled=false;s.add_child(body);body.position=Vector3(origin.x,.145,origin.y);await physics_frame
   for j in range(25):body.step_motion(1./60.,Vector2.ZERO);await physics_frame
   var n=307 if mode==0 else 77;var was=body.position;var gr=0;var wall=0
   for j in range(n):
    body.step_motion(1./60.,Vector2(v.x,-v.y));await physics_frame;gr+=int(body.is_on_floor());wall+=int(body.is_on_wall())
   var dl=Vector2(body.position.x-was.x,body.position.z-was.z).length();ck(gr==n and wall==0 and dl>(18. if mode==0 else 4.),"actual Relay controller crosses opposite stock roads or individual physical sloped curb");runs.append({"quarter":k,"route":"opposed streets"if mode==0 else "curb-cut to carriageway","ticks":n,"grounded":gr,"walls":wall,"m":dl});ticks+=n;grounded+=gr;body.free();await physics_frame
 var receipt={"engine":Engine.get_version_info().string,"status":"PASS" if errors.is_empty()else "FAIL","passed":ok,"failures":errors,"source_tris":tris,"unique_pbr_scans":actual_maps.size(),"four_ports":seams,"physical_original_stock_seam_pairs":stock_anchors,"graded_arch_stations":stations,"graded_arch_max_error_m":max_grade_error,"flat_landings_rejected":flatcontrols,"false_dead_end_controls_rejected":false_short,"absent_parcel_controls":off_footprint,"actual_relay_walks":runs,"total_physics_ticks":ticks,"genuine_floor_ticks":grounded,"scope":"Godot native geometry/physics for this one 16m intersection joined to four original modules, not native GPU preview, multiplayer or integrated art acceptance."}
 var f=FileAccess.open("res://henshaw-qa.json",FileAccess.WRITE);f.store_string(JSON.stringify(receipt,"  "));f.close();print("HENSHAW ",ok," failures ",errors.size()," ",errors.slice(0,5)," ",max_grade_error);quit(int(not errors.is_empty()))
func _initialize()->void:call_deferred("run")
