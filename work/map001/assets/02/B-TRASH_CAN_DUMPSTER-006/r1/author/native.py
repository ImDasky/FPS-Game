"""Original Kinsley static punched receptacle. Existing verified project finish refs, no copies."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from geometry import R,P,A,O,make
base='Map001/Props/B-TRASH_CAN_DUMPSTER-006/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,q in stock.items():
 p=P/q['godot_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256'];dep[n]=q['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,a):
 p=A/'textures'/(n+'.png');Image.fromarray(np.uint8(np.clip(np.round(a),0,255))).save(p);return base+'textures/'+p.name
def val(n,size=None):
 i=Image.open(P/dep[n]).convert('RGB')
 if size:i=i.resize(size,Image.Resampling.LANCZOS)
 return np.asarray(i,dtype=float)@np.array([.2126,.7152,.0722])
W,H=1024,1024;yy,xx=np.mgrid[0:H,0:W];u=xx/(W-1);v=1-yy/(H-1)
src=val('TEX_URB_Zinc_Weathered_001_BaseColor.png',(W,H));g=(src-src.mean())*.50
# Hand-positioned localized outdoor rain trails just below rim, subtle heel scuffs and lower accumulated dust.
drips=np.zeros_like(v)
for x,ln,w,am in [(.24,.32,.014,.43),(.61,.23,.012,.31),(.79,.16,.009,.25)]:
 drips+=np.exp(-((u-x)/w)**2)*np.exp(-((1-v)/ln)**2)*np.minimum((1-v)*14,1)*am
bottom=np.exp(-v*10.)*(.8+.2*np.sin(np.pi*u)**2)
scuff=np.exp(-((u-.58)/.09)**2-((v-.16-.05*(u-.58))/.012)**2)*.33
rgb=np.array((72,86,84))+g[:,:,None]-bottom[:,:,None]*np.array((5,10,9))-drips[:,:,None]*np.array((12,15,13))+scuff[:,:,None]*np.array((28,25,18))
paint=tx('Kinsley_WeatheredSlatePetrol_PunchedPaint_BaseColor',rgb)
raw=val('Fenwick_ReturnedZinc_Roughness.png',(W,H))/255.;m=np.median(raw,axis=1);bias=m-gaussian_filter1d(m,24,mode='wrap')
# No brushed-direction roughness mistake on coated panel: remove actual measured row-bias, retain residual material variation.
corrected=raw-bias[:,None]
pr=tx('Kinsley_CoatedSteel_NoBrushedBias_Roughness',np.clip(.63+(corrected-.43)*.53+bottom*.06+drips*.06+scuff*.04,0,1)*255.)
basec=tx('Kinsley_MutedCastBase_RegisteredMetal_BaseColor',np.array((45,48,46))+g[:,:,None]*.84)
base_r=tx('Kinsley_CastBase_RegisteredResidual_Roughness',np.clip(.68+(corrected-.43)*.61,0,1)*255.)
zinc=tx('Kinsley_MutedRolledZinc_BaseColor',np.array((127,130,124))+(src-src.mean())[:,:,None]*.67)
d=lambda k:dep[k]
roles={'paint':dict(base=paint,rough=pr,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.12),
       'base':dict(base=basec,rough=base_r,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.18),
       'zinc':dict(base=zinc,rough=d('Fenwick_ReturnedZinc_Roughness.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.26),
       'liner':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.23)}
def mat(role,q):
 keys=[k for k in ['base','normal','rough','metalmap']if k in q]
 out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "Kinsley | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_Kinsley_{role}.tres').write_text('\n'.join(out)+'\n')
for role,q in roles.items():mat(role,q)
(O/'finishes.json').write_text(json.dumps({'roles':roles,'scope':'Original unique paint and short grade plinth finish derivative of exact existing registered Map001 metal source, no freshly scanned claim. Directional roughness bias removed for paint/cast (appropriate returned-zinc stock retained on actual metallic rim). Three hand-placed rain paths beneath rim, localized scuff and lower soil band, source wear retained, no random replacement.','raw_high_frequency_directional_row_std_8bit':float(np.std(bias*255)),'corrected_high_freq_residual_std_8bit':float(np.std((np.median(corrected,axis=1)-gaussian_filter1d(np.median(corrected,axis=1),24,mode='wrap'))*255))},indent=2)+'\n')
ext=[];sh=[];nd=[];far=make('Far')
for role in roles:
 for tier in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Kinsley_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]')
 ext.append('[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Kinsley_'+role+'.tres" id="S_'+role+'"]')
# Every actual component is static collision. Grade plinth and inner load seat solid convex; real perforated sheet stays exact concave.
for part in far:
 v,f,*_=part.compute();k=part.name
 if k in ('Separate_Grade_D_Plinth','Hidden_Inner_Load_Seat'):
  pts=np.unique(v,axis=0);sh+=['[sub_resource type="ConvexPolygonShape3D" id="C_'+k+'"]','points = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(q)for q in pts)+')','']
 else:
  pts=v[f].reshape(-1,3);sh+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+k+'"]','data = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(q)for q in pts)+')','backface_collision = true','']
 nd+=['[node name="Shape_'+k+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+k+'")','']
out=['[gd_scene load_steps='+str(1+len(roles)*3+len(far))+' format=3]','']+ext+['']+sh+['[node name="KinsleyMewsLitterReceptacle" type="Node3D"]','metadata/asset_id = "B-TRASH_CAN_DUMPSTER-006"','metadata/scope = "Original passive static wall-side D-shaped curved pierced sheet receptacle, open hollow liner, no functional mechanism."','']
for t in ('Near','Far'):
 for role in roles:out+=['[node name="'+t+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+t+'_'+role+'")','material_override = ExtResource("S_'+role+'")','custom_aabb = AABB(-0.221, 0, -0.119, 0.442, 0.681, 0.265)','visibility_range_begin = '+str(0. if t=='Near'else 6.),'visibility_range_end = '+str(6. if t=='Near'else 45.),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nd
(A/'PF_KinsleyMewsDReceptacle.tscn').write_text('\n'.join(out)+'\n')
print('KINSLEY_NATIVE',len(roles),'PBR roles',len(far),'individual static components')
