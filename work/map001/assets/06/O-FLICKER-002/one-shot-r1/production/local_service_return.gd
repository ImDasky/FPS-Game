extends Node
# Explicit, opt-in, local rendering aid. No autoload, timers, loops, networking or automatic startup.
const TOKEN = &"_map001_decorative_service_return_002"
@export var profile:Resource
var active:bool=false
var reduced_effects:bool=false
var elapsed:float=0.
var last_finish:String="idle"
var lamp:Light3D=null
var live_optics:Array=[]
var pinned_mats:Array=[]
var pinned_energy:Array=[]
var current_mats:Array=[]
var pinned_states:Array=[]
var last_optic_energy:Array=[]
var anchor_energy:float=0.
var last_lamp_energy:float=0.
var token:int=0
var profile_snapshot:Resource=null
func _ready():
 token=get_instance_id()
 set_process(false)
func _exit_tree():
 if active:_release("left_tree")
func _locked(n:Node)->bool:return n.has_meta(TOKEN)
func _owns(n)->bool:return is_instance_valid(n) and n.has_meta(TOKEN) and n.get_meta(TOKEN)==token
func _tidy_tag(n):
 if _owns(n):n.remove_meta(TOKEN)
func _matches(a:float,b:float)->bool:return absf(a-b)<=.00001*maxf(1.,absf(b))
func _material_state(m:StandardMaterial3D)->Dictionary:
 var snapshot={}
 for p in m.get_property_list():
  var k=StringName(p.name)
  if (int(p.usage)&PROPERTY_USAGE_STORAGE) and k!=&"emission_energy_multiplier" and not String(k).begins_with("resource_"):snapshot[k]=m.get(k)
 return snapshot
func start_on(practical:Node3D, source:Light3D, glass:Array)->bool:
 # Only caller-selected nodes under one receiver; two independently placed fixtures must remain separate.
 if active or reduced_effects or not is_inside_tree() or not is_instance_valid(practical) or not is_instance_valid(source):return false
 if not practical.is_ancestor_of(source) or get_parent()!=practical:return false
 if _locked(source) or glass.is_empty() or glass.size()>4 or not is_finite(source.light_energy) or source.light_energy<=0.:return false
 if profile==null or not profile.has_method("is_valid") or not profile.is_valid():return false
 var seen={}
 for mesh in glass:
  if not mesh is MeshInstance3D or not is_instance_valid(mesh) or not practical.is_ancestor_of(mesh) or seen.has(mesh.get_instance_id()) or _locked(mesh):return false
  seen[mesh.get_instance_id()]=true
  var m=mesh.material_override
  if not m is StandardMaterial3D or not m.emission_enabled or not is_finite(m.emission_energy_multiplier) or m.emission_energy_multiplier<=0.:return false
 # Snapshot profile so another owner changing its shared editable reference cannot alter this instance mid-event.
 profile_snapshot=profile.duplicate(true)
 token=get_instance_id();lamp=source;lamp.set_meta(TOKEN,token);last_lamp_energy=source.light_energy;anchor_energy=source.light_energy;elapsed=0.
 for mesh in glass:
  mesh.set_meta(TOKEN,token);var orig=mesh.material_override;var c=orig.duplicate() as StandardMaterial3D
  live_optics.append(mesh);pinned_mats.append(orig);pinned_energy.append(orig.emission_energy_multiplier);last_optic_energy.append(orig.emission_energy_multiplier);pinned_states.append(_material_state(c));current_mats.append(c);mesh.material_override=c
 active=true;last_finish="running";set_process(true);return true
func _release(why:String):
 # Respect independent editor/game writes while running. Never restore a foreign replacement or foreign current value.
 if _owns(lamp):
  if _matches(lamp.light_energy,last_lamp_energy):lamp.light_energy=anchor_energy
  _tidy_tag(lamp)
 for i in live_optics.size():
  var o=live_optics[i]
  if _owns(o):
   if o.material_override==current_mats[i]:
    var still_ours=_matches(current_mats[i].emission_energy_multiplier,last_optic_energy[i])
    if still_ours and _material_state(current_mats[i])==pinned_states[i]:o.material_override=pinned_mats[i]
    elif still_ours:current_mats[i].emission_energy_multiplier=pinned_energy[i]
   _tidy_tag(o)
 active=false;set_process(false);last_finish=why;elapsed=0.;lamp=null;profile_snapshot=null
 live_optics.clear();pinned_mats.clear();pinned_energy.clear();current_mats.clear();pinned_states.clear();last_optic_energy.clear()
func finish_to_static():
 if active:_release("static")
func set_reduced_effects(value:bool):
 reduced_effects=value
 if value and active:_release("reduced_effects")
func _process(delta):advance(delta)
func advance(delta:float):
 if not active:return
 if not is_finite(delta) or delta<0.:_release("invalid_time");return
 if not _owns(lamp) or not _matches(lamp.light_energy,last_lamp_energy):_release("foreign_light_change");return
 for i in live_optics.size():
  if not _owns(live_optics[i]) or live_optics[i].material_override!=current_mats[i] or not _matches(current_mats[i].emission_energy_multiplier,last_optic_energy[i]):_release("foreign_optic_change");return
 elapsed=minf(elapsed+delta,profile_snapshot.duration_s())
 if elapsed>=profile_snapshot.duration_s():_release("complete");return
 var value=profile_snapshot.source_factor(elapsed);var opal=profile_snapshot.optic_factor(elapsed)
 last_lamp_energy=anchor_energy*value;lamp.light_energy=last_lamp_energy
 for i in live_optics.size():
  last_optic_energy[i]=pinned_energy[i]*opal;current_mats[i].emission_energy_multiplier=last_optic_energy[i]
