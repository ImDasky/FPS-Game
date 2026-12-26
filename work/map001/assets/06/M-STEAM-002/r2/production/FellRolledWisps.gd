extends "../../production/FellWisps.gd"
const Upper=preload("FellUpperFold.gd")
const RolledAtlas=preload("TEX_URB_FellRolledUpper_002.png")
func _ready()->void:
 super._ready()
 if not _valid:return
 for i in _parts.size():
  _parts[i].mesh=Upper.make(SHAPE[i])
  _parts[i].custom_aabb=Upper.hulls[SHAPE[i]]
  _mats[i].albedo_texture=RolledAtlas
func _paint()->void:
 super._paint()
 for i in _parts.size():
  var part:=_parts[i]
  if not part.visible or part.get_blend_shape_count()!=2:continue
  var a:float=fposmod((_clock/float(LIFE[i]))+float(OFFSETS[i]),float(BURST[i]))
  if _tier==Tier.STILL:a=[.36,.54][i]
  var modulation:float=clampf(.86+.12*sin((a*1.4+i*.20)*TAU),.72,.98)
  var b:=smoothstep(.40,.76,a)*(1.-smoothstep(.88,1.,a))*(.88 if i%2==0 else modulation)
  var w:=smoothstep(.11,.45,a)*(1.-smoothstep(.64,.97,a))*(1.-b)*modulation
  part.set_blend_shape_value(0,w);part.set_blend_shape_value(1,b)
