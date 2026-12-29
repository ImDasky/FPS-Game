"""Original Amberley 1m chamfered plaster masonry corner with physical recessed brick strip.
A-CORNER-004 distinct from prior L-shaped regular brick return and dressed-stone quoins. Godot metre grid.
"""
from pathlib import Path
import numpy as np,math,hashlib,json,sys
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter,label,distance_transform_edt
B,P,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
def read(p,sha):
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==sha;return np.asarray(Image.open(p))
H=read(B/'TEX_URB_Brick_Aged_001_HeightSource16.png','beaa3e41feeaafbf7e0b9fc757a0ad56f0ff550c9beddab3448f5f4ce12779cf').astype(float)/65535
rgb=read(B/'TEX_URB_Brick_Aged_001_BaseColor.png','a2b7b831f3e64e2882d315e6ea490027a1bee185aae60536ff59826a3d196836').astype(float)
pl=read(P/'TEX_URB_Plaster_Painted_001_HeightSource16.png','a0d14e98958dd64b0432478dc36f8c65f1f8687b68734cfc6ddcd03615ad692e').astype(float)/65535
neutral=gaussian_filter(rgb[:,:,0]-rgb[:,:,1],1.0,mode='wrap')<23.5;labs,_=label(neutral);ids=np.unique(labs[neutral.mean(axis=1)>.82]);m=np.isin(labs,ids[ids>0]);pad=np.pad(m,32,mode='wrap');sdf=gaussian_filter((distance_transform_edt(pad)-distance_transform_edt(~pad))[32:-32,32:-32],.55,mode='wrap')
def sample(h,uv):
 q=np.vstack(((1-uv[:,1])*h.shape[0]-.5,uv[:,0]*h.shape[1]-.5));return map_coordinates(h,q,order=1,mode='grid-wrap')
class Mesh:
 def __init__(self,name):self.n=name;self.v=[];self.f=[];self.uv=[];self.sm=[];self.c=[]
 def add(self,v,f,uv,sm,name):
  v=np.array(v);f=np.array(f,int);uv=np.array(uv);p=v[f];vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];uv=uv[:,[0,2,1]];vol=-vol
  assert vol>1e-10 and np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1).min()>1e-11
  ed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);_,n=np.unique(np.sort(ed,axis=1),axis=0,return_counts=True);assert np.all(n==2)
  assert np.array_equal(np.sort(ed[:,0].astype('i8')*len(v)+ed[:,1]),np.sort(ed[:,1].astype('i8')*len(v)+ed[:,0]))
  q=uv[:,1]-uv[:,0];r=uv[:,2]-uv[:,0];assert np.min(abs(q[:,0]*r[:,1]-q[:,1]*r[:,0]))>1e-14
  ix=len(self.v);self.v.extend(v.tolist());self.f.extend((f+ix).tolist());self.uv.extend(uv.tolist());self.sm.extend(sm);self.c.append({'name':name,'triangles':len(f),'vertices':len(v),'volume_m3':vol,'bounds_m':[v.min(0).tolist(),v.max(0).tolist()]})
 def write(self):
  f=O/('SM_URB_Amberley'+self.n+'_004.obj');u,ix=np.unique(np.round(np.array(self.uv).reshape(-1,2),8),axis=0,return_inverse=True)
  with f.open('w')as w:
   w.write('# Original actual chamfered masonry inset; true physical relief.\n')
   for p in self.v:w.write('v %.8f %.8f %.8f\n'%tuple(p))
   for p in u:w.write('vt %.8f %.8f\n'%tuple(p))
   last=None
   for a,b,m in zip(self.f,ix.reshape(-1,3),self.sm):
    q=str(m)if m else 'off'
    if last!=q:w.write('s '+q+'\n');last=q
    w.write('f '+' '.join(f'{x+1}/{y+1}'for x,y in zip(a,b))+'\n')
  return dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),triangles=len(self.f),vertices=len(self.v),parts=self.c)
def extrude(m,name,r,lo,hi,xf):
 # Closed triangled physical cross section; can use either world Y-axis or local chamfer tangent extrusion.
 p=np.array(r);area=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))
 if area<0:p=p[::-1]
 def cr(a,b,c):return(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 order=list(range(len(p)));tt=[]
 while len(order)>3:
  for i,b in enumerate(order):
   a,c=order[i-1],order[(i+1)%len(order)]
   if cr(p[a],p[b],p[c])<=1e-11:continue
   if any(min(cr(p[a],p[b],p[j]),cr(p[b],p[c],p[j]),cr(p[c],p[a],p[j]))>=-1e-11 for j in order if j not in [a,b,c]):continue
   tt.append((a,b,c));order.pop(i);break
  else:raise ValueError((name,order))
 tt.append(tuple(order));n=len(p);v=[xf(d,u,v)for d in [lo,hi]for u,v in p];f=[];t=[]
 for a,b,c in tt:f.extend([(c,b,a),(a+n,b+n,c+n)]);t.extend([p[[c,b,a]]/1.4,p[[a,b,c]]/1.4])
 arc=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1))]/1.4;h=(hi-lo)/1.4
 for i in range(n):
  j=(i+1)%n;f.extend([(i,j,n+j),(i,n+j,i+n)]);t.extend([[(arc[i],0),(arc[i+1],0),(arc[i+1],h)],[(arc[i],0),(arc[i+1],h),(arc[i],h)]])
 m.add(v,f,t,[0]*len(f),name)
Pt=np.array([.7,0.]);tan=np.array([1,-1])/math.sqrt(2);normal=np.array([1,1])/math.sqrt(2);L=.3*math.sqrt(2);a=.048;b=L-.048
def plan(s,q):return Pt+s*tan+q*normal
def mapch(s,y,q):x,z=plan(s,q);return(x,y,z)
# Exact 1m modular socket with chamfer, visible relief inward from the original outer surface.
# The structural core physically cuts the blind middle bay, leaving >0.05m at inner corner.
rfull=[(0,-.016),(.7,-.016),*map(tuple,[plan(0,0),plan(L,0)]),(.984,-.3),(.984,-1),(.75,-1),(.75,-.25),(0,-.25)]
# Avoid tiny overlapping corner bevel due entering nominal chamfer with wall thickness. The actual inset structural back is -.082.
rfull=[(0,-.017),(.68,-.017),tuple(plan(.017,0)),tuple(plan(L-.017,0)),(.983,-.32),(.983,-1),(.75,-1),(.75,-.25),(0,-.25)]
rmid=[(0,-.017),(.68,-.017),tuple(plan(.017,0)),tuple(plan(a,0)),tuple(plan(a,-.100)),tuple(plan(b,-.100)),tuple(plan(b,0)),tuple(plan(L-.017,0)),(.983,-.32),(.983,-1),(.75,-1),(.75,-.25),(0,-.25)]
roles={};core=Mesh('ChamferedStructuralCore')
for n,r,y0,y1 in [('FootBand',rfull,0,.48),('ActuallyRecessedReturn',rmid,.48,2.46),('HeadBand',rfull,2.46,3.)]:
 extrude(core,n,r,y0,y1,lambda y,x,z:(x,y,z))
roles['Core']=core.write()
# Physically stepped and beveled cast header/sill, actual negative groove beneath the projecting head.
trim=Mesh('RealCastInsetSills')
extrude(trim,'outsloping pale sill with actual lower bevel',[(.447,-.110),(.447,-.034),(.455,.017),(.472,.026),(.490,.020),(.500,.003),(.515,-.082),(.515,-.110)],.018,L-.018,mapch)
extrude(trim,'formed header with 8mm physical recessed drip',[(2.414,-.107),(2.414,-.035),(2.412,-.007),(2.408,.002),(2.408,.011),(2.416,.013),(2.416,.021),(2.409,.023),(2.426,.031),(2.492,.022),(2.515,.006),(2.515,-.107)],.018,L-.018,mapch)
roles['Trim']=trim.write()
def patch(m,name,s0,s1,y0,y1,q0,depth,mapf,phase,h,tilex,tiley,step,gain,cut=False,exact_edge=False):
 x=np.linspace(s0,s1,max(2,math.ceil((s1-s0)/step))+1);y=np.linspace(y0,y1,max(2,math.ceil((y1-y0)/step))+1);xx,yy=np.meshgrid(x,y);p=np.column_stack((xx.ravel(),yy.ravel()));uv=p/np.array([tilex,tiley])+phase
 value=sample(h,uv);q=q0+gain*(value-(.75 if cut else .82))
 if cut:
  d=sample(sdf,uv);t=np.clip((d+3.6)/8.4,0,1);q-=.0028*t*t*(3-2*t)
 if exact_edge:
  e=np.minimum(p[:,0]-s0,s1-p[:,0]);t=np.clip(e/.012,0,1);q=q0+(q-q0)*t*t*(3-2*t)
 vv=[mapf(s,y,z)for (s,y),z in zip(p,q)];f=[];u=[];sm=[];n=len(x)
 for j in range(len(y)-1):
  for i in range(n-1):
   a=j*n+i;b=a+1;c=a+n+1;d=a+n
   f.extend([(a,b,c),(a,c,d)]);u.extend([uv[[a,b,c]],uv[[a,c,d]]]);sm.extend([1,1])
 ext={}
 for a,b,c in f:
  for i,j in[(a,b),(b,c),(c,a)]:
   k=(min(i,j),max(i,j))
   if k in ext:del ext[k]
   else:ext[k]=(i,j)
 rim=sorted(set(i for e in ext.values()for i in e));back={i:len(vv)+k for k,i in enumerate(rim)};vv.extend([mapf(*p[i],q0-depth)for i in rim]);cen=len(vv);vv.append(mapf((s0+s1)/2,(y0+y1)/2,q0-depth));cu=np.array([(s0+s1)/2/tilex,(y0+y1)/2/tiley])+phase
 for i,j in ext.values():
  L=np.linalg.norm(p[i]-p[j])/1.4;dd=abs(depth)/1.4
  f.extend([(j,i,back[i]),(j,back[i],back[j]),(back[j],back[i],cen)]);u.extend([[(L,0),(0,0),(0,dd)],[(L,0),(0,dd),(L,dd)],[uv[j],uv[i],cu]]);sm.extend([0,0,0])
 m.add(vv,f,u,sm,name)
for tier,step in [('Near',.012),('Far',.042)]:
 plaster=Mesh('Plaster'+tier)
 for name,s0,s1,q,depth,xf,u in [
 ('ExteriorFront',0,.70,0,.019,lambda x,y,q:(x,y,q),0),
 ('ExteriorSide',.30,1,1.,.019,lambda s,y,q:(q,y,-s),-.5),
 ('InteriorFront',0,.75,-.25,-.013,lambda x,y,q:(x,y,q),0),
 ('InteriorSide',.25,1,.75,-.013,lambda s,y,q:(q,y,-s),-.5)]:
  patch(plaster,name,s0,s1,0,3,q,depth,xf,np.array([u,0.]),pl,2,2,(.026 if tier=="Near" else .071),.005,False,True)
 roles['Plaster'+tier]=plaster.write()
 brick=Mesh('InsetBrick'+tier)
 patch(brick,'truly recessed solid source brick face',a-.003,b+.003,.495,2.435,-.069,.038,mapch,np.array([.137,.413]),H,2.4,1.2,step,.060,True,False)
 roles['Brick'+tier]=brick.write()
report={'asset':'A-CORNER-004','name':'Amberley chamfered inset masonry corner','nominal_extent_m':[1,3,1],'inset_structural_back_m':.100,'visual_brick_nominal_depth_m':.069,'minimum_inside_core_thickness_m':(.70-.5)/math.sqrt(2)-.100,'actual_face_endpoints':[Pt.tolist(),plan(L,0).tolist()],'inset_s_limits_m':[a,b],'chamfer_normal':normal.tolist(),'chamfer_tangent':tan.tolist(),'roles':roles,'source_materials':'Exact shared K-BRICK-001 Bricks085, K-PLASTER-001 Painted Plaster Wall, K-CONCRETE-001 for actual cast surround/tree. Original photo height; no commercial assets. Same 2m plaster phase as measured original Ridgemere at both 1m sockets.'}
(O/'source-dimensions.json').write_text(json.dumps(report,indent=2)+'\n');print([(k,r['triangles'])for k,r in roles.items()])
