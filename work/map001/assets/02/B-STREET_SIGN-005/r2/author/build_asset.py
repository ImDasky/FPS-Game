"""Original Havencross two-sided perpendicular district blade. Passive game art, no hardware engineering or real signage."""
from pathlib import Path
import os,sys,json,math,hashlib
from collections import defaultdict
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('HAVEN_NATIVE_PROJECT',R/'production')).resolve();A=P/'Map001/Props/B-STREET_SIGN-005';O=R/'proof'
h=Path(os.environ.get('MAP001_CLOSED_MESH_HELPER',R.parent/'branwick/author/closed_mesh.py')).resolve();assert hashlib.sha256(h.read_bytes()).hexdigest()==json.loads((R/'registered-source-helper.json').read_text())['sha256']
sys.path.insert(0,str(h.parent))
from closed_mesh import Part,contour,axial
def loft(name,role,c,lev,near,mode,loop=False):
 p=Part(name,role);n=5 if near else 2;s=2 if near else 1;rr=[]
 for t,w,height,rad in lev:
  uvs=contour(w,height,rad,s,n) if w else [(0,0)]
  rr.append(p.ring([tuple(np.array(c)+np.array((t,v,u) if mode=='side' else(u,v,t)))for u,v in uvs]))
 p.flat_axis=0 if mode=='side'else 2; p.loop=loop
 return p.seal(rr,loop)
def slab(name,role,c,t0,t1,w,height,r,near,mode,e):
 return loft(name,role,c,[(t0,0,0,0),(t0,w-e,height-e,r-e),(t0+e,w,height,r),(t1-e,w,height,r),(t1,w-e,height-e,r-e),(t1,0,0,0)],near,mode)
def arm(name,y,near):
 # Rounded tapered cast silhouette, landing behind the original opaque face. Inert decorative game art.
 p=Part(name,'bracket');levels=[(.012,0,0,0),(.013,.018,.024,.007),(.018,.019,.024,.008),(.026,.018,.022,.007),(.037,.0145,.018,.007),(.055,.012,.015,.006),(.076,.010,.012,.005),(.104,.009,.010,.004),(.128,.008,.009,.004),(.144,.008,.009,.004),(.149,0,0,0)]
 if not near:levels=[levels[k]for k in (0,1,3,5,7,8,9,10)]
 rings=[]
 for z,w,h,r in levels:
  rings.append(p.ring([(x,y+v,z)for x,v in contour(w,h,r,1,5 if near else 2)]if w else [(0,y,z)]))
 return p.seal(rings)
def coupler(name,y,near):
 # Separate small decorative rolled return hugs the edge only; never extends onto the printed border.
 c=(0,y,0)
 return loft(name,'edge',c,[(.116,0,0,0),(.117,.0125,.014,.006),(.120,.014,.015,.0065),(.122,.0145,.015,.0065),(.129,.0145,.015,.0065),(.133,.0135,.014,.006),(.136,.012,.0125,.005),(.137,0,0,0)],near,'front')
def make(near):
 out=[slab('Original_Passive_Wall_Pad','pad',(0,0,0),0,.004,.051,.135,.018,near,'front',.001),
      slab('Cast_Back_Plate','bracket',(0,0,0),.003,.019,.053,.138,.018,near,'front',.003)]
 for i,y in enumerate([-.095,.095]):
  out.append(arm('Projected_Separate_Support_'+str(i),y,near))
  out.append(coupler('Decorative_Edge_Coupler_'+str(i),y,near))
  out.append(axial('Decorative_Cast_Cap_'+str(i),'edge',(0,y,.019),(0,0,1),[(0,0),(0,.008),(.004,.008),(.006,.0056),(.006,0)],20 if near else 8))
 # Independent rolled perimeter ring with real edge thickness; broad closed backing core.
 c=(0.,0,.320);w=.195;hh=.126;r=.022
 out.append(slab('Opaque_Two_Sided_Core','bracket',c,-.010,.010,w-.003,hh-.003,r-.003,near,'side',.002))
 out.append(loft('Rolled_Perimeter_Enamel_Rim','edge',c,[(-.012,w-.003,hh-.003,r-.003),(-.011,w,hh,r),(-.007,w+.0015,hh+.0015,r+.0015),(.007,w+.0015,hh+.0015,r+.0015),(.011,w,hh,r),(.012,w-.003,hh-.003,r-.003),(.010,w-.008,hh-.008,r-.008),(.006,w-.008,hh-.008,r-.008),(-.006,w-.008,hh-.008,r-.008),(-.010,w-.008,hh-.008,r-.008)],near,'side',True))
 for i,side in enumerate([-1,1]):
  lo,hi=sorted([side*.009,side*.0124]);out.append(slab('Separate_Glazed_Face_'+str(i),'face',c,lo,hi,w-.007,hh-.007,r-.007,near,'side',.0008))
 return out
def uvs(p,vv,n):
 x,y,z=vv.T;flat=np.argmax(np.abs(n))
 if p.role=='face':
  # Text reads independently from both opposite approaches. +X face sees +Z maps left-to-right negative when viewed from +X.
  u=(z-.320)/.376+.5
  if np.mean(x)>0:u=1-u
  return np.column_stack([u,(y+.119)/.238])
 if flat==0:return np.column_stack([(z-.125)/.390,(y+.142)/.284])
 if flat==1:return np.column_stack([x/.15+.5,z/.52])
 return np.column_stack([x/.112+.5,y/.284+.5])
def write_geo():
 (A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ['Near','Far']:
  stats[tier]=[];parts=defaultdict(list)
  for p in make(tier=='Near'):parts[p.role].append(p)
  for role,pp in parts.items():
   vi=ti=ni=0;lines=['# Original Havencross inert decorative asset SI metres +Y; +Z projection.']
   for p in pp:
    v,f,fn,vn,m=p.compute();stats[tier].append(m);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q)for q in v]
    for ff,nn in zip(f,fn):
     vv=v[ff];nr=vn[ff].copy()
     if hasattr(p,'flat_axis') and abs(nn[p.flat_axis])>.995 and not getattr(p,'loop',False):nr[:]=nn
     lines+=['vn %.7f %.7f %.7f'%tuple(q)for q in nr];uv=uvs(p,vv,nn)
     # Explicit non-degenerate UV fallback for near-perpendicular thin bevels.
     area=lambda u:abs(np.linalg.det(np.stack([u[1]-u[0],u[2]-u[0]])))
     if area(uv)<1e-10:
      k=int(np.argmax(np.abs(nn))); uv=vv[:,[(2,1),(0,2),(0,1)][k]]/.52
     assert area(uv)>1e-15
     lines+=['vt %.7f %.7f'%tuple(q)for q in uv]
     lines+=['f '+' '.join('%d/%d/%d'%(vi+int(a)+1,ti+k+1,ni+k+1)for k,a in enumerate(ff))];ti+=3;ni+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Havencross_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');return stats
def write_mat():
 dep={};stock=json.loads((R/'registered-stock.json').read_text());(A/'textures').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
 for k,q in stock.items():
  p=P/q['godot_path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256'];dep[k]=q['godot_path']
 base='Map001/Props/B-STREET_SIGN-005/'
 def tx(name,x):
  p=A/'textures'/(name+'.png');Image.fromarray(np.uint8(np.clip(np.round(x),0,255))).save(p,optimize=True);return base+'textures/'+p.name
 def raw(n,wh):return np.asarray(Image.open(P/dep[n]).convert('L').resize(wh,Image.Resampling.LANCZOS),dtype=float)
 zinc='TEX_URB_Zinc_Weathered_001_BaseColor.png';g=raw(zinc,(320,320));g=gaussian_filter(g,.45);g-=g.mean()
 yy,xx=np.mgrid[0:320,0:320];u=xx/319;v=yy/319
 # Protected casting corners are dark; exposed lower contact edge and top return show mild directional chalking.
 band=np.exp(-v*23)*.75+np.exp(-(1-v)*17)*.45
 bracket=tx('Havencross_Coated_Cast_BaseColor',np.array([43,45,42])+g[:,:,None]*.50+band[:,:,None]*[7,7,6])
 rough=raw('TEX_URB_Zinc_Weathered_001_Roughness.png',(320,320))/255
 cast_r=tx('Havencross_Cast_Independent_Roughness',np.clip(.64+(rough-np.median(rough,axis=1)[:,None])*.46+band*.055,.46,.80)*255)
 W,H=896,560;g=raw(zinc,(W,H));g-=g.mean();yy,xx=np.mgrid[0:H,0:W];u=xx/(W-1);v=yy/(H-1)
 border=np.exp(-u*30)+np.exp(-(1-u)*30)+np.exp(-v*30)+np.exp(-(1-v)*30)
 drip=np.exp(-(u-.065)**2/.0006)*np.exp(-(v-.38)**2/.12)+np.exp(-(u-.94)**2/.0009)*np.exp(-(v-.60)**2/.21)
 b=np.array([42,65,70])+g[:,:,None]*.21+border[:,:,None]*[8,9,7]-drip[:,:,None]*[6,4,3]
 im=Image.fromarray(np.uint8(np.clip(b,0,255)));d=ImageDraw.Draw(im)
 f='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf';sf='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
 d.rounded_rectangle((29,29,W-30,H-30),radius=47,outline=(212,196,151),width=5)
 d.rounded_rectangle((40,40,W-41,H-41),radius=38,outline=(99,113,104),width=2)
 d.text((W//2,185),'HAVEN',font=ImageFont.truetype(f,124),anchor='mm',fill=(218,217,193))
 d.text((W//2,301),'CROSS',font=ImageFont.truetype(f,124),anchor='mm',fill=(218,217,193))
 d.line((180,382,W-181,382),fill=(183,162,117),width=4)
 d.text((W//2,437),'COURTYARD QUARTER',font=ImageFont.truetype(sf,44),anchor='mm',fill=(212,196,151))
 face=base+'textures/Havencross_Original_Two_Sided_Glazed_Print.png'
 ref=json.loads((O/'prior-original-graphic-reference.json').read_text())
 assert hashlib.sha256((P/face).read_bytes()).hexdigest()==ref['sha256']
 g2=raw('TEX_URB_Zinc_Weathered_001_Roughness.png',(W,H))/255
 face_r=tx('Havencross_Glaze_Independent_Roughness',np.clip(.245+(g2-np.median(g2,axis=1)[:,None])*.11+border*.065+drip*.030,.20,.43)*255)
 # Muted edge with stock-derived nonuniform zinc, not white/chrome.
 h=raw(zinc,(320,320));h-=h.mean()
 # Exposure variation follows edges as opposed to arbitrary dirt/noise.
 edge=tx('Havencross_Muted_Zinc_Return_BaseColor',np.array([113,117,110])+h[:,:,None]*1.25+band[:,:,None]*[7,7,6])
 edge_r=tx('Havencross_Muted_Zinc_Return_Roughness',np.clip(.59+(rough-np.mean(rough))*.60+band*.055,.43,.79)*255)
 d=lambda n:dep[n];normal=d('Fenwick_ReturnedZinc_NormalGL.png');rr=d('Fenwick_ReturnedZinc_Roughness.png')
 roles={'bracket':dict(base=bracket,rough=cast_r,normal=normal,metal=0.,roughscale=1.,normalscale=.065),
 'edge':dict(base=edge,rough=edge_r,normal=normal,metal=1.,metalmap=d('TEX_URB_Zinc_Weathered_001_Metallic.png'),roughscale=1.,normalscale=.10),
 'face':dict(base=face,rough=face_r,normal=normal,metal=0.,roughscale=1.,normalscale=.035),
 'pad':dict(base=d('Fenwick_rubber_BaseColor.png'),rough=d('Fenwick_rubber_Roughness.png'),normal=d('Fenwick_rubber_NormalGL.png'),metal=0.,roughscale=1.,normalscale=.10)}
 for role,q in roles.items():
  ids=[k for k in ['base','rough','normal','metalmap']if k in q];s=['[gd_resource type="StandardMaterial3D" load_steps='+str(len(ids)+1)+' format=3]']
  s += ['[ext_resource type="Texture2D" path="res://'+q[k]+'" id="'+k+'"]'for k in ids]
  s+=['','[resource]','resource_name = "Havencross | '+role+'"','albedo_texture = ExtResource("base")','roughness = 1.0','roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','normal_enabled = true','normal_scale = '+str(q['normalscale']),'normal_texture = ExtResource("normal")','metallic = '+str(q['metal']),'texture_filter = 5']
  if 'metalmap'in q:s+=['metallic_texture = ExtResource("metalmap")','metallic_texture_channel = 0']
  (A/'materials'/('MAT_Havencross_'+role+'.tres')).write_text('\n'.join(s)+'\n')
 prov={'roles':roles,'scope':'R2 corrected localized decorative cast junction, original graphic referenced byte-identically, independently adjusted glaze roughness, muted zinc return and cast coating derived from registered stock. No new scan or microgeometry claim.','original_text':'HAVEN / CROSS / COURTYARD QUARTER','typeface':[{'file':Path(p).name,'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest(),'license':'Installed DejaVu Sans / Bitstream Vera font license; font binaries not distributed.'}for p in (f,sf)]}
 (O/'finishes-and-graphic-provenance.json').write_text(json.dumps(prov,indent=2)+'\n');return roles
def write_scene(roles,stats):
 base='res://Map001/Props/B-STREET_SIGN-005/';ext=[];nd=[];sh=[];coll=[]
 for role in roles:
  for tier in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+base+'meshes/SM_Havencross_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]')
  ext.append('[ext_resource type="StandardMaterial3D" path="'+base+'materials/MAT_Havencross_'+role+'.tres" id="S_'+role+'"]')
 for p in make(False):
  if p.name.startswith('Decorative_Cast_Cap'):continue
  v,f,*_=p.compute();shape='ConcavePolygonShape3D'if p.name=='Rolled_Perimeter_Enamel_Rim' else 'ConvexPolygonShape3D'
  q=v[f].reshape(-1,3)if shape.startswith('Concave')else np.unique(v,axis=0)
  sh+=['[sub_resource type="'+shape+'" id="C_'+p.name+'"]',('data'if shape.startswith('Concave')else'points')+' = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(a)for a in q)+')']
  if shape.startswith('Concave'):sh+=['backface_collision = true']
  else:sh+=['margin = 0.0001']
  sh+=[''];coll+=['[node name="Shape_'+p.name+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+p.name+'")','']
 for tier in ('Near','Far'):
  for role in roles:
   nd+=['[node name="'+tier+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+tier+'_'+role+'")','material_override = ExtResource("S_'+role+'")','visibility_range_begin = '+('0.0'if tier=='Near'else'8.0'),'visibility_range_end = '+('8.0'if tier=='Near'else'70.0'),'']
 (A/'PF_HavencrossFictionalProjectedDistrictMarker.tscn').write_text('\n'.join(['[gd_scene load_steps='+str(1+len(ext)+len(sh)//4)+' format=3]','']+ext+['']+sh+['[node name="HavencrossFictionalProjectedDistrictMarker" type="Node3D"]','metadata/asset_id = "B-STREET_SIGN-005"','']+nd+['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+coll)+'\n')
 print('HAVENCROSS_R2_GEOMETRY',[(tier,len(rows),sum(q['triangles']for q in rows))for tier,rows in stats.items()])
if __name__=='__main__':
 s=write_geo();r=write_mat();write_scene(r,s)
