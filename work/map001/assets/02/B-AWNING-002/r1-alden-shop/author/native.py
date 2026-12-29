"""Native original passive Alden game-only canopy. Exact original registered metal donors and metric mounting interface; no structural engineering."""
from pathlib import Path
from PIL import Image
import json,hashlib,numpy as np
from geometry import R,P,A,O,make
base='Map001/Props/B-AWNING-002/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,q in stock.items():
 f=P/q['godot_path'];assert hashlib.sha256(f.read_bytes()).hexdigest()==q['sha256'];dep[n]=q['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,a):
 p=A/'textures'/(n+'.png');Image.fromarray(a).save(p);return base+'textures/'+p.name
def tint(c,a):
 p=np.asarray(Image.open(P/dep['TEX_URB_Zinc_Weathered_001_BaseColor.png']).convert('RGB'),dtype=float);v=p@np.array([.2126,.7152,.0722]);return np.uint8(np.clip(np.array(c)+(v-v.mean())[:,:,None]*a,0,255).round())
paint=tx('Alden_SlateGreen_RegisteredMetalPaint_BaseColor',tint([47,66,61],.96))
graphite=tx('Alden_DarkGraphite_Frame_BaseColor',tint([33,40,36],.75))
zinc=tx('Alden_MutedGalvanized_Return_BaseColor',tint([136,139,133],.93))
raw=np.asarray(Image.open(P/dep['Fenwick_ReturnedZinc_Roughness.png']).convert('L'),dtype=float)/255.
rough=tx('Alden_SatinPaint_RegisteredRoughness',np.uint8(np.clip(.62+(raw-.41)*.61,0,1)*255.+.5))
d=lambda n:dep[n]
roles={'paint':dict(base=paint,rough=rough,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),roughscale=1.,normalscale=.22,metal=0.),
 'trim':dict(base=graphite,rough=rough,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),roughscale=1.,normalscale=.21,metal=0.),
 'under':dict(base=zinc,rough=d('Fenwick_ReturnedZinc_Roughness.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),metal=1.,roughscale=1.,normalscale=.30)}
for role,q in roles.items():
 keys=[k for k in ['base','normal','rough','metalmap']if k in q]
 out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "Alden | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_Alden_{role}.tres').write_text('\n'.join(out)+'\n')
(O/'finishes.json').write_text(json.dumps({'roles':roles,'source_qualifier':'Existing exact registered project zinc finish maps; newly authored controlled slate green, graphite and muted galvanized color derivatives and calibrated satin roughness. No new independent scan or commercial-game material claimed. No random noise used.'},indent=2)+'\n')
P.joinpath('project.godot').write_text('config_version=5\n[application]\nconfig/name="Alden original static decorative canopy validation"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n')
parts=make('Far');ext=[];shapes=[];nodes=[]
for role in roles:
 for tier in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Alden_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]')
 ext.append('[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Alden_'+role+'.tres" id="S_'+role+'"]')
 vv=[]
 for p in parts:
  if p.role==role:
   v,f,*_=p.compute();vv+=v[f].reshape(-1,3).tolist()
 shapes+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+role+'"]','data = PackedVector3Array('+', '.join('%.6f, %.6f, %.6f'%tuple(x)for x in vv)+')','backface_collision = true','']
 nodes+=['[node name="Shape_'+role+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+role+'")','']
out=['[gd_scene load_steps='+str(1+len(roles)*4)+' format=3]','']+ext+['']+shapes+['[node name="AldenShopFormedCanopy" type="Node3D"]','metadata/asset_id = "B-AWNING-002"','metadata/wall_mount_interface = "X-centered 2m nominal bay; origin at upper rear wall datum, +Z exterior. Local wall face z=0. Reference mount measured 2.90m for Wicklow native upper backing."','metadata/scope = "Passive decorative static game prop only; no real world structure/load, safety, moving fabric or gameplay design."','']
for tier in ('Near','Far'):
 for role in roles:
  out+=['[node name="'+tier+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+tier+'_'+role+'")','material_override = ExtResource("S_'+role+'")','custom_aabb = AABB(-0.940, -0.390, 0, 1.88, 0.455, 0.785)','visibility_range_begin = '+str(0. if tier=='Near'else 8.0),'visibility_range_end = '+str(8.0 if tier=='Near'else 65.0),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nodes
(A/'PF_AldenShopFormedCanopy.tscn').write_text('\n'.join(out)+'\n')
# Generate collision-only receiver exactly from the two original native shape bodies, no recreated fake facade.
rec=json.loads((O/'registered-wall-receiver.json').read_text());s=['[gd_scene load_steps=3 format=3]','']
for name,q in rec['components'].items():s+=['[sub_resource type="'+q['type']+'" id="'+name+'"]',q['original_values'],'']
s+=['[node name="ExactWicklowCollisionReceiver" type="StaticBody3D"]','collision_layer = 2','collision_mask = 2','metadata/source_scope = "Two exact original native A-WALL-008 source collision shapes, not visual architecture geometry."','']
for name,q in rec['components'].items():s+=['[node name="'+name+'" type="CollisionShape3D" parent="."]','position = Vector3('+', '.join(map(str,q['position_xyz']))+')','shape = SubResource("'+name+'")','']
P.joinpath('PF_ExactWicklowCollisionReceiver.tscn').write_text('\n'.join(s)+'\n')
print('Alden native scene and independent actual registered source receiving collision fixture')
