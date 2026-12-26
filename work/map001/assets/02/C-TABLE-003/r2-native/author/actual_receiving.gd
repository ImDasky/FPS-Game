extends SceneTree
const RPATH="res://Map001/Props/C-SHELVING-001/PF_Stockroom_Aisle_2Bay.tscn"
const TPATH="res://Map001/Props/C-TABLE-003/PF_SellaConsole.tscn"
const MPATH="res://Map001/Props/C-PLATE_CUP_BOTTLE-001/C-PLATE_CUP_BOTTLE-001.tscn"
var room;var table;var cup;var checks=[];var failures=[]
func _initialize():call_deferred("run")
func req(b,s):
 checks.append([s,b]);if not b:failures.append(s)
func rays(p1,p2,mask,omit:Array[RID]=[]):
 var q=PhysicsRayQueryParameters3D.create(p1,p2,mask,omit);q.hit_back_faces=true
 return room.get_world_3d().direct_space_state.intersect_ray(q)
func make_body(m,layer):
 var b=StaticBody3D.new();b.collision_layer=layer;b.collision_mask=0;b.name="MeshWitness"+str(layer)
 var src=m.mesh.create_trimesh_shape();src.backface_collision=true
 var s=CollisionShape3D.new();s.shape=src;b.add_child(s);m.add_child(b);return b
func native_vertical_mm(m,x,z,highest):
 # Do not treat an absent small Jolt witness as support. Sample real rendered
 # ArrayMesh sub-millimetre triangles in local millimetres to avoid epsilon loss.
 var a=m.mesh.surface_get_arrays(0);var vs=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX]
 var result=-1e20 if highest else 1e20
 var d=Vector2(x,z)*1000
 for j in range(0,ix.size(),3):
  var p=vs[ix[j]]*1000;var q=vs[ix[j+1]]*1000;var r=vs[ix[j+2]]*1000
  if highest and maxf(p.y,maxf(q.y,r.y))<770:continue
  if not highest and minf(p.y,minf(q.y,r.y))>3.1:continue
  var v0=Vector2(q.x-p.x,q.z-p.z);var v1=Vector2(r.x-p.x,r.z-p.z)
  var den=v0.cross(v1);if absf(den)<1e-8:continue
  var hit=d-Vector2(p.x,p.z);var u=hit.cross(v1)/den;var v=v0.cross(hit)/den
  if u>=-1e-6 and v>=-1e-6 and u+v<=1.000001:
   var hit_y=p.y+u*(q.y-p.y)+v*(r.y-p.y);result=maxf(result,hit_y) if highest else minf(result,hit_y)
 return result
func pair(tier_mask):
 var gaps=[];var miss=0;var feet=0;var top_hits=0;var jolt_hits=0;var jolt_max_error=0.0
 var tier="Near" if tier_mask==8 else "Far"
 for j in range(27):
  # Positions are deliberately off tessellation spokes and on the actual 27.2mm foot.
  var phi=TAU*(j+.193)/27;var local=Vector3(.0272*cos(phi),0,.0272*sin(phi));var p=cup.to_global(local)
  var solemm=native_vertical_mm(cup.get_node(tier),local.x,local.z,false)
  var tl=table.to_local(p);var topmm=native_vertical_mm(table.get_node(tier+"wood"),tl.x,tl.z,true)
  var top=rays(Vector3(p.x,table.global_position.y+.812,p.z),Vector3(p.x,table.global_position.y+.785,p.z),tier_mask)
  if solemm<1e10:feet+=1
  if topmm> -1e10:top_hits+=1
  if not top.is_empty():
   jolt_hits+=1
   if topmm> -1e10:jolt_max_error=maxf(jolt_max_error,absf(top.position.y*1000-topmm-table.global_position.y*1000))
  if solemm>=1e10 or topmm<= -1e10:miss+=1;continue
  gaps.append((cup.global_position.y-table.global_position.y)*1000+solemm-topmm)
 return {"n":gaps.size(),"miss":miss,"actual_sole_hits":feet,"actual_tabletop_hits":top_hits,"jolt_tabletop_hits":jolt_hits,"jolt_maximum_positive_hit_disagreement_mm":jolt_max_error,"minimum_mm":gaps.min() if gaps.size() else null,"maximum_mm":gaps.max() if gaps.size() else null}
func grade(mask):
 var d=[]
 for j in range(21):
  var p=table.global_position+Vector3(-.442+.0441*j,.793,0)
  var wall=rays(Vector3(p.x,p.y,-.57),Vector3(p.x,p.y,-.83),1,[table.get_node("StaticMovement").get_rid()])
  var rear=rays(Vector3(p.x,p.y,-.75),Vector3(p.x,p.y,-.59),mask)
  if wall.is_empty() or rear.is_empty() or wall.collider!=room.get_node("RearWall"):continue
  d.append((rear.position.z-wall.position.z)*1000)
 return [d.size(),d.min() if d.size() else null,d.max() if d.size() else null]
func run():
 room=load(RPATH).instantiate();root.add_child(room)
 table=load(TPATH).instantiate();room.add_child(table);table.position=Vector3(-1.920,0,-.4737)
 cup=load(MPATH).instantiate();table.add_child(cup);cup.position=Vector3(.204,.7995,.085)
 var bodies=[]
 for tier in ["Near","Far"]:
  var layer=8 if tier=="Near" else 32
  bodies.append(make_body(table.get_node(tier+"wood"),layer))
 await physics_frame;await physics_frame
 var detail={}
 for tier in ["Near","Far"]:
  var layer=8 if tier=="Near" else 32
  var seated=pair(layer);var gap=grade(layer)
  req(seated.n==27 and absf(seated.minimum_mm)<.04 and absf(seated.maximum_mm)<.04 and seated.jolt_tabletop_hits>=25 and seated.jolt_maximum_positive_hit_disagreement_mm<.04,tier+" real Rook mug foot seats on real Sella field at 27 angles")
  req(gap[0]==21 and gap[1]>17 and gap[2]<20,tier+" 21 real rear band stations clear actual A10 room wall")
  detail[tier]={"seated":seated,"rear_wall_clearance_mm":gap}
 cup.position.y+=.006;await physics_frame;await physics_frame
 for tier in ["Near","Far"]:
  var layer=8 if tier=="Near" else 32
  var lifting=pair(layer);req(lifting.n==27 and lifting.minimum_mm>5.94 and lifting.maximum_mm<6.06,tier+" 27 actual lifted foot stations reject .00m seat")
  detail[tier]["lift_6mm"]=lifting
 cup.position.y-=.006;cup.position.x=.546;await physics_frame;await physics_frame
 for tier in ["Near","Far"]:
  var layer=8 if tier=="Near" else 32
  var edge=pair(layer);req(edge.miss==27 and edge.actual_sole_hits==27 and edge.actual_tabletop_hits==0,tier+" off-table witness gets zero support from the actual top");detail[tier]["off_edge"]=edge
 cup.position.x=.204; table.position.z-=.040;await physics_frame;await physics_frame
 for tier in ["Near","Far"]:
  var layer=8 if tier=="Near" else 32;var collision=grade(layer)
  req(collision[0]==21 and collision[1]<-20 and collision[2]<-20,tier+" known 40mm rear shift intersects actual existing wall")
  detail[tier]["known_bad_rear"]=collision
 var r={"asset":"C-TABLE-003 Sella R2","dependencies":"Exact two-bay A10 C-SHELVING-001 stockroom and actual C-PLATE_CUP_BOTTLE-001 R3 Rook mug. Real imported mug and wood native ArrayMesh geometry in mm; separate table-triangle Jolt measurements and actual preexisting room rear wall. Tiny removed Jolt-only prospect retained as diagnostic, not used to infer contact. None added to production prefab.","checks":checks,"failures":failures,"passed":failures.is_empty(),"geometric_contacts":detail,"game_installed":false,"gpu":false}
 var args=OS.get_cmdline_user_args();if args.size():
  var f=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify(r,"  ")+"\n");f.close()
 print("SELLA_RECEIVERS ",JSON.stringify(r));room.free();quit(0 if failures.is_empty() else 4)
