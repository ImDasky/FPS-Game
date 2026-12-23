extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b:fails.append(s)
func _initialize():call_deferred("run")
func run():
 var f=load("res://DustFixture.tscn").instantiate();root.add_child(f);await process_frame
 var e=f.get_node("Dust");var cam=f.get_node("Camera3D");var m=e.multi
 need(m.instance_count==24 and m.visible_instance_count==0 and not e.active,"actual default off pool")
 need(not e.valid_config(25,8.) and not e.valid_config(24,5.) and not e.valid_config(24,NAN),"invalid limits rejected")
 need(not e.activate_owned(cam,false,true) and not e.activate_owned(cam,true,false),"wrong owner / reduced effects refused")
 need(e.activate_owned(cam,true,true),"owned near activates")
 e.set_process(false)
 var prior=[];var prior_alpha=[];var initial=[];var maxstep=0.;var maxpositive=0;var after_cycles=0;var readback=true
 for i in 24:
  var t=m.get_instance_transform(i);var c=m.get_instance_color(i);var source=e.drawn_cpu[i];initial.append(source.duplicate());prior.append(source[0].origin);prior_alpha.append(source[1].a)
  if t.basis.x.length()<.002 or absf(c.a-e.slots[i].opacity)>.5:readback=false
 for tick in range(1501):
  e.tick(1./60.);var positive=0
  for i in 24:
   var actual=m.get_instance_transform(i);var actual_color=m.get_instance_color(i);var t=e.drawn_cpu[i][0];var c=e.drawn_cpu[i][1];var sz=t.basis.x.length();var pos=t.origin
   need(pos.is_finite() and sz>=.002 and sz<=.009,"actual CPU setter-state finite sizes")
   if not actual.is_equal_approx(t) or not actual_color.is_equal_approx(c):readback=false
   if c.a>.001:positive+=1
   if c.a>.01 and prior_alpha[i]>.01:maxstep=maxf(maxstep,pos.distance_to(prior[i]))
   need(e.BOX.has_point(pos) and c.a>=0 and c.a<=.221,"actual CPU setter-state bounded position/alpha")
   prior[i]=pos;prior_alpha[i]=c.a
  maxpositive=maxi(maxpositive,positive)
 for s in e.slots:after_cycles+=s.cycle
 need(after_cycles>0,"actual deterministic logical cycles")
 need(maxstep<=.0015 and maxpositive>0 and maxpositive<=24,"actual CPU setter-state drift and alpha-positive bound")
 cam.position.z=12.;e.update_visibility();need(m.visible_instance_count==0,"far cull")
 cam.position.z=3.;e.update_visibility();e.set_process(false);need(m.visible_instance_count==24,"near resumes")
 for i in 24:need(e.drawn_cpu[i][0].is_equal_approx(initial[i][0]) and e.drawn_cpu[i][1].is_equal_approx(initial[i][1]),"exact seeded restart CPU setter-state")
 e.tick(NAN);need(not e.active and m.visible_instance_count==0,"nonfinite update disables")
 need(e.find_children("*","CollisionObject3D",true,false).is_empty() and e.find_children("*","CollisionShape3D",true,false).is_empty() and e.find_children("*","NavigationRegion3D",true,false).is_empty(),"visual-only pool")
 print(JSON.stringify({"cpu_and_native_config_pass":fails.is_empty(),"full_render_backend_readback_pass":fails.is_empty() and readback,"fails":fails,"configured_pool":m.instance_count,"native_transform_color_readback":readback,"max_cpu_alpha_positive_instances":maxpositive,"max_step_nonzero_m":maxstep,"seeded_logical_respawns":after_cycles,"scope":"actual CPU state directly feeds native setters and native configured/culling/owner controls; dummy readback if false explicitly HOLD, no rendered visible count/pixel/game/real dust/GPU claim"}));quit(0 if fails.is_empty() else 1)
