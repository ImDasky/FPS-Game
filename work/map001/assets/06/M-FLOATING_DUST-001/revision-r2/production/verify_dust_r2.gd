extends SceneTree
## Detached readback of actual CPU setter-state only. Original prefab/script are byte-pinned.
## No Dummy MultiMesh transform/color getter retry or graphical inference.
const DT=1.0/60.0
const STEPS=720
var failures:Array[String]=[]
func need(ok:bool,label:String):
 if not ok and not failures.has(label):failures.append(label)
func _initialize():call_deferred("run")
func snapshot(e,i:int)->Dictionary:
 var slot:Dictionary=e.slots[i]
 var state:Array=e.drawn_cpu[i]
 var xf:Transform3D=state[0];var col:Color=state[1]
 return {"id":i,"cycle":int(slot.cycle),"age":float(slot.age),"life":float(slot.life),"base_opacity":float(slot.opacity),"size":xf.basis.x.length(),"center":xf.origin,"xf":xf,"color":col,"alpha":col.a}
func batch(e)->Array:
 var rows=[]
 for i in e.AMOUNT:rows.append(snapshot(e,i))
 return rows
func fade_valid(r:Dictionary)->bool:
 var expected:float=clampf(r.base_opacity*smoothstep(0.,.8,r.age)*smoothstep(0.,.8,r.life-r.age),0.,.22)
 return is_finite(r.alpha) and absf(r.alpha-expected)<.000001 and absf(r.color.a-r.alpha)<.000001
func bounds_valid(r:Dictionary,box:AABB)->bool:
 var half:float=r.size*sqrt(2.)*.5
 var p:Vector3=r.center
 return p.is_finite() and r.size>=.00299 and r.size<=.00801 and box.has_point(p-Vector3.ONE*half) and box.has_point(p+Vector3.ONE*half)
func transition_valid(a:Dictionary,b:Dictionary)->bool:
 if a.id!=b.id or not fade_valid(a) or not fade_valid(b):return false
 if a.cycle==b.cycle:
  var dist:float=a.center.distance_to(b.center)
  return absf((b.age-a.age)-DT)<.00001 and dist>.0000001 and dist<=.0015 and absf(a.size-b.size)<.000001
 if b.cycle==a.cycle+1:
  return a.life-a.age<=DT+.00001 and b.age>=0. and b.age<DT+.00001 and a.alpha<.002 and b.alpha<.002
 return false
func activate(e,cam:Camera3D,initial:Array)->bool:
 if not e.activate_owned(cam,true,true):return false
 e.set_process(false)
 return e.active and e.multi.visible_instance_count==e.AMOUNT and batch(e)==initial
func hidden(e)->bool:
 return not e.active and e.multi.visible_instance_count==0 and e.owner_camera==null
func run():
 var f=load("res://DustFixture.tscn").instantiate();root.add_child(f);await process_frame
 var e=f.get_node("Dust");var cam=f.get_node("Camera3D") as Camera3D;var m:MultiMesh=e.multi
 need(m.instance_count==24 and m.visible_instance_count==0 and not e.active,"exact default hidden 24-slot pool")
 need(e.activate_owned(cam,true,true),"actual local camera activation")
 e.set_process(false)
 var initial=batch(e);var prior=initial.duplicate(true)
 var checks={"records":0,"whole_billboard_bounds":0,"fade":0,"motion":0,"respawn":0,"positive_alpha":0,"max_positive_step_m":0.,"min_motion_step_m":1.0,"frozen_wrong":false,"opaque_respawn_wrong":false}
 var first_move_prior={};var first_move={};var first_respawn_prior={};var first_respawn={}
 for tick in STEPS:
  e.tick(DT)
  need(e.active and m.visible_instance_count==24 and e.drawn_cpu.size()==24,"actual configured active pool remains 24")
  var current=batch(e)
  for i in 24:
   var r:Dictionary=current[i];var p:Dictionary=prior[i]
   checks.records+=1
   if bounds_valid(r,e.BOX):checks.whole_billboard_bounds+=1
   if fade_valid(r):checks.fade+=1
   if r.alpha>.0:checks.positive_alpha+=1
   need(transition_valid(p,r),"actual same-slot motion / respawn / fade")
   if r.cycle==p.cycle:
    checks.motion+=1
    var movement:float=r.center.distance_to(p.center)
    checks.min_motion_step_m=minf(checks.min_motion_step_m,movement)
    if p.alpha>.01 and r.alpha>.01:checks.max_positive_step_m=maxf(checks.max_positive_step_m,movement)
    if first_move.is_empty():first_move_prior=p.duplicate(true);first_move=r.duplicate(true)
   else:
    checks.respawn+=1
    if first_respawn.is_empty():first_respawn_prior=p.duplicate(true);first_respawn=r.duplicate(true)
  prior=current
 need(checks.records==STEPS*24 and checks.whole_billboard_bounds==checks.records and checks.fade==checks.records,"full billboard AABB / exact fade across all actual records")
 need(checks.motion+checks.respawn==checks.records and checks.respawn>24 and checks.positive_alpha>0,"actual dynamic states and respawns")
 if first_move.is_empty():need(false,"actual moving witness unavailable")
 else:
  var frozen=first_move.duplicate(true);frozen.center=first_move_prior.center
  var frozen_xf:Transform3D=frozen.xf;frozen_xf.origin=frozen.center;frozen.xf=frozen_xf
  checks.frozen_wrong=transition_valid(first_move_prior,first_move) and not transition_valid(first_move_prior,frozen)
  need(checks.frozen_wrong,"same actual aged record with frozen displacement rejects")
 if first_respawn.is_empty():need(false,"actual respawn witness unavailable")
 else:
  var opaque=first_respawn.duplicate(true);opaque.alpha=.22
  var opaque_color:Color=opaque.color;opaque_color.a=.22;opaque.color=opaque_color
  checks.opaque_respawn_wrong=transition_valid(first_respawn_prior,first_respawn) and not transition_valid(first_respawn_prior,opaque) and not fade_valid(opaque)
  need(checks.opaque_respawn_wrong,"same actual respawn record with planted opaque fade rejects")
 var lifecycle={}
 cam.position.z=12.;e.tick(DT)
 lifecycle["far_hidden_retains_owner"]=e.active and m.visible_instance_count==0 and e.owner_camera==cam
 need(lifecycle.far_hidden_retains_owner,"actual far cull hides without changing owner")
 cam.position.z=3.;e.tick(0.);e.set_process(false)
 lifecycle["near_seed_reset"]=m.visible_instance_count==24 and batch(e)==initial
 need(lifecycle.near_seed_reset,"actual deterministic near reentry")
 lifecycle["active_reduced_disables"]=not e.activate_owned(cam,true,false) and hidden(e)
 need(lifecycle.active_reduced_disables,"actual active reduced-effects toggle hides and releases")
 need(activate(e,cam,initial),"exact restart after reduced effects")
 lifecycle["active_owner_loss_disables"]=not e.activate_owned(cam,false,true) and hidden(e)
 need(lifecycle.active_owner_loss_disables,"actual active owner loss hides and releases")
 need(activate(e,cam,initial),"exact restart after owner loss")
 var second=Camera3D.new();f.add_child(second);second.current=true;e.tick(DT)
 lifecycle["active_camera_switch_disables"]=hidden(e)
 need(lifecycle.active_camera_switch_disables,"actual current camera switch hides and releases")
 cam.current=true;need(activate(e,cam,initial),"exact restart after camera switch")
 for invalid in [["negative",-DT],["too_large",.251],["nan",NAN]]:
  e.tick(invalid[1]);lifecycle["invalid_"+invalid[0]]=hidden(e)
  need(hidden(e),"actual invalid dt disables then hides: "+invalid[0]);need(activate(e,cam,initial),"exact restart after "+invalid[0])
 need(e.find_children("*","CollisionObject3D",true,false).is_empty() and e.find_children("*","CollisionShape3D",true,false).is_empty() and e.find_children("*","NavigationRegion3D",true,false).is_empty(),"actual visual-only tree")
 e.disable_effect();need(hidden(e),"actual explicit final disabled")
 print(JSON.stringify({"pass":failures.is_empty(),"failures":failures,"actual_cpu_checks":checks,"actual_lifecycle":lifecycle,"source_scope":"immutable original prefab and CPU setter path; R2 strengthens recorded motion/fade/full billboard bounds and active owner/cull/invalid dt controls","backend_readback":"NOT_REPEATED_PREVIOUS_DUMMY_FALSE","rendered_graphics":"HOLD_NO_NATIVE_GRAPHICAL_EVIDENCE","source_scope_only":true}))
 f.queue_free();await process_frame;quit(0 if failures.is_empty() else 1)
