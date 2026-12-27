extends Node3D
## Local visual only. Same transform as A-WALL-006. +Z = street. Fixed glazing transmits light, not airflow.
const Shapes=preload("VennForms.gd")
const PaneInnerZ=0.128
const Slope=Vector2(.19,-.39)
const Bounds=AABB(Vector3(1.13,.40,-2.75),Vector3(2.27,2.12,2.76))
# Authored light-entry x/y, positive depth behind glazing, and slow orbital period (seconds).
const Seeds=[
	Vector4(1.40,1.66,.42,11.3),Vector4(2.23,2.18,1.36,15.7),Vector4(2.59,2.10,2.24,13.1),Vector4(1.92,1.77,.89,17.9),
	Vector4(2.35,2.29,2.56,14.4),Vector4(1.54,2.20,1.11,12.8),Vector4(2.11,1.66,1.85,19.6),Vector4(2.65,1.94,.64,12.1),
	Vector4(1.82,2.29,2.38,17.1),Vector4(2.51,1.63,1.24,15.9),Vector4(1.64,1.94,.55,20.7),Vector4(2.04,2.07,1.79,14.9)
]
const MetricHalf=[Vector3(.00105,.00065,.00015),Vector3(.00146,.00033,.00013),Vector3(.00070,.00073,.00019)]
const Pigment=[Color(.93,.86,.72),Color(.83,.81,.74),Color(.94,.90,.78)]
@export var enabled_on_load=false
@export var follow_viewport_camera=true
var live=false
var manual_visible=false
var tier=0
var quiet=false
var clock_time=0.0
var arrays=[]
var emitters=[]
var authored_states=[]
func _ready():
	for k in 3:
		var m=MultiMesh.new();m.transform_format=MultiMesh.TRANSFORM_3D;m.use_colors=true;m.instance_count=4;m.visible_instance_count=0;m.custom_aabb=Bounds
		var shape=Shapes.forms(k);var mat=StandardMaterial3D.new();mat.resource_name="Beam-lit dust, subdued and non-additive"
		mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA;mat.cull_mode=BaseMaterial3D.CULL_DISABLED;mat.vertex_color_use_as_albedo=true;mat.albedo_color=Color.WHITE
		shape.surface_set_material(0,mat);m.mesh=shape
		var node=MultiMeshInstance3D.new();node.name=["Lamina","Fibre","IrregularGrain"][k];node.multimesh=m;node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;node.custom_aabb=Bounds;add_child(node)
		arrays.append(m);emitters.append(node)
	authored_states.resize(Seeds.size());set_enabled_effect(enabled_on_load)
func set_enabled_effect(v:bool):
	live=v
	if not v:manual_visible=false;tier=0
	set_process(v)
	if live and follow_viewport_camera and is_inside_tree():observe_camera(get_viewport().get_camera_3d())
	_refresh()
func set_reduced_motion(v:bool):
	quiet=v;_refresh()
func observe_manual(local_eye:Vector3,frustum_intersects:bool):
	var old_visible=manual_visible;var old_tier=tier
	# Optional host-supplied visibility, since entering a room or enabling a camera may be managed externally.
	if not local_eye.is_finite() or not frustum_intersects or not live:
		manual_visible=false;tier=0
	else:
		var d=local_eye.distance_to(Bounds.get_center());manual_visible=d<6.5
		tier=0 if not manual_visible else (1 if d>=3.7 else 2)
	if old_visible!=manual_visible or old_tier!=tier:_refresh()
func observe_camera(cam:Camera3D):
	if cam==null:observe_manual(Vector3.ZERO,false);return
	var inside=false
	for corner in [Bounds.get_center(),Bounds.position,Bounds.end,Vector3(Bounds.end.x,Bounds.position.y,Bounds.end.z),Vector3(Bounds.position.x,Bounds.end.y,Bounds.position.z)]:
		if cam.is_position_in_frustum(to_global(corner)):inside=true;break
	if Bounds.has_point(to_local(cam.global_position)):inside=true
	observe_manual(to_local(cam.global_position),inside)
func _process(dt):
	if follow_viewport_camera:observe_camera(get_viewport().get_camera_3d())
	advance(dt)
func advance(dt:float):
	if not live or not manual_visible or quiet or dt<=0 or not is_finite(dt):return
	clock_time+=dt;_refresh()
func evaluate(i:int,t:float)->Array:
	var seed=Seeds[i];var theta=fposmod(t,seed.w)*TAU/seed.w+i*1.8326
	var depth=seed.z+.042*sin(theta+.45)+.013*cos(2*theta-.40*i)
	var u=seed.x+.047*sin(theta+.16*i)+.011*cos(2*theta+.71)
	var v=seed.y+.035*cos(theta-.44*i)+.010*sin(2*theta+.2)
	var pos=Vector3(u+Slope.x*depth,v+Slope.y*depth,PaneInnerZ-depth)
	var angle=Vector3(.46*sin(theta+.39*i),.37*cos(theta-.25)+i*.73,.81*sin(theta+.9*i)+i*.37)
	var shape=i%3;var small=.74+.066*((i*5)%8)
	var basis=Basis.from_euler(angle).scaled_local(MetricHalf[shape]*small)
	# Soft variation from the local illuminated orientation, not an additive flash or fabricated fog beam.
	var alpha=(.16+.08*(.5+.5*cos(theta+.3*i)))*(.80 if shape==2 else 1.)
	return [Transform3D(basis,pos),Color(Pigment[shape].r,Pigment[shape].g,Pigment[shape].b,alpha),Vector2(u,v)]
func _refresh():
	if arrays.size()!=3:return
	for k in 3:
		arrays[k].visible_instance_count=0 if not live or not manual_visible else (1 if quiet else (2 if tier==1 else 4))
	if not live or not manual_visible:return
	var t=1.75 if quiet else clock_time
	for k in 3:
		for j in arrays[k].visible_instance_count:
			var i=k+3*j;var a=evaluate(i,t);authored_states[i]=a
			arrays[k].set_instance_transform(j,a[0]);arrays[k].set_instance_color(j,a[1])
