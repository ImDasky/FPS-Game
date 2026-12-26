extends Node3D
## Five pooled, deterministic native mesh particles. Separate depth sorting per
## particle, shared ribbon/atlas, no fluid simulation, no GPU emitter, no collision.
const Forms=preload("FellRibbon.gd")
const Preset=preload("FellProfile.gd")
const Atlas=preload("TEX_URB_FellCondensation_Opacity.png")
const LIFE=[3.37,2.83,3.86,3.09,4.13]
const OFFSETS=[.08,.60,.83,.36,.45]
const BURST=[1.16,1.38,1.22,1.43,1.31]
const SHAPE=[0,1,2,0,1]
enum Tier { OFF, MIDDLE, NEAR, STILL }
@export var profile:Preset
@export var reduced_motion:bool=false
@export var follow_viewport_camera:bool=true
var _parts:Array[MeshInstance3D]=[]
var _mats:Array[StandardMaterial3D]=[]
var _tier:int=Tier.OFF
var _clock:float=0.
var _poll:float=0.
var _last_distance:float=INF
var _valid:bool=false
var _last_reduced:bool=false
func _ready()->void:
 _valid=profile!=null and profile.valid()
 if not _valid:set_process(false);return
 for i in 5:
  var p:=MeshInstance3D.new();p.name="FellThread%d"%i;p.mesh=Forms.mesh_for(SHAPE[i])
  p.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;p.gi_mode=GeometryInstance3D.GI_MODE_DISABLED
  var m:=StandardMaterial3D.new();m.resource_name="Fell condensed mist %d"%i
  m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA;m.cull_mode=BaseMaterial3D.CULL_DISABLED
  m.albedo_texture=Atlas;m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
  m.texture_repeat=false;m.roughness=1.;m.metallic_specular=0.;m.backlight_enabled=true;m.backlight=Color(.12,.13,.13,1)
  m.albedo_color=Color(profile.daylight_tint,0.);p.material_override=m;p.visible=false
  add_child(p);_parts.append(p);_mats.append(m)
 _last_reduced=reduced_motion
func update_observer(world_observer:Vector3)->int:
 if not _valid or not world_observer.is_finite():_enter(Tier.OFF);return _tier
 var d:=global_position.distance_to(world_observer);var old_d:=_last_distance;var old_t:=_tier;_last_distance=d
 if reduced_motion:
  _enter(Tier.STILL if d<profile.end_distance else Tier.OFF)
 elif _tier==Tier.NEAR and d<profile.near_distance+profile.hysteresis:
  _enter(Tier.NEAR)
 elif _tier==Tier.MIDDLE and d>=profile.near_distance-profile.hysteresis and d<profile.end_distance+profile.hysteresis:
  _enter(Tier.MIDDLE)
 elif d<profile.near_distance:_enter(Tier.NEAR)
 elif d<profile.end_distance:_enter(Tier.MIDDLE)
 else:_enter(Tier.OFF)
 if _tier!=Tier.OFF and old_t==_tier and absf(old_d-d)>.005:_paint()
 return _tier
func _enter(t:int)->void:
 if _tier==t:return
 _tier=t
 if _valid:_paint()
func set_reduced(value:bool)->void:
 reduced_motion=value;_last_reduced=value
 if is_finite(_last_distance):update_observer(global_position+Vector3.RIGHT*_last_distance)
func _process(dt:float)->void:
 if not _valid:return
 if reduced_motion!=_last_reduced:set_reduced(reduced_motion)
 if follow_viewport_camera:
  _poll-=dt
  if _poll<=0.:
   _poll=.20
   var cam:=get_viewport().get_camera_3d()
   if cam!=null:update_observer(cam.global_position)
   else:_last_distance=INF;_enter(Tier.OFF)
 if _tier==Tier.NEAR or _tier==Tier.MIDDLE:advance(dt)
func advance(dt:float)->void:
 if not _valid or not is_finite(dt) or dt<=0. or not _tier in [Tier.NEAR,Tier.MIDDLE]:return
 _clock+=dt*profile.tempo;_paint()
func _paint()->void:
 for i in _parts.size():
  var p:=_parts[i];var m:=_mats[i]
  if _tier==Tier.OFF or (_tier==Tier.MIDDLE and i>1) or (_tier==Tier.STILL and i>1):
   p.visible=false;continue
  var age:float=fposmod((_clock/float(LIFE[i]))+float(OFFSETS[i]),float(BURST[i]))
  if _tier==Tier.STILL:age=[.36,.54][i]
  if age>=1.:p.visible=false;continue
  var envelope:=smoothstep(0.,.23,age)*(1.-smoothstep(.48,1.,age))
  var amplitude:float=profile.max_opacity*envelope*float([1.,.87,.71,.80,.68][i])
  # The extra three threads are fully transparent by the INWARD tier boundary.
  # Both directions can change pool tier without an already-opaque pop.
  var distance_weight:=1.-smoothstep(profile.end_distance-2.5,profile.end_distance,_last_distance)
  if i>1:distance_weight*=1.-smoothstep(profile.near_distance-2.*profile.hysteresis,profile.near_distance-profile.hysteresis,_last_distance)
  amplitude*=distance_weight
  if _tier==Tier.STILL:amplitude*=.52
  var rootpoint:Vector3=profile.local_socket_a if i%2==0 else profile.local_socket_b
  var k:float=i*.83;var lift:=age*(.071+.012*(i%3))+.047*age*age
  var sweep:float=profile.drift_scale*(.024*age+.067*age*age)
  var dx:=sweep+.013*age*sin(k+age*TAU)
  var dz:float=(.009+.009*(i%3))*age+.019*age*sin(k+.78*age*TAU)
  var scale_x:float=(.31+.67*age+.31*smoothstep(.47,.93,age))*(.91+.05*(i%3))
  var scale_y:float=.46+.56*smoothstep(0.,.80,age)
  p.transform=Transform3D(Basis(Vector3.UP,(i-2)*.44+.35*age).scaled_local(Vector3(scale_x,scale_y,scale_x)),rootpoint+Vector3(dx,lift,dz))
  m.albedo_color=Color(profile.daylight_tint,amplitude)
  p.visible=amplitude>.0001
