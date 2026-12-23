extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b:fails.append(s)
func _initialize():call_deferred("run")
func run():
 var n=load("res://FlickerFixture.tscn").instantiate();root.add_child(n);await process_frame
 var e=n.get_node("Effect");var l=e.get_node("Practical") as SpotLight3D;var fill=n.get_node("UnrelatedFill") as OmniLight3D;var en=n.get_node("Environment").environment
 var color=l.light_color;var pos=l.transform;var range0=l.spot_range;var angle0=l.spot_angle;var shadow=l.shadow_enabled;var fill0=fill.light_energy;var ambient0=en.ambient_light_energy
 need(en.ambient_light_source==Environment.AMBIENT_SOURCE_COLOR and ambient0>0.,"persistent actual ambient fill")
 need(not e.active and absf(l.light_energy-1.25)<1e-6,"default off/static")
 var bad=[Vector3(2.5,.75,.2)];need(not e.valid(bad),"excess amplitude rejection")
 need(not e.valid([Vector3(2.5,.4,.1)]),"too brief rejection")
 need(not e.valid([Vector3(2.5,.75,.1),Vector3(2.7,.75,.1)]),"overlap rejection")
 need(not e.valid([Vector3(NAN,.75,.1)]),"nonfinite rejection")
 need(not e.start_owned(false,l) and not e.start_owned(true,fill),"wrong owner/foreign target rejected")
 need(e.start_owned(true,l),"correct owner starts")
 # Integer synthetic ticks of exact actual native property, not a displayed temporal or performance test.
 e.set_process(false);var values=[]
 for i in range(1441):
  values.append(l.light_energy/1.25)
  need(l.light_color==color and l.transform==pos and l.spot_range==range0 and l.spot_angle==angle0 and l.shadow_enabled==shadow and fill.light_energy==fill0 and en.ambient_light_energy==ambient0,"only target owned energy changed")
  e.tick(1./60.)
 var m=1.;var mx=0.;var adjacent=0.;var rep=0.;var dips=0
 for i in range(values.size()):
  m=minf(m,values[i]);mx=maxf(mx,values[i]);if i>0:adjacent=maxf(adjacent,absf(values[i]-values[i-1]))
  if i>=720:rep=maxf(rep,absf(values[i]-values[i-720]))
  if i>0 and i<720 and values[i]<values[i-1] and values[i]<values[i+1]:dips+=1
 need(m>=.82999 and m<=.83001 and mx<=1.000001,"bounded actual energy")
 need(adjacent<.008 and rep<.00001 and dips==3,"no abrupt native property modulation and exact repeating phase")
 e.reduce_effects(true);need(not e.active and absf(l.light_energy-1.25)<1e-6 and not e.start_owned(true,l),"reduced/static restore")
 e.reduce_effects(false);need(e.start_owned(true,l),"explicit opt-in restart");e.set_process(false);need(absf(l.light_energy-1.25)<1e-6 and e.phase==0.,"exact restart phase")
 e.tick(NAN);need(not e.active and absf(l.light_energy-1.25)<1e-6,"nonfinite time fail closed")
 print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"ticks":values.size(),"min_ratio":m,"max_ratio":mx,"max_adjacent_ratio_delta":adjacent,"repeat_max_error":rep,"minima_per_12s":dips,"fixed_fill":fill0,"fixed_ambient_energy":ambient0,"scope":"detached actual native property samples, synthetic ticks not visible temporal or photosensitivity safety certification; no native pixels/game/target GPU"}));quit(0 if fails.is_empty() else 1)
