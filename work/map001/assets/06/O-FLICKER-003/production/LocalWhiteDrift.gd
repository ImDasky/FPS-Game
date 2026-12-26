extends Node
## Opt-in decorative visual controller. No power changes; no sockets, audio,
## autoloads, inputs, physics, timer, networking or automatically repeated effects.
@export var profile:Resource
var active:=false
var reduced:=false
var elapsed:=0.0
var last_finish:="idle"
# Share the original local practical's reservation to prevent either optional
# effect from overriding/releasing the other's private lens material.
const RESERVATION=&"_map001_decorative_service_return_002"
var l:Light3D
var light_origin:=Color.WHITE
var light_last:=Color.WHITE
var optics:Array=[]
var previous:Array=[]
var copies:Array=[]
var baseline:Array=[]
var last_color:Array=[]
var material_unchanged:Array=[]
var curve:Resource
func _ready(): set_process(false)
func _exit_tree():
	if active:finish("left_tree")
func native_color(c:Color)->bool:
	for i in 3:
		if not is_finite(c[i]) or c[i]<0. or c[i]>1.:return false
	return c.a==1.
func owned(o)->bool:return is_instance_valid(o) and o.has_meta(RESERVATION) and o.get_meta(RESERVATION)==get_instance_id()
func remaining(m:StandardMaterial3D)->Dictionary:
	var out={}
	for a in m.get_property_list():
		var k=StringName(a.name)
		if int(a.usage)&PROPERTY_USAGE_STORAGE and not String(k).begins_with("resource_") and k!=&"emission":out[k]=m.get(k)
	return out
func begin(fixture:Node3D,lamp:Light3D,lenses:Array)->bool:
	if active or reduced or not is_inside_tree() or profile==null or not profile.has_method("valid") or not profile.valid():return false
	if not is_instance_valid(fixture) or not is_instance_valid(lamp) or get_parent()!=fixture or not fixture.is_ancestor_of(lamp):return false
	if lamp.has_meta(RESERVATION) or lenses.size()<1 or lenses.size()>4 or lamp.light_cull_mask==0 or not is_finite(lamp.light_energy) or lamp.light_energy<=0 or not native_color(lamp.light_color):return false
	if profile.linear_shift(lamp.light_color).length()<.016:return false
	var seen={}
	for lens in lenses:
		if not is_instance_valid(lens) or not lens is MeshInstance3D or not fixture.is_ancestor_of(lens) or lens.has_meta(RESERVATION) or seen.has(lens.get_instance_id()):return false
		seen[lens.get_instance_id()]=true
		var m=lens.material_override
		if not m is StandardMaterial3D or not m.emission_enabled or not is_finite(m.emission_energy_multiplier) or m.emission_energy_multiplier<=0. or not native_color(m.emission) or profile.linear_shift(m.emission).length()<.016:return false
	curve=profile.duplicate(true);l=lamp;light_origin=l.light_color;light_last=light_origin;l.set_meta(RESERVATION,get_instance_id())
	for lens in lenses:
		lens.set_meta(RESERVATION,get_instance_id());var m=lens.material_override
		var copy=m.duplicate(false) as StandardMaterial3D
		optics.append(lens);previous.append(m);copies.append(copy);baseline.append(m.emission);last_color.append(m.emission);material_unchanged.append(remaining(copy));lens.material_override=copy
	elapsed=0.;active=true;last_finish="running";set_process(true);return true
func finish(reason:String="static"):
	if not active:return
	if owned(l):
		if l.light_color.is_equal_approx(light_last):l.light_color=light_origin
		l.remove_meta(RESERVATION)
	for i in optics.size():
		var ob=optics[i]
		if not owned(ob):continue
		if ob.material_override==copies[i] and copies[i].emission.is_equal_approx(last_color[i]):
			if remaining(copies[i])==material_unchanged[i]:ob.material_override=previous[i]
			else:copies[i].emission=baseline[i] # preserve any outside edit to the copy
		ob.remove_meta(RESERVATION)
	l=null;optics.clear();previous.clear();copies.clear();baseline.clear();last_color.clear();material_unchanged.clear();curve=null
	elapsed=0.;active=false;set_process(false);last_finish=reason
func set_reduced_effects(on:bool):
	reduced=on
	if on:finish("reduced")
func _process(delta):advance(delta)
func advance(dt:float):
	if not active:return
	if not is_finite(dt) or dt<0.:finish("invalid_time");return
	if not owned(l) or not l.light_color.is_equal_approx(light_last):finish("foreign_light");return
	for i in optics.size():
		if not owned(optics[i]) or optics[i].material_override!=copies[i] or not copies[i].emission.is_equal_approx(last_color[i]):finish("foreign_optic");return
	elapsed=minf(curve.duration(),elapsed+dt)
	if elapsed>=curve.duration():finish("complete");return
	var w:float=curve.phase(elapsed)
	light_last=curve.sample_rgb(light_origin,w);l.light_color=light_last
	for i in optics.size():
		last_color[i]=curve.sample_rgb(baseline[i],w*.76)
		copies[i].emission=last_color[i]
