extends Node3D
## Local art showcase ONLY. Bit 12 is deliberately configured only on this *private*
## donor instance. Never install this demonstration policy in a shipping map.
const Scope = preload("../ScopeShelfWash.gd")
var binding: Dictionary = {}
var inside: Array = []
var outside: Array = []
var initial: Array = []
func _ready():
 for tier in ["Near","Far"]:
  for name_ in ["NicheLiner","ClosedBack","CastSill"]:
   var receiver=$LogbookWall.get_node(tier+"/"+name_) as GeometryInstance3D
   inside.append(receiver);initial.append(receiver.layers);receiver.set_layer_mask_value(12,true)
  for name_ in ["FrontBoard","RearBoard","EndChannels"]:
   outside.append($LogbookWall.get_node(tier+"/"+name_))
 $DetachedBatten.position=Vector3(1.04,1.8293+(.105-.055)*(.0007/.073),.105)
 $DetachedBatten.rotation.x=-atan(.0007/.073)
 $InspectionCamera.look_at(Vector3(1.04,1.491,.083),Vector3.UP)
 $BenchFill.look_at(Vector3(1.04,1.5,.08),Vector3.UP)
 set_local_wash(true)
func set_local_wash(enabled: bool) -> bool:
 var light=$DetachedBatten/BiasedShelfWash as AreaLight3D
 if not enabled:
  return Scope.restore(binding) if not binding.is_empty() else light.light_cull_mask==0
 if not binding.is_empty():return true
 binding=Scope.bind(light,12,inside,outside)
 return not binding.is_empty()
func _unhandled_key_input(event: InputEvent):
 if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode==KEY_SPACE:
  set_local_wash(binding.is_empty())
func _exit_tree():
 if not binding.is_empty():Scope.restore(binding)
 for i in inside.size():
  if is_instance_valid(inside[i]):inside[i].layers=initial[i]
