"""Separate inherited Aldwych material/paint-film master revision, old R1.1 exact wood substrate, hardware and seats unchanged."""
from pathlib import Path
import json,sys,hashlib,shutil,math
D=Path(__file__).resolve().parents[1];N=D/'native';stock,host=map(Path,sys.argv[1:]);assert not host.exists();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();L=json.loads((D/'source/existing-stock-lock.json').read_text());assert all(sha(stock/p)==e['sha256']for p,e in L['files'].items())
for p in stock.rglob('*'):
 if not p.is_file():continue
 q=p.relative_to(stock)
 if '.godot' in q.parts or p.suffix=='.log':continue
 dst=host/q;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
j=json.loads((N/'geometry.json').read_text())
mat='''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-003/textures/Wood092_Color.png" id="col"]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-003/textures/Wood092_NormalGL.png" id="nrm"]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-003/textures/Wood092_Roughness.png" id="rgh"]
[resource]
resource_name = "Aldwych authored matte weathered grey-green exterior paint film on authentic original timber"
albedo_color = Color(0.24,0.52,0.41,1)
albedo_texture = ExtResource("col")
metallic = 0.0
roughness = 1.0
roughness_texture = ExtResource("rgh")
roughness_texture_channel = 0
normal_enabled = true
normal_texture = ExtResource("nrm")
normal_scale = 0.28
texture_repeat = true
'''
m='MAT_URB_AldwychWeatheredPaintFilm_001.tres';(N/m).write_text(mat)
s='''[gd_scene format=3]
[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/MutedStain/PF_URB_AldwychStationaryMutedPair_001.tscn" id="base"]
'''
s+=f'[ext_resource type="Material" path="{m}" id="paint"]\n'
for tier in ['Near','Far']:s+=f'[ext_resource type="Mesh" path="{j["roles"][tier]["file"]}" id="{tier}"]\n'
s+='[node name="AldwychWeatheredPaintFilmMaster001" instance=ExtResource("base")]\nmetadata/usage = "Original stationary exact native Aldwych muted timber substrate/hardware/seat; additional thin authored exterior paint film only. No operational shutter or gameplay."\n'
for tier in ['Near','Far']:s+=f'[node name="PaintFilm" type="MeshInstance3D" parent="{tier}" index="3"]\nmesh = ExtResource("{tier}")\nmaterial_override = ExtResource("paint")\nvisibility_range_{"end"if tier=="Near"else"begin"} = 12.0\n'
pf='PF_URB_AldwychWeatheredPaintFilmMaster_001.tscn';(N/pf).write_text(s);dest=host/'assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/PaintFilmMaster';dest.mkdir(parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.import','.tscn','.tres']:shutil.copy2(p,dest/p.name)
original=host/'PF_AldwychMutedActualRidgemereReceiver_001.tscn';txt=original.read_text()
# Exact old actual receiver and matching native camera transforms. Add diagnostic macro camera at actual modeled peel.
probe=max(j['actual_peel_probes'],key=lambda p:p['actual_peel_length_mm']*p['actual_peel_depth_mm']);P=probe['actual_underlying_point_world_local_m'];norm=probe['normal'];at=[P[i]+norm[i]*.20+(.025 if i==0 else .018 if i==1 else 0)for i in range(3)];tgt=P;d=[tgt[i]-at[i]for i in range(3)];rot=(math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0.)
vv=lambda q:'Vector3('+','.join(str(round(v,9))for v in q)+')'
txt+=f'[node name="PeelEye" type="Camera3D" parent="."]\nposition = {vv(at)}\nrotation = {vv(rot)}\nfov = 41.0\nnear = 0.015\nfar = 12.0\n'
old_resource='res://assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/MutedStain/PF_URB_AldwychStationaryMutedPair_001.tscn';new_resource='res://assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/PaintFilmMaster/'+pf;assert txt.count(old_resource)==1
for name,body in [('PF_AldwychWeatheredMasterOriginalControl_001.tscn',txt),('PF_AldwychWeatheredMasterActualReceiver_001.tscn',txt.replace(old_resource,new_resource))]:
 (D/'fixtures'/name).write_text(body);(host/name).write_text(body)
(D/'checks/selected_macro_actual_peel.json').write_text(json.dumps({'probe':probe,'camera_position':at,'camera_rotation':rot,'scope':'Same added native camera to old and new actual fixture; previous original camera transforms unchanged.'},indent=2)+'\n')
print('staged',len(L['files']),'exact source files and two new film meshes, single actual matte finish')
