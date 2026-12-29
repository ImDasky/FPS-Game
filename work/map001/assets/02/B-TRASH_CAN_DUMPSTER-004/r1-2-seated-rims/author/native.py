"""Wexford Hall passive indoor sorting station. Registered existing map finishes and original graphic badges; no scanned finish provenance invented."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image,ImageDraw,ImageFont
from geometry import A,P,R,O,make
base='Map001/Props/B-TRASH_CAN_DUMPSTER-004/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,v in stock.items():
 p=P/v['godot_path'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==v['sha256'];dep[n]=v['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,arr):
 p=A/'textures'/(n+'.png');Image.fromarray(arr).save(p);return base+'textures/'+p.name
def rgb_from(n,col,amount):
 a=np.array(Image.open(P/dep[n]).convert('RGB'),dtype=float);v=a@np.array([.2126,.7152,.0722]);return np.uint8(np.clip(np.array(col)+(v-v.mean())[:,:,None]*amount,0,255).round())
body=tx('Wexford_PowderCoatedStoneGrey_BaseColor',rgb_from('Atley_poly_BaseColor.png',(116,117,110),1.08))
kick=tx('Wexford_CharcoalTrim_BaseColor',rgb_from('Fenwick_rubber_BaseColor.png',(43,44,41),.84))
d=lambda n:dep[n]
roles={
'body':dict(base=body,normal=d('Atley_poly_NormalGL.png'),rough=d('Atley_poly_Roughness.png'),roughscale=.88,normalscale=.22,metal=0.0),
'kick':dict(base=kick,normal=d('Fenwick_rubber_NormalGL.png'),rough=d('Fenwick_rubber_Roughness.png'),roughscale=.93,normalscale=.31,metal=0.),
'zinc':dict(base=d('TEX_URB_Zinc_Weathered_001_BaseColor.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),rough=d('Fenwick_ReturnedZinc_Roughness.png'),metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),metal=1.,roughscale=1.,normalscale=.36),
'rubber':dict(base=d('Fenwick_rubber_BaseColor.png'),normal=d('Fenwick_rubber_NormalGL.png'),rough=d('Fenwick_rubber_Roughness.png'),roughscale=1.,normalscale=.36,metal=0.)}
# Author distinctive contemporary civic labels from neutral type, no logos/copyrighted game assets.
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';sub='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
for n,word,bg,accent,small in [('paper','PAPER',(37,58,65),(146,197,210),'CLEAN PAPER'),('mixed','MIXED',(65,63,55),(218,187,128),'OTHER WASTE')]:
 im=Image.new('RGB',(768,286),bg);dr=ImageDraw.Draw(im);dr.rounded_rectangle((9,9,759,277),25,outline=accent,width=5)
 dr.rectangle((40,41,70,245),fill=accent)
 dr.text((106,53),word,font=ImageFont.truetype(font,92),fill=(237,234,220),stroke_width=0)
 dr.text((109,166),small,font=ImageFont.truetype(sub,36),fill=accent)
 k=tx('Wexford_'+n+'_OriginalBadge_BaseColor',np.asarray(im));roles[n]=dict(base=k,rough=d('Atley_poly_Roughness.png'),normal=d('Atley_poly_NormalGL.png'),roughscale=.97,normalscale=.10,metal=0.)
def mat(role,q):
 keys=[k for k in ['base','normal','rough','metalmap'] if k in q];out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]' for k in keys]
 out+=['','[resource]','resource_name = "Wexford | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_Wexford_{role}.tres').write_text('\n'.join(out)+'\n')
for role,q in roles.items():mat(role,q)
(O/'finishes.json').write_text(json.dumps({'roles':roles,'provenance':'Existing registered Map001 material inputs preserved by SHA; dry paint tint and original civic typographic labels are new authored derivatives, not newly scanned or commercial-game textures. No additional independent photo provenance claimed.'},indent=2)+'\n')
(P/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Wexford original prop validation"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n')
parts=make('Far');ext=[];sh=[];nd=[]
for role in roles:
 for tier in ('Near','Far'):ext+=['[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Wexford_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]']
 ext+=['[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Wexford_'+role+'.tres" id="S_'+role+'"]']
 # Exact-mesh concave static receivers are generated from the authored Far triangulation, only the physical main structural material bodies.
 if role in ('body','kick','zinc','rubber'):
  vs=[]
  for part in parts:
   if part.role==role:
    v,f,*_=part.compute();vs+=v[f].reshape(-1,3).tolist()
  sh+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+role+'"]','data = PackedVector3Array('+', '.join('%.6f, %.6f, %.6f'%tuple(v)for v in vs)+')','backface_collision = true','']
  nd+=['[node name="Shape_'+role+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+role+'")','']
out=['[gd_scene load_steps='+str(1+len(roles)*3+4)+' format=3]','']+ext+['']+sh+['[node name="WexfordHallSortingStation" type="Node3D"]','metadata/asset_id = "B-TRASH_CAN_DUMPSTER-004"','metadata/scope = "Static authored indoor civic prop; two permanently open deep liners, no dynamic systems."','']
for tier in ('Near','Far'):
 for n in roles:
  out+=['[node name="'+tier+'_'+n+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+tier+'_'+n+'")','material_override = ExtResource("S_'+n+'")','custom_aabb = AABB(-0.386, 0, -0.210, 0.772, 0.765, 0.43)','visibility_range_begin = '+str(0. if tier=='Near'else 6.0),'visibility_range_end = '+str(6.0 if tier=='Near'else 40.0),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nd
(A/'PF_WexfordHallSortingStation.tscn').write_text('\n'.join(out)+'\n')
print('engine prefab',len(roles),'roles and four real concave structural collision groups')
