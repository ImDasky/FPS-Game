"""Beryl R1.1 same-ID witness. Four photographed-alloy stock patches for turned hardware. Replace inappropriate vertical cabinet-brush marks flowing through screw crowns. No paint slashes—the topology supplies the slots."""
from pathlib import Path
import hashlib,json,numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1];base=root.parents[1];P=root/'production';E=root/'evidence';orig=base/'production';hdoc=json.loads((base/'evidence/registered-brass-and-contact.json').read_text())
W=512;N=256;scale=7.40
locs=[(25,75,.28),(-25,75,-.51),(25,-75,-.18),(-25,-75,.70)]
D=np.asarray(Image.open(base/'provider/registered/ExteriorAlloy_diff.png').convert('RGB'),float)/255
R=np.asarray(Image.open(base/'provider/registered/ExteriorAlloy_rough.png').convert('L'),float)/255
NN=np.asarray(Image.open(base/'provider/registered/ExteriorAlloy_nor_gl.png').convert('RGB'),float)/255
def lin(a):return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a):return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,0)**(1/2.4)-.055)
def u8(a):return np.rint(np.clip(a,0,1)*255).astype('uint8')
Al=np.zeros((W,W,3),np.uint8);Nm=Al.copy();ORM=Al.copy()
# i,j indexing each cell in UV, equivalent to lower-left at pixel y=511 for the OBJ.
for j,(cx,cy,t) in enumerate(locs):
 ix=j%2;iy=j//2; X=(np.arange(N,dtype=float)+.5)/N*scale-scale/2;Y=((N-np.arange(N,dtype=float)-.5)/N-.5)*scale
 xx,yy=np.meshgrid(X,Y);cos,sin=np.cos(t),np.sin(t);wx=xx*cos-yy*sin+cx;wy=xx*sin+yy*cos+cy
 ax=np.clip((wx/68+.5)*D.shape[1],0,D.shape[1]-1);ay=np.clip((.5-wy/180)*D.shape[0],0,D.shape[0]-1)
 # Actual regional stock pigment and roughness for each screw—not the plate's authored/polished finish.
 from scipy.ndimage import map_coordinates
 read=lambda im:map_coordinates(im,[ay,ax],order=1,mode='nearest')
 dif=np.stack([read(D[:,:,i])for i in range(3)],-1);stock=lin(dif)@np.array([.2126,.7152,.0722])
 kr=read(R);rad=np.hypot(xx,yy);theta=np.arctan2(yy,xx)
 # Spinning/dressing: roughness rises toward the formed rim; shielded slot surface remains a modestly more matte alloy.
 patio=np.clip(.69+.32*(stock/(np.median(stock)+1e-6)),.72,1.28)
 groove=np.sin(2*np.pi*(rad/.147+.018*np.sin(2*theta+.9*j))) # gently imperfect original concentric hand-finished turn, 0.147mm feed
 proper=np.clip(.30+.085*(kr-.42)+.07*np.clip((rad-2.)/1.05,0,1)+.021*groove, .248,.51)
 sheltered=np.clip((.47-np.abs(yy))/.21,0,1);proper+=.077*sheltered
 color=np.array([.66,.495,.206])[None,None,:]*patio[...,None]**.29*(1-.022*sheltered[...,None])
 # Height amplitude <=1.58µm even with the rim; tiny radial normal responds to lighting. Never a baked dark slot.
 relief=.00155*np.cos(2*np.pi*rad/.147+.09*np.sin(2*theta+j))*(1-.46*sheltered)
 DY,DX=np.gradient(relief,scale/N,scale/N);tx=-DX-.038*(read(NN[...,1])*2-1);ty=DY+.038*(read(NN[...,0])*2-1)
 normal=np.stack([tx,ty,np.ones_like(tx)],-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
 yy0=(1-iy)*N;xx0=ix*N;sl=np.s_[yy0:yy0+N,xx0:xx0+N,:];Al[sl]=u8(srgb(color));Nm[sl]=u8(.5*normal+.5);ORM[sl]=u8(np.stack([np.ones_like(rad),proper,np.clip(.946-.014*sheltered,.91,.96)],-1))
for name,v in [('Beryl_R11_TurnedAlloy',Al),('Beryl_R11_TurnedGL',Nm),('Beryl_R11_TurnedORM',ORM)]:Image.fromarray(v).save(P/(name+'.png'))
def meshfile(tier):
 f=orig/('SM_URB_Beryl_Heads_'+tier+'.obj');l=f.read_text().splitlines();v=np.asarray([list(map(float,s.split()[1:])) for s in l if s.startswith('v ')])*1000.
 ns=[s for s in l if s.startswith('vn ')];fv=[[tuple(map(int,a.split('/'))) for a in line.split()[1:]]for line in l if line.startswith('f ')]
 uids={};uv=[];tr=[];bad=0
 for face in fv:
  p=v[[y[0]-1 for y in face]];i=int(np.argmin([(p[:,0].mean()-x)**2+(p[:,1].mean()-y)**2 for x,y,t in locs]))
  x,y,t=locs[i];c,s=np.cos(t),np.sin(t);q=p.copy();q[:,:2]=(p[:,:2]-[x,y])@np.array([[c,-s],[s,c]])
  normal=np.cross(q[1]-q[0],q[2]-q[0]);chart=np.argmax(abs(normal));corn=[]
  for vv,old in zip(q,face):
   x0,y0,z0=vv
   a,b=(x0,y0) if chart==2 else (x0,z0-1.30) if chart==1 else (z0-1.30,y0)
   key=tuple(np.round(((np.array([a,b])/scale+.5)+[i%2,i//2])/2,9))
   if key not in uids:uids[key]=len(uv)+1;uv.append(key)
   corn.append((old[0],uids[key],old[2]))
  top=np.asarray([uv[k[1]-1]for k in corn]);a,b=top[1]-top[0],top[2]-top[0]
  bad+=int(abs(a[0]*b[1]-a[1]*b[0])<1.e-14);tr.append(corn)
 assert not bad
 data=['# Authored physical screw positions, triangles and visual normals unchanged. Registered per-head finite turned-material chart.','o Beryl_'+tier+'_TurnedCrowns','s on',*[s for s in l if s.startswith('v ')],*['vt %.9f %.9f'%x for x in uv],*ns,*['f '+' '.join('%s/%s/%s'%i for i in t) for t in tr]]
 out=P/('SM_URB_Beryl_Heads_'+tier+'_R11.obj');out.write_text('\n'.join(data)+'\n')
 return {'tier':tier,'input':f.name,'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'output':out.name,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'positions_unchanged':len(v),'normals_unchanged':len(ns),'triangles_unchanged':len(fv),'zero_uv_area':bad}
old=(orig/'MAT_URB_Beryl_HandTouchedBrass.tres').read_text()
for a,b in [('Beryl_AlloyBase','Beryl_R11_TurnedAlloy'),('Beryl_GLMicro','Beryl_R11_TurnedGL'),('Beryl_PackedORM','Beryl_R11_TurnedORM'),('Beryl / brushed yellow alloy, center hand contact / 68 x 180 mm finite chart','Beryl / separately turned and slightly sheltered brass crowns, individually registered'),('anisotropy = 0.24','anisotropy = 0.0')]:old=old.replace(a,b)
(P/'MAT_URB_Beryl_TurnedCrowns_R11.tres').write_text(old)
scene=(orig/'PF_URB_Beryl_FittedPushPlate.tscn').read_text().replace('load_steps=7','load_steps=8')
for filename in ['SM_URB_Beryl_Escutcheon_Near.obj','SM_URB_Beryl_Escutcheon_Far.obj','SM_URB_Beryl_Fitted_Distant.obj','MAT_URB_Beryl_HandTouchedBrass.tres']:
 scene=scene.replace('path="'+filename,'"PLACEHOLDER'+filename).replace('"PLACEHOLDER','path="../../../production/')
scene=scene.replace('Beryl_Heads_Near.obj','Beryl_Heads_Near_R11.obj').replace('Beryl_Heads_Far.obj','Beryl_Heads_Far_R11.obj')
scene=scene.replace('[node name="BerylDecorativeBrass"','[ext_resource type="Material" path="MAT_URB_Beryl_TurnedCrowns_R11.tres" id="7"]\n[node name="BerylDecorativeBrass"')
for id in ['2','4']:scene=scene.replace('mesh = ExtResource("'+id+'")\nmaterial_override = ExtResource("5")','mesh = ExtResource("'+id+'")\nmaterial_override = ExtResource("7")')
(P/'PF_URB_Beryl_FittedPushPlate_R11.tscn').write_text(scene)
record={'asset':'K-METAL-006 Beryl same-slot R1.1 paired material for 4 recessed crown heads only','why':'Original brushed contact face flowed implausibly through all four fasteners. Geometry is unchanged, using registered regional alloy base, protected slot floors and independent concentric turning instead. Outer face, authored contact, physical fit and receiver unchanged.','input_crops':hdoc['registered_lossless_input'],'stock_license':hdoc['input_license'],'package_reuses':'Canonical R1 accepted geometry/source, not a new inventory slot.','atlas_px':[512,512],'physical_chart_mm_per_cell':scale,'frequency_mm':.147,'fine_turn_microns_amplitude':1.55,'head_meshes':[meshfile(t)for t in ['Near','Far']],'visual':'Unreviewed until mounted A/B. This is not a mechanical design.'}
(E/'turned-source-check.json').write_text(json.dumps(record,indent=2)+'\n')
print([r['triangles_unchanged'] for r in record['head_meshes']])
