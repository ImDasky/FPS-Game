@tool
extends Node3D
@export var profile:Resource
@export var glint_mesh:Mesh
@export var glint_template:ShaderMaterial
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
		if is_node_ready():_write()
@export_range(0.0,120.0,.1) var lifetime_s:float=0.0
var _phase=0.0
var _nodes:Array[MeshInstance3D]=[]
func _ready():
	$Deadline.timeout.connect(stop)
	if profile and glint_mesh and glint_template:
		for i in profile.anchors.size():
			var node=MeshInstance3D.new()
			node.name="Glint%02d"%i;node.mesh=glint_mesh;node.material_override=glint_template.duplicate();node.cast_shadow=0;node.gi_mode=0;node.visibility_range_end=22.
			$Glints.add_child(node);_nodes.append(node)
	_write();_sync()
func local_age(k:int,t:float)->float:return fposmod(t+profile.births[k],1.)
func position_at(k:int,t:float)->Vector3:
	var age=local_age(k,t);var w=profile.waves[k]
	return profile.anchors[k]+profile.drifts[k]*age+Vector3(.07*sin(TAU*age+w)*sin(PI*age),.024*sin(TAU*age+w+.3)*sin(PI*age),.035*cos(TAU*age+w)*sin(PI*age))
func opacity_at(k:int,age:float)->float:
	var envelope=smoothstep(.04,.16,age)*(1.-smoothstep(.43,.94,age))
	return envelope*(.43+.19*profile.tone_seeds[k])*(.82+.18*sin(TAU*age+profile.waves[k])*sin(TAU*age+profile.waves[k]))
func _write():
	if not profile:return
	var phase=fposmod(fixed_phase if fixed_phase>=0 else _phase,1.)
	for i in _nodes.size():
		var age=local_age(i,phase)
		var d:float=profile.diameters_m[i]
		var ro:Vector3=profile.spin_initial[i]+profile.spin_cycles[i]*TAU*age
		var tone:float=clampf(profile.tone_seeds[i]*(1.0-.32*age),0.,1.)
		var color=Vector3(.45,.09,.012).lerp(Vector3(.98,.46,.09),tone)
		var n=_nodes[i];n.transform=Transform3D(Basis.from_euler(ro).scaled(Vector3.ONE*d),position_at(i,phase))
		n.material_override.set_shader_parameter("mote_color_linear",color)
		n.material_override.set_shader_parameter("mote_opacity",opacity_at(i,age))
func _sync():
	$Glints.visible=effect_enabled and not reduce_motion and strength>0 and profile!=null
	for node in _nodes:node.material_override.set_shader_parameter("overall_strength",strength)
	set_process($Glints.visible and not Engine.is_editor_hint())
func _process(delta):
	if profile and fixed_phase<0:
		_phase=fposmod(_phase+delta/profile.period_s,1.);_write()
func play():
	effect_enabled=true;$Deadline.stop()
	if lifetime_s>0 and not Engine.is_editor_hint():$Deadline.start(clampf(lifetime_s,.025,120.))
func stop():
	effect_enabled=false;$Deadline.stop()
