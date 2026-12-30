"""Original district emblem typography, physically sculpted icon and mapped PBR native prefab."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib
from scipy.ndimage import gaussian_filter1d
from geometry import R,P,A,O,make
base='Map001/Props/B-STREET_SIGN-003/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,q in stock.items():
 p=P/q['godot_path'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['git_blob'];dep[n]=q['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,a):
 p=A/'textures'/(n+'.png');Image.fromarray(np.uint8(np.clip(np.round(a),0,255))).save(p);return base+'textures/'+p.name
def val(n,sz):
 im=Image.open(P/dep[n]).convert('RGB').resize(sz,Image.Resampling.LANCZOS)
 return np.asarray(im,dtype=float)@np.array([.2126,.7152,.0722])
metal='TEX_URB_Zinc_Weathered_001_BaseColor.png';raw=val(metal,(512,512));g=raw-raw.mean()
back=tx('Meregate_CastGraphite_BaseColor',np.array([39,47,46])+g[:,:,None]*.42)
rim=tx('Meregate_WarmSatinMetal_BaseColor',np.array([135,128,110])+g[:,:,None]*.68)
em=val(metal,(256,256));em=tx('Meregate_WaterRelief_Enamel_BaseColor',np.array([213,211,183])+(em-em.mean())[:,:,None]*.19)
r=val('Fenwick_ReturnedZinc_Roughness.png',(512,512))/255;med=np.median(r,axis=1);corrected=r-(med-gaussian_filter1d(med,12,mode='wrap'))[:,None]
paint_r=tx('Meregate_RegisteredCastPaint_Roughness',np.clip(.65+(corrected-.43)*.53,.23,.91)*255)
W=H=1024
z=val(metal,(W,H));yy,xx=np.mgrid[0:H,0:W];u=xx/(W-1);v=yy/(H-1);rad=np.hypot(u-.5,v-.5);g=(z-z.mean())*.19
# restrained patina at near-bottom retained rim and narrow directional run-off, not random grime.
edge=np.exp(-((rad-.48)/.034)**2)*np.clip((v-.51)*1.8,0,1)
run=np.exp(-(u-.73)**2/.0011)*np.exp(-((v-.60)/.29)**2)
b=np.array([27,64,65])+g[:,:,None]-edge[:,:,None]*np.array([3,11,9])-run[:,:,None]*np.array([1,4,3])
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf';subpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ft=ImageFont.truetype(fontpath,112);sub=ImageFont.truetype(subpath,53)
mask=Image.new('L',(W,H),0);d=ImageDraw.Draw(mask)
d.ellipse((57,57,967,967),outline=225,width=7)
d.text((512,283),'MEREGATE',font=ft,anchor='mm',fill=255)
d.text((512,747),'CIVIC QUARTER',font=sub,anchor='mm',fill=250)
d.text((512,826),'DISTRICT • 03',font=ImageFont.truetype(subpath,36),anchor='mm',fill=223)
# small graphic ornaments remain separate from the central true raised geometry.
d.line((159,512,213,512),fill=215,width=5);d.line((811,512,865,512),fill=215,width=5)
a=np.asarray(mask,dtype=float)/255.;ink=np.array([219,219,193])+g[:,:,None]*.21
face=tx('Meregate_Original_DistrictEmblem_BaseColor',b*(1-a[:,:,None])+ink*a[:,:,None])
rr=np.asarray(Image.fromarray(np.uint8(np.clip(corrected*255,0,255))).resize((W,H),Image.Resampling.LANCZOS),dtype=float)/255.
fr=tx('Meregate_Original_Print_and_Enamel_Roughness',np.clip(.61+(rr-.43)*.33-a*.055,.2,.9)*255)
d=lambda k:dep[k]
roles={'paint':dict(base=back,rough=paint_r,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.12),'zinc':dict(base=rim,rough=d('Fenwick_ReturnedZinc_Roughness.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.19),'seal':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.22),'face':dict(base=face,rough=fr,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.08),'emblem':dict(base=em,rough=paint_r,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=.91,normalscale=.08)}
def mat(role,q):
 keys=[k for k in ['base','normal','rough','metalmap']if k in q]
 out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "Meregate | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_Meregate_{role}.tres').write_text('\n'.join(out)+'\n')
for role,q in roles.items():mat(role,q)
fonts=[]
for p in (fontpath,subpath):
 bb=Path(p).read_bytes();fonts.append({'family':'DejaVu Sans (installed DejaVu/Bitstream Vera license, no font binary copied)','filename':Path(p).name,'sha256':hashlib.sha256(bb).hexdigest()})
report={'scope':'Original authored fictional civic graphic and physically sculpted three independent water strokes, no existing brand or regulatory signage. Exact registered Map001 zinc derivatives; no noise shortcut and no fake relief texture.','roles':roles,'graphic':{'title':'MEREGATE','subtitle':'CIVIC QUARTER','texture_resolution':[W,H],'font_provenance':fonts,'font_px':112,'three_sculpted_strokes':True,'main_cap_height_m':(ft.getbbox('MEREGATE')[3]-ft.getbbox('MEREGATE')[1])*.434/H}}
(O/'finishes-and-graphic-provenance.json').write_text(json.dumps(report,indent=2)+'\n')
ext=[];sh=[];nd=[];far=make('Far')
for role in roles:
 for tier in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Meregate_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]')
 ext.append('[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Meregate_'+role+'.tres" id="S_'+role+'"]')
parts=[p for p in far if not p.name.startswith('Passive_Head') and not p.name.startswith('Sculpted_Enamel')]
for p in parts:
 v,f,*_=p.compute();k=p.name
 if k in ('Continuous_Cast_Bevelled_Perimeter','Physically_Recessed_Perimeter_Gasket'):
  pts=v[f].reshape(-1,3);sh+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+k+'"]','data = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(a)for a in pts)+')','backface_collision = true','']
 else:
  pts=np.unique(v,axis=0);sh+=['[sub_resource type="ConvexPolygonShape3D" id="C_'+k+'"]','points = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(a)for a in pts)+')','']
 nd+=['[node name="Shape_'+k+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+k+'")','']
# Cosmetic strokes and tiny decorative heads omitted from collision. Real closed disk/continuous rim retained.
out=['[gd_scene load_steps='+str(1+len(roles)*3+len(parts))+' format=3]','']+ext+['']+sh+['[node name="MeregateFictionalCivicSeal" type="Node3D"]','metadata/asset_id = "B-STREET_SIGN-003"','metadata/scope = "Original fictional static civic emblem, nonfunctional environmental artwork."','']
for t in ('Near','Far'):
 for role in roles:out+=['[node name="'+t+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+t+'_'+role+'")','material_override = ExtResource("S_'+role+'")','custom_aabb = AABB(-0.236, -0.236, 0, 0.472, 0.472, 0.064)','visibility_range_begin = '+str(0. if t=='Near'else 8.),'visibility_range_end = '+str(8. if t=='Near'else 70.),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nd
(A/'PF_MeregateFictionalCivicSeal.tscn').write_text('\n'.join(out)+'\n')
print('MEREGATE_NATIVE',len(roles),len(parts),report['graphic'])
