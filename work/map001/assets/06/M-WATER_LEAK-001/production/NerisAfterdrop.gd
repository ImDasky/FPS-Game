extends Node3D
## Decorative only: requires explicit pairing to a deliberately wet art surface.
## No impact messages, particles spawned onto actors, sounds or multiplayer state.
const Forms=preload("NerisWaterForms.gd")
const INTERVAL:=[1.19,1.82,.37,1.48,2.05,.81,1.53]
const G:=9.807
const RING_LIFE:=.67
const CYC:=9.25
@export var follow_viewport_camera:=true
@export var reduced_motion:=false
var _wet:=false
var _near:=false
var _distance_weight:=0.
var _reduced_at_last:=false
var _source:=Vector3.ZERO
var _receiver:=Vector3(0,-.98,0)
var _normal:=Vector3.UP
var _clock:=0.
var _poll:=0.
var _fall_s:=0.
var _span:=0.
var _drops:Array[MeshInstance3D]=[]
var _rings:Array[MeshInstance3D]=[]
var _rim_materials:Array[StandardMaterial3D]=[]
var _bead:MeshInstance3D
var _starts:Array[float]=[]
var _last_sample:Dictionary={}
static func _material(ring:bool)->StandardMaterial3D:
 var m:=StandardMaterial3D.new();m.resource_name="Neris clear surface relief" if ring else "Neris clear water bead"
 m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
 m.albedo_color=Color(.83,.91,.94,.26 if ring else .63);m.roughness=.135 if ring else .095
 m.metallic=0.;m.metallic_specular=.57;m.cull_mode=BaseMaterial3D.CULL_BACK;m.vertex_color_use_as_albedo=true
 return m
func _piece(id:String,shape:Mesh,ma:Material)->MeshInstance3D:
 var x:=MeshInstance3D.new();x.name=id;x.mesh=shape;x.material_override=ma;x.visible=false
 x.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;x.gi_mode=GeometryInstance3D.GI_MODE_DISABLED;add_child(x);return x
func _ready()->void:
 var t:=0.
 for interval:float in INTERVAL:_starts.append(t);t+=interval
 var fluid:=_material(false);_bead=_piece("Pendant",Forms.drop(0),fluid)
 for i in 3:
  _drops.append(_piece("AirBead%d"%i,Forms.drop(1),fluid))
  var ma:=_material(true);_rim_materials.append(ma);_rings.append(_piece("TwinnedWave%d"%i,Forms.ripple(),ma))
 _reduced_at_last=reduced_motion;_paint()
func _upright()->bool:
 if not is_inside_tree():return false
 var b:=global_transform.basis
 return absf(b.x.length()-1.)<.0001 and absf(b.y.length()-1.)<.0001 and absf(b.z.length()-1.)<.0001 and absf(b.x.dot(b.z))<.0001 and b.y.dot(Vector3.UP)>.99984 and b.determinant()>.9998
func set_wet_pair(source_world:Vector3,receiver_world:Vector3,normal_world:Vector3,wet:bool)->bool:
 # No global ray query/scene mutation — supply two independently verified
 # game-art surface points and an explicit wet receiver normal.
 _wet=false;_near=false;_clock=0.
 if not wet or not _upright() or not source_world.is_finite() or not receiver_world.is_finite() or not normal_world.is_finite() or normal_world.length()<.99 or normal_world.length()>1.01:_paint();return false
 var s:=to_local(source_world);var r:=to_local(receiver_world);var dif:=s-r
 var nn:Vector3=(global_transform.basis.inverse()*normal_world).normalized()
 if dif.y<.32 or dif.y>2.25 or Vector2(dif.x,dif.z).length()>.006 or nn.dot(Vector3.UP)<.9902:_paint();return false
 # Intersect the true vertical drop line with the intentional receiving plane.
 # An allowed few-mm marker tolerance must not make the impact teleport sideways.
 _source=s;_receiver=Vector3(s.x,r.y-(nn.x*(s.x-r.x)+nn.z*(s.z-r.z))/nn.y,s.z)
 _normal=nn;_span=s.y-_receiver.y;_fall_s=sqrt(2.*(_span-.00570-.00390)/G);_wet=true;_paint();return true
func clear_pair()->void:_wet=false;_near=false;_clock=0.;_paint()
func _center()->Vector3:return to_global((_source+_receiver)*.5)
func observe(p:Vector3)->bool:
 if not _wet or not _upright() or not p.is_finite():_near=false
 else:
  var d:=_center().distance_to(p)
  _near=d<8.60 if _near else d<7.60
  _distance_weight=1.-smoothstep(6.2,7.6,d)
 _paint();return _near
func _process(dt:float)->void:
 if not _wet:return
 if _reduced_at_last!=reduced_motion:_reduced_at_last=reduced_motion;_paint()
 if follow_viewport_camera:
  _poll-=dt
  if _poll<=0.:
   _poll=.16;var c:=get_viewport().get_camera_3d()
   if c:observe(c.global_position)
   else:_near=false;_paint()
 advance(dt)
func advance(dt:float)->void:
 if not _wet or not _near or reduced_motion or not is_finite(dt) or dt<0.:return
 _clock=fposmod(_clock+dt,CYC);_paint()
func set_reduced(x:bool)->void:reduced_motion=x;_reduced_at_last=x;_paint()
func _paint()->void:
 if not is_instance_valid(_bead):return
 _bead.visible=false
 for i in _drops.size():_drops[i].visible=false;_rings[i].visible=false
 _last_sample={"pendant":false,"air":[],"wave":[]}
 if not _wet or not _near or _distance_weight<=.0002:return
 var fluid:=_bead.material_override as StandardMaterial3D;fluid.albedo_color=Color(.83,.91,.94,.63*_distance_weight)
 if reduced_motion:
  _bead.position=_source;_bead.scale=Vector3(.58,.42,.58);_bead.visible=true;_last_sample.pendant=true;return
 var tangent:=Vector3.RIGHT-_normal*_normal.x;tangent=tangent.normalized();var zaxis:=tangent.cross(_normal).normalized()
 for i in _starts.size():
  var age:=fposmod(_clock-_starts[i],CYC);var prior:float=INTERVAL[(i+INTERVAL.size()-1)%INTERVAL.size()]
  var grow:=minf(.49,prior*.74);var until:=CYC-age
  if until<grow:
   var g:=smoothstep(0.,1.,1.-until/grow);var rad:=.17+.83*pow(g,.55);var stretch:=.12+.88*g
   _bead.position=_source;_bead.scale=Vector3(rad,stretch,rad);_bead.visible=true;_last_sample.pendant=true
  var pool:=i%3
  if age<_fall_s:
   var dropped:=.5*G*age*age;_drops[pool].position=_source+Vector3.DOWN*(.00570+dropped);_drops[pool].visible=true;_last_sample.air.append([i,age,dropped])
  elif age<_fall_s+RING_LIFE:
   var b:float=(age-_fall_s)/RING_LIFE
   # Splash crest begins close to the drop body, opens/damps continuously.
   var diameter_scale:float=.093+.97*(1.-pow(1.-b,1.65));var ht:float=.18+.82*pow(1.-b,1.5)
   var al:float=_distance_weight*.44*(1.-smoothstep(.24,1.,b))*(.15+.85*smoothstep(0.,.028,b))
   var loc:=_receiver+_normal*.00016
   var ring_basis:=Basis(tangent,_normal,zaxis).scaled_local(Vector3(diameter_scale,ht,diameter_scale))
   _rings[pool].transform=Transform3D(ring_basis,loc);_rim_materials[pool].albedo_color=Color(.83,.91,.94,al);_rings[pool].visible=al>.0007;_last_sample.wave.append([i,b,diameter_scale,ht,al])
