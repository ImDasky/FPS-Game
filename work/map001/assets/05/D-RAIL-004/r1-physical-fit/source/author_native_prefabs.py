"""Original R1 inert decorative static game rail, native source material aliases and exact matching physical kit scenes."""
from pathlib import Path
import sys,json,hashlib,re,math,shutil
r,stock=map(Path,sys.argv[1:3]);p=r/'production';d=json.loads((r/'source/shared-dependencies.json').read_text());base=stock.read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest();blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
assert len(base)==d['canonical_zinc_material']['bytes'] and blob(base)==d['canonical_zinc_material']['git_blob']
records={}
for role,q in d['material_profiles'].items():
 if role=='TubeZinc':continue
 s=base.decode();c=', '.join(str(v)for v in q['albedo_tint'])+', 1.0';s=s.replace('albedo_texture = ExtResource("1")','albedo_color = Color('+c+')\nalbedo_texture = ExtResource("1")')
 for k,v in [('roughness',q['roughness_multiplier']),('normal_scale',q['normal_scale'])]:
  s=re.sub(r'^'+k+r' = .*?$',k+' = '+str(float(v)),s,flags=re.M)
 f=p/'materials'/('Hollinwick'+role+'.tres');f.write_text(s);assert re.findall(r'^\[ext_resource.*$',base.decode(),re.M)==re.findall(r'^\[ext_resource.*$',s,re.M);records[role]={'sha256':sha(f.read_bytes()),'canonical_original_source_blob':blob(base),'actual_variant_profile':q}
(r/'evidence/canonical-native-material-profile.json').write_text(json.dumps({'canonical_shared_zinc_source_exact_blob':blob(base),'local_variants':records,'all_original_shared_texture_refs_retained':True},indent=2)+'\n')
gd='''extends Node3D
const TUBE=preload("res://MAT_URB_Zinc_Weathered_001.tres")
const CAST=preload("res://hollinwick/materials/HollinwickCastFittingZinc.tres")
const HARD=preload("res://hollinwick/materials/HollinwickHardwareZinc.tres")
func _ready()->void:
 var near_mesh={}
 for tier in ["Near","Far"]:
  for m:MeshInstance3D in get_node(tier).find_children("*","MeshInstance3D",true,false):
   var n=String(m.name);var role="CastFittingZinc" if n.begins_with("CastFittingZinc")else("HardwareZinc"if n.begins_with("HardwareZinc")else"TubeZinc")
   for i in m.mesh.get_surface_count():m.set_surface_override_material(i,TUBE if role=="TubeZinc"else(CAST if role=="CastFittingZinc"else HARD))
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   if tier=="Near":
    near_mesh[role]=m;m.visibility_range_end=16.0
   else:
    m.visibility_range_begin=16.0
    if near_mesh.has(role):
     var a:MeshInstance3D=near_mesh[role];var bb=a.mesh.get_aabb().merge(m.mesh.get_aabb());a.custom_aabb=bb;m.custom_aabb=bb
'''
(p/'hollinwick_lod.gd').write_text(gd)
for part,name in [('Panel','PF_URB_HollinwickDoubleTube2m'),('Terminal','PF_URB_HollinwickClosingPost'),('StartCaps','PF_URB_HollinwickStartCaps')]:
 collider=part!='StartCaps'
 text=f'''[gd_scene load_steps={5 if collider else 4} format=3]
[ext_resource type="PackedScene" path="res://hollinwick/Hollinwick{part}-Near.glb" id="near"]
[ext_resource type="PackedScene" path="res://hollinwick/Hollinwick{part}-Far.glb" id="far"]
[ext_resource type="Script" path="res://hollinwick/hollinwick_lod.gd" id="script"]
'''
 if collider:text+='[sub_resource type="BoxShape3D" id="art_proxy"]\nsize = '+('Vector3(2.068, 0.951, 0.068)'if part=='Panel'else'Vector3(0.068, 0.951, 0.068)')+'\n'
 text+=f'''[node name="Hollinwick{part}" type="Node3D"]
script = ExtResource("script")
[node name="Near" parent="." instance=ExtResource("near")]
[node name="Far" parent="." instance=ExtResource("far")]
'''
 if collider:
  text+='''[node name="SimplifiedStaticArtCollider" type="StaticBody3D" parent="."]
collision_layer = 1
collision_mask = 0
[node name="Shape" type="CollisionShape3D" parent="SimplifiedStaticArtCollider"]
position = '''+('Vector3(1, 0.4755, 0)'if part=='Panel'else'Vector3(0, 0.4755, 0)')+'\nshape = SubResource("art_proxy")\n'
 if part=='Panel':text+='[node name="NextSharedPost" type="Marker3D" parent="."]\nposition = Vector3(2, 0, 0)\n'
 (p/(name+'.tscn')).write_text(text)
text='''[gd_scene load_steps=5 format=3]
[ext_resource type="PackedScene" path="res://hollinwick/PF_URB_HollinwickDoubleTube2m.tscn" id="rail"]
[ext_resource type="PackedScene" path="res://hollinwick/PF_URB_HollinwickClosingPost.tscn" id="post"]
[ext_resource type="PackedScene" path="res://hollinwick/PF_URB_HollinwickStartCaps.tscn" id="caps"]
[ext_resource type="PackedScene" path="res://D-SIDEWALK-001.tscn" id="walk"]
[node name="HollinwickActualOriginalSidewalkAssembly" type="Node3D"]
'''
for i,z in enumerate([4,0,-4]):text+=f'[node name="OriginalWalk{i}" parent="." instance=ExtResource("walk")]\nposition = Vector3(0,0,{z})\n'
for i,z in enumerate([-.25,-2.25,-4.25]):
 ref='post'if i==2 else'rail';text+=f'[node name="RailGrid{i}" parent="." instance=ExtResource("{ref}")]\nposition = Vector3(1.65,0.1,{z})\nrotation = Vector3(0,{math.pi/2},0)\n'
text+=f'[node name="StartCaps" parent="." instance=ExtResource("caps")]\nposition = Vector3(1.65,0.1,-0.25)\nrotation = Vector3(0,{math.pi/2},0)\n'
(p/'PF_Map001_Hollinwick_Original_Sidewalk_Terminals.tscn').write_text(text)
shutil.copyfile(r/'evidence/Hollinwick-source-register.json',p/'Hollinwick-source-register.json')
