"""Produce local native StandardMaterial3D instances from pinned untouched canonical receiver materials; preserve exact real photo paths and native projection parameters."""
from pathlib import Path
import argparse,json,hashlib,re
a=argparse.ArgumentParser();a.add_argument('--r1',type=Path,required=True);a.add_argument('--r2',type=Path,required=True);a.add_argument('--stock-native',type=Path,required=True);k=a.parse_args()
r=k.r2;prod=r/'production';m=prod/'materials';m.mkdir(parents=True,exist_ok=True);s=json.loads((r/'source/material-profile.json').read_text());pin=json.loads((k.r1/'source/shared-dependency-register.json').read_text())
aliases={"Limestone":"MAT_URB_Curb_Limestone","CastSlab":"MAT_URB_Sidewalk_ConcreteShared","CurbJoint":"MAT_URB_Curb_Joint","WalkJoint":"MAT_URB_Sidewalk_Joint"}
new={};proof={}
def sha(b):return hashlib.sha256(b).hexdigest()
def setprop(txt,n,v):
 line=n+' = '+v
 pattern=r'^'+re.escape(n)+r' = .*?$'
 if re.search(pattern,txt,re.M):return re.sub(pattern,line,txt,flags=re.M)
 return txt.rstrip()+'\n'+line+'\n'
for role,alias in aliases.items():
 f=k.stock_native/(alias+'.tres');b=f.read_bytes();assert sha(b)==pin['shared_native_host'][alias+'.tres']['sha256'];src=b.decode()
 q=s['states']['R2'][role];c=', '.join(str(x)for x in q['albedo_color'])+', 1.0';txt=setprop(src,'albedo_color','Color('+c+')')
 for key in ['normal_scale','roughness','metallic_specular']:txt=setprop(txt,key,str(float(q[key])))
 n='BriarmereR2_'+role+'.tres';p=m/n;p.write_text(txt);assert re.findall(r'^\[ext_resource.*?\]$',src,re.M)==re.findall(r'^\[ext_resource.*?\]$',txt,re.M)
 assert all(re.findall(r'^'+re.escape(kk)+r' = .*?$',src,re.M)==re.findall(r'^'+re.escape(kk)+r' = .*?$',txt,re.M)for kk in ['uv1_scale','uv1_triplanar','uv1_world_triplanar','texture_repeat','ao_enabled','ao_texture_channel','metallic','roughness_texture_channel','normal_enabled'])
 new[role]=n;proof[role]={'source_material_alias':alias+'.tres','source_sha256':sha(b),'new_material_sha256':sha(p.read_bytes()),'original_texture_refs_unchanged':True,'uv_triplanar_repeat_projection_ao_unchanged':True,'new_parameters':q}
text=(k.r1/'production/briarmere_lod.gd').read_text()
for role,alias in aliases.items():text=text.replace('preload("res://'+alias+'.tres")','preload("res://briarmere/materials/'+new[role]+'")')
(prod/'briarmere_lod.gd').write_text(text)
# Same R1 physical fixture composition. Adapter optional, only receiver instances inside explicit review scene, no mutation of resource assets.
fixture=(k.r1/'production/PF_Map001_Briarmere_Matched_Terminals.tscn').read_text();fixture=fixture.replace('load_steps=5','load_steps=6').replace('[node name="BriarmereQuarterTurnTerminals" type="Node3D"]','[ext_resource type="Script" path="res://briarmere/optional_terminal_material_adapter.gd" id="material_adapter"]\n\n[node name="BriarmereQuarterTurnTerminals" type="Node3D"]\nscript = ExtResource("material_adapter")')
(prod/'PF_Map001_Briarmere_Matched_Terminals.tscn').write_text(fixture)
adapter='''extends Node3D
@export var apply_matching_terminal_materials:bool=true
const VARIANTS={
'''+''.join(' "res://'+alias+'.tres": preload("res://briarmere/materials/'+new[role]+'"),\n'for role,alias in aliases.items())+'''}
func _ready()->void:
 if not apply_matching_terminal_materials:return
 for receiver in [$EntryNeighbor,$ExitNeighbor]:
  for m:MeshInstance3D in receiver.find_children("*","MeshInstance3D",true,false):
   for i in range(m.mesh.get_surface_count()):
    var original=m.get_surface_override_material(i)
    if original and VARIANTS.has(original.resource_path):
     m.set_surface_override_material(i,VARIANTS[original.resource_path])
'''
(prod/'optional_terminal_material_adapter.gd').write_text(adapter)
(r/'evidence/native-local-material-delta.json').write_text(json.dumps({'material_variants':proof,'original_R1_GLBs_not_rewritten':True,'original_R1_fixture_geometry_nodes_transforms_and_stock_scene_paths_retained':True,'optional_receiver_adapter_scoped_to_fixture_children':True},indent=2)+'\n')
