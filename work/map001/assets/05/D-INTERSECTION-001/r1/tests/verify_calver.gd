extends SceneTree
var failures:Array[String]=[]
var checks=0
func need(b:bool,name:String)->void:
 checks+=1
 if not b:failures.append(name)
func _initialize():call_deferred("go")
func height(x:float,t:float)->float:
 var start=Vector3(x,.35,-t);var hit=root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(start,start+Vector3(0,-.8,0),1));return -100. if hit.is_empty()else hit.position.y
func curve(north:bool,theta:float,u:float)->Vector2:
 var radius=2.5-u
 return Vector2(10.5-radius*sin(theta),14.5-radius*cos(theta)) if north else Vector2(10.5-radius*cos(theta),1.5+radius*sin(theta))
func player_path(b:CharacterBody3D,pts:Array,level:float)->Dictionary:
 var start:Vector2=pts[0];b.position=Vector3(start.x,level+.851,-start.y);await physics_frame
 var hits=0;var walls=0;var frames=0;var max_grade_error=0.
 for j in range(1,pts.size()):
  var aim:Vector2=pts[j]
  while frames<1200:
   var here=Vector2(b.position.x,-b.position.z);var step=aim-here
   if step.length()<.014:break
   var sp=step.normalized()*minf(2.50,step.length()*60)
   await physics_frame;b.velocity=Vector3(sp.x,-2.,-sp.y);b.move_and_slide();frames+=1
   if b.is_on_floor():hits+=1
   if b.is_on_wall():walls+=1;break
   max_grade_error=maxf(max_grade_error,absf(b.position.y-.85-level))
 var dist=Vector2(b.position.x,-b.position.z).distance_to(pts[-1]);return {"ticks":frames,"grounded":hits,"walls":walls,"finish_distance":dist,"max_height_error":max_grade_error}
func upper_project(role:MeshInstance3D,x:float,t:float)->Vector2:
 var arr=role.mesh.surface_get_arrays(0);var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX];var n=0;var h=-50.
 for j in range(0,ix.size(),3):
  var a=v[ix[j]];var b=v[ix[j+1]];var c=v[ix[j+2]]
  if x<minf(a.x,minf(b.x,c.x))-.00001 or x>maxf(a.x,maxf(b.x,c.x))+.00001 or -t<minf(a.z,minf(b.z,c.z))-.00001 or -t>maxf(a.z,maxf(b.z,c.z))+.00001:continue
  var aq=Vector2(a.x,-a.z);var ab=Vector2(b.x-a.x,-b.z+a.z);var ac=Vector2(c.x-a.x,-c.z+a.z);var p=Vector2(x,t)-aq;var det=ab.cross(ac)
  if absf(det)<1e-10:continue
  var u=p.cross(ac)/det;var z=ab.cross(p)/det
  if u>=-.0001 and z>=-.0001 and u+z<=1.0001:n+=1;h=maxf(h,a.y+u*(b.y-a.y)+z*(c.y-a.y))
 return Vector2(n,h)
func go():
 var p=load("res://calver/PF_Map001_Calver_Three_Port_Proof.tscn")
 if not p:push_error("no actual Calver packed scene");quit(2);return
 var proof=p.instantiate();root.add_child(proof);await physics_frame;await physics_frame;var j=proof.get_node("Junction");var core=j.get_node("Core");var short=j.get_node("ShortSouth")
 need(j.get_node("SouthPort").global_position.is_equal_approx(Vector3(4,0,0))and j.get_node("NorthPort").global_position.is_equal_approx(Vector3(4,0,-16))and j.get_node("EastPort").global_position.is_equal_approx(Vector3(16,0,-8)),"three exact native 4m-grid terminal pivots")
 var measured={};var physical_surface_stations=0
 for tier in ["Near","Far"]:
  var cored={}
  for x in [core,short]:
   var count=0;var roles=x.mesh_nodes(x.get_node(tier))
   for m in roles:
    var ar=m.mesh.surface_get_arrays(0);count+=int(ar[Mesh.ARRAY_INDEX].size()/3);var n=ar[Mesh.ARRAY_VERTEX].size();need(ar[Mesh.ARRAY_NORMAL].size()==n and ar[Mesh.ARRAY_TANGENT].size()==4*n and ar[Mesh.ARRAY_TEX_UV].size()==n and ar[Mesh.ARRAY_TEX_UV2].size()==n,tier+" source tangent/UV completeness "+String(m.name))
    need(m.get_surface_override_material(0)!=null and m.get_surface_override_material(0).normal_enabled,tier+" complete actual shared PBR "+String(m.name));need((m.visibility_range_end==20. if tier=="Near" else m.visibility_range_begin==20.)and m.custom_aabb.size.length()>.1,tier+" paired source LOD bounds "+String(m.name))
    if x==core:cored[String(m.name)]=m
   need(count==((63072 if tier=="Near"else 15828)if x==core else(5600 if tier=="Near"else 1740)),tier+" actual native mesh tri count for "+String(x.name));measured[tier+String(x.name)]=count
  var shm=short.mesh_nodes(short.get_node(tier))[0].mesh;need(j.get_node("ShortNorth").mesh_nodes(j.get_node("ShortNorth/"+tier))[0].mesh==shm,tier+" repeated shorter adapters share the actual mesh resource")
  for north in [false,true]:
   var label="North"if north else"South"
   for angle in [.15,.32,.59,.82,1.07,1.33]:
    var inner=curve(north,angle,-.10);var c=curve(north,angle,.10);var walk=curve(north,angle,1.0);var outside=curve(north,angle,2.18)
    var onroad=upper_project(cored["Carriageway"],inner.x,inner.y);var nowrap=upper_project(cored["Carriageway"],c.x,c.y);var cp=upper_project(cored[label+"CurbBody"],c.x,c.y);var wp=upper_project(cored[label+"WalkBody"],walk.x,walk.y);var op=upper_project(cored[label+"WalkBody"],outside.x,outside.y)
    if onroad.x>0 and absf(onroad.y)<.006 and nowrap.x==0 and cp.x>0 and absf(cp.y-.1)<.004 and wp.x>0 and absf(wp.y-.1)<.004 and op.x==0:physical_surface_stations+=1
 need(physical_surface_stations==24,"24 angular native render-mesh stations distinguish curved surfaces from flat/overlapping substitutes")
 var seam_hits=0
 for side in ["South","North","East"]:
  for station in [-1.7,-.14,.05,.50,1.25,2.50,4.00,6.,7.94,8.14,9.71]:
   var expected=.1 if station<0 or station>8 else 0.
   for eps in [-.021,-.001,.001,.021]:
    var x=station;var t=eps if side=="South"else 16+eps
    if side=="East":x=16+eps;t=12-station
    if absf(height(x,t)-expected)<.0015:seam_hits+=1
 need(seam_hits==132,"132 real seam and sidewalk rays across three independent street branches")
 var curved_grades=0;var no_step=0
 for north in [false,true]:
  for it in range(1,16):
   var theta=it*PI/32.
   for u in [-.10,.125,.51,1.05,1.85,2.055]:
    var x=curve(north,theta,u);var got=height(x.x,x.y)
    if u>2:
     if got < -20:no_step+=1
    elif absf(got-(0. if u<0 else .1))<.0015:curved_grades+=1
 need(curved_grades==150 and no_step==30,"two truly curved collision returns and 30 behind-walk no-floor controls")
 var west_out=0
 for t in [3.,5.,7.,8.,9.,11.,13.]:
  if height(-2.06,t)<-20 and absf(height(-1.92,t)-.1)<.0015:west_out+=1
 need(west_out==7,"deliberately absent fourth street stays absent behind the genuine west sidewalk")
 var body=CharacterBody3D.new();body.collision_layer=0;body.collision_mask=1;var cs=CollisionShape3D.new();var sh=CapsuleShape3D.new();sh.height=1.7;sh.radius=.3;cs.shape=sh;body.add_child(cs);root.add_child(body)
 var paths=[[Vector2(4,-2.5),Vector2(4,18.1)],[Vector2(4,2.1),Vector2(5.8,7.8),Vector2(18.2,7.8)],[Vector2(17.8,8.2),Vector2(4.1,8.2),Vector2(4.1,17.3)]]
 for north in [false,true]:
  var tr=[]
  if north:tr.append(Vector2(11.05,12.95))
  else:tr.append(Vector2(8.95,.94))
  for it in range(17):tr.append(curve(north,it*PI/32.,.95))
  if north:tr.append(Vector2(8.95,15.08))
  else:tr.append(Vector2(11.08,3.05))
  paths.append(tr)
 var walks=[]
 for i in range(paths.size()):
  var result=await player_path(body,paths[i],.1 if i>=3 else 0.);walks.append(result);need(result.walls==0 and result.grounded>=result.ticks-2 and result.finish_distance<.02 and result.max_height_error<.005,"actual traversal route "+str(i))
 print(JSON.stringify({"asset":"D-INTERSECTION-001 Calver R1","tests":checks,"passed":checks-failures.size(),"failures":failures,"actual_role_triangles":measured,"physical_curve_ray_stations":physical_surface_stations,"three_port_samples":seam_hits,"curved_physics_samples":curved_grades,"outside_curve_controls":no_step,"no_fourth_arm_controls":west_out,"real_character_paths":walks,"scope":"genuine Godot 4.8 headless game environment fixture; not a whole networked map, target-GPU verification or traffic-engineering specification"}));quit(0 if failures.is_empty()else 1)
