"""Original fictional Canal Walk single-post pedestrian marker, decorative static art."""
from pathlib import Path
import numpy as np,json,hashlib
from scipy.ndimage import gaussian_filter1d
from PIL import Image,ImageDraw,ImageFont
from geometry import R,P,A,O,make
base='Map001/Props/B-STREET_SIGN-002/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,q in stock.items():
 p=P/q['godot_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256'];dep[n]=q['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,a):
 p=A/'textures'/(n+'.png');Image.fromarray(np.uint8(np.clip(np.round(a),0,255))).save(p);return base+'textures/'+p.name
def val(k,sz=None):
 i=Image.open(P/dep[k]).convert('RGB')
 if sz:i=i.resize(sz,Image.Resampling.LANCZOS)
 return np.asarray(i,dtype=float)@np.array([.2126,.7152,.0722])
z=val('TEX_URB_Zinc_Weathered_001_BaseColor.png',(1024,1024));g=z-z.mean()
cast=tx('CanalWalk_DarkWeatheredCastPaint_BaseColor',np.array([48,53,51])+g[:,:,None]*.56)
zinc=tx('CanalWalk_MutedZinc_Returns_BaseColor',np.array([114,118,114])+g[:,:,None]*.64)
raw=val('Fenwick_ReturnedZinc_Roughness.png',(1024,1024))/255.
med=np.median(raw,axis=1);corr=raw-(med-gaussian_filter1d(med,24,mode='wrap'))[:,None]
castr=tx('CanalWalk_CastPaint_NoBrushedBias_Roughness',np.clip(.67+(corr-.43)*.56,.15,.95)*255)
# Original 1024x1600 civic wayfinding artwork, no brand, route or regulatory claims. Physical plaque .406 x .636 m.
W,H=1024,1600;zz=val('TEX_URB_Zinc_Weathered_001_BaseColor.png',(W,H));gg=(zz-zz.mean())*.25
yy,xx=np.mgrid[0:H,0:W];u=xx/(W-1);v=yy/(H-1)
rain=np.exp(-((u-.18)/.026)**2-((v-.09)/.35)**2)*.27+np.exp(-((u-.79)/.017)**2-((v-.10)/.28)**2)*.30
bottom=np.exp(-(1-v)*11.)*.60
bg=np.array([38,62,67])+gg[:,:,None]-rain[:,:,None]*np.array([7,10,9])-bottom[:,:,None]*np.array([7,9,7])
bold='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf';normal='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def fitted(text,px,width,path=bold):
 while True:
  f=ImageFont.truetype(path,px);bb=f.getbbox(text)
  if bb[2]-bb[0]<=width:return f
  px-=2
mask=Image.new('L',(W,H),0);dr=ImageDraw.Draw(mask)
dr.rounded_rectangle((40,42,W-40,H-42),radius=45,outline=235,width=12)
f=fitted('CANAL',204,880);g2=fitted('WALK',204,880)
dr.text((512,250),'CANAL',font=f,anchor='mm',fill=255);dr.text((512,441),'WALK',font=g2,anchor='mm',fill=255)
sub=fitted('PEDESTRIAN DISTRICT',56,850,normal);dr.text((512,610),'PEDESTRIAN DISTRICT',font=sub,anchor='mm',fill=237)
dr.line((100,690,924,690),fill=223,width=6)
ft=fitted('VELLWICK',93,570);ft2=fitted('ROW',93,570)
dr.text((579,807),'VELLWICK',font=ft,anchor='mm',fill=255);dr.text((579,921),'ROW',font=ft2,anchor='mm',fill=255)
# Simple original pictographic arrows, painted graphics only, fictional district directions.
dr.polygon([(92,865),(176,788),(176,837),(270,837),(270,894),(176,894),(176,942)],fill=250)
dr.line((100,1020,924,1020),fill=223,width=6)
fm=fitted('MARKET',93,570);fc=fitted('COURT',93,570)
dr.text((425,1145),'MARKET',font=fm,anchor='mm',fill=255);dr.text((425,1259),'COURT',font=fc,anchor='mm',fill=255)
dr.polygon([(932,1204),(850,1127),(850,1176),(752,1176),(752,1233),(850,1233),(850,1281)],fill=250)
footer=fitted('CANAL DISTRICT',58,810,normal);dr.text((512,1460),'CANAL DISTRICT',font=footer,anchor='mm',fill=232)
a=np.asarray(mask,float)/255.;ink=np.array([224,224,207])+gg[:,:,None]*.16
face=tx('CanalWalk_Original_District_Wayfinding_Enamel_BaseColor',bg*(1-a[:,:,None])+ink*a[:,:,None])
q=np.asarray(Image.fromarray(np.uint8(np.clip(corr*255,0,255))).resize((W,H),Image.Resampling.LANCZOS),dtype=float)/255
fr=tx('CanalWalk_Rough_Enamel_and_Print_Roughness',np.clip(.71+(q-.43)*.32+bottom*.025-a*.065,.2,.95)*255)
d=lambda k:dep[k]
roles={'cast':dict(base=cast,rough=castr,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.13),
'zinc':dict(base=zinc,rough=d('Fenwick_ReturnedZinc_Roughness.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.22),
'seal':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.20),
'face':dict(base=face,rough=fr,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.07)}
def mat(role,q):
 keys=[k for k in ['base','normal','rough','metalmap']if k in q]
 out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "CanalWalk | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_CanalWalk_{role}.tres').write_text('\n'.join(out)+'\n')
for role,q in roles.items():mat(role,q)
fonts=[{'file':Path(p).name,'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest(),'license':'Installed DejaVu/Bitstream Vera font, no font binary distributed.'}for p in (bold,normal)]
bb=f.getbbox('CANAL');bb2=ft.getbbox('VELLWICK')
out={'scope':'Original fictional Canal Walk nonbrand civic typography, hand-drawn simple vector-style painted arrows, no actual geography/traffic instruction, real rough enamel response. Registered existing source stock, corrected inappropriate row-wise brushed bias for paint only; muted zinc retains actual exposed metallic finish. No generated noise or invented scan.','roles':roles,'graphic':{'title':'CANAL WALK','subtitle':'PEDESTRIAN DISTRICT','directions':['VELLWICK ROW','MARKET COURT'],'footer':'CANAL DISTRICT','dimensions_px':[W,H],'font_sha_provenance':fonts,'main_glyph_height_mm':(bb[3]-bb[1])*.636/H*1000,'secondary_glyph_height_mm':(bb2[3]-bb2[1])*.636/H*1000,'main_display_pixels_at_2m_estimate':(bb[3]-bb[1])*.636/H*1080/(2*np.tan(np.deg2rad(35)))/2.}}
(O/'finishes-and-graphic-provenance.json').write_text(json.dumps(out,indent=2)+'\n')
ext=[];sh=[];nd=[];far=make('Far')
for role in roles:
 for t in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_CanalWalk_'+role+'_'+t+'.obj" id="M_'+t+'_'+role+'"]')
 ext.append('[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_CanalWalk_'+role+'.tres" id="S_'+role+'"]')
parts=[p for p in far if not(p.name.startswith('Base_Passive_Captive_Head')or p.name.startswith('Collar_Visual_Round_Head'))]
solid=['Grade_Seated_Cast_Base_Flange','Rounded_Square_Single_Post','Separate_Formed_Top_Cap','Independent_Forward_Plaque_Seat_0','Independent_Forward_Plaque_Seat_1','Pressed_Rear_Sign_Backing','Original_Fictional_Directional_Enamel_Plate']
for p in parts:
 v,f,*_=p.compute();k=p.name
 if k in solid:
  pts=np.unique(v,axis=0);sh+=['[sub_resource type="ConvexPolygonShape3D" id="C_'+k+'"]','points = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(x)for x in pts)+')','']
 else:
  pts=v[f].reshape(-1,3);sh+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+k+'"]','data = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(x)for x in pts)+')','backface_collision = true','']
 nd+=['[node name="Shape_'+k+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+k+'")','']
out=['[gd_scene load_steps='+str(1+len(roles)*3+len(parts))+' format=3]','']+ext+['']+sh+['[node name="CanalWalkDistrictMarker" type="Node3D"]','metadata/asset_id = "B-STREET_SIGN-002"','metadata/scope = "Original fictional single-post civic pedestrian wayfinding marker; inert game environment art, no functional traffic control."','']
for t in ('Near','Far'):
 for role in roles:out+=['[node name="'+t+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+t+'_'+role+'")','material_override = ExtResource("S_'+role+'")','custom_aabb = AABB(-0.214, 0, -0.111, 0.428, 1.93, 0.222)','visibility_range_begin = '+str(0. if t=='Near'else 9.),'visibility_range_end = '+str(9. if t=='Near'else 75.),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nd
(A/'PF_CanalWalkDistrictMarker.tscn').write_text('\n'.join(out)+'\n')
print('CANALWALK_NATIVE',len(roles),len(parts),'component collision shapes')
