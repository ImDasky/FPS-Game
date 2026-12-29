extends SceneTree
var checks=0
func require(c:bool,msg:String):
 if not c:push_error(msg);quit(2);assert(c,msg)
 checks+=1
func ar(v:Vector3):return [v.x,v.y,v.z]
func ray(space,start,end):
 var a=space.intersect_ray(PhysicsRayQueryParameters3D.create(start,end))
 return null if a.is_empty() else [ar(a.position),str(a.collider.name)]
func contacts(space,p,sz):
 var b=BoxShape3D.new();b.size=sz
 var q=PhysicsShapeQueryParameters3D.new();q.shape=b;q.transform=Transform3D(Basis.IDENTITY,p);q.margin=.0003
 return space.intersect_shape(q,32).size()
func write_json(path,value):
 var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(value,"  ")+"\n");f.close()
func _initialize():go.call_deferred()
func go():
 var args=OS.get_cmdline_user_args()
 var scene=load("res://skyline/skyline.tscn").instantiate();root.add_child(scene);await physics_frame;await physics_frame
 var original=scene.get_node("NearAnnex_F_1_1")
 var glass=original.get_node("Far/FourRealPaneLights")
 require(glass.mesh!=null,"Actual Far original sash geometry")
 require(is_equal_approx(glass.visibility_range_begin,12.),"Original Far source unchanged")
 var space=root.world_3d.direct_space_state
 var baselines=[];var rays=[]
 for ix in range(27):
  for iy in range(55):
   var x=-2.925+ix*.025;var y=3.99+iy*.025
   rays.append([Vector3(x,y,-40.5),Vector3(x,y,-43.0)])
 for q in rays:baselines.append(ray(space,q[0],q[1]))
 var p=load("res://bramwell/PF_URB_BramwellPairedWindowFlicker_002.tscn").instantiate()
 scene.add_child(p);p.position=Vector3(-2.6,4.691125,-42.08);await physics_frame
 require(p.find_children("*","CollisionObject3D",true,false).size()==0,"No collision")
 require(p.find_children("*","Light3D",true,false).size()==0,"No actual lighting")
 require(p.find_children("*","AudioStreamPlayer3D",true,false).size()==0,"No audio")
 require(p.find_children("*","MeshInstance3D",true,false).size()==2,"Exactly two native visual cards")
 var data=[]
 for i in range(2):
  var card:MeshInstance3D=p.get_node(["LowerVeil","UpperVeil"][i])
  require(card.mesh is QuadMesh,"Real native QuadMesh")
  require(not card.visible,"Default off")
  require(card.cast_shadow==0 and card.gi_mode==0,"No shadow/GI")
  require(is_equal_approx(card.visibility_range_begin,15.) and is_equal_approx(card.visibility_range_end,75.),"Only distant")
  var sz=Vector2(.482,[.552,.512][i]);require(card.mesh.size.is_equal_approx(sz),"Exact native registered dimensions")
  var a=card.mesh.get_mesh_arrays();var v=a[Mesh.ARRAY_VERTEX] as PackedVector3Array;var uv=a[Mesh.ARRAY_TEX_UV] as PackedVector2Array;var idx=a[Mesh.ARRAY_INDEX] as PackedInt32Array
  require(v.size()==4 and uv.size()==4 and idx.size()==6,"Four vertices, six indices, actual two triangles")
  var pts=[];var uvs=[]
  for k in range(v.size()):
   pts.append(ar(card.global_transform*v[k]));uvs.append([uv[k].x,uv[k].y])
  require(contacts(space,card.global_position,Vector3(sz.x,sz.y,.008))==0,"Full physical card box clear")
  var opposite=card.global_position;opposite.z=[-41.8531,-41.8901][i]
  require(contacts(space,opposite,Vector3(sz.x,sz.y,.008))>0,"Deliberate shift into actual original glass collision")
  require(is_equal_approx(float(card.material_override.get_shader_parameter("role")),float(i)),"Distinct source art role")
  data.append({"node":str(card.name),"actual_global_vertices":pts,"actual_uv0":uvs,"actual_indices":Array(idx),"actual_size_m":[sz.x,sz.y],"actual_global_center":ar(card.global_position),"original_glass_negative_z":opposite.z})
 p.play();await physics_frame
 var a1:MeshInstance3D=p.get_node("LowerVeil");var a2:MeshInstance3D=p.get_node("UpperVeil");var m1=a1.material_override;var m2=a2.material_override
 require(a1.visible and a2.visible,"Opt-in both")
 require(m1!=m2,"Role materials isolated")
 require(is_equal_approx(float(m1.get_shader_parameter("effect_strength")),1.),"Strength")
 require(is_equal_approx(float(m1.get_shader_parameter("opacity_cap")),.6),"Opacity")
 require(is_equal_approx(float(m2.get_shader_parameter("period")),7.),"Period")
 p.fixed_cycle_phase=.375;require(is_equal_approx(float(m1.get_shader_parameter("manual_phase")),.375)and is_equal_approx(float(m2.get_shader_parameter("manual_phase")),.375),"Fixed phase in both")
 p.reduce_motion=true;require(not a1.visible and not a2.visible,"Reduced motion")
 p.reduce_motion=false;require(a1.visible and a2.visible,"Restore")
 p.visual_strength=0.;require(not a1.visible and not a2.visible,"Zero strength off")
 p.visual_strength=1.;require(a1.visible and a2.visible,"Restore strength")
 p.opacity_cap=0.;require(not a1.visible and not a2.visible,"Zero opacity off")
 p.opacity_cap=.6;require(a1.visible and a2.visible,"Restore opacity")
 for i in range(rays.size()):require(ray(space,rays[i][0],rays[i][1])==baselines[i],"Original window physical ray exactly unchanged")
 var other=load("res://bramwell/PF_URB_BramwellPairedWindowFlicker_002.tscn").instantiate();scene.add_child(other)
 require(other.get_node("LowerVeil").material_override!=m1,"Per-instance isolation")
 p.lifetime_s=.025;p.restart_deadline();await create_timer(.10).timeout;require(not a1.visible and not a2.visible,"Deadline")
 write_json(args[1],{"asset":"M-FIRE-002","source_native_quad_meshes":data,"scope":"Actual native real planar source meshes, original fixture physical fit and negative controls; no game-rendered pixel or GPU claim."})
 var r={"asset":"M-FIRE-002","engine":Engine.get_version_info().string,"checks":checks,"actual_original_unchanged_queries":rays.size(),"actual_original_hit_count":baselines.filter(func(x):return x!=null).size(),"actual_registered_native_card_count":2,"actual_triangles":4,"actual_card_physical_clear":2,"actual_shifted_original_glass_rejected":2,"scope":"Exact existing Woldmere diagnostic receiver, not recovered J skyline or playable map. Dummy headless native data/physics only. No actual light, fire or effects on gameplay; native GPU transparency sorting/performance unknown."}
 write_json(args[0],r);print("BRAMWELL_NATIVE ",JSON.stringify(r));quit(0)
