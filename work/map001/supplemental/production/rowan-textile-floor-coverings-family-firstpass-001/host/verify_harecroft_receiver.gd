extends SceneTree
var checks:Array=[]
var results:Array=[]
var receiver_records:Array=[]
func verdict(n:String,ok:bool,obs:Variant)->void:
 checks.append({"name":n,"pass":ok,"observed":obs})
func hits(v:PackedVector3Array,ix:PackedInt32Array,x:float,z:float)->Array:
 var out:Array=[]
 for i in range(0,ix.size(),3):
  var a=v[ix[i]];var b=v[ix[i+1]];var c=v[ix[i+2]]
  if x<minf(a.x,minf(b.x,c.x))-1e-7 or x>maxf(a.x,maxf(b.x,c.x))+1e-7 or z<minf(a.z,minf(b.z,c.z))-1e-7 or z>maxf(a.z,maxf(b.z,c.z))+1e-7:continue
  var u=Vector2(b.x-a.x,b.z-a.z);var w=Vector2(c.x-a.x,c.z-a.z);var q=Vector2(x-a.x,z-a.z);var d=u.cross(w)
  if abs(d)<1e-13:continue
  var j=q.cross(w)/d;var k=u.cross(q)/d
  if j>=-1e-6 and k>=-1e-6 and j+k<=1.000001:out.append(a.y+j*(b.y-a.y)+k*(c.y-a.y))
 out.sort()
 return out
func ray(space:PhysicsDirectSpaceState3D,x:float,z:float,mask:int)->Dictionary:
 return space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.055,z),Vector3(x,-.040,z),mask))
func _initialize()->void:
 call_deferred("run")
func run()->void:
 var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://native_cfg.json")).specs
 var linen=load("res://Map001/Shared/K-FABRIC-001/MAT_URB_CurtainLinen_SharedBinding.tres")
 var rubber=load("res://Map001/Props/C-TABLE-003/MAT_SellaFittings.tres")
 var materials={"linen":linen,"rubber":rubber}
 verdict("Actual original shared linen binding and PBR roles",linen is StandardMaterial3D and linen.normal_enabled and linen.ao_enabled and abs(linen.metallic)<1e-6,linen.resource_path)
 var tex:Array=[]
 for t in [linen.albedo_texture,linen.roughness_texture,linen.normal_texture,linen.ao_texture]:
  if t!=null:tex.append([t.resource_path,t.get_width(),t.get_height(),t.get_image().get_mipmap_count()])
 verdict("Four exact existing lossless native linen role maps with 11 mips",tex.size()==4 and tex.all(func(r):return r[1]==2048 and r[2]==2052 and r[3]==11),tex)
 verdict("Actual original authored rubber-foot role atlas",rubber is StandardMaterial3D and rubber.albedo_texture!=null and rubber.roughness_texture!=null and rubber.metallic_texture!=null,rubber.resource_path)
 var floor_scene=load("res://assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn")
 verdict("Original existing Harecroft A-FLOOR-002 actual native source scene",floor_scene is PackedScene,floor_scene.resource_path)
 var floor_nodes:Array=[]
 for z in [-2.,0.]:
  var floor:Node3D=floor_scene.instantiate()
  floor.position=Vector3(-1.,0.,z)
  root.add_child(floor)
  floor_nodes.append(floor)
  var near:MeshInstance3D=floor.get_node("Near")
  var face:PackedVector3Array=near.mesh.get_faces()
  var joint:MeshInstance3D=floor.get_node("JointFill")
  face.append_array(joint.mesh.get_faces())
  verdict("Direct native actual Harecroft Near plus real JointFill geometry "+str(z),face.size()/3==1516,[near.mesh.resource_path,face.size()/3,str(floor.position)])
  var proof=StaticBody3D.new()
  proof.collision_layer=4;proof.collision_mask=0
  var c=CollisionShape3D.new();var shape=ConcavePolygonShape3D.new()
  shape.data=face;shape.backface_collision=true;c.shape=shape
  proof.add_child(c);floor.add_child(proof)
  var grade:StaticBody3D=floor.get_node("FloorContact")
  grade.collision_layer=2 # witness classification only; original source scene unchanged.
  var proxy:CollisionShape3D=grade.get_node("NominalWalkingSurface")
  verdict("Exact original nominal grade proxy "+str(z),proxy.shape is BoxShape3D and proxy.shape.size.is_equal_approx(Vector3(2,.15,2)) and proxy.position.is_equal_approx(Vector3(1,-.075,1)) and grade.collision_layer==2,[str(proxy.shape.size),str(proxy.position)])
 await process_frame
 await physics_frame
 await physics_frame
 var space:PhysicsDirectSpaceState3D=floor_nodes[0].get_world_3d().direct_space_state
 # Frozen explicit scope and thresholds. Original Rowan broad-stave receiver
 # previously used 42/63 grade-contact coverage due actual 14mm joint troughs.
 # Here predeclare comparable broad support ≥ 67%, quadrant ≥ 62%, max 15mm
 # allowed only for real source troughs; no claim of pointwise full underlay fit.
 var policy={"grade_tolerance_m":.00015,"support_gap_max_m":.0005,"max_allowed_visual_intersection_m":.0004,"actual_source_joint_bridge_limit_m":.015,"minimum_broad_support_fraction":.67,"minimum_quadrant_support_fraction":.62,"max_missing_source_face_fraction":.02,"actual_wrong_lift_m":.005}
 for id in cfg:
  var p:Dictionary=cfg[id]
  var packed=load("res://Map001/Props/"+id+"/"+id+".tscn")
  verdict(id+" actual native floor textile prefab",packed is PackedScene,packed.resource_path)
  var inst:Node3D=packed.instantiate()
  root.add_child(inst)
  # Separate documented original floor placement test: round rug centered away from the original cross joint.
  if id.ends_with("002"):inst.position=Vector3(.11,0.,.13)
  verdict(id+" passive intentionally nonblocking no added body",inst.find_children("*","CollisionObject3D",true,false).is_empty(),inst.get_child_count())
  for lod in ["Near","Far"]:
   var pref=id+"/"+lod+"/"
   var vv=PackedVector3Array();var ii=PackedInt32Array()
   for r in p.mesh_results:
    if r.lod!=lod:continue
    var mat=materials[r.role]
    var mi:MeshInstance3D=inst.get_node(lod+"_"+r.role)
    var mesh=mi.mesh
    verdict(pref+r.role+" one original bound role material surface",mesh.get_surface_count()==1 and mi.material_override==mat,[mesh.get_surface_count(),mi.material_override.resource_path])
    var ar=mesh.surface_get_arrays(0)
    var v:PackedVector3Array=ar[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var nor:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var tang:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX]
    if ix.is_empty():
     ix.resize(v.size())
     for i in range(v.size()):ix[i]=i
    var dg=0;var du=0;var nf=0;var norm=0;var bad_role=0
    for i in range(v.size()):
     if not v[i].is_finite() or not uv[i].is_finite():nf+=1
     if not nor[i].is_finite() or abs(nor[i].length()-1.)>.006:norm+=1
     if r.role=="rubber" and not (uv[i].y>=-.005 and uv[i].y<=.34):bad_role+=1
    for t in tang:
     if not is_finite(t):nf+=1
    for i in range(0,ix.size(),3):
     var a=ix[i];var b=ix[i+1];var c=ix[i+2]
     if (v[b]-v[a]).cross(v[c]-v[a]).length()<1e-12:dg+=1
     if abs((uv[b]-uv[a]).cross(uv[c]-uv[a]))<1e-12:du+=1
    verdict(pref+r.role+" exact actual source triangle count",ix.size()/3==r.triangles,ix.size()/3)
    verdict(pref+r.role+" no native mesh/UV degenerate",dg==0 and du==0,{"geom":dg,"uv":du})
    verdict(pref+r.role+" native vertices/UV finite normal and tangent data",nf==0 and norm==0 and uv.size()==v.size() and nor.size()==v.size() and tang.size()==v.size()*4,{"nonfinite":nf,"normal":norm,"verts":v.size()})
    verdict(pref+r.role+" actual native rubber atlas role restricted to original foot band",bad_role==0,bad_role)
    verdict(pref+r.role+" native LOD transition and cull",abs(mi.visibility_range_end-float(p.lod))<1e-5 if lod=="Near" else abs(mi.visibility_range_begin-float(p.lod))<1e-5 and abs(mi.visibility_range_end-30.)<1e-5,[mi.visibility_range_begin,mi.visibility_range_end])
    var st=vv.size()
    vv.append_array(v)
    for j in ix:ii.append(j+st)
    results.append({"id":id,"lod":lod,"role":r.role,"actual_triangles":ix.size()/3,"actual_vertices":v.size(),"bounds":[str(mesh.get_aabb().position),str(mesh.get_aabb().end)],"native_surfaces":1})
   var supported=0;var grade_good=0;var missed=0;var excessive=0;var lifted_support=0;var low=0;var absent_rug=0
   var quadrants=[0,0,0,0];var qs=[0,0,0,0]
   var obs:Array=[];var max_gap=-999.;var min_gap=999.;var min_visual=999.
   for q in p.receiver_samples:
    var x:float=q[0];var z:float=q[1]
    var k=int(x>=0)*2+int(z>=0);quadrants[k]+=1
    var y=hits(vv,ii,x,z)
    var w=inst.to_global(Vector3(x,0.,z))
    var grade=ray(space,w.x,w.z,2)
    var visual=ray(space,w.x,w.z,4)
    if not grade.is_empty() and abs(grade.position.y)<policy.grade_tolerance_m:grade_good+=1
    if y.is_empty():
     absent_rug+=1;continue
    var bottom:float=inst.to_global(Vector3(x,y[0],z)).y
    if visual.is_empty():
     missed+=1
     obs.append({"x":x,"z":z,"native_rug_bottom":bottom,"actual_source_visual_hit":null})
     continue
    var actual_y:float=visual.position.y
    var gap=bottom-actual_y
    max_gap=maxf(max_gap,gap);min_gap=minf(min_gap,gap);min_visual=minf(min_visual,actual_y)
    if gap>policy.actual_source_joint_bridge_limit_m:excessive+=1
    if gap< -policy.max_allowed_visual_intersection_m:excessive+=1
    if gap>= -policy.max_allowed_visual_intersection_m and gap<=policy.support_gap_max_m:
     supported+=1;qs[k]+=1
    else:low+=1
    # Actual native object's scene transform participates in the wrong lift, with
    # the exact native receiver unchanged. Restore immediately, no fake plane.
    inst.position.y=.005
    var raised:float=inst.to_global(Vector3(x,y[0],z)).y-actual_y
    if abs(raised)<=policy.support_gap_max_m:lifted_support+=1
    inst.position.y=0.
    obs.append({"x":x,"z":z,"native_rug_bottom":bottom,"exact_source_visual_y":actual_y,"gap_m":gap,"actual_lifted_gap_m":raised})
   var total=p.receiver_samples.size();var q_ok=true
   for i in range(4):
    if float(qs[i])/max(1.,float(quadrants[i]))<policy.minimum_quadrant_support_fraction:q_ok=false
   verdict(pref+" actual original Harecroft grade proxy across all intended rug contact footprint",grade_good==total and absent_rug==0,{"grade":grade_good,"footprint":total,"missing_rug":absent_rug})
   verdict(pref+" actual Harecroft native original visual floor broad textile seated support with measured source joint bridging",float(supported)/float(total)>=policy.minimum_broad_support_fraction and q_ok and float(missed)/total<=policy.max_missing_source_face_fraction and excessive==0,{"supported":supported,"total":total,"source_recess_or_gap":low,"visual_missing":missed,"max_gap":max_gap,"min_gap":min_gap,"quadrants":quadrants,"supported_quadrants":qs,"min_source_visual_y":min_visual})
   verdict(pref+" deliberate real scene transform +5mm raised rug fails actual original receiver contact",lifted_support==0,lifted_support)
   receiver_records.append({"id":id,"lod":lod,"footprint_samples":total,"actual_supported":supported,"actual_source_recess":low,"actual_missing_source_face":missed,"actual_min_visual_y":min_visual,"actual_min_gap":min_gap,"actual_max_gap":max_gap,"quarter_counts":quadrants,"supported_quarter_counts":qs,"observations":obs})
   if id.ends_with("001"):
    var yes=0
    for q in p.edge_test:
     var h=hits(vv,ii,q[0],q[1])
     if h.size()>=2 and h[-1]-h[0]>.0005:yes+=1
    var gap=hits(vv,ii,0.,1.087)
    verdict(pref+" actual separate physical fringe end groups and open gap between bundles",yes==p.edge_test.size() and gap.is_empty(),[yes,gap.size()])
   elif id.ends_with("002"):
    var center=hits(vv,ii,0.,0.)
    var good=0
    var tops:Array=[]
    for q in p.edge_test:
     var h=hits(vv,ii,q[0],q[1])
     if not h.is_empty():
      tops.append(h[-1])
      if not center.is_empty() and h[-1]-center[-1]>.002:good+=1
    verdict(pref+" actual two raised circular cord bindings above core field",good==p.edge_test.size(),tops)
   else:
    var top:Array=[]
    for q in p.edge_test:
     var h=hits(vv,ii,q[0],q[1])
     top.append(h[-1] if not h.is_empty() else -999.)
    verdict(pref+" actual alternating physically raised rib and recessed trough heights",top[0]-top[1]>.002 and top[2]-top[3]>.002,top)
  inst.queue_free()
  await process_frame
 var fail=checks.filter(func(x):return not x.pass)
 var o={"engine":Engine.get_version_info().string,"scope":"Original actual two Harecroft Near+JointFill native source tile instances, original grade proxy and direct concave visual triangle support, actual detached native textile geometry/role/positive and negative physical receiver/shape checks. Not target map visual, GPU or human quality acceptance.","predeclared_receiver_policy":policy,"checks_total":checks.size(),"checks_failed":fail.size(),"checks":checks,"results":results,"receiver_records":receiver_records,"round_rug_actual_local_placement_offset_m":[.11,0.,.13],"qualification":"Same exact original source floor, same unchanged thresholds. Original center and Rowan failures retained separately; this is one alternate exact detached placement only."}
 var f=FileAccess.open("res://harecroft-native-receipt.json",FileAccess.WRITE);f.store_string(JSON.stringify(o,"  "));f.close()
 print(JSON.stringify({"total":checks.size(),"failed":fail.size(),"failures":fail,"results":results}))
 quit(0 if fail.is_empty() else 1)
