@tool
extends Node3D
@export var profile:Resource:
	set(v):
		profile=v
		if is_node_ready():_build()
@export var mote_template:ShaderMaterial
@export var effect_enabled:bool=false:
	set(v):
		effect_enabled=v
		if is_node_ready():_sync()
@export var reduce_motion:bool=false:
	set(v):
		reduce_motion=v
		if is_node_ready():_sync()
@export_range(0.0,1.0,.01) var strength:float=1.0:
	set(v):
		strength=clampf(v,0,1)
		if is_node_ready():_sync()
@export_range(-1.0,1.0,.005) var fixed_phase:float=-1.0:
	set(v):
		fixed_phase=clampf(v,-1,1)
		if is_node_ready():_write_phase()
@export_range(0.0,120.0,.1) var lifetime_s:float=0.0
var _phase:float=0.0
var _nodes:Array[MeshInstance3D]=[]
func _ready():
	$Deadline.timeout.connect(stop)
	_build()
func _build():
	for old in _nodes:
		if is_instance_valid(old):
			$Motes.remove_child(old);old.queue_free()
	_nodes.clear()
	if not profile or not mote_template:return
	var quad=QuadMesh.new()
	quad.size=Vector2.ONE
	for k in profile.anchors.size():
		var node=MeshInstance3D.new()
		node.name="Mote%02d"%k
		node.mesh=quad
		var mat=mote_template.duplicate() as ShaderMaterial
		node.material_override=mat
		mat.set_shader_parameter("individual_opacity",profile.opacity_seed[k])
		node.cast_shadow=0;node.gi_mode=0
		node.visibility_range_end=10.0
		$Motes.add_child(node)
		_nodes.append(node)
	_write_phase();_sync()
func position_at(k:int,t:float)->Vector3:
	var w:Vector3=profile.phase_radians[k];var hz:Vector3=profile.cycles[k];var a:Vector3=profile.amplitudes[k]
	return profile.anchors[k]+a*Vector3(sin(TAU*hz.x*t+w.x),sin(TAU*hz.y*t+w.y),sin(TAU*hz.z*t+w.z))
func _write_phase():
	if not profile:return
	var phase=fposmod(fixed_phase if fixed_phase>=0 else _phase,1.0)
	for i in _nodes.size():
		var d:float=profile.diameters_m[i]
		_nodes[i].transform=Transform3D(Basis.from_scale(Vector3.ONE*d),position_at(i,phase))
func _sync():
	$Motes.visible=effect_enabled and not reduce_motion and strength>0 and profile!=null
	for node in _nodes:node.material_override.set_shader_parameter("strength",strength)
	set_process($Motes.visible and not Engine.is_editor_hint())
func _process(delta):
	if profile and fixed_phase<0:
		_phase=fposmod(_phase+delta/profile.period_s,1.0)
		_write_phase()
func play():
	effect_enabled=true
	$Deadline.stop()
	if lifetime_s>0 and not Engine.is_editor_hint():$Deadline.start(clampf(lifetime_s,.025,120.))
func stop():
	effect_enabled=false
	$Deadline.stop()
