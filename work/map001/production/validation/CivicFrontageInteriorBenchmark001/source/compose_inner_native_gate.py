from pathlib import Path
import hashlib,sys
q,old=map(Path,sys.argv[1:3]);driver=old/'tests/read_actual_frontage.gd';assert hashlib.sha256(driver.read_bytes()).hexdigest()=='420cb89c37336f49a6f8ee2009cf94714490f26bb5c50c6832fa073c18d95602'
s=driver.read_text()
# Retain proven exporter/material/camera helpers, exact original master array comparator
# and original route test. Replace old wall-only test with actual room receiving gates.
s=s.replace('func _initialize():run.call_deferred()', '''func hit_mask(room:Node3D,p:Vector3,q:Vector3,layer:int)->Dictionary:
 var ray=PhysicsRayQueryParameters3D.create(p,q,layer);ray.hit_back_faces=true
 return room.get_world_3d().direct_space_state.intersect_ray(ray)
func group_only(room:Node3D,nodes:Array)->Array[RID]:
 var ex:Array[RID]=[]
 for n in room.find_children("*","CollisionObject3D",true,false):
  var inc=false
  for root0 in nodes:inc=inc or root0==n or root0.is_ancestor_of(n)
  if not inc:ex.append(n.get_rid())
 return ex
func point_hit(room:Node3D,p:Vector3,ex:Array[RID])->Array[Dictionary]:
 var q=PhysicsPointQueryParameters3D.new();q.position=p;q.collision_mask=1;q.exclude=ex
 return room.get_world_3d().direct_space_state.intersect_point(q,16)
func crossing(room:Node3D,t:Node3D,x:float,outward:bool)->Dictionary:
 var body=CharacterBody3D.new();body.collision_layer=16;body.collision_mask=1;body.floor_snap_length=.12;body.safe_margin=.001;body.max_slides=5
 var sh=CollisionShape3D.new();var cap=CapsuleShape3D.new();cap.radius=.278;cap.height=1.72;sh.shape=cap;body.add_child(sh);room.add_child(body);body.global_position=t.to_global(Vector3(x,.90,-1.29 if outward else .89));await physics_frame;await physics_frame
 var n=0;var walls=0;var maxh=-INF
 var d=t.global_transform.basis*Vector3(0,0,1.24 if outward else -1.24)
 for i in range(128):
  body.velocity.y=-.7 if body.is_on_floor()else maxf(-5.,body.velocity.y-9.81/60.);body.velocity.x=d.x;body.velocity.z=d.z;body.move_and_slide()
  if i>=10 and body.is_on_floor():n+=1
  if body.is_on_wall():walls+=1
  maxh=maxf(maxh,t.to_local(body.global_position).y);await physics_frame
 var pos=t.to_local(body.global_position);var res={"local_x":x,"outward":outward,"final_local_z":pos.z,"grounded_after_settling":n,"wall_contacts":walls,"max_local_body_center_m":maxh,"pass":(pos.z>.99 if outward else pos.z<-1.24)and n>=115 and walls==0}
 body.queue_free();await physics_frame;return res
func _initialize():run.call_deferred()''')
s=s.replace('load("res://PF_Map001_CivicFrontageBenchmark001.tscn").instantiate() as Node3D;root.add_child(room)','load("res://PF_Map001_CivicFrontageInteriorBenchmark001.tscn").instantiate() as Node3D;root.add_child(room)',1)
s=s.replace('room.get_node_or_null("Context/WicklowEntry/OriginalOpenDoorFrame")','room.get_node_or_null("ExistingFrontage/Context/WicklowEntry/OriginalOpenDoorFrame")',1)
s=s.replace('load("res://walk-surface-study/PF_Map001_CivicStreetMixed001_R5WalkSurfaceStudy.tscn").instantiate()','load("res://PF_Map001_CivicFrontageBenchmark001.tscn").instantiate()',1)
# The baseline camera look_at calls must match actual current derived scene.
s=s.replace('sub.add_child(base);await process_frame','sub.add_child(base);await process_frame\n for c in base.find_children("*","Camera3D",true,false):c.look_at(c.get_meta("aim"),Vector3.UP)',1)
s=s.replace('var current=room.get_node("Street")','var current=room.get_node("ExistingFrontage")',1)
s=s.replace('elif v is Vector3:u[k]=ar3(v)','elif v is Vector3:u[k]=ar3(v)\n   elif v is Vector2:u[k]=[v.x,v.y]',1)
a=s.index(' var wallrows=[]');b=s.index(' # Actual original controller routes',a)
s=s[:a]+(q/'tests/new_native_room_gate.txt').read_text()+s[b:]
s=s.replace('"physical_wall_toe_grade_diagnostic":wallrows','"actual_original_room_receiving_portal_and_enclosure_gates":room_report',1)
s=s.replace('path.begins_with("Context/")','path.begins_with("InnerRoom/")',1)
s=s.replace('Original source closure and detached actual native geometry, collision, route and matched eye transforms. No structural foundation or real building approval; seat probes are native proxy tests only, optional props separate independent QA. Actual CPU geometry later photographed, not native GPU.','Exact original full prior frontage source arrays/collision plus actual reused transformed original inner room, doorway/floor/ceiling/side contacts and original routes. Actual CPU source arrays, no exterior foundation, roof, structural or GPU/performance approval.',1)
s=s.replace('FRONTAGE_ACTUAL','FRONTAGE_INNER_ACTUAL',1)
(q/'tests/read_actual_inner_context.gd').write_text(s)
