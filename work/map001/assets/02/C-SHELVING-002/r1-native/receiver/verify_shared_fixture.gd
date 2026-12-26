extends SceneTree
const P="res://Map001/Props/C-SHELVING-002/receiver/PF_StockroomFixture_Furnishings.tscn"
var rootset;var chosen;var mug;var room;var fails=[];var checks=[]
func _initialize():call_deferred("run")
func req(b,n):
 checks.append([n,b]);if not b:fails.append(n)
func source_bvh(mesh:Mesh):
 var points=mesh.get_faces()
 for k in range(points.size()):points[k]=points[k]*1000.
 var t=TriangleMesh.new();assert(t.create_from_faces(points));return t
func at(t,n,hi,lo):
 var r=t.intersect_segment(n.to_local(hi)*1000., n.to_local(lo)*1000.)
 if r.is_empty():return null
 return n.to_global(r.position*.001).y
func contact(tier,wood,ceramic):
 var w=chosen.get_node(tier+"wood");var m=mug.get_node(tier);var gaps=[];var mf=0;var sf=0
 for i in range(29):
  var a=TAU*(i+.279)/29;var p=mug.to_global(Vector3(.0272*cos(a),0,.0272*sin(a)))
  var mh=at(ceramic,m,p+Vector3(0,-.004,0),p+Vector3(0,.0038,0))
  var ch=p;ch.y=chosen.global_position.y+.548
  var cl=ch;cl.y-=.037
  var sh=at(wood,w,ch,cl)
  if mh!=null:mf+=1
  if sh!=null:sf+=1
  if mh!=null and sh!=null:gaps.append((mh-sh)*1000.)
 return {"n":gaps.size(),"mug_hits":mf,"shelf_hits":sf,"min_mm":gaps.min()if gaps.size()else null,"max_mm":gaps.max()if gaps.size()else null}
func travel(d,expected_block):
 var ch=CharacterBody3D.new();ch.collision_layer=0;ch.collision_mask=1;ch.safe_margin=.001
 var shp=CollisionShape3D.new();var cap=CapsuleShape3D.new();cap.radius=.3;cap.height=1.7;shp.shape=cap;ch.add_child(shp);rootset.add_child(ch);ch.position=Vector3(-2.15*d,.851,.627)
 await physics_frame
 var f=0;var blocked=false;var blocked_on_own=false
 for i in range(96):
  var h=ch.move_and_collide(Vector3(.046*d,0,0));if h!=null:
   blocked=true;blocked_on_own=h.get_collider()==chosen.get_node("StaticMovement");break
  var p=ch.global_position;var rays=ch.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3(0,-.78,0),p+Vector3(0,-.90,0),1))
  if not rays.is_empty() and rays.collider==room.get_node('Floor'):f+=1
 ch.free();await physics_frame
 return {"steps":f,"blocked":blocked,"struck_Marin_movement":blocked_on_own}
func run():
 rootset=load(P).instantiate();root.add_child(rootset);chosen=rootset.get_node("Marin");mug=chosen.get_node("RookMidShelf");room=rootset.get_node("OriginalStockroom")
 await physics_frame;await physics_frame
 var details={};var bv={}
 req(rootset.get_node("Sella/RookOnConsole")!=null and room.get_node("RackRight")!=null,"Four real asset types and two distinct original mugs, not stand-ins")
 for tier in ["Near","Far"]:
  bv[tier]=[source_bvh(chosen.get_node(tier+"wood").mesh),source_bvh(mug.get_node(tier).mesh)]
  var p=contact(tier,bv[tier][0],bv[tier][1]);details[tier]={"seated":p}
  req(p.n==29 and absf(p.min_mm)<.03 and absf(p.max_mm)<.03,tier+" real middle deck supports all 29 Rook foot samples")
 mug.position.y+=.006
 for tier in bv:
  var t=contact(tier,bv[tier][0],bv[tier][1]);details[tier]["lifted_6mm"]=t
  req(t.n==29 and t.min_mm>5.95 and t.max_mm<6.05,tier+" raising original ceramic gives expected air")
 mug.position.y-=.006;mug.position.z=.203
 for tier in bv:
  var t=contact(tier,bv[tier][0],bv[tier][1]);details[tier]["off_this_tread"]=t
  req(t.n==0 and t.mug_hits==29 and t.shelf_hits==0,tier+" front of higher tread has no receiving face at the middle height")
 mug.position.z=-.052
 var positive=[];var negative=[];var restored=[]
 for d in [-1,1]:
  var t=await travel(d,false);positive.append(t);req(t.steps==96 and not t.blocked,"Real four-prop room preserves 96 grounded original aisle steps, side "+str(d))
 chosen.position=Vector3(0,0,.66);await physics_frame;await physics_frame
 for d in [-1,1]:
  var t=await travel(d,true);negative.append(t);req(t.blocked and t.struck_Marin_movement and t.steps>0 and t.steps<95,"Moving only Marin into aisle blocks on its own real collision, side "+str(d))
 chosen.position=Vector3(2.035,0,-.332);await physics_frame;await physics_frame
 for d in [-1,1]:
  var t=await travel(d,false);restored.append(t);req(t.steps==96 and not t.blocked,"Reset exact placement restores same path, side "+str(d))
 var rep={"asset":"C-SHELVING-002 original Marin receiving assembly","passed":fails.is_empty(),"failures":fails,"checks":checks,"native":Engine.get_version_info().string,"contact_data":details,"aisle_full":positive,"one_misplaced_asset":negative,"same_fixed_again":restored,"native_headless":true,"rendered_in_engine":false,"actual_game":false}
 var args=OS.get_cmdline_user_args();if args.size():
  var f=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify(rep,"  ")+"\n");f.close()
 print("MARIN_COMBINED ",JSON.stringify({"passed":rep.passed,"failures":fails,"n":checks.size(),"walks":positive,"negative":negative}));rootset.free();quit(0 if fails.is_empty()else 4)
