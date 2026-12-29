extends SceneTree
var checks=0
func require(c:bool,msg:String):
 if not c:push_error(msg);quit(2);assert(c,msg)
 checks+=1
func shot(space,start,end):
 var a=space.intersect_ray(PhysicsRayQueryParameters3D.create(start,end))
 return null if a.is_empty() else [a.position.x,a.position.y,a.position.z,str(a.collider.name)]
func hits(space,p,sz):
 var b=BoxShape3D.new();b.size=sz
 var q=PhysicsShapeQueryParameters3D.new();q.shape=b;q.transform=Transform3D(Basis.IDENTITY,p);q.margin=.0005
 return space.intersect_shape(q,32).size()
func _initialize():go.call_deferred()
func go():
 var reg=JSON.parse_string(FileAccess.get_file_as_string("res://registration.json"))
 var scene=load("res://PF_HolbeckEnclosedRoomFixture_003.tscn").instantiate()
 root.add_child(scene);await physics_frame;await physics_frame
 var space=root.world_3d.direct_space_state
 var original=[]
 var rays=[]
 for iy in range(23):
  for ix in range(23):
   var x=.05+ix*.05;var y=.08+iy*.053
   rays.append([Vector3(x,y,.55),Vector3(x,y,-2.35)])
 for ix in range(13):
  for iz in range(19):
   var x=.02+ix*.075;var z=-.32-iz*.09
   rays.append([Vector3(x,.95,z),Vector3(x,-1,z)])
 for q in rays:original.append(shot(space,q[0],q[1]))
 var p=load("res://fensholm/PF_URB_FensholmAmberFlicker_001.tscn").instantiate()
 scene.add_child(p);p.position=Vector3(.90,.31,-.52)
 var mesh=p.get_node("DensityEnvelope")
 require(not mesh.visible,"Default disabled")
 require(mesh.mesh is BoxMesh and mesh.mesh.size.is_equal_approx(Vector3(.37,.60,.34)) and mesh.cast_shadow==0 and mesh.gi_mode==0,"Native visual-only proxy")
 require(p.find_children("*","CollisionObject3D",true,false).is_empty(),"No colliders")
 require(p.find_children("*","Light3D",true,false).is_empty(),"No lights")
 require(p.find_children("*","AudioStreamPlayer3D",true,false).is_empty(),"No audio")
 require(hits(space,p.position,mesh.mesh.size)==0,"Whole actual support physically clear")
 require(hits(space,Vector3(.60,.31,-.10),mesh.mesh.size)>0,"Negative actually intersects physical mullion")
 require(hits(space,Vector3(0.03,.31,-.10),Vector3(.20,.54,.20))>0,"Negative actually intersects physical window jamb")
 p.play();await physics_frame;require(mesh.visible,"Opt in")
 var mat=mesh.material_override
 require(is_equal_approx(float(mat.get_shader_parameter("opacity_cap")),.68),"Opacity")
 require(is_equal_approx(float(mat.get_shader_parameter("density")),8.),"Density")
 require(is_equal_approx(float(mat.get_shader_parameter("period")),5.),"Cycle")
 p.fixed_cycle_phase=.375
 require(is_equal_approx(float(mat.get_shader_parameter("manual_phase")),.375),"Manual phase")
 p.reduce_motion=true;require(not mesh.visible,"Reduced motion")
 p.reduce_motion=false;require(mesh.visible,"Restore")
 p.visual_density=0;require(not mesh.visible,"Density zero")
 p.visual_density=8.;require(mesh.visible,"Restore density")
 p.opacity_cap=0;require(not mesh.visible,"Opacity zero")
 p.opacity_cap=.68
 require(is_equal_approx(mesh.visibility_range_end,23),"Range bound")
 for i in range(rays.size()):
  require(original[i]==shot(space,rays[i][0],rays[i][1]),"Original window and room physical queries unchanged")
 var maxext=Vector3.ZERO
 for j in range(reg.fields.size()):
  var ff=reg.fields[j];var hi=j/6.
  for i in range(161):
   var t=i/160.;var wave=TAU*(t+float(ff[6]));var c=Vector3(ff[0]+(.006+.022*hi)*sin(wave*3.),ff[1]+.013*cos(wave*2.),ff[2]+.010*sin(wave*2.))
   var rr=Vector3(ff[3]*(.9+.1*cos(wave*2.)),ff[4]*(.89+.11*sin(wave*3.)),ff[5]*(.86+.14*cos(wave)))
   var d=Vector3(rr.x+.14*abs(sin(wave))*rr.y,rr.y,rr.z+.10*abs(cos(wave))*rr.y)
   var e=c.abs()+d;maxext=maxext.max(e)
   require(e.x<.185 and e.y<.30 and e.z<.17,"All visibly styled supports inside actual proxy")
 var p2=load("res://fensholm/PF_URB_FensholmAmberFlicker_001.tscn").instantiate()
 scene.add_child(p2);require(p2.get_node("DensityEnvelope").material_override!=mat,"Independent material")
 p.lifetime_s=.025;p.restart_deadline();await create_timer(.1).timeout;require(not mesh.visible,"Deadline expires")
 var result={"asset":"M-FIRE-001","checks":checks,"engine":Engine.get_version_info().string,"actual_original_rays_unchanged":rays.size(),"actual_original_hit_count":original.filter(func(x):return x!=null).size(),"whole_support_physical_clear":true,"actual_window_jamb_and_mullion_rejection_controls":2,"support_phase_checks":161*7,"observed_support_half_extents":[maxext.x,maxext.y,maxext.z],"scope":"Native Godot actual original optional Holbeck window/room with default-off detached purely decorative stylized light shape; headless Dummy data/physics, no complete enclosed/playable room, real combustion, dynamic lighting, native GPU optics or FPS."}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result,"  ")+"\n");f.close();print("FENSHOLM_NATIVE ",JSON.stringify(result));quit(0)
