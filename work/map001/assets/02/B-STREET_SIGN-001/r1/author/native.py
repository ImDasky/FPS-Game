"""Original fictional street-name plaque graphic and physical native static prefab.
Verified existing stock, original nonbrand typography; not actual regulatory or traffic equipment."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,hashlib
from scipy.ndimage import gaussian_filter1d
from geometry import R,P,A,O,make
base='Map001/Props/B-STREET_SIGN-001/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,q in stock.items():
 p=P/q['godot_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256'];dep[n]=q['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,a):
 p=A/'textures'/(n+'.png');Image.fromarray(np.uint8(np.clip(np.round(a),0,255))).save(p);return base+'textures/'+p.name
def val(n,sz=None):
 im=Image.open(P/dep[n]).convert('RGB')
 if sz:im=im.resize(sz,Image.Resampling.LANCZOS)
 return np.asarray(im,dtype=float)@np.array([.2126,.7152,.0722])
metal='TEX_URB_Zinc_Weathered_001_BaseColor.png';z=val(metal,(1024,1024));g=(z-z.mean())
back=tx('Vellwick_DarkSlate_PaintedBacking_BaseColor',np.array([35,47,49])+g[:,:,None]*.52)
zinc=tx('Vellwick_MutedRolledMetalEdge_BaseColor',np.array([116,119,115])+g[:,:,None]*.68)
raw=val('Fenwick_ReturnedZinc_Roughness.png',(1024,1024))/255.
med=np.median(raw,axis=1);corrected=raw-(med-gaussian_filter1d(med,24,mode='wrap'))[:,None]
paint_r=tx('Vellwick_PaintedSteel_RegisteredResidual_Roughness',np.clip(.64+(corrected-.43)*.55,.1,.9)*255)
# Original legible fictional civic design, 2K-wide original graphic; exact installed DejaVu font no brand.
W,H=2048,512
z2=val(metal,(W,H));yy,xx=np.mgrid[0:H,0:W];u=xx/(W-1);v=yy/(H-1)
g=(z2-z2.mean())*.27
# Low contrast original plate patina based on contact/water location, not random dirt or obstruction of letters.
runoff=np.exp(-(u-.81)**2/.00032)*np.exp(-((v-.07)/.37)**2)*.32+np.exp(-(u-.22)**2/.0008)*np.exp(-((v-.10)/.26)**2)*.22
lower=np.exp(-(1-v)*18.)*.25
base_rgb=np.array([35,60,65])+g[:,:,None]-runoff[:,:,None]*np.array([6,10,9])-lower[:,:,None]*np.array([4,8,6])
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf';subpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
title='VELLWICK ROW';subtitle='CANAL DISTRICT'
size=204
while True:
 ft=ImageFont.truetype(fontpath,size);bb=ft.getbbox(title)
 if bb[2]-bb[0]<=1780:break
 size-=2
sub=ImageFont.truetype(subpath,67)
mask=Image.new('L',(W,H),0);d=ImageDraw.Draw(mask)
# Original civic graphic with strong readable hierarchy; outer band remains clear of actual roll rim.
d.rounded_rectangle((49,52,W-49,H-52),radius=53,outline=235,width=15)
d.text((W//2,184),title,font=ft,anchor='mm',fill=255)
d.line((215,306,W-215,306),fill=231,width=5)
d.text((W//2,382),subtitle,font=sub,anchor='mm',fill=243)
a=np.asarray(mask,dtype=float)/255.
ink=np.array([223,224,207])+g[:,:,None]*.17
face=tx('Vellwick_Row_Original_Civic_Print_BaseColor',base_rgb*(1-a[:,:,None])+ink*a[:,:,None])
# Actual print and paint roughness separate; neither has misleading preprinted fake embossed geometry.
rr=np.asarray(Image.fromarray(np.uint8(np.clip(corrected*255,0,255))).resize((W,H),Image.Resampling.LANCZOS),dtype=float)/255
fr=tx('Vellwick_Row_Print_and_Paint_Roughness',np.clip(.59+(rr-.43)*.35-a*.075,.2,.9)*255)
d=lambda k:dep[k]
roles={'paint':dict(base=back,rough=paint_r,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.12),
       'zinc':dict(base=zinc,rough=d('Fenwick_ReturnedZinc_Roughness.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.24),
       'seal':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.22),
       'face':dict(base=face,rough=fr,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.08)}
def mat(role,q):
 keys=[k for k in ['base','normal','rough','metalmap']if k in q]
 out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "Vellwick | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_Vellwick_{role}.tres').write_text('\n'.join(out)+'\n')
for role,q in roles.items():mat(role,q)
fonts=[]
for p in (fontpath,subpath):
 b=Path(p).read_bytes();fonts.append({'family':'DejaVu Sans (installed DejaVu/Bitstream Vera license, no font binary copied into asset)','filename':Path(p).name,'sha256':hashlib.sha256(b).hexdigest()})
lum=lambda x:float(np.array(x)@np.array([.2126,.7152,.0722]))
main_bbox=ft.getbbox(title);sub_bbox=sub.getbbox(subtitle)
report={'scope':'Original authored fictional street-name graphic, not a real-world sign, no mark, brand, game source or regulatory claim. Actual typed DejaVu Sans original typography, face enamel not pretend raised lettering. Controlled derivatives of exact registered Map001 zinc finishes, paint row bias removed while actual metallic rim retains original zinc finish.','roles':roles,'graphic':{'title':title,'subtitle':subtitle,'texture_resolution':[W,H],'font_provenance':fonts,'main_font_px':size,'main_text_bbox_px':list(main_bbox),'subtitle_bbox_px':list(sub_bbox),'main_cap_height_m':(main_bbox[3]-main_bbox[1])*.168/H,'main_estimated_1080px_eye_glyph_height_at_2m':(main_bbox[3]-main_bbox[1])*.168/H*(1080/(2*np.tan(np.deg2rad(35))))/2.,'nominal_srgb_luminance_ink':lum([223,224,207]),'nominal_srgb_luminance_base':lum([35,60,65])}}
(O/'finishes-and-graphic-provenance.json').write_text(json.dumps(report,indent=2)+'\n')
# Actual prefab role arrays and separate structural collision components.
ext=[];sh=[];nd=[];far=make('Far')
for role in roles:
 for t in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Vellwick_'+role+'_'+t+'.obj" id="M_'+t+'_'+role+'"]')
 ext.append('[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Vellwick_'+role+'.tres" id="S_'+role+'"]')
parts=[p for p in far if not p.name.startswith('Rounded_Ear_Visual_Head')]
for p in parts:
 v,f,*_=p.compute();k=p.name
 if k in ('Continuous_Physically_Rolled_Plaque_Metal_Edge','Thin_Continuous_Recess_Seat'):
  pts=v[f].reshape(-1,3);sh+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+k+'"]','data = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(a)for a in pts)+')','backface_collision = true','']
 else:
  pts=np.unique(v,axis=0);sh+=['[sub_resource type="ConvexPolygonShape3D" id="C_'+k+'"]','points = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(a)for a in pts)+')','']
 nd+=['[node name="Shape_'+k+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+k+'")','']
# Direct emitted BVH found both side arcs, but native concave rays repeatedly missed them.
# For this static solid rolled edge, add exact source-vertex convex envelopes of the STRAIGHT two narrow side strips.
# Never fill the center opening or blanket the printed face. Preserve the original entire concave rim too.
rim=next(p for p in far if p.name=='Continuous_Physically_Rolled_Plaque_Metal_Edge')
verts,*_=rim.compute()
strip_proof=[]
for i,sign in enumerate((-1,1)):
 k='Exact_Rolled_Side_Envelope_'+str(i)
 points=np.unique(verts[(verts[:,0]*sign>=.3289)&(np.abs(verts[:,1])<.074)],axis=0)
 assert len(points)>20
 sh+=['[sub_resource type="ConvexPolygonShape3D" id="C_'+k+'"]','points = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(q)for q in points)+')','']
 nd+=['[node name="Shape_'+k+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+k+'")','']
 strip_proof.append({'name':k,'source_vertex_count':len(points),'actual_bounds_min':points.min(axis=0).tolist(),'actual_bounds_max':points.max(axis=0).tolist()})
(O/'exact-source-vertex-side-envelope-proof.json').write_text(json.dumps({'scope':'Two narrow actual Far rim side strip convex support envelopes only; original full rim concave retained. Direct source triangle proof confirmed real present geometry despite duplicate native misses. No central aperture filling.','strips':strip_proof},indent=2)+'\n')
out=['[gd_scene load_steps='+str(1+len(roles)*3+len(parts)+2)+' format=3]','']+ext+['']+sh+['[node name="VellwickRowFictionalStreetName" type="Node3D"]','metadata/asset_id = "B-STREET_SIGN-001"','metadata/scope = "Original fictional static wall street-name plaque, nonfunctional environmental artwork, no traffic control."','']
for t in ('Near','Far'):
 for role in roles:out+=['[node name="'+t+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+t+'_'+role+'")','material_override = ExtResource("S_'+role+'")','custom_aabb = AABB(-0.397, -0.104, 0, 0.794, 0.208, 0.030)','visibility_range_begin = '+str(0. if t=='Near'else 8.),'visibility_range_end = '+str(8. if t=='Near'else 70.),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nd
(A/'PF_VellwickRowFictionalStreetPlaque.tscn').write_text('\n'.join(out)+'\n')
print('VELLWICK_NATIVE',len(roles),'PBR roles',len(parts),'native collision bodies',report['graphic'])
