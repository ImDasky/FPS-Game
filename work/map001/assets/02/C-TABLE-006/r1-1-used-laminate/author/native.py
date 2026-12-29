"""Original passive shop breakroom furniture materials and source-native assembly. Exact inherited registered stock, no engineering rating or gameplay."""
from pathlib import Path
from PIL import Image
import json,hashlib,numpy as np
from geometry import R,P,A,O,make
base='Map001/Props/C-TABLE-006/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,q in stock.items():
 f=P/q['godot_path'];assert hashlib.sha256(f.read_bytes()).hexdigest()==q['sha256'];dep[n]=q['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
from laminate_wear import return_value as used
def tx(n,a):
 p=A/'textures'/(n+'.png');Image.fromarray(a).save(p);return base+'textures/'+p.name
def tint(n,col,amp):
 a=np.asarray(Image.open(P/dep[n]).convert('RGB'),dtype=float);v=a@np.array([.2126,.7152,.0722]);return np.uint8(np.clip(np.array(col)+(v-v.mean())[:,:,None]*amp,0,255).round())
cream=tx('Linton_WarmIvory_RegisteredPressedLaminate_BaseColor',tint('Elsen_PressedSheet_BaseColor.png',[178,168,145],1.35))
board=tx('Linton_WarmPressedBoard_BaseColor',tint('Elsen_PressedSheet_BaseColor.png',[115,93,72],1.62))
frame=tx('Linton_CharcoalGreen_RegisteredMetalPaint_BaseColor',tint('TEX_URB_Zinc_Weathered_001_BaseColor.png',[42,51,46],.88))
zinc=tx('Linton_MutedUnderseatMetal_BaseColor',tint('TEX_URB_Zinc_Weathered_001_BaseColor.png',[125,130,124],.92))
packed=np.asarray(Image.open(P/dep['Elsen_PressedSheet_ARH.png']).convert('RGB'))
rough=tx('Linton_Laminate_ActualRegisteredRoughness',packed[:,:,1].copy());ao=tx('Linton_Laminate_ActualRegisteredAO',packed[:,:,0].copy())
raw=np.asarray(Image.open(P/dep['Fenwick_ReturnedZinc_Roughness.png']).convert('L'),dtype=float)/255.
roughframe=tx('Linton_SatinFrame_RegisteredRoughness',np.uint8(np.clip(.59+(raw-.41)*.60,0,1)*255.+.5))
d=lambda n:dep[n]
roles={
 'laminate':dict(base=used['base'],rough=used['rough'],normal=used['normal'],ao=used['ao'],metal=0.,roughscale=.94,normalscale=.42),
 'board':dict(base=board,rough=rough,normal=d('Elsen_PressedSheet_NormalGL.png'),ao=ao,metal=0.,roughscale=1.25,normalscale=.55),
 'edge':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.30),
 'frame':dict(base=frame,rough=roughframe,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.23),
 'zinc':dict(base=zinc,rough=d('Fenwick_ReturnedZinc_Roughness.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.30)}
for role,q in roles.items():
 keys=[k for k in ['base','normal','rough','metalmap','ao']if k in q]
 out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "Linton | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 if 'ao'in q:out+=['ao_enabled = true','ao_texture = ExtResource("ao")','ao_texture_channel = 0']
 (A/'materials'/f'MAT_Linton_{role}.tres').write_text('\n'.join(out)+'\n')
(O/'finishes.json').write_text(json.dumps({'roles':roles,'source_qualifier':'Exact actual previously registered pressed-sheet, metal and elastomer project stock. Original restrained unique worn laminate on exact prior source, original pressed underside/paint and muted metal derivatives. Top unique metric original ring residue/scuff mask; rough/AO derived from exact registered ARH. No extra photogrammetry or commercial game source claim. No random noise substitution.'},indent=2)+'\n')
P.joinpath('project.godot').write_text('config_version=5\n[application]\nconfig/name="Linton shop breakroom original static asset validation"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n')
parts=make('Far');ext=[];shapes=[];nodes=[]
for role in roles:
 for tier in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Linton_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]')
 ext.append('[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Linton_'+role+'.tres" id="S_'+role+'"]')
 vv=[]
 for q in parts:
  if q.role==role and '_Molded_Runner_Shoe_'not in q.name:
   v,f,*_=q.compute();vv+=v[f].reshape(-1,3).tolist()
 shapes+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+role+'"]','data = PackedVector3Array('+', '.join('%.6f, %.6f, %.6f'%tuple(a)for a in vv)+')','backface_collision = true','']
 nodes+=['[node name="Shape_'+role+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+role+'")','']
# Four molded soles are closed solid convex external forms. Exact Far source vertices produce robust ray/shape collision on grade rather than numerical shared concave triangle seams.
for q in parts:
 if '_Molded_Runner_Shoe_'in q.name:
  tag=q.name.replace('_Molded_Runner_Shoe_','_')
  v,_,*_=q.compute()
  shapes+=['[sub_resource type="ConvexPolygonShape3D" id="C_Shoe_'+tag+'"]','points = PackedVector3Array('+', '.join('%.6f, %.6f, %.6f'%tuple(a)for a in v)+')','']
  nodes+=['[node name="Shoe_'+tag+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_Shoe_'+tag+'")','']
out=['[gd_scene load_steps='+str(1+len(roles)*4+4)+' format=3]','']+ext+['']+shapes+['[node name="LintonShopBreakroomTable" type="Node3D"]','metadata/asset_id = "C-TABLE-006"','metadata/scope = "Original passive static breakroom table with actual laminated layers and continuous bent support loops; no structural/load, real-world or gameplay engineering."','']
for tier in ('Near','Far'):
 for role in roles:
  out+=['[node name="'+tier+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+tier+'_'+role+'")','material_override = ExtResource("S_'+role+'")','custom_aabb = AABB(-0.49, 0, -0.33, 0.98, 0.750, 0.66)','visibility_range_begin = '+str(0. if tier=='Near'else 6.5),'visibility_range_end = '+str(6.5 if tier=='Near'else 40.0),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nodes
(A/'PF_LintonShopBreakroomTable.tscn').write_text('\n'.join(out)+'\n')
# Same real native Rowan baked source body and original box size/position, diagnostic collision masks separated.
orig=json.loads((O/'registered-rowan-receiver.json').read_text());mesh=orig['original_sources'][1]
f=P/'assets/map001/architecture/A-FLOOR-001'/mesh['filename'];assert hashlib.sha256(f.read_bytes()).hexdigest()==mesh['sha256']
rec=['[gd_scene load_steps=3 format=3]','[ext_resource type="Mesh" path="res://assets/map001/architecture/A-FLOOR-001/'+mesh['filename']+'" id="actual"]','[sub_resource type="BoxShape3D" id="proxy"]','size = Vector3(2, 0.15, 2)','[node name="ExactOriginalRowanFloorReceiver" type="StaticBody3D"]','collision_layer = 2','collision_mask = 0','metadata/scope = "Exact original Rowan baked near mesh and original grade proxy, diagnostic receiver not new floor."','[node name="ActualNearFloorVisual" type="MeshInstance3D" parent="."]','mesh = ExtResource("actual")','[node name="NominalWalkingSurface" type="CollisionShape3D" parent="."]','position = Vector3(1, -0.075, 1)','shape = SubResource("proxy")']
P.joinpath('PF_ExactRowanReceiver.tscn').write_text('\n'.join(rec)+'\n')
print('Linton original native scene and exact prior floor receiver')
