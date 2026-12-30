extends SceneTree
func hits(v:PackedVector3Array,x:float,y:float)->Array:
 var out:Array=[]
 for i in range(0,v.size(),3):
  var a=v[i];var b=v[i+1];var c=v[i+2]
  if x<minf(a.x,minf(b.x,c.x))-1e-7 or x>maxf(a.x,maxf(b.x,c.x))+1e-7 or y<minf(a.y,minf(b.y,c.y))-1e-7 or y>maxf(a.y,maxf(b.y,c.y))+1e-7:continue
  var ab=Vector2(b.x-a.x,b.y-a.y);var ac=Vector2(c.x-a.x,c.y-a.y);var aq=Vector2(x-a.x,y-a.y);var den=ab.cross(ac)
  if absf(den)<1e-13:continue
  var u=aq.cross(ac)/den;var w=ab.cross(aq)/den
  if u>=-1e-6 and w>=-1e-6 and u+w<=1.000001:out.append(a.z+u*(b.z-a.z)+w*(c.z-a.z))
 out.sort();return out
func _initialize()->void:call_deferred("run")
func run()->void:
 var p=load("res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn");var wall:Node3D=p.instantiate();root.add_child(wall);var m:StaticBody3D=wall.get_node("Masonry");m.collision_layer=4
 await physics_frame;await physics_frame
 var space=wall.get_world_3d().direct_space_state;var rows=[];var bad=[]
 for tier in ["Near","Far"]:
  var n:MeshInstance3D=wall.get_node(tier+"/PiercedRenderedShell");var v=n.mesh.get_faces();var rec=[]
  for x in [.508,.55,.592]:
   for y in [2.22,2.26,2.31,2.36,2.41,2.43]:
    var h=hits(v,x,y);var r=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,y,.5),Vector3(x,y,-.1),4));var ok=not h.is_empty()and absf(h[-1]-.25)<=.001 and not r.is_empty()and r.collider==m and absf(r.position.z-.25)<.0002
    if not ok:bad.append([tier,x,y,h,r.get("position")])
    rec.append({"actual_native_source_wall_front_z_m":h[-1]if not h.is_empty()else null,"x_y_m":[x,y],"actual_native_original_wall_static_hit":str(r.get("position")),"pass":ok})
  rows.append({"tier":tier,"actual_original_full_scene_path":wall.scene_file_path,"actual_original_mesh_triangles":v.size()/3,"actual_original_material":n.material_override.resource_path,"actual_preflight_samples":rec})
 var f=FileAccess.open(OS.get_environment("SIGN_WALL_PREFLIGHT"),FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Full actual original Ridgemere native wall with actual material-bearing Near/Far visual shell direct indexed probes and original masonry static proxy. Decorative sign mount, predeclared +-1mm actual uneven plaster surface fit vs nominal plane; no installation/load engineering.","actual_samples":rows,"actual_failures":bad,"passed":bad.is_empty()},"  "));f.close();print(JSON.stringify({"actual_samples":36,"failed":bad}));quit(0 if bad.is_empty()else 1)
