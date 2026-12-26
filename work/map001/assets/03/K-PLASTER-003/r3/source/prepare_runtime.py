#!/usr/bin/env python3
"""Bind existing authored fields as engine-native material resources and an editable Godot witness."""
from pathlib import Path
import shutil,sys
src=Path(__file__).resolve().parent; out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
for n in ['BaseColor','AO_Rough_Wear','NormalPhysical','NormalFlat','MeshHeight']:
 shutil.copyfile(src/'fields'/('Farrow_'+n+'.png'),out/('Farrow_'+n+'.png'))
for kind,normal in [('Physical','NormalPhysical'),('Flat','NormalFlat')]:
 s='[gd_resource type="StandardMaterial3D" format=3]\n\n'
 for i,f in enumerate(['BaseColor','AO_Rough_Wear',normal],1):s+=f'[ext_resource type="Texture2D" path="Farrow_{f}.png" id="{i}"]\n'
 s+='\n[resource]\nresource_name = "Farrow / '+kind+'"\nalbedo_texture = ExtResource("1")\nmetallic = 0.0\nmetallic_specular = 0.36\nroughness = 1.0\nroughness_texture = ExtResource("2")\nroughness_texture_channel = 1\nao_enabled = true\nao_light_affect = 0.0\nao_texture = ExtResource("2")\nao_texture_channel = 0\nnormal_enabled = true\nnormal_scale = 1.0\nnormal_texture = ExtResource("3")\ntexture_filter = 4\n'
 (out/('MAT_URB_FarrowCement_003_'+kind+'.tres')).write_text(s)
(out/'PF_URB_FarrowCement_003_Witness.tscn').write_text('[gd_scene format=3]\n\n[ext_resource type="Script" path="FarrowFinishPanel.gd" id="1"]\n\n[node name="Farrow384mmPhysicalWitness" type="MeshInstance3D"]\nscript = ExtResource("1")\n')
shutil.copyfile(src/'FarrowFinishPanel.gd',out/'FarrowFinishPanel.gd')
