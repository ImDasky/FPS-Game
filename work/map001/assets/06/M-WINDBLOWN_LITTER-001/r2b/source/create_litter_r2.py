"""Original small cosmetic paper and dried leaf source geometry and authored material maps.
Visual art only; no real wind/transport model or gameplay mechanisms."""
from pathlib import Path
import json,math,hashlib,random
from collections import Counter
import numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1]
def mesh(name,front,nx,ny,thick):
 V=np.array(front,float);n=len(V);V=np.vstack([V,V-[0,0,thick]]);UV=np.array([[i/(nx-1),1-j/(ny-1)]for j in range(ny)for i in range(nx)]+[[1-i/(nx-1),1-j/(ny-1)]for j in range(ny)for i in range(nx)])
 faces=[]
 for j in range(ny-1):
  for i in range(nx-1):
   a=j*nx+i;b=a+1;c=a+nx;d=c+1
   F=[(a,b,d),(a,d,c)]if(i+j)%2==0 else [(a,b,c),(b,d,c)]
   for f in F:faces.extend([('front',f),('reverse',(f[2]+n,f[1]+n,f[0]+n))])
 B=list(range(nx))+[i*nx+nx-1 for i in range(1,ny)]+list(range(n-2,n-nx-1,-1))+[i*nx for i in range(ny-2,0,-1)]
 for a,b in zip(B,B[1:]+B[:1]):faces.extend([('edge',(b,a,a+n)),('edge',(b,a+n,b+n))])
 E=Counter(tuple(sorted((f[i],f[(i+1)%3])))for k,f in faces for i in range(3));assert set(E.values())=={2}
 vol=sum(np.dot(V[a],np.cross(V[b],V[c]))/6 for _,(a,b,c) in faces);assert vol>0
 nsum=np.zeros_like(V)
 for k,f in faces:
  x,y,z=V[list(f)];N=np.cross(y-x,z-x)
  if k!='edge':
   for i in f:nsum[i]+=N
 vertices=[];normals=[];colors=[];uv=[]
 for k,f in faces:
  x,y,z=V[list(f)];normal=np.cross(y-x,z-x);normal/=np.linalg.norm(normal)
  tone={'front':[1.,1.,1.],'reverse':[.90,.88,.85],'edge':[.63,.59,.52]}[k]
  for i in (f[0],f[2],f[1]):
   N=normal if k=='edge' else nsum[i]/np.linalg.norm(nsum[i])
   vertices.append(list(V[i]));normals.append(list(N));colors.append([*tone,1.]);uv.append(list(UV[i]))
 p=r/'production'/f'SM_URB_Harrowby_{name}.obj';p.write_text('# Original editable physical sheet R2\n'+'\n'.join('v %.8f %.8f %.8f'%tuple(v) for v in V)+'\n'+'\n'.join('vt %.8f %.8f'%tuple(v) for v in UV)+'\n'+'\n'.join('f '+' '.join(f'{i+1}/{i+1}'for i in f)for _,f in faces)+'\n')
 return {'shape':name,'closed_source_vertices':len(V),'triangles':len(faces),'closed_edges':len(E),'signed_volume_art_units':float(vol),'vertices':vertices,'normals':normals,'colors':colors,'uv':uv}
# Physically curled and irregularly torn paper; a rounded diagonal fold, independent edge curl.
P=[]
left=[-.42,-.48,-.45,-.47,-.405,-.45,-.38,-.34]
right=[.42,.46,.43,.48,.445,.40,.435,.38]
for j,y in enumerate(np.linspace(-.49,.49,8)):
 for i,t in enumerate(np.linspace(0,1,7)):
  x=left[j]*(1-t)+right[j]*t
  yy=y+(.018*np.sin(8*t+.6*j)+.010*np.sin(20*t+1.17*j))*(1 if j in (0,7) else .22)
  crease=.075*np.exp(-((x-.27*y+.055)/.125)**2)
  saddle=.085*(.38*np.sin(5.8*y)+.70*np.sin(5.2*x+1.6*y))+.035*x*y
  curl=.14*(max(0.,(t-.74)/.26)**2)*(.35+.65*np.cos(2.4*y))+.105*max(0.,(-y-.26)/.23)**2*(.35+.65*(1-t))
  P.append([x,yy,crease+saddle+curl])
paper=mesh('PaperFold_001',P,7,8,.006)
# Asymmetric lanceolate dry leaf, nonuniform scalloped edges, raised real center vein and lateral ridges.
P=[]
widths=[.010,.055,.132,.212,.268,.292,.249,.208,.154,.075,.009]
for j,y in enumerate(np.linspace(-.50,.50,11)):
 for i,t in enumerate(np.linspace(-1,1,7)):
  w=widths[j];c=.048*np.sin(3.2*y)+.026*y
  amp=(1 if i in (0,6) else .12);serr=[0,.08,-.06,.10,-.055,.05,-.085,.06,-.04,.07,0][j];x=c+t*w*(1+amp*(serr+(0.042 if t>0 else -.018)*np.sin(j*1.8)))
  yy=y+.012*abs(t)*np.sin(j*1.52+float(t>0))
  fold=.047*(1-abs(t))+.022*np.exp(-((t)/.21)**2)
  vein=.011*(np.cos(2*np.pi*(4.6*y-0.55*abs(t)))+1)/2*(1-abs(t)) if j not in (0,10) else 0.
  curl=.065*abs(t)**2*(.62*np.sin(5*y+1.0)+.30*t)
  z=.055*np.sin(4.4*y)+fold+vein+curl
  P.append([x,yy,z])
leaf=mesh('DryLeaf_001',P,7,11,.004)
# Authored material artwork. No stochastic noise substitute; structured fibers, authored print and leaf vein detail.
T=256;Y,X=np.mgrid[0:T,0:T];u=X/(T-1);v=Y/(T-1)
base=np.array([178.,172.,157.])[None,None,:]
paper_tone=3*np.sin(2*np.pi*(1.10*u+.28*v))+2.2*np.cos(2*np.pi*(.31*u+1.15*v))
im=Image.fromarray(np.uint8(np.clip(base+paper_tone[:,:,None]+np.array([1.,0.,-1.]),0,255)),'RGB');d=ImageDraw.Draw(im)
# Fictional printed design, restrained faded ink, no outside text or copied graphic.
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bf='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
d.text((25,17),'DISTRICT',font=ImageFont.truetype(bf,15),fill=(113,109,102))
d.text((26,37),'LOCAL NOTES',font=ImageFont.truetype(f,8),fill=(125,120,111))
d.line((23,52,233,52),fill=(124,120,109),width=1)
for col,x in enumerate([25,103,179]):
 for j in range(18):
  y=60+j*8
  if y>210:continue
  leng=55 if (j+2*col)%5 else 35
  for k,dx in enumerate(range(0,leng,9)):
   d.line((x+dx,y,x+dx+max(3,6-(j+k+col)%3),y),fill=(137-(j%3)*3,131-(j%3)*3,120-(j%3)*2),width=1)
# Fine directional paper fiber marks selectively apparent, not random grain overlay.
for j in range(74):
 x=(37*j+13)%241;y=(89*j+31)%252;length=3+(j*19)%7
 d.line((x,y,min(255,x+length),min(255,y+1)),fill=(169+(j%4),163+(j%4),149+(j%4)),width=1)
im.save(r/'production/paper_albedo.png')
rough=np.clip(221+5*np.sin(2*np.pi*(u+.51*v))-18*np.exp(-((u-.55+.18*v)/.06)**2),0,255).astype(np.uint8)
Image.fromarray(rough,'L').save(r/'production/paper_roughness.png')
# Dry leaf artwork anchored to central + secondary veins, marginal desiccation and directional color zones.
t=2*u-1;central=np.exp(-(t/.045)**2)
vein=np.exp(-(np.sin(np.pi*(4.6*(.5-v)-.55*abs(t)))/.13)**2)*(1-abs(t))
edge=np.maximum(0,(abs(t)-.71)/.29)**1.4
mature=(np.sin(np.pi*v)**.7)*(.6+.4*np.cos(4.3*t+2.0*v))
base=np.stack([126+25*mature-17*edge-21*central-15*vein,83+21*mature-18*edge-9*central-10*vein,39+12*mature-9*edge+5*central-5*vein],2)
Image.fromarray(np.uint8(np.clip(base,0,255)),'RGB').save(r/'production/leaf_albedo.png')
rough=np.uint8(np.clip(226+13*edge-13*central-8*vein,0,255));Image.fromarray(rough,'L').save(r/'production/leaf_roughness.png')
reg=json.loads((r.parent/'r1/production/art_profile.json').read_text());reg['revision']='R2b';reg['scope']+=' R2 improves geometry and material art only. Original motion unchanged.'
(r/'production/art_profile.json').write_text(json.dumps(reg,indent=2)+'\n')
shapes=[paper,leaf];(r/'production/shapes.json').write_text(json.dumps({'shapes':shapes},separators=(',',':'))+'\n')
(r/'production/HarrowbyData.gd').write_text('extends RefCounted\n# Generated original editable native data R2.\nconst SHAPES='+json.dumps(shapes,separators=(',',':'))+'\nconst PROFILE='+json.dumps(reg,separators=(',',':'))+'\n')
out={'scope':'Actual closed editable meshes and source material maps, authored physical relief, no billboards. No physical wind model.','source_roles':[{k:a[k]for k in ['shape','closed_source_vertices','triangles','closed_edges','signed_volume_art_units']}for a in shapes],'actual_native_proxy_triangle_budget':4*paper['triangles']+2*leaf['triangles'],'material_map_files':{}}
for p in r.glob('production/*.png'):
 im=Image.open(p).convert('RGB');out['material_map_files'][p.name]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':list(im.size),'source_top_left_rgb':list(im.getpixel((0,0))),'source_center_rgb':list(im.getpixel((128,128)))}
(r/'evidence/editable-shape-topology.json').write_text(json.dumps(out,indent=2)+'\n')
