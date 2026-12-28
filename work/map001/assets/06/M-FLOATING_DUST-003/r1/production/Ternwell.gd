extends Node3D
## Optional local decorative asset. Same receiver transform as Rowan tile. No gameplay, audio, collision.
@export var effect_enabled=true:
 set(v):
  effect_enabled=v
  if is_node_ready():_sync()
@export var reduced_motion=false:
 set(v):
  reduced_motion=v
  if is_node_ready():_sync()
@export_range(0.,1.,.01) var intensity=.64:
 set(v):
  intensity=clampf(v,0.,1.)
  if is_node_ready():_sync()
@export_range(5.,16.,.1) var cycle_seconds=8.7:
 set(v):
  cycle_seconds=clampf(v,5.,16.)
  if is_node_ready():_sync()
@export_range(0.,1.,.001) var phase_offset=0.:
 set(v):
  phase_offset=fposmod(v,1.)
  if is_node_ready():_sync()
@export_range(0.,90.,.1) var lifetime_seconds=0.
var optics:ShaderMaterial
var hold=-1.
func _ready():
 var node=$SettledPatch as MeshInstance3D
 optics=node.material_override.duplicate() as ShaderMaterial
 node.material_override=optics
 $Lifetime.timeout.connect(_end)
 _sync();_start_lifetime()
func _sync():
 if optics==null:return
 $SettledPatch.visible=effect_enabled and not reduced_motion and intensity>0.
 optics.set_shader_parameter("intensity",intensity)
 optics.set_shader_parameter("cycle_s",cycle_seconds)
 optics.set_shader_parameter("phase_bias",phase_offset)
 optics.set_shader_parameter("hold_phase",hold)
 optics.set_shader_parameter("motion_scale",0. if reduced_motion else 1.)
func _start_lifetime():
 if not is_node_ready():return
 $Lifetime.stop()
 if effect_enabled and lifetime_seconds>0:$Lifetime.start(clampf(lifetime_seconds,.1,90.))
func freeze_at(v:float):
 hold=clampf(v,0.,1.);_sync()
func play():
 hold=-1.;effect_enabled=true;_sync();_start_lifetime()
func stop():
 effect_enabled=false
 if is_node_ready():$Lifetime.stop()
func _end():effect_enabled=false
