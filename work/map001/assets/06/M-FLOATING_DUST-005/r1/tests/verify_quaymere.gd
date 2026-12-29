extends SceneTree
var checks=0
func require(c:bool,msg:String):
 if not c:push_error(msg);quit(2);assert(c,msg)
 checks+=1
func shot(space,x,z):
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,1,z),Vector3(x,-.4,z))
 var a=space.intersect_ray(q)
 return null if a.is_empty() else [a.position.y,str(a.collider.name)]
func _initialize():go.call_deferred()
func go():
 var reg=JSON.parse_string(FileAccess.get_file_as_string("res://registration.json"))
 var scene=load(reg.source_original_scene).instantiate()
 root.add_child(scene);await physics_frame;await physics_frame
 var space=root.world_3d.direct_space_state
 var baseline=[]
 for ix in range(51):
  for iz in range(51):
   baseline.append(shot(space,3.5+ix*.05,-6.7+iz*.05))
 var p=load("res://quaymere/PF_URB_QuaymereCrossingDrift_005.tscn").instantiate()
 scene.add_child(p);p.position=Vector3(5,0,-5.55)
 var mesh=p.get_node("DensityEnvelope")
 require(not mesh.visible,"Defaults off")
 require(mesh.mesh is BoxMesh and mesh.cast_shadow==0 and mesh.gi_mode==0,"Visual-only box witness")
 require(p.find_children("*","CollisionObject3D",true,false).size()==0,"No colliders")
 require(p.find_children("*","Light3D",true,false).size()==0,"No lights")
 require(p.find_children("*","AudioStreamPlayer3D",true,false).size()==0,"No audio")
 require(mesh.mesh.size.is_equal_approx(Vector3(1.6,.32,1.16)),"Actual native proxy")
 p.play();await physics_frame;require(mesh.visible,"Opt in")
 var mat=mesh.material_override
 require(is_equal_approx(float(mat.get_shader_parameter("opacity_cap")),.13),"Opacity")
 require(is_equal_approx(float(mat.get_shader_parameter("density")),1.4),"Density")
 require(is_equal_approx(float(mat.get_shader_parameter("period")),8.),"Cycle")
 p.fixed_cycle_phase=.375
 require(is_equal_approx(float(mat.get_shader_parameter("manual_phase")),.375),"Manual phase")
 p.reduce_motion=true;require(not mesh.visible,"Reduced motion off")
 p.reduce_motion=false;require(mesh.visible,"Restore")
 p.visual_density=0;require(not mesh.visible,"Density zero")
 p.visual_density=1.4;require(mesh.visible,"Restore density")
 p.opacity_cap=0;require(not mesh.visible,"Opacity zero")
 p.opacity_cap=.13;p.fade_distances_m=Vector2(5,13)
 require(is_equal_approx(mesh.visibility_range_end,14),"Range bound")
 var n=0;var clear=0;var original_min=1.;var original_max=0.
 for ix in range(51):
  for iz in range(51):
   var x=3.5+ix*.05;var z=-6.7+iz*.05
   var old=baseline[n];var fresh=shot(space,x,z)
   require(old==fresh,"Original physical surface exactly unchanged")
   n+=1
   if fresh==null:continue
   original_min=min(original_min,fresh[0]);original_max=max(original_max,fresh[0])
   for f in reg.fields:
    var rect=f.swept_ground_rect
    if x>=rect[0][0] and x<=rect[1][0] and z>=rect[0][1] and z<=rect[1][1]:
     require(f.center[1]-f.radii[1]-.004>=fresh[0]+.0095,"Full excursion physically clear")
     clear+=1
 var minv=mesh.position-mesh.mesh.size*.5
 var maxv=mesh.position+mesh.mesh.size*.5
 for f in reg.fields:
  for nphase in range(121):
   var wave=TAU*(nphase/120.+float(f.seed))
   var c=Vector3(f.center[0]+.07*sin(wave),f.center[1]+.004*sin(2.*wave),f.center[2]+.04*cos(wave))
   var d=Vector3(f.radii[0],f.radii[1],f.radii[2]+.18*f.radii[0])
   require((c-d).x>=minv.x and (c-d).y>=minv.y and (c-d).z>=minv.z and (c+d).x<=maxv.x and (c+d).y<=maxv.y and (c+d).z<=maxv.z,"Bound full support")
 var p2=load("res://quaymere/PF_URB_QuaymereCrossingDrift_005.tscn").instantiate()
 scene.add_child(p2);require(p2.get_node("DensityEnvelope").material_override!=mat,"Instance material isolation")
 p.lifetime_s=.025;p.restart_deadline();await create_timer(.10).timeout;require(not mesh.visible,"Timer expires")
 var r={"scope":"Actual native Godot data and physical receiver tests via Dummy renderer; not GPU optics, FPS, full art grade or cobble context.","asset":"M-FLOATING_DUST-005","engine":Engine.get_version_info().string,"checks":checks,"original_rays_unchanged":n,"individual_swept_terrain_clearance_samples":clear,"original_hit_count":2600,"original_ground_height_extrema":[original_min,original_max],"envelope_support_phase_checks":8*121,"effect_gameplay_components":0}
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(r,"  ")+"\n");f.close()
 print("QUAYMERE_NATIVE ",JSON.stringify(r));quit(0)
