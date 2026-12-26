extends RefCounted
const Bead=preload("NerisMeniscus.gdshader")
const Crest=preload("NerisOpenCrest.gdshader")
static func make(ring:bool)->ShaderMaterial:
 var m:=ShaderMaterial.new();m.shader=Crest if ring else Bead
 m.resource_name="Neris clear open crest" if ring else "Neris clear refracted bead"
 m.set_shader_parameter("visibility_weight",0.)
 m.render_priority=1 if ring else 0
 return m
