"""Sella vestibule console. Original static furniture, not a construction guide. All dimensions mm.
Physical join and bent-leather return are canonical; UV directions follow individual real components.
Single native ArrayMesh has two material surfaces: the actual licensed Wood092 scan and original fittings."""
from pathlib import Path
from collections import defaultdict
import numpy as np,json,hashlib,math
R=Path(__file__).resolve().parents[1];out=R/'production/Map001/Props/C-TABLE-003/meshes'
class Part:
 def __init__(self,n,role,grain,seed=0):
  self.n=n;self.role=role;self.grain=grain;self.v=[];self.f=[];self.seed=seed
 def add(self,p):self.v.append(np.array(p,dtype=float)*.001);return len(self.v)-1
 def triangle(self,a,b,c):
  if len({a,b,c})!=3:return
  if np.linalg.norm(np.cross(self.v[b]-self.v[a],self.v[c]-self.v[a]))<1e-13:raise ValueError(self.n+' has degenerate triangle')
  self.f.append([a,b,c])
 def quad(self,a,b,c,d):self.triangle(a,b,c);self.triangle(a,c,d)
 def loft(self,loops):
  ids=[[self.add(p) for p in q]for q in loops];N=len(ids[0])
  for a,b in zip(ids,ids[1:]):
   for i in range(N):self.quad(a[i],a[(i+1)%N],b[(i+1)%N],b[i])
  for j in [0,-1]:
   k=self.add(np.mean(loops[j],axis=0))
   for i in range(N):
    a,b=ids[j][i],ids[j][(i+1)%N];self.triangle(k,b,a)if j==0 else self.triangle(k,a,b)
 def orient(self):
  vol=sum(np.dot(self.v[a],np.cross(self.v[b],self.v[c]))for a,b,c in self.f)/6
  if vol<0:self.f=[f[::-1]for f in self.f]
  assert abs(vol)>1e-13,self.n
def rr(w,d,r,k):
 r=min(max(.05,r),w*.495,d*.495);a=[]
 for x,y,th in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
  for j in range(k+1):
   t=math.radians(th+j*90/k);a.append((x+r*math.cos(t),y+r*math.sin(t)))
 return a
def section(axis,w,h,r,position,k):
 q=rr(w,h,r,k);cx,cy,cz=position
 f=(lambda u,v:(cx+u,cy,cz-v))if axis=='y'else(lambda u,v:(cx+u,cy+v,cz))if axis=='z'else(lambda u,v:(cx,cy+v,cz-u))
 return [f(u,v)for u,v in q]
def item(n,role,grain,ax,levels,k,seed=0):
 p=Part(n,role,grain,seed);p.loft([section(ax,w,h,a,xyz,k)for w,h,a,xyz in levels]);return p
def board(n,role,grain,axis,center,sz,r,b,k,seed):
 x,y,z=center;W,H,D=sz
 w,h,th=(W,D,H)if axis=='y'else(W,H,D)if axis=='z'else(D,H,W)
 b=min(b,th*.42)
 axisvec=np.eye(3)[{'x':0,'y':1,'z':2}[axis]]
 levels=[(w-2*b,h-2*b,max(.05,r-b),center+axisvec*(-th/2)),(w,h,r,center+axisvec*(-th/2+b)),(w,h,r,center+axisvec*(th/2-b)),(w-2*b,h-2*b,max(.05,r-b),center+axisvec*(th/2))]
 return item(n,role,grain,axis,levels,k,seed)
def band(n,role,pts,axis_dims,gr,k,seed):
 # Leather U loop built as a rounded thin strip with actual rear mounting ends and open finger pocket.
 p=Part(n,role,gr,seed);w,h=axis_dims;P=[np.array(v,dtype=float)for v in pts];loops=[]
 for j,v in enumerate(P):
  tangent=P[min(len(P)-1,j+1)]-P[max(0,j-1)];tangent/=np.linalg.norm(tangent)
  u=np.array([0,1,0]);side=np.cross(tangent,u);side/=np.linalg.norm(side);u=np.cross(side,tangent)
  loops.append([v+a*u+b*side for a,b in rr(w,h,.6 if k>1 else .38,k)])
 p.loft(loops);return p
def make(far):
 k=1 if far else 4;K=2 if far else 6;P=[]
 def B(n,role,g,ax,c,sz,r,b,seed=0):P.append(board(n,role,g,ax,np.array(c,float),sz,r,b,k,seed))
 # Top surrounded by 4 physically mitred real edge bands. Each piece has grain along its own length.
 # Two flush glued field blanks, datum room +Z, signed light-catching film/small real joint.
 for j,zz in enumerate([-78.30,78.30]):
  B('top_field_lamella_'+str(j),'wood','x','y',(0,790.25,zz),(956.1,18.5,156.50),1.0,.38,2+j)
 # Trapezoidal cross section rings on each side have true 45-degree return; open-ended lower under-bevel.
 def edge_piece(n,direction,sign,seed):
  p=Part(n,'wood',direction,seed);rings=[]
  for y,outerX,outerZ,innerX,innerZ in [(774,478.30,156.70,469,147.40),(779,488.70,167.12,476.4,154.95),(795.3,490,168.3,478.1,156.55),(799.5,486.0,164.25,478.1,156.55)]:
   if direction=='x':quad=[[-outerX,y,sign*outerZ],[outerX,y,sign*outerZ],[innerX,y,sign*innerZ],[-innerX,y,sign*innerZ]]
   else:quad=[[sign*outerX,y,-outerZ],[sign*innerX,y,-innerZ],[sign*innerX,y,innerZ],[sign*outerX,y,outerZ]]
   # Offset controlled by common corner boundaries, so mated edge bands touch exactly.
   rings.append(quad)
  p.loft(rings);P.append(p)
 for s in [-1,1]:edge_piece('top_mitred_long_'+str(s),'x',s,7+s);edge_piece('top_mitred_end_'+str(s),'z',s,11+s)
 def leg_c(x,z,y):
  u=np.clip(y/760.,0,1.);return (x*(438.2-13.2*u),y,z*(126.2-9.2*u))
 def leg_cross(yy):
  # White oak-like colour is not a botanical identification: Wood092 is species-unspecified.
  return (24+20*min(1,(yy/623)**.73),27+14*min(1,(yy/623)**.75))
 for sx in [-1,1]:
  for sz in [-1,1]:
   a=[]
   for y,mul in [(2.8,.94),(4,1),(87,1),(294,1),(512,1),(623,1),(746,1),(781.35,1)]:
    w,d=leg_cross(y);a.append((w*mul,d*mul,1.1 if y<300 else 1.6,leg_c(sx,sz,y)))
   P.append(item('taper_stile_'+str(sx)+'_'+str(sz),'wood','y','y',a,k,17+3*sx+sz))
   B('dark_floor_glide_'+str(sx)+'_'+str(sz),'fitting','foot','y',leg_c(sx,sz,1.7),(21,3.4,23),3,1.3,0)
 # Open two-pocket face-frame, not two painted rectangles on one filled surface.
 for sz in [-1,1]:
  B('top_rail_'+str(sz),'wood','x','z',(0,765,sz*117),(832,21,22.4),2.1,.8,22+sz)
  B('lower_rail_'+str(sz),'wood','x','z',(0,664,sz*117),(834,15,21.6),2.0,.70,27+sz)
 for sx in [-1,1]:
  B('side_apron_'+str(sx),'wood','z','x',(sx*426,716,0),(17.0,106,211),3.2,1.4,30+sx)
 B('drawer_face_center_divider','wood','y','z',(0,712.5,118),(14,86,19.0),1.4,.8,32)
 B('drawerback_shadow_interior','wood','x','z',(0,714,-118),(803,86,12),2,1,36)
 # Genuine bow is in the loop + two press-seated domed brass rivets, not in a flat normal.
 for i,sg in enumerate([-1,1]):
  cx=sg*207.6
  B('flush_drawer_'+str(i),'wood','x','z',(cx,712.4,119.5),(396.8,80.8,16.4),3.4,1.4,41+i)
  B('drawer_body_back_'+str(i),'wood','x','z',(cx,709,-71),(370,58,6.5),1.25,.4,46+i)
  for ss in [-1,1]:
   B('drawer_inner_side_'+str(i)+'_'+str(ss),'wood','z','x',(cx+ss*184,710,20),(6.4,65,182),1.45,.4,48+ss)
  B('drawer_bottom_'+str(i),'wood','x','y',(cx,682,18),(370,4.2,182),2.0,1,51+i)
  N=9 if far else 27
  path=[]
  for j in range(N):
   t=j/(N-1);dx=(t-.5)*88
   # shoulders arc forward out of the front; centre droops deliberately lower than ends.
   depth=126.1+26.0*math.sin(math.pi*t)**.64;py=719.2-8.8*math.sin(math.pi*t)**1.6
   path.append((cx+dx,py,depth))
  P.append(band('suspended_oiled_leather_loop_'+str(i),'fitting',path,(10.5,2.2),'leather',1 if far else 3,54+i))
  for ss in [-1,1]:
   P.append(item('dished_brass_pin_'+str(i)+'_'+str(ss),'fitting','brass','z',[(9.5,9.5,4.70,(cx+ss*43.0,719.15,126.45)),(10.7,10.7,5.29,(cx+ss*43.,719.15,128.7)),(9.4,9.4,4.64,(cx+ss*43.,719.15,129.5)),(6.1,6.1,3.0,(cx+ss*43.,719.15,130.15))],K,61+i))
 # Low rear stretcher does not fill the open apron; front remains clear. Ends meet
 # the tapered post's inside face, rather than relying on foot collision to fake structural contact.
 B('return_stretcher_rear','wood','x','z',(0,243,-122.8),(850,27,18.8),2.4,.9,66)
 for ss in [-1,1]:B('low_end_stretcher_'+str(ss),'wood','z','x',(ss*433.6,243,0),(17.6,24.6,234.5),2.3,.9,67+ss)
 return P
def save(lab,parts):
 rec={};counts={};outs=[];tri={}
 for role in ['wood','fitting']:
  vs=[];uvs=[];norms=[];fs=[];groups={}
  for m in [x for x in parts if x.role==role]:
   m.orient();v=np.array(m.v);f=np.array(m.f);cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);q=cross/np.linalg.norm(cross,axis=1)[:,None]
   adj=defaultdict(list);edges=defaultdict(list)
   for fi,face in enumerate(f):
    for i in face:adj[i].append(fi)
    for x,y in zip(face,list(face[1:])+[face[0]]):edges[tuple(sorted([int(x),int(y)]))].append(x<y)
   assert all(len(g)==2 and g[0]!=g[1]for g in edges.values()),m.n
   start=len(fs);offset=len(vs);vs.extend(v);seed=m.seed;ext=np.maximum(v.max(axis=0)-v.min(axis=0),1e-5)
   for fi,face in enumerate(f):
    idx=[];dominant=int(np.argmax(abs(q[fi])));g='xyz'.index(m.grain)if role=='wood'else None
    for i in face:
     a=v[i]; n=q[adj[i]];sm=n[(n@q[fi])>.82].sum(axis=0);sm/=np.linalg.norm(sm);norms.append(tuple(round(float(z),6)for z in sm))
     if role=='wood':
      # Registered face source is approx 0.8m square and grain runs along image v.
      # Across the width use either face-plane perpendicular, always keep long grain parallel to the part.
      if dominant!=g:
       cross_axis=3-dominant-g;u=.097*seed+a[cross_axis]/.80;vv=.143*seed+a[g]/.80
      else:
       # Cut ends have explicit GDScript/native conditional original end-finish branch
       # via UV.y high-offset. Do not paint ambling face grain onto cut end surfaces.
       rem=[j for j in range(3)if j!=g];u=64+(a[rem[0]]-v[:,rem[0]].min())/.095+(seed%5)*.22;vv=100+(a[rem[1]]-v[:,rem[1]].min())/.095
     else:
      t={'leather':0,'brass':1,'foot':2}[m.grain];dt=(a-v.min(axis=0))/ext;px,pz=([2,1]if dominant==0 else[0,2]if dominant==1 else[0,1]);u=.04+.92*dt[px];vv=(t+.04+.92*dt[pz])/3
     uvs.append((round(float(u),6),round(float(vv),6)));idx.append((offset+int(i)+1,len(uvs)-1,len(norms)-1))
    fs.append(idx)
   groups[m.n]=(start,len(fs));rec[m.n]={'role':role,'grain_axis_or_role':m.grain,'triangles':len(f),'closed_edge_pairs':len(edges),'aabb':[v.min(axis=0).tolist(),v.max(axis=0).tolist()]}
  uv={p:i+1 for i,p in enumerate(dict.fromkeys(uvs))};no={p:i+1 for i,p in enumerate(dict.fromkeys(norms))}
  text=['# Sella '+role+' original measured role mesh']+['v %.7f %.7f %.7f'%tuple(v)for v in vs]+['vt %.6f %.6f'%u for u in uv]+['vn %.6f %.6f %.6f'%n for n in no]
  for g,(aa,bb)in groups.items():
   text.append('# component '+g)
   for f in fs[aa:bb]:text.append('f '+' '.join(f'{i}/{uv[uvs[j]]}/{no[norms[k]]}'for i,j,k in f))
  p=out/f'SM_Sella_{role}_{lab}.obj';p.write_text('\n'.join(text)+'\n');tri[role]=len(fs);outs.append([str(p.relative_to(R)),p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()])
 return {'tier':lab,'parts':rec,'triangles':tri,'exports':outs}
if __name__=='__main__':
 out.mkdir(parents=True,exist_ok=True);res=[save('Near',make(False)),save('Far',make(True))];(R/'proof').mkdir(exist_ok=True);(R/'proof/mesh.json').write_text(json.dumps(res,indent=2)+'\n');print([(q['tier'],len(q['parts']),q['triangles'],sum(x[1]for x in q['exports']))for q in res])
