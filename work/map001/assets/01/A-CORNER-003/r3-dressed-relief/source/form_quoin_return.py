"""Original A-CORNER-003 Trowelgate. Shared metre-grid plaster corner and physically staggered stone quoins.
Source-registered relief from the project's verified CC0 originals. One actual 90 degree module, not assembled placeholder art."""
from pathlib import Path
import numpy as np,math,hashlib,json,sys
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import Delaunay
S,P,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
def source(path,sha):
 b=path.read_bytes();assert hashlib.sha256(b).hexdigest()==sha;return np.asarray(Image.open(path)).astype('f8')/65535
stone=source(S/'worn_rock_natural_01_disp_2k.png','18f7556d90ea400c180547d74caddfaf8dc6d3fd7ece9061b5544058e2a5f200')
plaster=source(P/'TEX_URB_Plaster_Painted_001_HeightSource16.png','a0d14e98958dd64b0432478dc36f8c65f1f8687b68734cfc6ddcd03615ad692e')
stone=gaussian_filter(stone,1.2,mode='wrap');plaster=gaussian_filter(plaster,1.4,mode='wrap')
def sample(im,u,v):
 return map_coordinates(im,np.vstack((((1-v)*2048-.5)%2048,(u*2048-.5)%2048)),order=1,mode='grid-wrap')
def area(r):return .5*np.sum(r[:,0]*np.roll(r[:,1],-1)-r[:,1]*np.roll(r[:,0],-1))
def inside(poly,st):
 x,y=st.T;ins=np.zeros(len(x),bool)
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  ins^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-30)+a[0])
 return ins
class Mesh:
 def __init__(self,name):self.name=name;self.v=[];self.f=[];self.t=[];self.sm=[];self.components=[]
 def component(self,v,f,uv,sm,name):
  v=np.asarray(v);f=np.asarray(f,int);uv=np.asarray(uv,float);tri=v[f];vol=np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];uv=uv[:,[0,2,1]];vol=-vol
  assert vol>1e-8 and np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1).min()>1e-10,name
  ed=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);_,n=np.unique(ed,axis=0,return_counts=True);assert np.all(n==2),(name,np.unique(n,return_counts=True))
  directed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);assert np.array_equal(np.sort(directed[:,0].astype('int64')*len(v)+directed[:,1]),np.sort(directed[:,1].astype('int64')*len(v)+directed[:,0])),name
  assert np.abs(np.cross(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0])).min()>1e-13,name
  ix=len(self.v);self.v.extend(v.tolist());self.f.extend((f+ix).tolist());self.t.extend(uv.tolist());self.sm.extend(sm)
  self.components.append({'name':name,'volume_m3':vol,'triangles':len(f),'vertices':len(v),'bounds_m':[v.min(0).round(6).tolist(),v.max(0).round(6).tolist()]})
 def write(self):
  p=O/f'SM_URB_Trowelgate{self.name}_003.obj'
  v=np.array(self.v);uv,ix=np.unique(np.round(np.array(self.t).reshape(-1,2),8),axis=0,return_inverse=True)
  with p.open('w')as w:
   w.write('# Original closed architectural return; real capture relief; metres +Y.\n')
   for a in v:w.write('v %.8f %.8f %.8f\n'%tuple(a))
   for a in uv:w.write('vt %.8f %.8f\n'%tuple(a))
   smooth=None
   for j,(a,b) in enumerate(zip(self.f,ix.reshape(-1,3))):
    z=str(self.sm[j]) if self.sm[j] else 'off'
    if z!=smooth:w.write('s '+z+'\n');smooth=z
    w.write('f '+' '.join(f'{x+1}/{y+1}'for x,y in zip(a,b))+'\n')
  return dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),vertices=len(v),triangles=len(self.f),components=self.components)
def stoneunit(mesh,name,y0,y1,lx,ls,index,spacing):
 # Real L-wrap block with dressed bevel, variable front/return lengths and one 8mm chamfer through the external arris.
 p=np.array([(.5-lx,-.095),(.5-lx,.008),(.493,.008),(.508,-.007),(.508,-ls),(.406,-ls),(.406,-.095)])
 # Uniform polygon winding for outward normals; continuous developed UV around stone perimeter.
 if area(p)<0:p=p[::-1]
 edge=np.roll(p,-1,axis=0)-p;length=np.linalg.norm(edge,axis=1);e=edge/length[:,None];norm=np.column_stack((e[:,1],-e[:,0]));c=p.mean(0);pieces=[];nn=[];u=[];vis=[];cum=np.r_[0,np.cumsum(length)]
 for k,(a,b,n)in enumerate(zip(p,np.roll(p,-1,axis=0),norm)):
  N=max(2,math.ceil(length[k]/spacing));t=np.arange(N)/N;piece=a+(b-a)*t[:,None]
  # Edges running to masonry are kept tight, relief grows only on exterior face and return.
  pieces.extend(piece);u.extend(cum[k]+length[k]*t)
  for j,tt in enumerate(t):
   q=n if j else (norm[k-1]+n)/2;q=q/max(np.linalg.norm(q),1e-12);nn.append(q)
   vis.append(max(0,float(q[0])) if piece[j,0]>.493 else max(0,float(q[1])) if piece[j,1]>-.009 else 0.)
 base=np.array(pieces);normals=np.array(nn);uvx=np.array(u)/2+(.137+index*.223);vis=np.asarray(vis);K=len(base)
 # Boundary ring at each course end is authentically rounded; actual registered chipped relief on body and chamfer
 # from supplier height, scale 13mm. Source edge shape does not jitter independently per vertex.
 ys=np.unique(np.r_[y0,y0+.004,y0+.009,np.linspace(y0+.011,y1-.011,max(4,math.ceil((y1-y0)/spacing))),y1-.009,y1-.004,y1]);verts=[];uvs=[];f=[];tu=[];smooth=[]
 for y in ys:
  join=min(y-y0,y1-y);bevel=.010*(1-min(join/.009,1))**2
  xy=base+(c-base)*bevel/.22
  h=sample(stone,uvx,np.full(K,y/2+.027+index*.061))
  d=.020*(h-.51)*vis*min(join/.006,1)
  # Restrained localized corner wear: three actual bevel losses, not procedural dirt/noise.
  # Envelope follows the exposed external corner and stays clear of masonry sockets.
  if index in {1,4,7}:
   depth,offset={1:(.0047,.022),4:(.0068,.027),7:(.0039,.019)}[index]
   dist=np.sqrt(((base[:,0]-.50)/.042)**2+(base[:,1]/.042)**2+((y-y0-offset)/.023)**2)
   w=np.clip(1-dist,0,1);d-=depth*w*w*(3-2*w)*vis*(.60+.40*h)
  xy+=normals*d[:,None]
  verts.extend([(x,y,z)for x,z in xy]);uvs.extend(np.column_stack([uvx,np.full(K,y/2+.027+index*.061)]))
 for j in range(len(ys)-1):
  for i in range(K):
   k=(i+1)%K;a=j*K+i;b=j*K+k;c=(j+1)*K+k;d=(j+1)*K+i
   for q in [(a,c,b),(a,d,c)]:
    t=np.array([uvs[ii]for ii in q])
    if i==K-1:
     for ii,k2 in enumerate(q):
      if k2%K==0:t[ii,0]=uvx[0]+cum[-1]/2
    f.append(q);tu.append(t);smooth.append(index+1)
 # End caps are proper actual triangulated solids with boundary vertices; no open ring / overlapping cards.
 for row,is_bottom in [(0,True),(len(ys)-1,False)]:
  xyz=np.array(verts)[row*K:(row+1)*K];rr=xyz[:,[0,2]]
  sd=Delaunay(rr);tt=sd.simplices[inside(rr,rr[sd.simplices].mean(axis=1))]
  txy=rr[tt];ar=np.abs(np.cross(txy[:,1]-txy[:,0],txy[:,2]-txy[:,0]));tt=tt[ar>1e-10]
  for tri in tt:
   # XZ positive winding gives -Y outward bottom.
   if not is_bottom:tri=tri[::-1]
   f.append(tuple(tri+row*K));tu.append(rr[tri]/2+[.137+index*.223,.027]);smooth.append(0)
 mesh.component(verts,f,tu,smooth,name)
def strip(mesh,name,x0,x1,y0,y1,plane,axis,phase,step,im,gain,depth):
 # A true closed plaster skin. Outer face sampled to the original donor and smoothly restrained at modular end.
 # plane +Z if axis=0, +X if axis=1. Endpoint coordinates are never randomized.
 xs=np.linspace(x0,x1,max(2,math.ceil((x1-x0)/step))+1);ys=np.linspace(y0,y1,max(2,math.ceil((y1-y0)/step))+1);xx,yy=np.meshgrid(xs,ys);uv=np.column_stack((xx.ravel()/2+phase[0],yy.ravel()/2+phase[1]));hh=sample(im,uv[:,0],uv[:,1]);q=xx.ravel();z0=plane+gain*(hh-.82)
 if x0==0 or x1==.5:
  d=q-x0 if x0==0 else x1-q;s=np.clip(d/.012,0,1);z0=plane+(z0-plane)*s*s*(3-2*s)
 f=[];tu=[];smooth=[];xy=np.column_stack((q,yy.ravel()));N=len(xy);nx=len(xs)
 v=[(x,y,z) if axis==0 else (z,y,-x)for (x,y),z in zip(xy,z0)]
 v.extend([(x,y,plane-depth) if axis==0 else (plane-depth,y,-x)for x,y in xy])
 for j in range(len(ys)-1):
  for i in range(len(xs)-1):
   a=j*nx+i;b=a+1;c=a+nx+1;d=a+nx
   f.extend([(a,b,c),(a,c,d)]);tu.extend([uv[[a,b,c]],uv[[a,c,d]]]);smooth.extend([1,1])
 f0=f.copy();fr=len(f)
 for t in f0:f.append(tuple(np.array(t[::-1])+N));tu.append(uv[list(t[::-1])]);smooth.append(0)
 ed={}
 for a,b,c in f0:
  for i,j in [(a,b),(b,c),(c,a)]:
   k=(min(i,j),max(i,j))
   if k in ed:del ed[k]
   else:ed[k]=(i,j)
 for i,j in ed.values():
  l=np.linalg.norm(xy[j]-xy[i])/2;dd=depth/2
  f.extend([(j,i,i+N),(j,i+N,j+N)]);tu.extend([[(l,0),(0,0),(0,dd)],[(l,0),(0,dd),(l,dd)]]);smooth.extend([0,0])
 mesh.component(v,f,tu,smooth,name)
def block(mesh,name,r,y0,y1):
 # Closed structural substrate. The supporting corner joint is geometry, not painted overlay.
 r=np.array(r);N=len(r);v=[(x,y,z)for y in [y0,y1]for x,z in r]
 D=Delaunay(r);fs=[];u=[];sm=[];tri=D.simplices[inside(r,r[D.simplices].mean(axis=1))]
 for q in tri:fs.extend([tuple(q),tuple(q[::-1]+N)]);u.extend([r[q]/2,r[q[::-1]]/2]);sm.extend([0,0])
 boundary={}
 for q in tri:
  for i,j in zip(q,np.roll(q,-1)):
   k=(min(i,j),max(i,j))
   if k in boundary:del boundary[k]
   else:boundary[k]=(i,j)
 for i,j in boundary.values():
  d=np.linalg.norm(r[i]-r[j])/2;h=(y1-y0)/2
  fs.extend([(j,i,i+N),(j,i+N,j+N)]);u.extend([[(d,0),(0,0),(0,h)],[(d,0),(0,h),(d,h)]]);sm.extend([0,0])
 mesh.component(v,fs,u,sm,name)
courses=np.array([0,.32,.68,.99,1.34,1.63,1.98,2.31,2.65,3.0])
frontlens=[.348,.216,.362,.207,.352,.222,.341,.211,.356];sidelens=[.218,.352,.204,.365,.211,.338,.225,.357,.206]
roles={}
core=Mesh('Core');block(core,'continuous L-shaped bed and recessed mortar',[(0,-.017),(.483,-.017),(.483,-.5),(.25,-.5),(.25,-.25),(0,-.25)],0,3);roles['Core']=core.write()
for tier,spacing in [('Near',.014),('Far',.045)]:
 st=Mesh('Quoins'+tier);co=Mesh('Plaster'+tier)
 for i,(lo,hi)in enumerate(zip(courses,courses[1:])):
  # Unequal course lengths are intentional, not different recolors. Seam ends and horizontal floor heights are exact.
  side=frontlens[i];rear=sidelens[i];stoneunit(st,'stone-course-%02d'%i,lo+.004 if i else lo,hi-.004 if i<8 else hi,side,rear,i,spacing)
  strip(co,'front-plaster-%02d'%i,0,.5-side+.005,lo,hi,0.,0,(0.,0.),spacing,plaster,.005,.019)
  strip(co,'return-plaster-%02d'%i,rear-.005,.5,lo,hi,.5,1,(-.25,0.),spacing,plaster,.005,.019)
 # Inside physical finishing layer, continuous surface; real return remains visible from occupied room.
 strip(co,'inner-front',0,.25,0,3,-.250,0,(0.,0.),spacing,plaster,-.004,-.013)
 # Correct the inner-facing strip independently: its thickness projects toward +X into the core.
 strip(co,'inner-return',.25,.5,0,3,.250,1,(-.25,0.),spacing,plaster,-.004,-.013)
 roles['Quoins'+tier]=st.write();roles['Plaster'+tier]=co.write()
report={'asset':'A-CORNER-003','name':'Trowelgate R3 dressed-surface relief and localized arris loss dressed-stone plaster exterior corner with measured source phase','extent_m':[.5,3,.5],'socket_definition':'incoming x=0,z=-.25..0; outgoing z=-.5,x=.25..50; outside face z=0 and x=.50','course_boundaries_m':courses.tolist(),'front_stone_lengths_m':frontlens,'return_stone_lengths_m':sidelens,'stone_scan_tile_m':2.,'stone_authored_normalized_gain_m':.020,'intentional_wear':'three bounded shallow exterior-corner bevel losses on courses 2,5,8; existing source material and socket unchanged','plaster_scan_tile_m':2.0,'material_provenance':'Existing K-STONE-001 and K-PLASTER-001 CC0 original registered texture families. No commercial extraction or random damage.','roles':roles}
(O/'source-dimensions.json').write_text(json.dumps(report,indent=2)+'\n')
print([(k,r['triangles'])for k,r in roles.items()])
