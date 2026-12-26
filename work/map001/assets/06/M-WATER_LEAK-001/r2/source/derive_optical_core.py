"""Deterministic material-interface patch against preserved R1; never changes R1."""
from pathlib import Path
import hashlib
r=Path(__file__).resolve().parents[1];old=r.parent/'production';src=(old/'NerisAfterdrop.gd').read_text();gate=(r.parent/'inspection/neris_gate.gd').read_text()
assert hashlib.sha256(src.encode()).hexdigest()=='e7d36184def3ce623ce029596140cc9938cf84cf963bdcda858cc42bd16974f7'
assert hashlib.sha256(gate.encode()).hexdigest()=='29e1b9b64ced62880501a4ad4b48251bb804774025d161a7ee08ed0fea193c94'
def once(s,a,b):assert s.count(a)==1,a;return s.replace(a,b)
src=once(src,'preload("NerisWaterForms.gd")','preload("../../production/NerisWaterForms.gd")\nconst ClearOptics=preload("NerisClearOptics.gd")');src=once(src,'_rim_materials:Array[StandardMaterial3D]','_rim_materials:Array[ShaderMaterial]')
lo=src.index('static func _material(');hi=src.index('func _piece(',lo);src=src[:lo]+'static func _material(ring:bool)->ShaderMaterial:return ClearOptics.make(ring)\n'+src[hi:]
src=once(src,'var fluid:=_bead.material_override as StandardMaterial3D;fluid.albedo_color=Color(.83,.91,.94,.63*_distance_weight)','var fluid:=_bead.material_override as ShaderMaterial;fluid.set_shader_parameter("visibility_weight",_distance_weight)')
src=once(src,'_rim_materials[pool].albedo_color=Color(.83,.91,.94,al)','_rim_materials[pool].set_shader_parameter("visibility_weight",al/.44)')
(r/'production/NerisAfterdropR2.gd').write_text(src)
ss=(old/'PF_URB_Neris_EaveAfterdrop_001.tscn').read_text().replace('NerisAfterdrop.gd','NerisAfterdropR2.gd').replace('NerisEaveAfterdrop001','NerisEaveAfterdrop001R2')
(r/'production/PF_URB_Neris_EaveAfterdrop_001_R2.tscn').write_text(ss)
# The inherited gate captures the old timeline parameter, not transmission
# opacity; rescale stored envelope values accordingly (no change to checks).
gate=once(gate,'(x.material_override as StandardMaterial3D).albedo_color.a','float((x.material_override as ShaderMaterial).get_shader_parameter("visibility_weight"))*(.44 if str(x.name).begins_with("TwinnedWave") else .63)')
gate=once(gate,'/production/PF_URB_Neris_EaveAfterdrop_001.tscn','/r2/production/PF_URB_Neris_EaveAfterdrop_001_R2.tscn')
(r/'inspection/neris_gate_r2.gd').write_text(gate)
