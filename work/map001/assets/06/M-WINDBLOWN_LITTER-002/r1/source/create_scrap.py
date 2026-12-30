"""Original folded torn scrap visual geometry and authored PBR material artwork.
No actual wind, real material movement or gameplay/physics interaction."""
from pathlib import Path
from collections import Counter
import hashlib,json,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1]
nx,ny=8,9;V=[];UV=[]
L=[-.089,-.103,-.096,-.102,-.091,-.096,-.094,-.082,-.067]
R=[.083,.104,.096,.102,.092,.102,.088,.098,.077]
for j,z0 in enumerate(np.linspace(-.075,.075,ny)):
 for i,t in enumerate(np.linspace(0,1,nx)):
  z=z0+(.0021*np.sin(t*10.+.72*j)+.0011*np.sin(t*22.+1.83*j))*(1. if j in [0,8] else .22)
  x=L[j]*(1-t)+R[j]*t
  # Torn folded sheet with a shallow real curved ridge and lifted torn corner.
  ridge=.0075*np.exp(-((x-.32*z-.006)/.016)**2)
  curl=.0155*max(0.,(t-.72)/.28)**2*(.44+.56*(.5+.5*np.sin(21*z)))+.0095*max(0.,(-z-.038)/.037)**2*(1-t)
  cup=.0035*np.sin(19*x+.63*np.sin(z*24))+.0016*np.cos(z*31)
  y=.0045+ridge+curl+cup
  V.append([x,y,z]);UV.append([t,j/(ny-1)])
V=np.asarray(V,float);V[:,1]-=V[:,1].min()+.00015;n=len(V);V=np.vstack([V,V-[0,.00065,0]])
UV=np.array(UV+[[1-u,v]for u,v in UV])
# Top faces use outward upward orientation in native world. Bottom and border are closed.
F=[]
for j in range(ny-1):
 for i in range(nx-1):
  a=j*nx+i;b=a+1;c=a+nx;d=c+1
  for f in [(a,d,b),(a,c,d)] if (i+j)%2 else [(a,c,b),(b,c,d)]:
   F.extend([f,(f[2]+n,f[1]+n,f[0]+n)])
B=list(range(nx))+[j*nx+nx-1 for j in range(1,ny)]+list(range(n-2,n-nx-1,-1))+[j*nx for j in range(ny-2,0,-1)]
for a,b in zip(B,B[1:]+B[:1]):F.extend([(a,b,a+n),(b,b+n,a+n)])
E=Counter(tuple(sorted((f[i],f[(i+1)%3])))for f in F for i in range(3));assert set(E.values())=={2};vol=sum(np.dot(V[a],np.cross(V[b],V[c]))/6 for a,b,c in F);assert vol>0,vol
# Assign explicit smooth normals to the two sheet faces, edge normals stay physical.
nn=np.zeros_like(V)
for k,f in enumerate(F[:(nx-1)*(ny-1)*4]):
 p=V[list(f)];N=np.cross(p[1]-p[0],p[2]-p[0])
 for i in f:nn[i]+=N
nn/=np.linalg.norm(nn,axis=1,keepdims=True)
obj=r/'production/SM_URB_MerecrossTornLeaflet_002.obj'
obj.write_text('# Original actual folded closed paper fragment, meters\n'+'\n'.join('v %.9f %.9f %.9f'%tuple(x)for x in V)+'\n'+'\n'.join('vt %.9f %.9f'%tuple(u)for u in UV)+'\n'+'\n'.join('vn %.9f %.9f %.9f'%tuple(u)for u in nn)+'\n'+'\n'.join('f '+' '.join(f'{i+1}/{i+1}/{i+1}'for i in f)for f in F)+'\n')
(r/'production/scrap_source_geometry.json').write_text(json.dumps({'vertices_m':V.tolist(),'uv':UV.tolist(),'normals':nn.tolist(),'closed_faces':F,'top_vertex_count':n,'source_triangles':len(F)},separators=(',',':'))+'\n')
# Original muted worn newsprint without external imagery. Structured fibers, original typography and folded-paper surface variation.
N=256;y,x=np.mgrid[0:N,0:N];u=x/(N-1);v=y/(N-1)
tone=3.7*np.sin(2*np.pi*(.71*u+.19*v))+2.1*np.cos(2*np.pi*(.24*u+1.12*v))
edge=np.maximum(0,(np.maximum(abs(2*u-1),abs(2*v-1))-.82)/.18)
local=np.exp(-((u-.13)**2+(v-.82)**2)/.014)
albedo=np.array([176,169,149])[None,None,:]+tone[:,:,None]-edge[:,:,None]*np.array([8,9,9])-local[:,:,None]*np.array([8,7,6])
im=Image.fromarray(np.uint8(np.clip(albedo,0,255)),'RGB');D=ImageDraw.Draw(im)
f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
D.text((21,19),'DISTRICT SERVICE',font=ImageFont.truetype(B,16),fill=(111,108,96))
D.text((23,40),'PUBLIC NOTICE / 04',font=ImageFont.truetype(f,10),fill=(126,121,108))
D.line((20,57,229,57),fill=(121,116,105),width=1)
for col,x0 in enumerate([20,95,170]):
 for j in range(16):
  y0=68+j*9
  if y0>214:continue
  for k in range(6 if (j+col)%4 else 4):
   d=3+(k+j+col)%5;D.line((x0+k*9,y0,x0+k*9+d,y0),fill=(139-(j%3)*3,131-(j%3)*2,115-(j%3)*2),width=1)
# Faint oriented fibre strokes, not random noise used as geometry substitute.
for j in range(102):
 x0=(43*j+13)%246;y0=(91*j+7)%250;le=2+(j*19)%7
 D.line((x0,y0,min(255,x0+le),min(255,y0+1)),fill=(169+j%5,161+j%4,143+j%3),width=1)
im.save(r/'production/paper_albedo.png')
rough=np.uint8(np.clip(226+6*edge-12*np.exp(-((u-.54-.13*v)/.07)**2)+3*np.sin(2*np.pi*v),0,255));Image.fromarray(rough,'L').save(r/'production/paper_roughness.png')
o={'scope':'Actual original closed editorial folded paper geometry in meters with authored albedo/roughness and UV/normals. No actual physics.','vertices':len(V),'triangles':len(F),'edges_each_two_faces':len(E),'signed_volume_m3':float(vol),'dimensions_m':(V.max(0)-V.min(0)).tolist(),'material_maps':{}}
for p in sorted(r.glob('production/*.png')):o['material_maps'][p.name]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':Image.open(p).size}
(r/'evidence/editable-shape-topology.json').write_text(json.dumps(o,indent=2)+'\n')
