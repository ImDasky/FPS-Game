extends SceneTree
var checks={};var fail=[]
func _initialize():go.call_deferred()
func ck(k:String,good:bool,v:Variant=null):
 checks[k]={"pass":good,"value":v}
 if not good:fail.append(k)
func art_proxy(node:Node3D,m:MeshInstance3D,layer:int):
 var b=StaticBody3D.new();b.collision_layer=layer;b.collision_mask=0
 var sh=CollisionShape3D.new();var s=m.mesh.create_trimesh_shape();s.backface_collision=true;sh.shape=s;b.add_child(sh);node.add_child(b);b.transform=m.transform;return b
func ray(x:float,y:float,fromz:float,toz:float,layer:int)->Dictionary:
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,y,fromz),Vector3(x,y,toz),layer);q.hit_back_faces=true
 return root.world_3d.direct_space_state.intersect_ray(q)
func vec_array(v:Vector3):return [v.x,v.y,v.z]
func go():
 var args=OS.get_cmdline_user_args();var expected=JSON.parse_string(FileAccess.get_file_as_string("res://cast-trim-family-expected.json"))
 var samples=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
 var room=load("res://PF_CastTrimFamilyActualReceiver.tscn").instantiate();root.add_child(room)
 var wall=room.get_node("OriginalRidgemere");art_proxy(wall,wall.get_node("Near/PiercedRenderedShell"),1024)
 var metrics={};var lookup={"004":"cornice","005":"shaft","006":"apron"}
 for id in expected:
  var g=expected[id]["geometry"];var spec=g["recipe"];var index=id.right(3);var nodes=[]
  for n in range(spec.installations.size()):
   var o=room.get_node("Trim"+index+"_"+str(n));nodes.append(o)
   ck(id+" actual placement "+str(n),o.position.is_equal_approx(Vector3(spec.installations[n][0],spec.installations[n][1],g.placement_seat_z)))
   var body=o.get_node("NominalStatic") as StaticBody3D;var col=body.get_node("Body")as CollisionShape3D
   var size=Vector3(spec.collider[0],spec.collider[1],spec.collider[2])
   ck(id+" static nominal collider actual "+str(n),body.collision_layer==1 and body.collision_mask==0 and col.shape is BoxShape3D and col.shape.size.is_equal_approx(size) and col.position.is_equal_approx(size*.5))
   for tier in ["Near","Far"]:art_proxy(o,o.get_node(tier),2048 if tier=="Near"else 4096)
  var o=nodes[0];var tier_data={}
  for tier in ["Near","Far"]:
   var m=o.get_node(tier)as MeshInstance3D;var a=m.mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var n=a[Mesh.ARRAY_NORMAL];var u=a[Mesh.ARRAY_TEX_UV];var iv=a[Mesh.ARRAY_INDEX];var t=a[Mesh.ARRAY_TANGENT];var count=int(iv.size()/3)
   var ok=v.size()==n.size() and v.size()==u.size() and t.size()==v.size()*4 and count==int(g.roles[tier].triangles)
   var mina=INF;var min_uv=INF;var maxdot=0.0
   for k in v.size():
    var tang=Vector3(t[k*4],t[k*4+1],t[k*4+2]);ok=ok and v[k].is_finite()and n[k].is_finite()and u[k].is_finite()and tang.is_finite()
    maxdot=maxf(maxdot,absf(n[k].dot(tang)))
   for i in range(0,iv.size(),3):
    var a0=iv[i];var b0=iv[i+1];var c0=iv[i+2]
    mina=minf(mina,(v[b0]-v[a0]).cross(v[c0]-v[a0]).length()*.5)
    min_uv=minf(min_uv,absf((u[b0]-u[a0]).cross(u[c0]-u[a0]))*.5)
   ck(id+" actual native full finite indexed "+tier,ok and mina>1e-12 and min_uv>1e-12 and maxdot<.003,{"triangles":count,"actual_vertices":v.size(),"min_triangle_area":mina,"min_uv_triangle_area":min_uv,"max_normal_tangent_dot":maxdot})
   var b=m.mesh.get_aabb();var want=g.roles[tier].components[0].bounds_m;var lo=Vector3(want[0][0],want[0][1],want[0][2]);var hi=Vector3(want[1][0],want[1][1],want[1][2])
   ck(id+" actual source envelope "+tier,(b.position-lo).length()<.00004 and (b.end-hi).length()<.00004,{"min":vec_array(b.position),"max":vec_array(b.end)})
   var mat=m.material_override as StandardMaterial3D
   ck(id+" exact registered existing material and all four roles "+tier,mat.resource_path=="res://MAT_URB_Concrete_Cast_001.tres" and mat.albedo_texture.resource_path.ends_with("TEX_URB_Concrete_Cast_001_BaseColor.png")and mat.normal_texture.resource_path.ends_with("TEX_URB_Concrete_Cast_001_NormalGL.png")and mat.roughness_texture.resource_path.ends_with("TEX_URB_Concrete_Cast_001_Roughness.png")and mat.ao_texture.resource_path.ends_with("TEX_URB_Concrete_Cast_001_AO.png"))
   ck(id+" actual LOD switch "+tier,m.visibility_range_end==12.0 if tier=="Near"else m.visibility_range_begin==12.0)
   tier_data[tier]={"candidate_triangle_count":count,"actual_vertices":v.size(),"minimum_physical_triangle_area":mina,"minimum_uv_area":min_uv,"max_normal_tangent_dot":maxdot}
  metrics[id]={"actual_tiers":tier_data}
 await physics_frame;await physics_frame
 for id in expected:
  var idx=id.right(3);var desc=lookup[idx];var q=samples[desc]["samples"];var rdata={}
  for tier in ["Near","Far"]:
   var layer=2048 if tier=="Near"else 4096
   var lo=INF;var hi=-INF;var rays=0
   for i in q.size():
    var st=q[i];var wallhit=ray(st[0],st[1],.8,-.2,1024);var hit=ray(st[0],st[1],-.1,.8,layer)
    var ok=not wallhit.is_empty() and not hit.is_empty()
    var overlap=-1.0
    if ok:
     overlap=(wallhit.position.z-hit.position.z)*1000.
     lo=minf(lo,overlap);hi=maxf(hi,overlap);rays+=1
    # Strict frozen physical seat: .2–1.6mm actual concealed rear overlap, actual original native front agrees with original probe.
    ck(id+" actual "+tier+" original shell and rear seat sample "+str(i),ok and overlap>=.2 and overlap<=1.6 and absf(wallhit.position.z-st[2])<.00005,overlap)
   rdata[tier]={"locations":rays,"minimum_concealed_wall_overlap_mm":lo,"maximum_concealed_wall_overlap_mm":hi}
   var left=[];var right=[]
   if idx=="004":
    for xy in [Vector2(1.999,2.85),Vector2(2.001,2.85),Vector2(2.,2.85)]:
     var h=ray(xy.x,xy.y,.8,.22,layer);left.append(h.position.z if not h.is_empty()else -1.)
    ck(id+" actual same-tier butt assembly no visible gap "+tier,left[0]>.25 and left[1]>.25 and left[2]>.25 and absf(left[0]-left[1])<.0005,left)
    var a=ray(.8,2.798,.8,.22,layer);var b=ray(.8,2.820,.8,.22,layer)
    ck(id+" actual weather profile raised/recessed shoulder "+tier,not a.is_empty() and not b.is_empty() and b.position.z-a.position.z>.025)
   elif idx=="005":
    var a=ray(3.573,1.4,.8,.22,layer);var b=ray(3.595,1.4,.8,.22,layer)
    ck(id+" actual recessed flute depth "+tier,not a.is_empty() and not b.is_empty() and b.position.z-a.position.z>.008,((b.position.z-a.position.z)*1000.)if not a.is_empty()and not b.is_empty()else -1)
   else:
    var a=ray(1.44,.307,.8,.22,layer);var b=ray(1.44,.45,.8,.22,layer)
    ck(id+" actual recessed center framed relief "+tier,not a.is_empty()and not b.is_empty() and a.position.z-b.position.z>.020,((a.position.z-b.position.z)*1000.)if not a.is_empty()and not b.is_empty()else -1)
  metrics[id]["actual_receiver_seat"]=rdata
 # Deliberate wrong paired fascia displacement, art proxy moves with parent. Restore exactly.
 var second=room.get_node("Trim004_1");var oldpos=second.position;second.position.x+=.012
 await physics_frame;await physics_frame
 for layer in [2048,4096]:
  var h=ray(2.006,2.85,.8,.22,layer)
  ck("004 deliberately wrong 12mm joint gap rejected layer "+str(layer),h.is_empty())
 second.position=oldpos;await physics_frame;await physics_frame
 for layer in [2048,4096]:
  var h=ray(2.006,2.85,.8,.22,layer)
  ck("004 restored butt joint layer "+str(layer),not h.is_empty())
 # Deliberate backwards receiver offset changes only fixture placement, not source. No ray on old original windows should hit trim.
 for p in [Vector2(1.38,1.31),Vector2(1.38,2.13),Vector2(2.53,1.31),Vector2(2.53,2.13)]:
  for layer in [2048,4096]:
   ck("original window clear no new visual obstruction "+str(p)+" "+str(layer),ray(p.x,p.y,.8,-.1,layer).is_empty())
 var report={"scope":"Actual original wall, three first-pass distinct cast trim native prefabs, separate actual art proxy receiver/physical profile/joints, nominal collision. No final visual/optimization/AAA or live player claim.","checks":checks,"failed":fail,"metrics":metrics}
 var f=FileAccess.open(args[1],FileAccess.WRITE);f.store_string(JSON.stringify(report,"  ")+"\n");f.close();print("CAST_TRIM_DRAFT ",checks.size()-fail.size(),"/",checks.size()," ",fail)
 quit(0 if fail.is_empty()else 6)
