from pathlib import Path
import sys
p=Path(sys.argv[1]);p.mkdir(exist_ok=True,parents=True)
for role,local,scale in [('SharedIron','false','1,1'),('AccessibleFace','true','1.203125,0.828125'),('ProtectedReturn','false','1,1')]:
 lines=['[gd_resource type="ShaderMaterial" format=3]','','[ext_resource type="Shader" path="MerrowOxidizedIron.gdshader" id="1"]']
 for i,name in enumerate(['Merrow_Skin_BaseColor.png','Merrow_Skin_AO_Rough_Metal.png','Merrow_Skin_NormalGL.png','Merrow_Local_Crest_Shelter.png']):
  # The reusable master and the sheltered side genuinely share only the global three texture handles.
  if i==3 and local=='false':continue
  lines+=['[ext_resource type="Texture2D" path="'+name+'" id="'+str(i+2)+'"]']
 lines+=['','[resource]','resource_name = "Merrow cast iron / '+role+'"','shader = ExtResource("1")','shader_parameter/oxide_pigment = ExtResource("2")','shader_parameter/ao_rough_metal = ExtResource("3")','shader_parameter/molding_normal = ExtResource("4")']
 if local=='true':lines+=['shader_parameter/local_crest_mask = ExtResource("5")']
 lines+=['shader_parameter/use_local_crest = '+local,'shader_parameter/tiles_per_uv = Vector2('+scale+')','shader_parameter/accessible_contact = 0.0','shader_parameter/exposure_gain = 0.86','shader_parameter/exposed_iron_linear = Vector3(0.51,0.49,0.46)']
 (p/('MAT_URB_Merrow_'+role+'.tres')).write_text('\n'.join(lines)+'\n')
(p/'PF_URB_MerrowIron_005.tscn').write_text('[gd_scene format=3]\n\n[ext_resource type="Script" path="MerrowCastWitness.gd" id="1"]\n\n[node name="Merrow_005_Cast_Wainscot_Sample" type="MeshInstance3D"]\nscript = ExtResource("1")\n')
