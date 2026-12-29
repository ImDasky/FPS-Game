"""Static decorative receptacle; exact shared stock and localized hand-placed environmental patina."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib
from geometry import R,P,A,O,make
base='Map001/Props/B-TRASH_CAN_DUMPSTER-005/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,q in stock.items():
 p=P/q['godot_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256'];dep[n]=q['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,arr):
 p=A/'textures'/(n+'.png');Image.fromarray(np.uint8(np.clip(np.round(arr),0,255))).save(p);return base+'textures/'+p.name
def lumin(n,size=None):
 im=Image.open(P/dep[n]).convert('RGB')
 if size:im=im.resize(size,Image.Resampling.LANCZOS)
 return np.asarray(im,dtype=float)@np.array([.2126,.7152,.0722])
metal='TEX_URB_Zinc_Weathered_001_BaseColor.png';rough='Fenwick_ReturnedZinc_Roughness.png';normal='Fenwick_ReturnedZinc_NormalGL.png'
z=lumin(metal,(1024,1024));cast=tx('Branwick_WeatheredCharcoalCastPaint_BaseColor',np.array((53,58,55))+(z-z.mean())[:,:,None]*.62)
zinc=tx('Branwick_DullGalvanizedReturns_BaseColor',np.array((132,133,125))+(z-z.mean())[:,:,None]*.72)
# UV physical shell sides are individually mapped to four atlas columns. No seeded noise: use registered stock and localized rain/touch events.
W,H=2048,640;yy,xx=np.mgrid[0:H,0:W];s=xx/(W-1);v=1-yy/(H-1);local=(s*4)%1
z=lumin(metal,(W,H));gray=(z-z.mean())*0.44
bottom=np.exp(-v*9.)*(.75+.25*np.sin(np.pi*local)**2);top=np.exp(-(1-v)*22.)*.36
drips=np.zeros_like(v)
# Narrow vertical water paths begin directly under the cover, at non-repeated positions and lengths.
for side,u,length,w,am in [(0,.34,.34,.014,.42),(0,.67,.19,.010,.29),(1,.50,.27,.011,.33),(2,.29,.38,.018,.40),(3,.69,.25,.012,.31)]:
 q=np.exp(-((local-u)/w)**2)*np.exp(-((1-v)/length)**2)*(np.minimum((1-v)*16,1.));
 drips+=q*am*(np.minimum((local)*9,1)*np.minimum((1-local)*9,1))*((np.floor(s*4)==side))
# Local minor heel scuff where people stand, not arbitrary procedural dirt.
scuff=np.zeros_like(v)
for side,u,y,l,t,amp in [(0,.56,.13,.065,.011,.24),(0,.51,.145,.043,.006,.13),(2,.76,.17,.028,.008,.16)]:
 scuff+=np.exp(-((local-u)/l)**2-((v-y-.08*(local-u))/t)**2)*amp*(np.floor(s*4)==side)
rgb=np.array((89,101,91))+gray[:,:,None]-bottom[:,:,None]*np.array((8,12,9))-top[:,:,None]*np.array((6,8,6))-drips[:,:,None]*np.array((14,16,13))+scuff[:,:,None]*np.array((33,32,22))
body=tx('Branwick_RegisteredSageShell_LocalizedWeathering_BaseColor',rgb)
r=np.asarray(Image.open(P/dep[rough]).convert('L').resize((W,H),Image.Resampling.LANCZOS),dtype=float)/255
bodyrough=tx('Branwick_RegisteredSageShell_LocalizedWeathering_Roughness',np.clip((.60+(r-.45)*.37+bottom*.06+drips*.07+scuff*.06),.25,.9)*255)
cast_r=np.asarray(Image.open(P/dep[rough]).convert('L'),dtype=float)/255
castrough=tx('Branwick_CastPaint_Registered_Roughness',np.clip(.68+(cast_r-.42)*.60,0,1)*255)
# Original neutral municipal lettering, small subdued cream on matching dark steel, no game logo.
im=Image.new('RGB',(768,240),(52,57,53));dr=ImageDraw.Draw(im)
dr.rounded_rectangle((12,12,756,228),28,outline=(124,134,118),width=4)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
dr.text((384,78),'LITTER',font=ImageFont.truetype(font,88),anchor='mm',fill=(203,202,180))
dr.text((384,176),'PUBLIC WASTE',font=ImageFont.truetype(font,33),anchor='mm',fill=(157,165,144))
label=tx('Branwick_OriginalCivicText_BaseColor',np.asarray(im))
d=lambda n:dep[n]
roles={'shell':dict(base=body,rough=bodyrough,normal=d(normal),metal=0.,roughscale=1.,normalscale=.22),
       'cast':dict(base=cast,rough=castrough,normal=d(normal),metal=0.,roughscale=1.,normalscale=.26),
       'zinc':dict(base=zinc,rough=d(rough),normal=d(normal),metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.32),
       'liner':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.28),
       'label':dict(base=label,rough=castrough,normal=d(normal),metal=0.,roughscale=1.,normalscale=.10)}
def mat(role,q):
 keys=[k for k in ['base','normal','rough','metalmap'] if k in q];out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "Branwick | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_Branwick_{role}.tres').write_text('\n'.join(out)+'\n')
for role,q in roles.items():mat(role,q)
(O/'finishes.json').write_text(json.dumps({'roles':roles,'provenance':'Verified exact Map001 shared metal/polymer stock; cast finish derivation, sage shell atlas and localized wear authored from mapped existing metal stock, original installed DejaVu Sans lettering. No new photogrammetry or proprietary game source; no seed/random dirt.','atlas':{'resolution':[W,H],'unique_side_panels':4,'hand_placed_drips':5,'hand_placed_scuffs':3,'bottom_grime_anchor':'grade','rain_anchor':'below canopy/rim','maximum_drip_mask':float(drips.max())}},indent=2)+'\n')
(P/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Branwick actual prop validation"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n')
ext=[];sh=[];nd=[];far=make('Far')
for role in roles:
 for tier in ('Near','Far'):ext+=['[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Branwick_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]']
 ext+=['[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Branwick_'+role+'.tres" id="S_'+role+'"]']
# Per-component receiver for cap/support/plinth: convex shapes only for geometrically solid profiles; geometry of open shells and hood stays concave.
parts=[p for p in far if p.name in ['Cast_Grade_Plinth','Hidden_Raised_Seat','Tapered_Pressed_Outer_Shell','Deep_Independent_Empty_Liner','Cast_Returned_Upper_Opening_Rim','Cast_Canopy_Cheek_0','Cast_Canopy_Cheek_1','Shallow_Domed_Cast_Rain_Cover']]
for p in parts:
 v,f,*_=p.compute();k=p.name
 if k in ('Cast_Grade_Plinth','Hidden_Raised_Seat'):
  pts=np.unique(v,axis=0);sh+=['[sub_resource type="ConvexPolygonShape3D" id="C_'+k+'"]','points = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(q)for q in pts)+')','']
 else:
  pts=v[f].reshape(-1,3);sh+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+k+'"]','data = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(q)for q in pts)+')','backface_collision = true','']
 nd+=['[node name="Shape_'+k+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+k+'")','']
out=['[gd_scene load_steps='+str(1+len(roles)*3+len(parts))+' format=3]','']+ext+['']+sh+['[node name="BranwickSquare" type="Node3D"]','metadata/asset_id = "B-TRASH_CAN_DUMPSTER-005"','metadata/scope = "Static decorative cast canopy civic litter receptacle; no dynamic or functional mechanism."','']
for tier in ('Near','Far'):
 for n in roles:out+=['[node name="'+tier+'_'+n+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+tier+'_'+n+'")','material_override = ExtResource("S_'+n+'")','custom_aabb = AABB(-0.244, 0, -0.232, 0.488, 0.910, 0.464)','visibility_range_begin = '+str(0. if tier=='Near'else 6.),'visibility_range_end = '+str(6. if tier=='Near'else 45.),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nd
(A/'PF_BranwickSquare.tscn').write_text('\n'.join(out)+'\n')
print('BRANWICK_NATIVE',len(roles),'roles',len(parts),'individual structural receiver components')
