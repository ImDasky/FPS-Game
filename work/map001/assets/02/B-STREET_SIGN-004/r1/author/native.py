"""Original neighborhood printed graphics, directional weathering and native static prefab."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter1d
import numpy as np,json,hashlib
from geometry import R,P,A,O,make
base='Map001/Props/B-STREET_SIGN-004/';res='res://'+base
stock=json.loads((R/'registered-stock.json').read_text());dep={}
for n,q in stock.items():
 p=P/q['godot_path'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['git_blob'];dep[n]=q['godot_path']
(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
def tx(n,a):
 p=A/'textures'/(n+'.png');Image.fromarray(np.uint8(np.clip(np.round(a),0,255))).save(p);return base+'textures/'+p.name
def val(n,sz):
 return np.asarray(Image.open(P/dep[n]).convert('RGB').resize(sz,Image.Resampling.LANCZOS),dtype=float)@np.array([.2126,.7152,.0722])
metal='TEX_URB_Zinc_Weathered_001_BaseColor.png';raw=val(metal,(512,512));g=raw-raw.mean();yy,xx=np.mgrid[0:512,0:512];u=xx/511;v=yy/511
# Weather is spatially directed: runoff beneath both lip ends, dirt accumulation at lower frame,
# small fading near exposed top and matte micro variation from exact stock. No arbitrary noise.
streak=np.exp(-(u-.065)**2/.0019)*np.exp(-((v-.29)/.44)**2)*.85+np.exp(-(u-.92)**2/.0015)*np.exp(-((v-.35)/.43)**2)*.75
lower=np.exp(-(1-v)*19.)*(.45+.55*np.exp(-(u-.81)**2/.026))
top=np.exp(-v*14.)*.55
back=tx('Orchard_Weathered_Charcoal_Olive_BaseColor',np.array([54,58,49])+g[:,:,None]*.55-streak[:,:,None]*np.array([9,9,7])-lower[:,:,None]*np.array([9,10,7])+top[:,:,None]*np.array([13,12,8]))
zinc=tx('Orchard_Muted_Stamped_Metal_BaseColor',np.array([87,88,79])+g[:,:,None]*.60)
rr=val('Fenwick_ReturnedZinc_Roughness.png',(512,512))/255;med=np.median(rr,axis=1);cor=rr-(med-gaussian_filter1d(med,12,mode='wrap'))[:,None]
pr=tx('Orchard_Weathered_CastPaint_Roughness',np.clip(.71+(cor-.43)*.53+lower*.09+streak*.025,.3,.94)*255)
W,H=1536,1024
z=val(metal,(W,H));yy,xx=np.mgrid[0:H,0:W];u=xx/(W-1);v=yy/(H-1);g=(z-z.mean())*.19
run=np.exp(-(u-.046)**2/.0014)*np.exp(-((v-.24)/.48)**2)+np.exp(-(u-.95)**2/.0015)*np.exp(-((v-.39)/.48)**2)
low=np.exp(-(1-v)*17.)
b=np.array([64,70,53])+g[:,:,None]-run[:,:,None]*np.array([7,8,6])-low[:,:,None]*np.array([5,6,4])
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf';subpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ft=ImageFont.truetype(fontpath,108);sub=ImageFont.truetype(subpath,45)
mask=Image.new('L',(W,H),0);d=ImageDraw.Draw(mask)
d.text((W//2,120),'ORCHARD MEWS',font=ft,anchor='mm',fill=255)
d.text((W//2,207),'NEIGHBOURHOOD NOTICES',font=sub,anchor='mm',fill=235)
d.line((85,253,W-85,253),fill=219,width=5)
d.ellipse((42,39,63,60),fill=161);d.ellipse((W-63,39,W-42,60),fill=161)
a=np.asarray(mask,dtype=float)/255.;ink=np.array([220,218,194])+g[:,:,None]*.16
face=tx('Orchard_Original_Noticeboard_Header_BaseColor',b*(1-a[:,:,None])+ink*a[:,:,None])
frr=np.asarray(Image.fromarray(np.uint8(np.clip(cor*255,0,255))).resize((W,H),Image.Resampling.LANCZOS),dtype=float)/255
fr=tx('Orchard_Original_Board_Print_Roughness',np.clip(.66+(frr-.43)*.35-a*.04+low*.05,.2,.92)*255)
# Two wholly original printed notice graphics; separate physical cards use left/right atlas.
CW,CH=1024,512
z=val(metal,(CW,CH));g=(z-z.mean())*.13;yy,xx=np.mgrid[0:CH,0:CW]
local=(xx%512)/511;v=yy/511;edge=np.exp(-v*17.)*.65+np.exp(-(1-v)*20.)*.45+np.exp(-local*30.)*.38+np.exp(-(1-local)*30.)*.32
b=np.empty((CH,CW,3),float);b[:,:512]=[205,193,159];b[:,512:]=[191,201,185]
b+=g[:,:,None];b-=edge[:,:,None]*np.array([12,10,6])
card=Image.fromarray(np.uint8(np.clip(b,0,255)));d=ImageDraw.Draw(card)
big=ImageFont.truetype(fontpath,56);mid=ImageFont.truetype(fontpath,42);small=ImageFont.truetype(subpath,30)
for i,(headline,tag,lines) in enumerate((('MARKET DAY','SATURDAY',('Orchard courtyard','09:00 – 13:00','Neighbourhood market')),('COMMUNITY','ROOM OPEN',('TUESDAY • THURSDAY','18:00 – 20:00','All neighbours welcome')))):
 x=i*512+256;ink=(49,51,40) if i==0 else (43,69,62)
 d.rounded_rectangle((i*512+27,26,(i+1)*512-27,CH-25),radius=12,outline=ink,width=3)
 d.text((x,91),headline,font=big,anchor='mm',fill=ink)
 d.text((x,167),tag,font=mid,anchor='mm',fill=ink)
 d.line((i*512+58,205,(i+1)*512-58,205),fill=ink,width=4)
 for j,line in enumerate(lines):d.text((x,254+j*62),line,font=small,anchor='mm',fill=ink)
notice=tx('Orchard_Two_Original_Laminated_Notices_BaseColor',np.asarray(card))
paper_r=tx('Orchard_Laminated_Card_Roughness',np.clip((.79+edge*.042+g*.0019)*255,0,255))
d=lambda k:dep[k]
roles={'paint':dict(base=back,rough=pr,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.14),'zinc':dict(base=zinc,rough=d('Fenwick_ReturnedZinc_Roughness.png'),normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.22),'seal':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.19),'face':dict(base=face,rough=fr,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.06),'notice':dict(base=notice,rough=paper_r,normal=d('Fenwick_ReturnedZinc_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.025)}
def mat(role,q):
 keys=[k for k in ['base','normal','rough','metalmap']if k in q];out=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(keys))+' format=3]']+['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in keys]
 out+=['','[resource]','resource_name = "Orchard | '+role+'"','albedo_texture = ExtResource("base")','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(q['normalscale']),'roughness = '+str(q['roughscale']),'roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','metallic = '+str(q['metal']),'texture_filter = 5']
 if 'metalmap'in q:out+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
 (A/'materials'/f'MAT_Orchard_{role}.tres').write_text('\n'.join(out)+'\n')
for role,q in roles.items():mat(role,q)
fonts=[]
for p in (fontpath,subpath):
 bb=Path(p).read_bytes();fonts.append({'family':'DejaVu Sans (installed DejaVu/Bitstream Vera license; no font binary copied)','filename':Path(p).name,'sha256':hashlib.sha256(bb).hexdigest()})
report={'scope':'Original fictional neighborhood notice board, title and two original printed notices, separate real card surfaces; actual location-directed restrained runoff and lower-edge dirt on paint derived from registered zinc donor. No brand, external link, real signage, or functional fixing mechanism.','roles':roles,'graphic':{'title':'ORCHARD MEWS','board_resolution':[W,H],'cards_atlas_resolution':[CW,CH],'font_provenance':fonts,'cards':['MARKET DAY / SATURDAY','COMMUNITY / ROOM OPEN']}}
(O/'finishes-and-graphic-provenance.json').write_text(json.dumps(report,indent=2)+'\n')
ext=[];sh=[];nd=[];far=make('Far')
for role in roles:
 for tier in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+res+'meshes/SM_Orchard_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]')
 ext.append('[ext_resource type="StandardMaterial3D" path="'+res+'materials/MAT_Orchard_'+role+'.tres" id="S_'+role+'"]')
parts=[p for p in far if not p.name.startswith('Passive_Back_Mount_Head') and not p.name.startswith('Separate_Notice_Clip') and not p.name.startswith('Laminated_Paper_Notice')]
for p in parts:
 v,f,*_=p.compute();k=p.name
 if k in ('Physical_Closed_Extruded_Weather_Frame','Actual_Separate_Inset_Perimeter_Seal'):
  pts=v[f].reshape(-1,3);sh+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+k+'"]','data = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(a)for a in pts)+')','backface_collision = true','']
 else:
  pts=np.unique(v,axis=0);sh+=['[sub_resource type="ConvexPolygonShape3D" id="C_'+k+'"]','points = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(a)for a in pts)+')','']
 nd+=['[node name="Shape_'+k+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+k+'")','']
out=['[gd_scene load_steps='+str(1+len(roles)*3+len(parts))+' format=3]','']+ext+['']+sh+['[node name="OrchardMewsFictionalNoticeBoard" type="Node3D"]','metadata/asset_id = "B-STREET_SIGN-004"','metadata/scope = "Original fictional static neighborhood notice board, opaque inserts, inert environmental art."','']
for t in ('Near','Far'):
 for role in roles:out+=['[node name="'+t+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+t+'_'+role+'")','material_override = ExtResource("S_'+role+'")','custom_aabb = AABB(-0.283, -0.190, 0, 0.566, 0.384, 0.084)','visibility_range_begin = '+str(0. if t=='Near'else 8.),'visibility_range_end = '+str(8. if t=='Near'else 70.),'']
out+=['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nd
(A/'PF_OrchardMewsFictionalNoticeBoard.tscn').write_text('\n'.join(out)+'\n')
print('ORCHARD_NATIVE',len(roles),len(parts),report['graphic'])
