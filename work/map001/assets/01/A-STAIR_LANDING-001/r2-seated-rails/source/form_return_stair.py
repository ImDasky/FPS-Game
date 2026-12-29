"""Marwick static original game stair. Actual continuous stepped concrete body and physical source-height caps.
Metres, 3m storey, 2.5×4m attachment. Not structural engineering."""
import numpy as np,json,math,hashlib,sys
from pathlib import Path
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
H,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256(H.read_bytes()).hexdigest()=='e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508'
height=np.asarray(Image.open(H)).astype('f8')/65535;height=gaussian_filter(height,1.3,mode='wrap')
pitch=height.shape[0];tile=1.4
def sample(u,v):return map_coordinates(height,np.vstack(((1-v)*height.shape[0]-.5,u*height.shape[1]-.5)),order=1,mode='grid-wrap')
class Mesh:
 def __init__(self,name):self.name=name;self.v=[];self.f=[];self.t=[];self.sm=[];self.parts=[]
 def add(self,v,f,uv,sm,name):
  v=np.array(v);f=np.array(f,int);uv=np.array(uv);p=v[f];vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];uv=uv[:,[0,2,1]];vol=-vol
  assert vol>1e-9,name
  ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);assert ar.min()>1e-11,name
  ed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);_,cnt=np.unique(np.sort(ed,axis=1),axis=0,return_counts=True);assert np.all(cnt==2)
  assert np.array_equal(np.sort(ed[:,0].astype('i8')*len(v)+ed[:,1]),np.sort(ed[:,1].astype('i8')*len(v)+ed[:,0]))
  q=uv[:,1]-uv[:,0];r=uv[:,2]-uv[:,0];assert np.min(abs(q[:,0]*r[:,1]-q[:,1]*r[:,0]))>1e-14,name
  ix=len(self.v);self.v.extend(v.tolist());self.f.extend((f+ix).tolist());self.t.extend(uv.tolist());self.sm.extend(sm);self.parts.append(dict(name=name,vertices=len(v),triangles=len(f),volume_m3=vol,bounds_m=[v.min(0).tolist(),v.max(0).tolist()]))
 def write(self):
  p=O/('SM_URB_Marwick'+self.name+'_001.obj');uv,inv=np.unique(np.round(np.array(self.t).reshape(-1,2),8),axis=0,return_inverse=True)
  with p.open('w')as w:
   w.write('# Original actual modular static stair; source relief and closed modeled parts.\n')
   for a in self.v:w.write('v %.8f %.8f %.8f\n'%tuple(a))
   for a in uv:w.write('vt %.8f %.8f\n'%tuple(a))
   last=None
   for (a,b,sm) in zip(self.f,inv.reshape(-1,3),self.sm):
    q=str(sm)if sm else 'off'
    if q!=last:w.write('s '+q+'\n');last=q
    w.write('f '+' '.join(f'{x+1}/{y+1}'for x,y in zip(a,b))+'\n')
  return dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),vertices=len(self.v),triangles=len(self.f),parts=self.parts)
def prism(m,name,axis,lo,hi,rr):
 p=np.asarray(rr);area=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))
 if area<0:p=p[::-1]
 def cross(a,b,c):return(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 order=list(range(len(p)));tt=[]
 while len(order)>3:
  for j,b in enumerate(order):
   a,c=order[j-1],order[(j+1)%len(order)]
   if cross(p[a],p[b],p[c])<=1e-11:continue
   if any(min(cross(p[a],p[b],p[i]),cross(p[b],p[c],p[i]),cross(p[c],p[a],p[i]))>=-1e-11 for i in order if i not in [a,b,c]):continue
   tt.append((a,b,c));order.pop(j);break
  else:raise Exception((name,order))
 tt.append(tuple(order));n=len(p);v=[];ax=[(1,2),(2,0),(0,1)][axis]
 for d in [lo,hi]:
  for a,b in p:
   x=[0.,0.,0.];x[axis]=d;x[ax[0]]=a;x[ax[1]]=b;v.append(x)
 f=[];uv=[]
 for a,b,c in tt:f+= [(c,b,a),(n+a,n+b,n+c)];uv+=[p[[c,b,a]]/tile,p[[a,b,c]]/tile]
 # Side UV made from the actual developed edge length and extrusion, exact texture scale.
 arc=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1))]/tile;q=(hi-lo)/tile
 for i in range(n):
  j=(i+1)%n;f +=[(i,j,n+j),(i,n+j,n+i)];uv += [[(arc[i],0),(arc[i+1],0),(arc[i+1],q)],[(arc[i],0),(arc[i+1],q),(arc[i],q)]]
 m.add(v,f,uv,[0]*len(f),name)
def tread(m,name,x0,x1,z0,z1,top,nose,step,source_shift,index,landing=False):
 # Closed source-registered fine tread cap; all nosing relief is actual geometry and the underlying monolithic carcass remains.
 # A continuous rounded front edge retains a true 9mm casting bevel. No painted sill.
 x=np.unique(np.r_[x0,x0+.006,x0+.014,np.linspace(x0+.018,x1-.018,max(3,math.ceil((x1-x0)/step))),x1-.014,x1-.006,x1])
 dz=np.sign(z1-z0);xx=np.linspace(0,abs(z1-z0),max(3,math.ceil(abs(z1-z0)/step)));xx=np.unique(np.clip(np.r_[0,.003,.008,.014,xx,abs(z1-z0)],0,abs(z1-z0)))
 xx,zz=np.meshgrid(x,z0+dz*xx);u=xx.ravel();v=zz.ravel();uv=np.column_stack((u/tile+source_shift[0],v/tile+source_shift[1]));hh=sample(uv[:,0],uv[:,1]);front=abs(v-z0);edge=np.minimum(u-x0,x1-u)
 ease=np.clip(np.minimum(front,edge)/.014,0,1);curve=.010*(1-ease)**2 if not landing else .003*(1-ease)**2
 zheight=top+.0048*(hh-.515)*np.clip(np.minimum(front,edge)/.009,0,1)-curve
 if not landing and index in [2,6,13]:
  # Restrained localized physical chip on three different leading exposed arris segments, not arbitrary surface noise.
  target=x0+(.18 if index!=6 else .77)*(x1-x0);dist=np.hypot((u-target)/.040,front/.016);q=np.clip(1-dist,0,1);zheight-=.004*q*q*(3-2*q)
 n=len(u);vtx=np.column_stack([u,zheight,v]).tolist();f=[];tu=[];sm=[];nx=len(x)
 for j in range(len(zz)-1):
  for i in range(nx-1):
   a=j*nx+i;b=a+1;c=a+nx+1;d=a+nx;f.extend([(a,b,c),(a,c,d)]);tu.extend([uv[[a,b,c]],uv[[a,c,d]]]);sm.extend([index+1,index+1])
 frontf=f.copy()
 ed={}
 for a,b,c in frontf:
  for i,j in [(a,b),(b,c),(c,a)]:
   key=(min(i,j),max(i,j))
   if key in ed:del ed[key]
   else:ed[key]=(i,j)
 rim=sorted(set(i for a in ed.values()for i in a));back={i:len(vtx)+k for k,i in enumerate(rim)};vtx.extend([(u[i],top-.039,v[i])for i in rim]);center=len(vtx);vtx.append(((x0+x1)/2,top-.039,(z0+z1)/2))
 center_uv=np.array([(x0+x1)/2/tile+source_shift[0],(z0+z1)/2/tile+source_shift[1]])
 for i,j in ed.values():
  L=np.linalg.norm([u[i]-u[j],v[i]-v[j]])/tile;d=.039/tile;f.extend([(j,i,back[i]),(j,back[i],back[j]),(back[j],back[i],center)])
  tu.extend([[(L,0),(0,0),(0,d)],[(L,0),(0,d),(L,d)],[uv[j],uv[i],center_uv]]);sm.extend([0,0,0])
 m.add(vtx,f,tu,sm,name)
rise=1/6;run=.28
roles={};core=Mesh('MonolithicFlights')
for side in [0,1]:
 yb=1.5*side;zstart=0 if side==0 else -2.52;sign=-1 if side==0 else 1;x0,x1=(.075,1.20)if side==0 else(1.30,2.425)
 # Real continuous stair profile: full vertical riser faces and a sloped physically closed soffit.
 p=[(yb-.165,zstart)]
 for i in range(9):
  z=zstart+sign*i*run;y=yb+(i+1)*rise-.035
  if i==0:p.append((y,z))
  else:p.append((y,z))
  p.append((y,z+sign*run))
 p.append((yb+1.5-.197,zstart+sign*9*run))
 # Closure is true underside slope rather than nine detached primitive boxes.
 prism(core,'continuous formed stair flight '+str(side+1),0,x0,x1,p)
# Three landing supports at known elevations. Lower-left and upper-right mating platforms 0.5m; middle full return.
for name,x0,x1,z0,z1,y in [('Lower',0,1.25,0,.5,0),('Mid',0,2.5,-3.5,-2.52,1.5),('Upper',1.25,2.5,0,.5,3)]:
 prism(core,name+' structural landing',0,x0,x1,[(y-.18,z0),(y-.18,z1),(y-.035,z1),(y-.035,z0)])
roles['Core']=core.write()
for tier,step in [('Near',.026),('Far',.083)]:
 m=Mesh('TreadCaps'+tier)
 for side in [0,1]:
  yb=1.5*side;zstart=0 if side==0 else -2.52;sgn=-1 if side==0 else 1;x0,x1=(.075,1.20)if side==0 else(1.30,2.425)
  for i in range(9):
   z=zstart+sgn*i*run;y=yb+(i+1)*rise
   tread(m,f'cast-tread-{9*side+i+1:02d}',x0,x1,z-sgn*.010,z+sgn*run,y,sgn,step,(.141+side*.083,.193),9*side+i)
 # Landings have real mild source relief but exact full shared nominal collision datum.
 for name,x0,x1,z0,z1,y in [('Lower',0,1.25,.5,0,0),('Mid',0,2.5,-3.5,-2.52,1.5),('Upper',1.25,2.5,.5,0,3)]:
  tread(m,name+' real landing cap',x0,x1,z0,z1,y,1,step,(.141,.193),20+len(m.parts),True)
 roles['Treads'+tier]=m.write()
# Physical metal rails and uprights, original visual game prop, not safety/engineering spec.
def tube(mesh,name,A,B,r,n=16):
 A=np.array(A);B=np.array(B);axis=(B-A)/np.linalg.norm(B-A);v=np.cross(axis,[0,1,0] if abs(axis[1])<.9 else [1,0,0]);v/=np.linalg.norm(v);w=np.cross(axis,v);p=[]
 for o in [A,B]:
  for i in range(n):
   a=2*np.pi*i/n;p.append(o+r*(np.cos(a)*v+np.sin(a)*w))
 p.extend([A,B]);f=[];uv=[];sm=[]
 for i in range(n):
  j=(i+1)%n;u=i*2*np.pi*r/n/tile;b=(i+1)*2*np.pi*r/n/tile;d=np.linalg.norm(B-A)/tile
  f.extend([(i,j,n+j),(i,n+j,n+i)]);uv.extend([[(u,0),(b,0),(b,d)],[(u,0),(b,d),(u,d)]]);sm.extend([1,1])
  # Radial cap chart retains valid UVs.
  q=np.array([np.cos(2*np.pi*i/n),np.sin(2*np.pi*i/n)])*r/tile;qq=np.array([np.cos(2*np.pi*j/n),np.sin(2*np.pi*j/n)])*r/tile
  f.extend([(j,i,2*n),(n+i,n+j,2*n+1)]);uv.extend([[qq,q,[0,0]],[q,qq,[0,0]]]);sm.extend([0,0])
 mesh.add(p,f,uv,sm,name)
m=Mesh('RailAndPosts');plates=Mesh('SeatedFootPlates');bolts=Mesh('CosmeticCaptiveHeads');seats=[]
def foot(name,x,y,z):
 # Actual plate fits the native tread cap inboard. Bottom intentionally seats 4 mm below nominal source top.
 r=.027;ch=.005;q=[(z-r+ch,x-r),(z+r-ch,x-r),(z+r,x-r+ch),(z+r,x+r-ch),(z+r-ch,x+r),(z-r+ch,x+r),(z-r,x+r-ch),(z-r,x-r+ch)]
 prism(plates,name,1,y-.004,y+.007,q)
 # Inert visible small heads originate on the actual plate, not a pasted albedo.
 for dx,dz in [(-.019,-.019),(.019,.019)]:
  tube(bolts,name+' cosmetic head',(x+dx,y+.007,z+dz),(x+dx,y+.012,z+dz),.0055,10)
 seats.append([name,x,y,z])
for side in [0,1]:
 y0=1.5*side;z0=0 if side==0 else -2.52;sgn=-1 if side==0 else 1
 for x in ([.107,1.168] if side==0 else [1.332,2.393]):
  A=(x,y0+1.06,z0);B=(x,y0+2.56,z0+sgn*2.52);tube(m,f'formed continuous stair rail {side}-{x}',A,B,.019,20)
  for i in [0,2,4,6,8]:
   t=(i+.5)/9;z=z0+sgn*(i+.5)*.28;y=y0+(i+1)/6;top=y0+1.06+1.5*t
   foot(f'flight-{side}-{x}-tread-{i+1}',x,y,z);tube(m,f'physically seated rail upright {side}-{x}-{i}',(x,y+.007,z),(x,top,z),.013,12)
# Extents of the actual source cap; ensure all rear and side landing posts are physically seated.
tube(m,'rear landing rail',(.107,2.56,-3.445),(2.393,2.56,-3.445),.019,20)
for x in [.107,.65,1.25,1.85,2.393]:
 foot('rear landing foot '+str(x),x,1.5,-3.445);tube(m,'rear landing upright '+str(x),(x,1.507,-3.445),(x,2.56,-3.445),.013,12)
for x in [.107,2.393]:
 tube(m,'mid landing side rail '+str(x),(x,2.56,-2.52),(x,2.56,-3.445),.019,20)
 for z in [-2.58,-2.995]:
  foot('mid landing side foot '+str((x,z)),x,1.5,z);tube(m,'mid landing side upright '+str((x,z)),(x,1.507,z),(x,2.56,z),.013,12)
tube(m,'high landing inner rail',(1.332,4.06,0),(1.332,4.06,.5),.019,20)
foot('high landing inner foot',1.332,3,.445);tube(m,'high landing inner upright',(1.332,3.007,.445),(1.332,4.06,.445),.013,12)
roles['FootPlates']=plates.write();roles['CosmeticHeads']=bolts.write()
roles['Rail']=m.write()
rep={'asset':'A-STAIR_LANDING-001','name':'Marwick two-flight residential return stair','nominal_grid_m':[2.5,3,4], 'x_range':[0,2.5],'z_range':[-3.5,.5],'rise_each_m':rise,'run_each_m':run,'flights':2,'treads_total':18,'landings_y_m':[0,1.5,3], 'native_collision_scope':'Separate conservative continuous incline proxy for exact original RelayPlayer controller; actual visible stepped source geometry remains. No real-world structure/safety certification.','source_height_gain_m':.0048,'source_height_sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'authored_seated_rail_mount_centers':seats,'roles':roles}
(O/'source-dimensions.json').write_text(json.dumps(rep,indent=2)+'\n')
print([(k,r['triangles'])for k,r in roles.items()])
