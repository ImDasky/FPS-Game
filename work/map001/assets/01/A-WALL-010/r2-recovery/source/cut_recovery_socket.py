"""New Fenwick R2 recovery receiver; NOT the missing historical R1 socket.
Original panel meshes are unchanged, socket and cast bearing geometry are newly authored for an inert prop.
Requires the verified original Bricks085 donor channels. +Y up, +Z outdoors. Metres.
"""
import numpy as np, hashlib, json, math, sys
from scipy.spatial import Delaunay
from scipy.ndimage import gaussian_filter, label, distance_transform_edt, map_coordinates
from PIL import Image
from pathlib import Path
D,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
def donor(tag,sha):
 p=D/f'TEX_URB_Brick_Aged_001_{tag}.png';assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 return np.asarray(Image.open(p))
H=donor('HeightSource16','beaa3e41feeaafbf7e0b9fc757a0ad56f0ff550c9beddab3448f5f4ce12779cf').astype(float)/65535
rgb=donor('BaseColor','a2b7b831f3e64e2882d315e6ea490027a1bee185aae60536ff59826a3d196836').astype(float)
neutral=gaussian_filter(rgb[:,:,0]-rgb[:,:,1],1.0,mode='wrap')<23.5
lab,_=label(neutral);ids=np.unique(lab[neutral.mean(axis=1)>.82]);m=np.isin(lab,ids[ids>0]);pad=np.pad(m,32,mode='wrap');sdf=gaussian_filter((distance_transform_edt(pad)-distance_transform_edt(~pad))[32:-32,32:-32],.55,mode='wrap')
X0,X1,Y0,Y1=1.394,2.954,.495,2.385
def save(name,v,f,uvfront=None,front=0):
 v=np.array(v);f=np.array(f,dtype=int);p=v[f];vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
 if vol<0: f=f[:,[0,2,1]];p=v[f];vol=-vol
 normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); assert np.min(np.linalg.norm(normal,axis=1))>1e-10
 edge=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);_,count=np.unique(edge,axis=0,return_counts=True);assert np.all(count==2),name
 t=np.empty((len(f),3,2));a=np.argmax(abs(normal),axis=1)
 for j,idx in enumerate(a):
  if j<front and uvfront is not None: t[j]=uvfront[f[j]]
  else:
   uvaxes=[(2,1),(0,2),(0,1)][idx];t[j]=p[j][:,uvaxes]/1.4
 assert np.min(abs((t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,1,1]-t[:,0,1])*(t[:,2,0]-t[:,0,0])))>1e-13,name
 q=O/('SM_URB_FenwickR2'+name+'_010.obj')
 uv=np.unique(np.round(t.reshape(-1,2),8),axis=0,return_inverse=True)
 with q.open('w') as w:
  w.write('# Fenwick R2 recovery; physically authored closed geometry, not historical R1.\n')
  for a in v:w.write('v %.8f %.8f %.8f\n'%tuple(a))
  for a in uv[0]:w.write('vt %.8f %.8f\n'%tuple(a))
  prev=None
  for i,(a,b) in enumerate(zip(f,uv[1].reshape(-1,3))):
   sm='1' if i<front else 'off'
   if prev!=sm:w.write('s '+sm+'\n');prev=sm
   w.write('f '+' '.join(f'{x+1}/{y+1}'for x,y in zip(a,b))+'\n')
 return dict(file=q.name,sha256=hashlib.sha256(q.read_bytes()).hexdigest(),triangles=len(f),vertices=len(v),front_triangles=front,volume_m3=vol,bounds_m=[v.min(0).tolist(),v.max(0).tolist()],closed_edges=int(len(count)))
def grid(n):
 def ax(edges):
  return np.unique(np.round(np.concatenate([np.linspace(a,b,math.ceil((b-a)/n)+1)for a,b in zip(edges[:-1],edges[1:])]),8))
 x=ax([0,X0,X1,4]);y=ax([0,Y0,Y1,3]);xx,yy=np.meshgrid(x,y);xy=np.column_stack([xx.ravel(),yy.ravel()]);nx=len(x);tris=[]
 for iy in range(len(y)-1):
  for ix in range(len(x)-1):
   a=iy*nx+ix; b=a+1;d=a+nx;c=d+1; gx=(x[ix]+x[ix+1])/2;gy=(y[iy]+y[iy+1])/2
   if X0<gx<X1 and Y0<gy<Y1:continue
   tris.extend([(a,b,c),(a,c,d)]if(ix+iy)%2 else [(a,b,d),(b,c,d)])
 f=np.array(tris);indices=np.unique(f);inv=np.full(len(xy),-1);inv[indices]=np.arange(len(indices));f=inv[f];xy=xy[indices];uv=xy/np.array([2.4,1.2])+[.193,.271]
 pix=np.vstack(((1-uv[:,1])*1024-.5,uv[:,0]*2048-.5))
 hh=map_coordinates(H,pix,order=1,mode='grid-wrap');sd=map_coordinates(sdf,pix,order=1,mode='grid-wrap')
 q=np.clip((sd+3.6)/8.4,0,1);z=.010+.06*(hh-.75)-.0028*q*q*(3-2*q)
 # Exact fixed datum only at unavoidable mating perimeter. Retains almost all relief around the cast opening.
 x,y=xy.T;ed=np.minimum.reduce([x,4-x,y,3-y]);q=np.clip(ed/.018,0,1);z=-.003+(z+.003)*q*q*(3-2*q)
 v=np.column_stack([xy,z]).tolist();front=len(f);f=f.tolist();ed={}
 for a,b,c in f:
  for i,j in [(a,b),(b,c),(c,a)]:
   k=(min(i,j),max(i,j))
   if k in ed:del ed[k]
   else:ed[k]=(i,j)
 rim=sorted(set(i for a in ed.values() for i in a));rb={i:len(v)+k for k,i in enumerate(rim)};rxy=xy[rim];v.extend([(x,y,-.25)for x,y in rxy])
 # Rear cap arranged from exact perimeter including opening. Boundary edges are tested for manifold closure.
 interior=np.array([[.7,.8],[.7,2],[3.44,.8],[3.44,2],[2.16,.2],[2.16,2.7]])
 rr=np.vstack([rxy,interior]);rb_ids=[rb[i]for i in rim]+list(range(len(v),len(v)+len(interior)));v.extend([(x,y,-.25)for x,y in interior])
 for t in Delaunay(rr).simplices:
  p=rr[t];gx,gy=p.mean(0)
  if X0+1e-7<gx<X1-1e-7 and Y0+1e-7<gy<Y1-1e-7:continue
  f.append(tuple(rb_ids[i]for i in t[::-1]))
 for i,j in ed.values():f.extend([(j,i,rb[i]),(j,rb[i],rb[j])])
 # Exact rim-to-back seams. No geometry spanning the opening.
 return v,f,uv,front
def profile(name,axis,lo,hi,ring):
 # Genuine section extrusion, including correctly triangulated nonconvex weather profiles.
 ring=list(ring)
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 if sum(a[0]*b[1]-a[1]*b[0]for a,b in zip(ring,ring[1:]+ring[:1]))<0:ring.reverse()
 order=list(range(len(ring)));tt=[]
 while len(order)>3:
  for i,b in enumerate(order):
   a,c=order[i-1],order[(i+1)%len(order)]
   if cross(ring[a],ring[b],ring[c])<=1e-11:continue
   if any(min(cross(ring[a],ring[b],ring[j]),cross(ring[b],ring[c],ring[j]),cross(ring[c],ring[a],ring[j]))>=-1e-11 for j in order if j not in [a,b,c]):continue
   tt.append((a,b,c));order.pop(i);break
  else:raise Exception((name,ring,order))
 tt.append(tuple(order));n=len(ring);v=[];axis2=[(1,2),(2,0),(0,1)][axis]
 for p in (lo,hi):
  for a,b in ring:
   xyz=[0.0]*3;xyz[axis]=p;xyz[axis2[0]]=a;xyz[axis2[1]]=b;v.append(xyz)
 f=[]
 for a,b,c in tt:f.extend([(c,b,a),(n+a,n+b,n+c)])
 for i in range(n):j=(i+1)%n;f.extend([(i,j,n+j),(i,n+j,n+i)])
 return save(name,v,f)
roles={}
for n,step in [('MasonryNear',.016),('MasonryFar',.046)]:
 v,f,uv,k=grid(step);roles[n]=save(n,v,f,uv,k)
# Four distinct physically shaped cast trim limbs. Jambs are trapezoidal around the socket, not facade texture planes.
# Vertical jamb cross-sections x,z; axis=Y uses z,x. Upper 24mm physical cast bedding rib seated into wall.
lx=[(1.375,-.248),(1.375,.015),(1.410,.025),(1.508,.025),(1.524,.009),(1.580,-.014),(1.576,-.047),(1.560,-.160),(1.552,-.248)]
rx=[(4.348-x,z) for x,z in lx[::-1]]
for n,r in [('LeftBearing',lx),('RightBearing',rx)]:
 roles[n]=profile(n,1,.609,2.178,[(z,x)for x,z in r])
roles['Sill']=profile('Sill',0,1.375,2.973,[(.475,-.248),(.475,-.054),(.483,.006),(.499,.032),(.540,.034),(.561,.022),(.625,-.020),(.641,-.092),(.641,-.248)])
roles['Head']=profile('Head',0,1.375,2.973,[(2.164,-.248),(2.164,-.112),(2.180,-.047),(2.199,-.011),(2.210,.024),(2.239,.035),(2.403,.013),(2.412,-.007),(2.412,-.248)])
# A physically seated mortar course bridges the head and upper masonry; avoids a deep black graphic line.
roles['HeadBedding']=profile('HeadBedding',0,1.389,2.959,[(2.385,-.246),(2.386,-.021),(2.394,.004),(2.412,.003),(2.418,-.023),(2.418,-.246)])
roles['BlindBacking']=profile('BlindBacking',0,X0-.006,X1+.006,[(Y0-.006,-.25),(Y0-.006,-.188),(Y1+.006,-.188),(Y1+.006,-.25)])
rep={"asset":"A-WALL-010","revision":"R2 explicitly newly authored recovery, not missing historical R1 socket or render bytes","nominal_dimensions_m":[4,3,.25],"socket":[X0,X1,Y0,Y1],"real_blind_back_depth_m":.188,"registered_height_gain":.06,"extra_mortar_seat":.0028,"mesh_roles":roles}
(O/'recovery-socket.json').write_text(json.dumps(rep,indent=2)+'\n')
print([(n,z['triangles'])for n,z in roles.items()])
