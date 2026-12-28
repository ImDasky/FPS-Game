"""Finite Beryl fixture: true four counterbores, feathered rolled face edge and open slots in separate retained heads.
Only decorative game geometry. Coordinates millimetres here; native OBJ units metres, +Y up, +Z toward viewer.
"""
import math,pathlib,json,hashlib,collections
import numpy as np
D=pathlib.Path(__file__).resolve().parents[1];P=D/'production';E=D/'evidence'
def pt(v):return tuple(round(float(n),8)for n in v)
class Mesh:
 def __init__(self,name):self.name=name;self.p=[];self.ids={};self.tri=[];self.groups=[]
 def vertex(self,v):
  k=pt(v)
  if k not in self.ids:self.ids[k]=len(self.p);self.p.append(k)
  return self.ids[k]
 def poly(self,vs,n,grp):
  ids=[self.vertex(p)for p in vs];n=np.asarray(n)
  for j in range(1,len(vs)-1):
   t=(ids[0],ids[j],ids[j+1]);a,b,c=[np.array(self.p[i])for i in t];h=np.cross(b-a,c-a)
   if np.linalg.norm(h)<1e-11:continue
   self.tri.append(t if np.dot(h,n)>=0 else(t[0],t[2],t[1]));self.groups.append(grp)
 def write(self,name):
  p=np.array(self.p);t=np.array(self.tri);vs=p[t];cr=np.cross(vs[:,1]-vs[:,0],vs[:,2]-vs[:,0]);area=np.linalg.norm(cr,axis=1)
  normals=cr/area[:,None];ec=collections.Counter();dr=collections.Counter()
  for a,b,c in t:
   for i,j in ((a,b),(b,c),(c,a)):ec[tuple(sorted((i,j)))]+=1;dr[(i,j)]+=1
  topofail=[k for k,v in ec.items()if v!=2 or dr[k]!=1 or dr[(k[1],k[0])]!=1]
  vol=float(np.einsum('ij,ij->i',vs[:,0],np.cross(vs[:,1],vs[:,2])).sum()/6)
  facts={'name':name,'vertex_count':len(p),'triangles':len(t),'signed_volume_mm3':vol,'boundary_or_bad_winding':len(topofail),'first_bad':[(tuple(map(int,k)),p[list(k)].round(4).tolist(),ec[k],dr[k])for k in topofail[:6]],'min_triangle_mm2':float(area.min()/2),'bbox_mm':[p.min(axis=0).tolist(),p.max(axis=0).tolist()]}
  if topofail or vol<=0: print(name,json.dumps(facts));raise ValueError('Composite shell not closed and outward')
  # Retain geometry conventions as actual OBJ, not baked image. Corner normals deliberate feature creases.
  accum=collections.defaultdict(lambda:np.zeros(3));maps={}
  for i,tri in enumerate(t):
   for j,idx in enumerate(tri):
    va=vs[i,(j+1)%3]-vs[i,j];vb=vs[i,(j-1)%3]-vs[i,j]
    theta=math.atan2(np.linalg.norm(np.cross(va,vb)),float(va@vb))
    accum[(idx,self.groups[i])]+=normals[i]*theta
  ns=[];uv=[];uvid={};faces=[];bad_uv=0
  for i,tri in enumerate(t):
   group=self.groups[i];n=normals[i];chart=int(np.argmax(np.abs(n)))
   face=[]
   for j in tri:
    k=(j,group)
    if k not in maps: maps[k]=len(ns)+1;v=accum[k];ns.append(v/max(np.linalg.norm(v),1e-12))
    # Source front face uses full metric chart; edge/countersink use appropriately scaled perpendicular views.
    x,y,z=p[j]
    u,v=(x/68+.5,y/180+.5)if chart==2 else ((x/68+.5,.52+z/180)if chart==1 else (.48+z/68,y/180+.5))
    key=pt((u,v))
    if key not in uvid:uvid[key]=len(uv)+1;uv.append(key)
    face.append((int(j)+1,uvid[key],maps[k]))
   vals=np.asarray([uv[n[1]-1]for n in face]);a=vals[1]-vals[0];b=vals[2]-vals[0]
   if abs(a[0]*b[1]-a[1]*b[0])<1e-14:bad_uv+=1
   faces.append(face)
  assert bad_uv==0,(name,bad_uv)
  s=['# Original fixture geometry; metre scale, standard Godot frame.','o '+name,'s on']+['v %.10f %.10f %.10f'%tuple(v*.001)for v in p]+['vt %.8f %.8f'%v for v in uv]+['vn %.8f %.8f %.8f'%tuple(v)for v in ns]+['f '+' '.join('%s/%s/%s'%v for v in f)for f in faces]
  out=P/(name+'.obj');out.write_text('\n'.join(s)+'\n');facts.update(sha256=hashlib.sha256(out.read_bytes()).hexdigest(),bytes=out.stat().st_size,zero_uv_area=bad_uv)
  return facts

def ringbridge(m,A,B,des,grp,enabled=None):
 for j in range(len(A)):
  if enabled is not None and not enabled[j]:continue
  k=(j+1)%len(A);vv=[A[j],A[k],B[k],B[j]]
  m.poly(vv,des(np.array(vv).mean(axis=0))if callable(des)else des,grp)
def body(lod):
 # Flat faces are constrained independently of the pocket tessellation.
 # No coplanar grid, duplicated seam or radial subdivision of the long straight outer edges.
 from scipy.spatial import Delaunay
 m=Mesh('BerylPress');tz=2.48;nc,nh=(7,40) if lod=='Near' else (3,24)
 profiles=[(.42,0.),(.16,.09),(.0,.26),(.0,1.90),(.12,2.17),(.36,2.33),(.72,2.42),(1.38,2.48)]
 if lod=='Far':profiles=[(.42,0),(.0,.24),(.0,1.92),(.36,2.33),(1.38,2.48)]
 def outline(inset,z):
  arr=[]
  for xc,yc,start in [(29,85,0),(-29,85,90),(-29,-85,180),(29,-85,270)]:
   for theta in np.linspace(start,start+90,nc+1)*np.pi/180:
    arr.append([xc+(5-inset)*np.cos(theta),yc+(5-inset)*np.sin(theta),z])
  return np.array(arr)
 ax=np.arange(nh)*2*np.pi/nh
 def hole(x,y,rr,z):return np.array([x+rr*np.cos(ax),y+rr*np.sin(ax),np.full_like(ax,z)]).T
 hs=[(-25,-75),(-25,75),(25,-75),(25,75)]
 for outer,r,z,n,grp in [(outline(profiles[-1][0],tz),3.27,tz,(0,0,1),'plane'),(outline(profiles[0][0],0),1.76,0,(0,0,-1),'back')]:
  loops=[outer]+[hole(x,y,r,z) for x,y in hs]
  vert=np.concatenate(loops); cat=np.concatenate([[a]*len(loop) for a,loop in enumerate(loops)])
  for ijk in Delaunay(vert[:,:2]).simplices:
   labs=cat[ijk]
   if labs[0]!=0 and np.all(labs==labs[0]):continue # circular negative space
   m.poly(vert[ijk],n,grp)
 for x,y in hs:
  levels=[(1.76,0),(1.68,.10),(1.68,.77),(3.19,2.40),(3.27,tz)]
  for (ra,za),(rb,zb) in zip(levels,levels[1:]):
   ringbridge(m,hole(x,y,ra,za),hole(x,y,rb,zb),lambda p:np.r_[np.array([x,y])-p[:2],1.3 if zb>1 else 0],'sink' if zb>1 else 'tunnel')
 for (a,za),(b,zb) in zip(profiles,profiles[1:]):
  def normal(p):
   sign=np.sign(p[:2]);dg=np.abs(p[:2])-[29,85]
   xy=np.maximum(dg,0)
   if np.linalg.norm(xy)<1e-8:xy=np.eye(2)[np.argmax(dg)]
   xy=xy*sign/np.linalg.norm(xy)
   return np.r_[xy,0 if a==b else (1 if b>a else -1)]
  ringbridge(m,outline(a,za),outline(b,zb),normal,'rolled')
 return m

def screw_mesh(lod):
 M=Mesh('BerylFittedHeads');n=17 if lod=='Near' else 8;w=.34; zf=1.95; zb=2.36
 def bore(z):return 1.68+(3.19-1.68)*np.clip((z-.77)/(2.40-.77),0,1)
 rfloor=bore(zf)-.052;rtop=bore(zb)-.058;rcrown=rtop-.045
 # uniform indexed arcs with exact intersections with both slot side planes y=+-w
 def segment(r,s):
  lo=np.arcsin(w/r);t=np.linspace(lo,np.pi-lo,n+1);return np.column_stack([r*np.cos(t),s*r*np.sin(t)])
 def sidearc(r,sign):
  num=2 if lod=='Near' else 1
  a=np.arcsin(w/r);t=np.linspace(-a,a,num+1);return np.column_stack([sign*r*np.cos(t),r*np.sin(t)])
 def full(r):
  up=segment(r,1);le=sidearc(r,-1)[::-1];dn=segment(r,-1)[::-1];ri=sidearc(r,1)
  return np.concatenate([up[:-1],le[:-1],dn[:-1],ri[:-1]])
 for sx,sy,angle in [(1,1,.28),(-1,1,-.51),(1,-1,-.18),(-1,-1,.70)]:
  xc,yc=sx*25,sy*75;c,s=np.cos(angle),np.sin(angle);rot=np.array([[c,s],[-s,c]])
  def xyz(xy,z):return np.column_stack([xy@rot+np.array([xc,yc]),np.zeros(len(xy))+z])
  def rad(p):return (p[0]-xc,p[1]-yc,-.3)
  rings=[(1.46,.12),(1.53,.19),(1.53,.73),(bore(1.18)-.055,1.18),(rfloor,zf)]
  ringsz=[xyz(full(r),z) for r,z in rings]
  for a,b in zip(ringsz,ringsz[1:]):ringbridge(M,a,b,rad,'screwcone')
  mcenter=np.array([xc,yc,rings[0][1]])
  for i in range(len(ringsz[0])):M.poly([mcenter,ringsz[0][i],ringsz[0][(i+1)%len(ringsz[0])]],(0,0,-1),'screwbase')
  # Slot floor true open channel with curved ends, independently triangulated.
  fl=xyz(np.concatenate([sidearc(rfloor,1),sidearc(rfloor,-1)[::-1]]),zf)
  pc=np.array([xc,yc,zf]); 
  for j in range(len(fl)):M.poly([pc,fl[j],fl[(j+1)%len(fl)]],(0,0,1),'slotbottom')
  for side in (-1,1):
   loft=[xyz(segment(rfloor,side),zf),xyz(segment(rtop,side),zb),xyz(segment(rcrown,side),zb+.045)]
   for A,B in zip(loft,loft[1:]):
    for i in range(n):M.poly([A[i],A[i+1],B[i+1],B[i]],rad((A[i]+B[i])/2),'screwcone')
   ztop=zb+.045
   # Finite open milled slot interrupts crown; no albedo slash. Wall chord extends through two full sides.
   chordN=np.r_[np.array([0.,-side])@rot,0]
   for A,B in zip(loft,loft[1:]):
    M.poly([A[0],A[-1],B[-1],B[0]],chordN,'slotwall')
   top=loft[-1];center=xyz(np.array([[0.,side*(w+rcrown)*.54]]),ztop+.043)[0]
   for j in range(len(top)):M.poly([center,top[j],top[(j+1)%len(top)]],(0,0,1),'screwface')
 return M

if __name__=='__main__':
 facts={'asset':'K-METAL-006 Beryl formed-finish witness. Decorative only, one asset slot.','coordinate':'Godot metre, +Y vertical, +Z from door toward viewer, flat back Z=0. Hardware closes four intentional through-wells and has four actual split crowns. No functional hardware design, load, drilling or structural specification.'}
 for l in ['Near','Far']:
  for fn,n in [(body,'Escutcheon'),(screw_mesh,'Heads')]:
   facts[n+l]=fn(l).write('SM_URB_Beryl_'+n+'_'+l)
 (E/'formed-shape-validation.json').write_text(json.dumps(facts,indent=2)+'\n')
 for k,v in facts.items():
  if isinstance(v,dict):print(k,v['triangles'],v['signed_volume_mm3'],v['boundary_or_bad_winding'])
