extends Node3D
const Forms=preload("VarrisPlaqueForms.gd")
const LensInk=preload("MAT_URB_Varris_AmberBackprint_002.tres")
@export_range(0.,3.,.01) var level=0.8:
 set(v):
  level=clampf(v,0.,3.)
  if is_instance_valid(printed):printed.set_shader_parameter("illumination",level)
var printed:ShaderMaterial
static func finish(name:String,c:Color,rough:float,spec:float)->StandardMaterial3D:
 var m=StandardMaterial3D.new();m.resource_name=name;m.albedo_color=c;m.roughness=rough;m.metallic_specular=spec;return m
func piece(nam:String,mat:Material,w:float,h:float,r:float,b:float,f:float,bevel:float):
 var v=MeshInstance3D.new();v.name=nam;v.mesh=Forms.closed_form(w,h,r,b,f,bevel,.078);v.material_override=mat;v.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;add_child(v);return v
func _ready():
 printed=LensInk.duplicate();printed.set_shader_parameter("illumination",level)
 piece("BrushedCarrier",finish("Dark baked carrier",Color(.058,.054,.050),.54,.38),.424,.156,.009,0.,.006,.00065)
 piece("OpalBackprint",printed,.418,.150,.0078,.006,.007,.00022)
 var lens=finish("Clear faced turned PMMA edge",Color(.96,.97,.98,.036),.104,.53)
 lens.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA;lens.clearcoat_enabled=true;lens.clearcoat=.78;lens.clearcoat_roughness=.099;lens.cull_mode=BaseMaterial3D.CULL_BACK
 # Printed pigment is beneath 1.5mm of physical cover, not the same optical surface.
 piece("ProtectiveCover",lens,.419,.151,.0080,.00715,.00865,.00038)
