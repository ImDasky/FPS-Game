extends SceneTree
const NEW=preload("res://assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn")
const PREVIOUS=preload("res://assets/map001/architecture/A-DOOR_FRAME-002/PF_URB_Frame_150mm_Receiver_Test_002.tscn")
func _initialize()->void:call_deferred('run')
func intersections(mi:MeshInstance3D,yz:Vector2)->PackedFloat32Array:
 var ar=mi.mesh.get_faces();var rr:=PackedFloat32Array()
 for j in range(0,ar.size(),3):
  var a:Vector3=mi.global_transform*ar[j];var b:Vector3=mi.global_transform*ar[j+1];var c:Vector3=mi.global_transform*ar[j+2];var av:=Vector2(a.y,a.z);var ab:=Vector2(b.y,b.z)-av;var ac:=Vector2(c.y,c.z)-av;var dd:=ab.cross(ac);if absf(dd)<1.e-13:continue
  var p:=yz-av;var u:=p.cross(ac)/dd;var v:=ab.cross(p)/dd
  if minf(u,v)>=-.000003 and u+v<=1.000003:rr.append(a.x+u*(b.x-a.x)+v*(c.x-a.x))
 rr.sort();return rr
func zray(space:PhysicsDirectSpaceState3D,x:float,y:float)->Variant:
 var q=PhysicsRayQueryParameters3D.create(Vector3(x,y,.6),Vector3(x,y,-.30),1);var hit=space.intersect_ray(q)
 return hit.position.z if !hit.is_empty() else null
func overlap(space:PhysicsDirectSpaceState3D,x:float,y:float,z:float)->bool:
 var s:=SphereShape3D.new();s.radius=.018;var qr:=PhysicsShapeQueryParameters3D.new();qr.shape=s;qr.transform=Transform3D(Basis(),Vector3(x,y,z));qr.collision_mask=1;qr.margin=0.;return not space.intersect_shape(qr,1).is_empty()
func run()->void:
 var door:Node3D=PREVIOUS.instantiate();door.position.x=-2.624;root.add_child(door)
 var alc:Node3D=NEW.instantiate();root.add_child(alc);await process_frame;await physics_frame;await physics_frame
 var orig:MeshInstance3D=door.get_node('TestPartition/Right')
 var part:MeshInstance3D;var matches=0;var measure=[];var ok=true
 for y in [.06,.17,.42,.80,1.13,1.32,1.55,1.82,2.12,2.5,2.94]:
  for z in [.003,.010,.138,.147]:
   part=alc.get_node('Near/RearBoard' if z<.013 else 'Near/FrontBoard')
   var a=intersections(orig,Vector2(y,z));var b=intersections(part,Vector2(y,z))
   if a.is_empty() or b.is_empty():ok=false;continue
   var gap:float=b[0]-a[-1]
   if absf(gap)<.000005:matches+=1
   measure.append({'y':y,'z':z,'native_end_previous':a[-1],'native_start_alcove':b[0],'signed_gap_mm':1000.*gap})
 var slip=[]
 for dx in [-.008,.008]:
  alc.position.x=dx;await process_frame
  var n=0
  for rec in measure:
   part=alc.get_node('Near/RearBoard' if rec.z<.013 else 'Near/FrontBoard')
   var r=intersections(part,Vector2(rec.y,rec.z));if !r.is_empty() and absf(r[0]-rec.native_end_previous-dx)<.000006:n+=1
  slip.append({'deliberate_signed_error_mm':dx*1000.,'actual_measured_within_6um':n})
 alc.position.x=0;await physics_frame;await physics_frame
 var space=alc.get_world_3d().direct_space_state;var doors=0;var shoulders=0
 for x in [-2.42,-2.24,-2.00,-1.76,-1.58]:
  for y in [.30,.82,1.43,1.91,2.10]:
   if zray(space,x,y)==null:doors+=1
 for p in [Vector2(-2.61,1.30),Vector2(-1.39,1.30),Vector2(-2.,2.215)]:
  if zray(space,p.x,p.y)!=null:shoulders+=1
 var sphere_clear=0;var sphere_stops=0
 for x in [.60,.86,1.03,1.21,1.47]:
  for y in [1.27,1.54,1.71]:
   if not overlap(space,x,y,.082):sphere_clear+=1
   if overlap(space,x,y,.053):sphere_stops+=1
 ok=ok and matches==44 and slip[0].actual_measured_within_6um==44 and slip[1].actual_measured_within_6um==44 and doors==25 and shoulders==3 and sphere_clear==15 and sphere_stops==15
 var d={'exact_prior':'A-DOOR_FRAME-002 frozen 12-file real native runtime and original 150mm independent test partition; all verified by cold staging lock. Prior original door + receiver translated x -2.624 so its real right end meets the new module x=0. No edits to prior asset or map.','combined_sockets':measure,'matched_dimensional_witnesses':matches,'opposed_gap_and_overlap_controls':slip,'original_door_open_ray_witnesses':doors,'original_door_side_head_hits':shoulders,'probe_radius_m':.018,'alcove_pocket_probe_clear':sphere_clear,'alcove_closed_back_probe_hits':sphere_stops,'pass':ok}
 var f=FileAccess.open(OS.get_environment('WALL_OUT')+'/actual-door-receiving.json',FileAccess.WRITE);f.store_string(JSON.stringify(d,'  ')+'\n');print('ORIGINAL_DOOR_RECEIVING ',ok,' sockets=',matches,' gaps=',slip,' original aperture=',doors,' shoulders=',shoulders,' pocket=',sphere_clear,'/',sphere_stops);quit(0 if ok else 6)
