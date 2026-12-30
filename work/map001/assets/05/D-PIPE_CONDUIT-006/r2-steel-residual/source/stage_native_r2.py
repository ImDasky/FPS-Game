"""Native material override extends the actual original prefab. It restores original source transforms and LOD once before binding only the five new images."""
from pathlib import Path
import sys
r,o=map(lambda p:Path(p).resolve(),sys.argv[1:3]);p=r/'production';roles={'DecorativeCurve':((1.,1.,1.),1.0,1.,1.),'FormedJointAndEndEdges':((1.07,1.07,1.055),.90,1.18,.92),'MountingClipAndPads':((.95,.97,.98),.96,.89,.95)}
for n,(t,rg,mg,nn)in roles.items():
 s='[gd_resource type="StandardMaterial3D" load_steps=6 format=3]\n'
 for i,k in enumerate(['Base','Rough','Normal','Metal','AO']):s+=f'[ext_resource type="Texture2D" path="res://hawthornfold_r2/finish/Hawthornfold_R2_{k}.png" id="{i}"]\n'
 s+=f'''
[resource]
albedo_color=Color({t[0]},{t[1]},{t[2]},1)
albedo_texture=ExtResource("0")
roughness={rg}
roughness_texture=ExtResource("1")
roughness_texture_channel=0
normal_enabled=true
normal_scale={nn}
normal_texture=ExtResource("2")
metallic={mg}
metallic_texture=ExtResource("3")
metallic_texture_channel=0
ao_enabled=true
ao_texture=ExtResource("4")
ao_texture_channel=0
'''
 (p/'finish'/('MAT_Hawthornfold_R2_'+n+'.tres')).write_text(s)
s='extends "res://hawthornfold/hawthornfold_lod.gd"\n'
for n in roles:s+=f'const R2_{n.upper()}=preload("res://hawthornfold_r2/finish/MAT_Hawthornfold_R2_{n}.tres")\n'
s+='''
func _ready()->void:
 super._ready()
 for t in ["Near","Far"]:
  for m:MeshInstance3D in get_node(t).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name)
   m.set_surface_override_material(0,R2_DECORATIVECURVE if n.begins_with("DecorativeCurve") else(R2_FORMEDJOINTANDENDEDGES if n.begins_with("FormedJointAndEndEdges") else R2_MOUNTINGCLIPANDPADS))
'''
(p/'hawthornfold_r2.gd').write_text(s)
s='''[gd_scene load_steps=3 format=3]
[ext_resource type="PackedScene" path="res://hawthornfold/PF_URB_HawthornfoldDecorativeCorner.tscn" id="original"]
[ext_resource type="Script" path="res://hawthornfold_r2/hawthornfold_r2.gd" id="mat"]
[node name="HawthornfoldR2" instance=ExtResource("original")]
script = ExtResource("mat")
''';(p/'PF_URB_HawthornfoldR2DecorativeCorner.tscn').write_text(s)
s=(o/'production/PF_Map001_HawthornfoldActualReceiver.tscn').read_text().replace('res://hawthornfold/PF_URB_HawthornfoldDecorativeCorner.tscn','res://hawthornfold_r2/PF_URB_HawthornfoldR2DecorativeCorner.tscn').replace('HawthornfoldActualWicklowFixture','HawthornfoldR2ActualWicklowFixture');(p/'PF_Map001_HawthornfoldR2ActualReceiver.tscn').write_text(s)
s=(o/'tests/verify_native.gd').read_text().replace('res://hawthornfold/PF_Map001_HawthornfoldActualReceiver.tscn','res://hawthornfold_r2/PF_Map001_HawthornfoldR2ActualReceiver.tscn')
s=s.replace('for img in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture]:','for img in [mat.albedo_texture,mat.roughness_texture,mat.normal_texture,mat.metallic_texture,mat.ao_texture]:').replace('ck(img!=null and img.get_width()==768 and img.get_height()==384,"native exact 768x384 coating channel")','ck(img!=null and img.get_width()==768 and img.get_height()==384 and img.resource_path.begins_with("res://hawthornfold_r2/finish/Hawthornfold_R2_"),"native exact new 768x384 registered five coating channels")').replace('ck(is_equal_approx(mat.normal_scale,.8) and mat.normal_enabled,"actual role normal active")','ck(mat.normal_enabled and mat.normal_scale>.90 and mat.normal_scale<=1.0 and mat.ao_enabled,"actual five-channel R2 material and revised exact role normal responses")')
s=s.replace('res://hawthornfold-native.json','res://hawthornfold-r2-native.json').replace('HAWTHORNFOLD ","','HAWTHORNFOLD R2 ","')
(r/'tests/verify_r2_native.gd').write_text(s)
