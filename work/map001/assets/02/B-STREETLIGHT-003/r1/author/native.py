"""Static aesthetic civic wall fixture, original art. Existing exact stock read only."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
from geometry import R,P,A,O,make
base='Map001/Props/B-STREETLIGHT-003/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,r in stock.items():
 p=P/r['godot_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'];dep[n]=r['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,a):
 p=A/'textures'/(n+'.png');Image.fromarray(np.uint8(np.clip(np.round(a),0,255))).save(p);return base+'textures/'+p.name
def val(k,size=None):
 i=Image.open(P/dep[k]).convert('RGB')
 if size:i=i.resize(size,Image.Resampling.LANCZOS)
 return np.asarray(i,dtype=float)@np.array([.2126,.7152,.0722])
z=val('TEX_URB_Zinc_Weathered_001_BaseColor.png',(1024,1024))
cast=tx('Brookmere_DeepWarmGraphite_RegisteredCastPaint_BaseColor',np.array([43,47,45])+(z-z.mean())[:,:,None]*.65)
zinc=tx('Brookmere_DullZinc_RegisteredEdge_BaseColor',np.array([123,125,119])+(z-z.mean())[:,:,None]*.70)
rr=val('Fenwick_ReturnedZinc_Roughness.png')/255.
castrough=tx('Brookmere_WeatheredSatinCast_Registered_Roughness',np.clip(.58+(rr-.43)*.66,0,1)*255)
q=val('Thornmere_NeutralClearShell_BaseColor.png')
opal=tx('Brookmere_NeutralWarmFrostedInsert_BaseColor',np.array([179,176,165])+(q-q.mean())[:,:,None]*.42)
d=lambda n:dep[n]
roles={'cast':dict(base=cast,rough=castrough,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.22),
'zinc':dict(base=zinc,rough=d('Fenwick_ReturnedZinc_Roughness.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.28),
'seal':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.26),
'opal':dict(base=opal,rough=d('Thornmere_optic_Roughness.png'),normal=d('Thornmere_optic_NormalGL.png'),metal=0.,roughscale=.92,normalscale=.12)}
def mat(role,q):
 keys=[k for k in ['base','normal','rough','metalmap']if k in q];out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "Brookmere | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_Brookmere_{role}.tres').write_text('\n'.join(out)+'\n')
for role,q in roles.items():mat(role,q)
(O/'finishes.json').write_text(json.dumps({'roles':roles,'scope':'New original graphite cast, dulled metallic edge and fixed opaque frosted visual insert, controlled derivatives of exact existing Map001 materials. No new scans, real electrical or lighting behavior, no actual Light3D or emission.'},indent=2)+'\n')
(P/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Brookmere Lane source validation"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n')
# Exact original Wicklow collision receiver shapes are represented by metadata values, not original wall/stock body copied.
wall=json.loads((O/'registered-wall-receiver.json').read_text());w=wall['components'];q=w['SplayedUpperBacking'];h=w['HeadCourse']
def vec(v):return 'Vector3('+', '.join(str(x)for x in v)+')'
receiver=['[gd_scene load_steps=3 format=3]','', '[sub_resource type="ConvexPolygonShape3D" id="SplayedUpperBacking"]',q['original_values'],'','[sub_resource type="BoxShape3D" id="HeadCourse"]',h['original_values'],'','[node name="ExactWicklowCollisionReceiver" type="StaticBody3D"]','collision_layer = 2','collision_mask = 2','metadata/source_scope = "Exact original A-WALL-008 native registered collision shapes, independent from actual selected source visual receiver."','','[node name="SplayedUpperBacking" type="CollisionShape3D" parent="."]','position = '+vec(q['position_xyz']),'shape = SubResource("SplayedUpperBacking")','','[node name="HeadCourse" type="CollisionShape3D" parent="."]','position = '+vec(h['position_xyz']),'shape = SubResource("HeadCourse")','']
(P/'PF_ExactWicklowCollisionReceiver.tscn').write_text('\n'.join(receiver))
ext=[];sh=[];nd=[];far=make('Far')
for role in roles:
 for tier in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Brookmere_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]')
 ext.append('[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Brookmere_'+role+'.tres" id="S_'+role+'"]')
parts=[p for p in far if p.name in ['Seated_Rear_Wall_Seal','Beveled_Cast_Wall_Plate','Swept_Cast_Arm','Arm_Returned_Collar','Cast_Roof_With_Real_Recess','Return_Bezel','Inset_Dark_Seat_Ring','Opaque_Frosted_Fixed_Insert']]
for p in parts:
 v,f,*_=p.compute();k=p.name
 if k in ('Beveled_Cast_Wall_Plate','Seated_Rear_Wall_Seal','Opaque_Frosted_Fixed_Insert'):
  pts=np.unique(v,axis=0);sh+=['[sub_resource type="ConvexPolygonShape3D" id="C_'+k+'"]','points = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(x)for x in pts)+')','']
 else:
  pts=v[f].reshape(-1,3);sh+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+k+'"]','data = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(x)for x in pts)+')','backface_collision = true','']
 nd+=['[node name="Shape_'+k+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+k+'")','']
out=['[gd_scene load_steps='+str(1+len(roles)*3+len(parts))+' format=3]','']+ext+['']+sh+['[node name="BrookmereLaneWallFixture" type="Node3D"]','metadata/asset_id = "B-STREETLIGHT-003"','metadata/scope = "Purely static wall decoration, opaque fixed insert; no actual Light3D, emission, wiring, controls or gameplay."','']
for tier in ('Near','Far'):
 for r in roles:out+=['[node name="'+tier+'_'+r+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+tier+'_'+r+'")','material_override = ExtResource("S_'+r+'")','custom_aabb = AABB(-0.181, -0.116, 0, 0.362, 0.330, 0.446)','visibility_range_begin = '+str(0. if tier=='Near'else 7.),'visibility_range_end = '+str(7. if tier=='Near'else 55.),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nd
(A/'PF_BrookmereLaneWallFixture.tscn').write_text('\n'.join(out)+'\n')
print('BROOKMERE_NATIVE',len(roles),'material roles, 8 actual structural collision components')
