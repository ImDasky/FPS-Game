"""D-METAL_FENCE-002, Lydford Court: editable fictional game-art screen. Bent-sheet construction rather than the prior pierced picket system."""
from pathlib import Path
import math,json,argparse,collections,hashlib,sys
import numpy as np
A=np.array
def normalized(a):a=np.asarray(a,float);return a/max(1e-20,np.linalg.norm(a))
def circle(c,r,aa,bb,n):return [A([c[0]+r*math.cos(u),c[1]+r*math.sin(u)])for u in np.linspace(math.radians(aa),math.radians(bb),n+1)]
def section(w,dep,lip,rad,bead,hand,near):
 """Single folded open U, four actual quarter bends + turned-back lips. Broad web includes a controlled shallow off-center forming bead."""
 n=5 if near else 2;pts=[]
 def add(seq):
  for p in seq:
   q=A(p)
   if not pts or np.linalg.norm(pts[-1]-q)>1e-9:pts.append(q)
 add([(-w+lip,-dep)]);add(circle((-w+rad,-dep+rad),rad,-90,-180,n));add([(-w,-rad)]);add(circle((-w+rad,-rad),rad,180,90,n))
 if bead:
  cx=hand*.010;half=.013;u=np.linspace(cx-half,cx+half,11 if near else 5)
  add([(s,bead*(1+math.cos(math.pi*(s-cx)/half))/2)for s in u])
 add([(w-rad,0.)]);add(circle((w-rad,-rad),rad,90,0,n));add([(w,-dep+rad)]);add(circle((w-rad,-dep+rad),rad,0,-90,n));add([(w-lip,-dep)])
 return np.asarray(pts)
class Mesh:
 def __init__(self,name):self.name=name;self.p=[];self.f=[];self.names=[];self.lookup={}
 def tri(self,pos,normals,uv,d,tag):
  d=normalized(d);P=np.asarray(pos);N=np.asarray(normals);UV=np.asarray(uv);cr=np.cross(P[1]-P[0],P[2]-P[0]);assert np.linalg.norm(cr)>5e-15,(self.name,tag,P)
  order=[0,1,2]if cr@d>0 else[0,2,1];idx=[]
  for i in order:
   v=tuple(np.round(np.r_[P[i],normalized(N[i]),UV[i]],9));j=self.lookup.get(v)
   if j is None:j=len(self.p);self.lookup[v]=j;self.p.append(v)
   idx.append(j)
  self.f.append(idx);self.names.append(tag)
 def quad(self,p,n,uv,expected,tag):
  for inds in [[0,1,2],[0,2,3]]:self.tri([p[i]for i in inds],[n[i]for i in inds],[uv[i]for i in inds],expected,tag)
 def flat(self,p,expected,tag):
  p=np.asarray(p);ax=int(np.argmax(abs(np.asarray(expected))));dims=[[1,2],[0,2],[0,1]][ax];uv=p[:,dims]/.48
  self.quad(p,[expected]*4,uv,expected,tag)
 def fixed(self):
  v=np.asarray(self.p);f=np.asarray(self.f,dtype=np.uint32);p=v[:,:3];idx=np.unique(p,axis=0,return_inverse=True)[1][f];ee=np.vstack((idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]));keys,inv,c=np.unique(np.sort(ee,axis=1),axis=0,return_inverse=True,return_counts=True);sg=np.bincount(inv,weights=np.where(ee[:,0]<ee[:,1],1,-1));vol=np.sum(p[f[:,0]]*np.cross(p[f[:,1]],p[f[:,2]]))/6
  assert np.all(c==2)and np.all(sg==0)and vol>0,(self.name,np.unique(c,return_counts=True),vol,np.count_nonzero(sg))
  # Native tangent frame from physical UV derivative, accumulated within existing split-normal/UV vertices.
  aa=p[f[:,1]]-p[f[:,0]];bb=p[f[:,2]]-p[f[:,0]];uv=v[:,6:8];du=uv[f[:,1]]-uv[f[:,0]];dv=uv[f[:,2]]-uv[f[:,0]];det=du[:,0]*dv[:,1]-du[:,1]*dv[:,0];assert np.all(abs(det)>1e-16),(self.name,abs(det).min(),(abs(det)<=1e-16).sum())
  tang=(aa*dv[:,1,None]-bb*du[:,1,None])/det[:,None];bit=(bb*du[:,0,None]-aa*dv[:,0,None])/det[:,None];T=np.zeros_like(p);B=np.zeros_like(p)
  for i in range(3):np.add.at(T,f[:,i],tang);np.add.at(B,f[:,i],bit)
  nor=v[:,3:6];T-=nor*np.sum(nor*T,axis=1)[:,None];T/=np.maximum(1.e-14,np.linalg.norm(T,axis=1)[:,None]);W=np.where(np.sum(B*np.cross(nor,T),axis=1)<0,-1,1);full=np.column_stack([v,T,W])
  return full,f,{'closed_triangle_solid_count_by_tag':len(set(self.names)),'vertices_before_lightmap':len(v),'triangles':len(f),'positive_volume_m3':float(vol),'positions_bound_m':[p.min(axis=0).tolist(),p.max(axis=0).tolist()],'open_or_nonmanifold_source_edges':int(np.count_nonzero(c!=2)),'bad_winding':int(np.count_nonzero(sg)),'min_double_primary_uv_area':float(abs(det).min())}
def band(m,prof,gauge,wminmax,axis,offset,near,tag):
 # axis=Y vertical slat, or X horizontal folded mounting channel.
 uvpos=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))];dirs=np.diff(prof,axis=0);dirs/=np.linalg.norm(dirs,axis=1)[:,None];tan=np.vstack((dirs[0],dirs[:-1]+dirs[1:],dirs[-1]));tan/=np.linalg.norm(tan,axis=1)[:,None];normal=np.column_stack([-tan[:,1],tan[:,0]])
 # Offset the actual adjacent straight faces by a true half gauge; the bisector miter must be length-corrected at section joints. Keep the artist normals smooth.
 prior=np.vstack((dirs[0],dirs));den=np.sum(normal*np.column_stack((-prior[:,1],prior[:,0])),axis=1);shape_offset=normal/den[:,None]
 def place(q,w):return np.asarray((q[0],w,q[1])if axis=='Y'else(w,q[0],q[1]))+np.asarray(offset)
 def vec(q,w):return np.asarray((q[0],w,q[1])if axis=='Y'else(w,q[0],q[1]))
 left,right=[],[];nsets=[];pl=[]
 levels=[(0,gauge/2*.65,-.8),(.0007,gauge/2,0),(1-.0007,gauge/2,0),(1,gauge/2*.65,.8)] if near else [(0,gauge/2,0),(1,gauge/2,0)]
 for j,(fr,mag,edge)in enumerate(levels):
  da=[];db=[];wa=[];wb=[];ww=[]
  for i,pt in enumerate(prof):
   lo,hi=wminmax(pt);w=lo+(hi-lo)*fr;ww.append(w);da.append(place(pt+mag*shape_offset[i],w));db.append(place(pt-mag*shape_offset[i],w));wa.append(normalized(vec(normal[i],edge)));wb.append(normalized(vec(-normal[i],edge)))
  left.append(da);right.append(db);nsets.append((wa,wb));pl.append(ww)
 for lev in range(len(levels)-1):
  for i in range(len(prof)-1):
   for s0,n0 in [(left,0),(right,1)]:
    jj=[(lev,i),(lev,i+1),(lev+1,i+1),(lev+1,i)];pos=[s0[a][b]for a,b in jj];ns=[nsets[a][n0][b]for a,b in jj];tex=[(uvpos[b]/.48,pl[a][b]/.48)for a,b in jj]
    m.quad(pos,ns,tex,np.sum(ns,axis=0),tag)
  for ix,sg in [(0,-1),(-1,1)]:
   pos=[left[lev][ix],right[lev][ix],right[lev+1][ix],left[lev+1][ix]];n=vec(tan[ix]*sg,0);tex=[(0,pl[lev][ix]/.48),(gauge/.48,pl[lev][ix]/.48),(gauge/.48,pl[lev+1][ix]/.48),(0,pl[lev+1][ix]/.48)]
   m.quad(pos,[n]*4,tex,n,tag)
 for level,sg in [(0,-1),(len(levels)-1,1)]:
  for i in range(len(prof)-1):
   j=i+1;pp=[left[level][i],left[level][j],right[level][j],right[level][i]];ex=vec((0.,0.),sg);ns=normalized(np.cross(pp[1]-pp[0],pp[2]-pp[0]));ns=ns if ns@ex>0 else -ns
   m.quad(pp,[ns]*4,[(uvpos[i]/.48,0.),(uvpos[j]/.48,0.),(uvpos[j]/.48,gauge/.48),(uvpos[i]/.48,gauge/.48)],ex,tag)
N=18;CENTRES=[.15+.1*i for i in range(N)];T=.0019;W=.037;D=.018;FRONT=-D-T/2
def build(near):
 parts={a:Mesh(a)for a in ['BladeA','BladeB','MountingCarriers']}
 for k,hand in [('BladeA',-1),('BladeB',1)]:
  pro=section(W,D,.0075,.0035,.0027,hand,near)
  band(parts[k],pro,T,lambda p:(.137+.0035*(abs(p[0])/W)**5,1.352-.0068*(abs(p[0])/W)**4),'Y',(0.,0.,0.),near,'Closed folded blade')
 # Surface of both inward-turned lips on each slat is exactly seated against the carrier web.
 for h in [.286,1.173]:
  prof=section(.026,.027,.009,.0037,0,1,near);band(parts['MountingCarriers'],prof,.0027,lambda p:(.036,1.964),'X',(0,h,FRONT-.0027/2),near,'Closed folded back carrier '+str(h))
 return parts
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True);res={}
 for tier in ['Near','Far']:
  li={}
  for name,mesh in build(tier=='Near').items():
   v,f,checks=mesh.fixed();li[name]=checks
   # A truthful interim host-readable mesh file, in ordinary game GLB implementation next; source arrays are editable recipe, not claimed as a finished prefab.
   p=a.out/(name+'-'+tier+'.obj')
   with p.open('w')as o:
    o.write('# Lydford Court prototype — real closed formed game geometry in Godot Y-up metres\no '+name+'\n')
    for vv in v[:,:3]:o.write('v %.8f %.8f %.8f\n'%tuple(vv))
    for vv in v[:,6:8]:o.write('vt %.9f %.9f\n'%tuple(vv))
    for vv in v[:,3:6]:o.write('vn %.8f %.8f %.8f\n'%tuple(vv))
    for face in f:o.write('f '+' '.join('%d/%d/%d'%((int(i)+1,)*3)for i in face)+'\n')
   li[name]['real_source_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
  res[tier]=li
 (a.out/'actual-initial-forming.json').write_text(json.dumps({'status':'WORK_IN_PROGRESS, original formed stock and two real carriers only, not a complete/integrated fence','id':'D-METAL_FENCE-002','pitch_m':2,'blade_centres_x':CENTRES,'blade_real_gauge_m':T,'fold_radius_m':.0035,'material_provenance':'Existing original game green-grey powder + zinc stock; not represented as photography.','geometry':res},indent=2)+'\n');print({q:{k:(v['triangles'],v['positive_volume_m3'])for k,v in p.items()}for q,p in res.items()})
