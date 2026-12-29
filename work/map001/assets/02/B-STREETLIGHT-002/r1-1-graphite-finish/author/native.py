"""Actual packed passive Larkwell Court game asset. Two static visual appearances only, no electrical or lamp gameplay/wiring."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
from geometry import R,P,A,O,make
base='Map001/Props/B-STREETLIGHT-002/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,q in stock.items():
 p=P/q['godot_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256'];dep[n]=q['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,arr):
 p=A/'textures'/(n+'.png');Image.fromarray(arr).save(p);return base+'textures/'+p.name
def tint(n,col,amount):
 img=np.asarray(Image.open(P/dep[n]).convert('RGB'),dtype=float);v=img@np.array([.2126,.7152,.0722]);return np.uint8(np.clip(np.array(col)+(v-v.mean())[:,:,None]*amount,0,255).round())
cast=tx('Larkwell_DarkGraphite_RegisteredMetalPaint_BaseColor',tint('TEX_URB_Zinc_Weathered_001_BaseColor.png',[32,35,33],.88))
zincdark=tx('Larkwell_MutedWeatheredZinc_BaseColor',tint('TEX_URB_Zinc_Weathered_001_BaseColor.png',[124,126,122],.76))
rawrough=np.asarray(Image.open(P/dep['Fenwick_ReturnedZinc_Roughness.png']).convert('L'),dtype=float)/255.
cast_rough=tx('Larkwell_GraphitePaint_MaterialRoughness',np.uint8(np.clip(.64+(rawrough-.41)*.62,0.,1.)*255.+.5))
opal=tx('Larkwell_FrostedOpal_BaseColor',tint('Thornmere_NeutralClearShell_BaseColor.png',[177,176,166],.35))
glow=tx('Larkwell_StaticWarmGraphic_Emissive',tint('Thornmere_NeutralClearShell_BaseColor.png',[238,183,105],.24))
d=lambda n:dep[n]
roles={
'cast':dict(base=cast,rough=cast_rough,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.24),
'zinc':dict(base=zincdark,rough=d('Fenwick_ReturnedZinc_Roughness.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.33),
'seal':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.32),
'opal':dict(base=opal,rough=d('Thornmere_optic_Roughness.png'),normal=d('Thornmere_optic_NormalGL.png'),metal=0.,roughscale=.88,normalscale=.16,emissionmap=glow,emission=.85)}
def mat(role,q,lit=True):
 keys=[k for k in ['base','normal','rough','metalmap','emissionmap']if k in q and (k!='emissionmap' or lit)]
 out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "Larkwell | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 if 'emissionmap'in q and lit:out+=['emission_enabled = true','emission = Color(0, 0, 0, 1)','emission_texture = ExtResource("emissionmap")','emission_energy_multiplier = '+str(q['emission'])]
 (A/'materials'/f'MAT_Larkwell_{role}.tres').write_text('\n'.join(out)+'\n')
for role,q in roles.items():mat(role,q)
mat('opal_unlit',roles['opal'],False)
(O/'finishes.json').write_text(json.dumps({'roles':roles,'source_qualifier':'Exact registered existing game finish bodies; graphite painted aluminum-like finish is a measured color/roughness derivative of existing metal stock, and exposed metallic returns are muted without changing metallic mask; no new scanned or commercial game source. Opal surface opaque frosted molded approximation, visual-only emissive alternate, no real or game lighting behavior.'},indent=2)+'\n')
(P/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Larkwell static courtyard asset validation"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n')
far=make('Far')
def prefab(variant,lit):
 ext=[];shapes=[];nodes=[]
 for role in roles:
  for tier in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Larkwell_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]')
  m='opal_unlit'if role=='opal'and not lit else role
  ext.append('[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Larkwell_'+m+'.tres" id="S_'+role+'"]')
  vv=[]
  for p in far:
   if p.role==role:
    v,f,*_=p.compute();vv+=v[f].reshape(-1,3).tolist()
  if role=='opal':
   # Closed solid frosted optic has no intended through-hole; exact authored Far vertex convex receiver
   # avoids triangle-edge numerical ray gaps while preserving the actual sub-mm flute silhouette.
   pts=np.unique(np.asarray(vv),axis=0)
   shapes+=['[sub_resource type="ConvexPolygonShape3D" id="C_'+role+'"]','points = PackedVector3Array('+', '.join('%.6f, %.6f, %.6f'%tuple(q)for q in pts)+')','']
  else:
   shapes+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+role+'"]','data = PackedVector3Array('+', '.join('%.6f, %.6f, %.6f'%tuple(q)for q in vv)+')','backface_collision = true','']
  nodes+=['[node name="Collide_'+role+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+role+'")','']
 out=['[gd_scene load_steps='+str(1+len(roles)*4)+' format=3]','']+ext+['']+shapes+['[node name="LarkwellCourtDecorativePost" type="Node3D"]','metadata/asset_id = "B-STREETLIGHT-002"','metadata/static_appearance = "'+variant+'"','metadata/scope = "Purely decorative passive courtyard fixture; optional static surface appearance only; no actual light nodes, control, wiring or gameplay."','']
 for tier in ('Near','Far'):
  for role in roles:
   out+=['[node name="'+tier+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+tier+'_'+role+'")','material_override = ExtResource("S_'+role+'")','custom_aabb = AABB(-0.140, 0, -0.140, 0.280, 0.975, 0.280)','visibility_range_begin = '+str(0. if tier=='Near'else 7.0),'visibility_range_end = '+str(7.0 if tier=='Near'else 55.0),'']
 out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nodes
 (A/f'PF_LarkwellCourt_{variant}.tscn').write_text('\n'.join(out)+'\n')
prefab('Unlit',False);prefab('WarmAppearance',True)
print('Two passive static appearance prefabs; four authored physical collision groups; one inventory asset only.')
