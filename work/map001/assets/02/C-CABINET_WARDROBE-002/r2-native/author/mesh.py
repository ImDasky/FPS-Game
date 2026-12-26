"""Original Velin civic flat-file cabinet; metric editable fabrication profiles for inert game art.
Native X across, Y up, Z front. Millimetres in the design dimension routines. No engineering rating."""
from pathlib import Path
from collections import defaultdict
import math,json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'production/Map001/Props/C-CABINET_WARDROBE-002'
# 4x4 atlas cells (row measured from top). Each cell has an 8-pixel interior gutter.
# Five discrete drawer fields share a material/finish but not identical UV crops.
role_tile={'case':0,'edge':1,'pull':2,'shadow':3,'note0':8,'note1':9,'note2':10,'note3':11,'note4':12,'foot':13,'labelrim':14,'ply':15}
for i in range(5):role_tile['draw'+str(i)]=4+i if i<4 else 15 # fifth face uses native colour-match auxiliary cell
role_tile['ply']=0
class Module:
 def __init__(self,name,role):
  self.name=name;self.role=role;self.v=[];self.f=[]
 def vertex(self,p):
  self.v.append(np.array(p,dtype=float)/1000);return len(self.v)-1
 def tri(self,a,b,c):
  if len({a,b,c})==3 and np.linalg.norm(np.cross(self.v[b]-self.v[a],self.v[c]-self.v[a]))>1e-13:self.f.append([a,b,c])
 def quad(self,a,b,c,d):self.tri(a,b,c);self.tri(a,c,d)
 def loops(self,rings):
  N=len(rings[0]);ids=[[self.vertex(p) for p in row]for row in rings]
  for a,b in zip(ids,ids[1:]):
   for i in range(N):self.quad(a[i],a[(i+1)%N],b[(i+1)%N],b[i])
  for j in [0,-1]:
   ce=self.vertex(np.mean(rings[j],axis=0))
   for i in range(N):
    if j==0:self.tri(ce,ids[j][(i+1)%N],ids[j][i])
    else:self.tri(ce,ids[j][i],ids[j][(i+1)%N])
 def orient(self):
  vol=sum(np.dot(self.v[a],np.cross(self.v[b],self.v[c])) for a,b,c in self.f)/6.
  if vol<0:
   self.f=[f[::-1] for f in self.f]
  if abs(vol)<1e-12:raise ValueError(self.name+' collapsed')
  return abs(vol)
def ring(w,h,r,steps):
 r=min(w/2-.001,h/2-.001,max(r,.04));out=[]
 for x,y,start in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
  for k in range(steps+1):
   ang=math.radians(start+90*k/steps);out.append((x+r*math.cos(ang),y+r*math.sin(ang)))
 return out
def layer(name,role,plane,center,rings,steps):
 # XY points can be truly pressed/recessed, not stick-on inset graphics.
 m=Module(name,role)
 T=((lambda u,v,t: (u,v,t))if plane=='XY'else (lambda u,v,t:(u,t,-v))if plane=='XZ'else(lambda u,v,t:(t,v,-u)))
 coords=[]
 for w,h,r,d in rings:coords.append([np.array(T(u,v,d))+center for u,v in ring(w,h,r,steps)])
 m.loops(coords);return m
def plate(n,role,plane,center,w,h,depth,radius,rolled,K):
 b=min(rolled,depth*.42)
 return layer(n,role,plane,center,[(w-2*b,h-2*b,max(.05,radius-b),-depth/2),(w,h,radius,-depth/2+b),(w,h,radius,depth/2-b),(w-2*b,h-2*b,max(.05,radius-b),depth/2)],K)
def smooth_path(points,cut,K):
 p=[np.array(x,dtype=float)for x in points];out=[p[0]]
 for a,b,c in zip(p,p[1:],p[2:]):
  va=a-b;vc=c-b;d=min(cut,np.linalg.norm(va)*.41,np.linalg.norm(vc)*.41)
  start=b+va*d/np.linalg.norm(va);end=b+vc*d/np.linalg.norm(vc)
  for j in range(K+1):
   t=j/K;out.append((1-t)**2*start+2*(1-t)*t*b+t*t*end)
 out.append(p[-1]);return out
def drawer_fold(n,role,xlo,xhi,points,thick,radius,K):
 # Rolled lip is a true 2-sided pressed sheet: 1.3–2.1 mm wall and open mouth.
 A=Module(n,role);p=smooth_path(points,radius,K);s=[]
 for i,q in enumerate(p):
  v=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]);v/=np.linalg.norm(v);s.append(np.array((-v[1],v[0]))*thick/2)
 ids=np.array([[[A.vertex([x,*(q+ss*off)]) for ss in [-1,1]] for q,off in zip(p,s)]for x in[xlo,xhi]])
 N=len(p)
 for x in range(2):
  for i in range(N-1):
   face=[ids[x,i,0],ids[x,i+1,0],ids[x,i+1,1],ids[x,i,1]];A.quad(*(face[::-1]if x==0 else face))
 for i in range(N-1):
  for t in range(2):
   face=[ids[0,i,t],ids[1,i,t],ids[1,i+1,t],ids[0,i+1,t]];A.quad(*(face[::-1]if t==0 else face))
 for j in [0,N-1]:
  face=[ids[0,j,0],ids[0,j,1],ids[1,j,1],ids[1,j,0]];A.quad(*(face[::-1] if j==0 else face))
 return A
def build(far=False):
 K=1 if far else 4;F=1 if far else 3;L=[]
 # Frontage 1030 x 724. 2 mm physical shell. Closed rear and box return; not a solid cabinet volume.
 for s in [-1,1]:
  L.append(plate('case_'+('left'if s<0 else'right')+'_folded_skin','case','ZY',(s*514,397,0),684,632,2.4,6,1,K))
  L.append(plate('case_'+('left'if s<0 else'right')+'_front_return','edge','XY',(s*502,397,340),25.2,632,3.2,3,1,K))
  # Setback rear corner fold visible from alternate angle.
  L.append(plate('rear_return_'+str(s),'case','XY',(s*503,396,-339),22,630,2.1,3,.7,K))
 L+= [plate('back_closure','case','XY',(0,397,-340.4),1008,629,2,5,.65,K),
      plate('floor_return','shadow','XZ',(0,82.5,0),1024,678,3.3,6,1.2,K),
      plate('cap_folded_top','case','XZ',(0,717,0),1036,693,10.0,8,3.5,K)]
 # Distinct hollow seam under top, actual rolled apron sweeps front from -514..514
 L.append(drawer_fold('cap_nose_and_lower_underturn','case',-513.7,513.7,[(716,329),(716,342),(713,346),(701.8,346),(700.2,344),(700.2,339)],1.65,2.3,F))
 # Body stands over 53 mm recessed return plinth so gentle floor shadow has real geometry.
 L+= [plate('plinth_front','shadow','XY',(0,39,293),935,76,2.4,2,.65,K),
      plate('plinth_rear','shadow','XY',(0,39,-296),935,76,2.4,2,.65,K)]
 for sx in [-1,1]:
  L.append(plate('plinth_end_'+str(sx),'shadow','ZY',(sx*467.8,39,-1),590,76,2.3,2,.65,K))
  for sz in [-1,1]:L.append(plate('foot_'+str(sx)+'_'+str(sz),'foot','XZ',(sx*437,1.9,sz*268),52,43,3.8,4,.8,K))
 for i in range(5):
  c=145+i*122.45;f='draw'+str(i);ybase=c-55.6
  L.append(layer('pressed_drawer_face_'+str(i),f,'XY',(0,c,0),[
   (979,108,5.0,325.5),(984.6,112.7,7.0,329.1),(984.6,112.7,7.0,335.2),
   (982.6,110.7,6.3,336.5),(975,103.7,5.2,336.6),(970.4,99.6,4.8,335.1),(967,96.4,4.1,334.55)],K))
  # long shallow swept grip has a top lip, undercut turn, hidden rear land;
  # open from below rather than welded atop a flat painted plane.
  L.append(drawer_fold('formed_lipped_pull_'+str(i),'pull',-154,154,[(c+4.8,334.9),(c+24,334.9),(c+25.5,337.2),(c+25.5,350.8),(c+24,353.5),(c+17.3,353.5),(c+15.7,352),(c+15.7,348.6)],1.65,1.55,F))
  # Thin paper physically seated against a metal return, held behind three edge folds.
  # R2 independent letter-card receiving pan: five real folded sockets, not empty air.
  # Its back meets the pressed fascia and front closes the former ~1.59mm paper gap.
  L.append(plate('folded_register_pan_'+str(i),'labelrim','XY',(342,c+.25,335.175),78,29.4,2.00,2.2,.30,K))
  L.append(plate('label_card_'+str(i),'note'+str(i),'XY',(342,c+.2,336.5),73,25,.72,1,.21,K))
  for sx in [-1,1]:L.append(plate('label_side_'+str(i)+'_'+str(sx),'labelrim','XY',(342+sx*37.1,c+.6,337.08),2.9,27.2,2.0,.75,.4,K))
  L.append(drawer_fold('label_bottom_crimp_'+str(i),'labelrim',304.2,379.8,[(c-10.2,335.15),(c-14.1,335.15),(c-14.1,338.1),(c-11.0,338.1)],.82,.58,F))
  if not far:
   # Two geometric anchor studs and the rolled hollow opening in each stepped grip.
   for sx in [-1,1]:
    L.append(plate('pull_anchor_'+str(i)+'_'+str(sx),'pull','XY',(sx*144,c+11.0,336.05),5.7,5.7,.85,2.78,.28,3))
  # Drawer edge behind the flange, only enough to close the actual static cabinet.
  L.append(plate('drawer_rail_'+str(i),'shadow','XY',(0,c-59.25,326),978,6.8,2.1,1,.7,K))
 return L
def write(lod,mods):
 verts=[]; inds=[];vt=[]; vn=[];lines=['# Velin municipal flat-file, original fixed dressing. Right-handed, native metres.'];total=0;cs={}
 for m in mods:
  volume=m.orient()
  A=np.array(m.v);fs=np.array(m.f);cross=np.cross(A[fs[:,1]]-A[fs[:,0]],A[fs[:,2]]-A[fs[:,0]])
  normal=cross/np.linalg.norm(cross,axis=1)[:,None];adj=defaultdict(list);edges=defaultdict(list)
  for i,ids in enumerate(fs):
   for x in ids:adj[x].append(i)
   for a,b in zip(ids,list(ids[1:])+[ids[0]]):edges[tuple(sorted([int(a),int(b)]))].append(int(a)<int(b))
  bad=sum(len(p)!=2 or p[0]==p[1] for p in edges.values())
  if bad:raise ValueError((m.name,bad))
  base=len(verts);verts.extend(A);start=len(inds)
  # UV patches at true object-planar/projected surfaces; unwrapped dominant axis on sides, not screen textures.
  tile=role_tile[m.role];xcell=tile%4;ycell=tile//4;lo=A.min(axis=0);hi=A.max(axis=0)
  span=np.maximum(hi-lo,[.0001,.0001,.0001])
  for fi,face in enumerate(fs):
   ids=[];dom=int(np.argmax(np.abs(normal[fi])));axis=((2,1) if dom==0 else (0,2) if dom==1 else (0,1))
   for iv in face:
    uv=(A[iv]-lo)/span;u,w=uv[axis[0]],uv[axis[1]]
    if dom==2 and normal[fi,2]<0:u=1-u
    pair=(round((xcell+.036+.928*u)/4,6),round(1-(ycell+.964-.928*w)/4,6));vt.append(pair)
    Ns=normal[adj[iv]];ns=Ns[(Ns@normal[fi])>.83].sum(axis=0);ns/=np.linalg.norm(ns);vn.append(tuple(round(float(v),6) for v in ns))
    ids.append((base+int(iv),len(vt)-1,len(vn)-1))
   inds.append(ids)
  cs[m.name]={'triangles':len(m.f),'start':start,'end':len(inds),'signed_enclosed_cubic_m':volume,'closed_edge_pairs':len(edges),'role':m.role}
 unique_uv={p:i+1 for i,p in enumerate(dict.fromkeys(vt))};unique_n={p:i+1 for i,p in enumerate(dict.fromkeys(vn))}
 lines+=['v %.7f %.7f %.7f'%tuple(x)for x in verts]+['vt %.6f %.6f'%x for x in unique_uv]+['vn %.6f %.6f %.6f'%x for x in unique_n]
 for n,part in cs.items():
  # single continuous OBJ object/surface in engine; editable part ranges in registry (no 'g' splitting)
  lines.append('# component '+n)
  for f in inds[part['start']:part['end']]:lines.append('f '+' '.join(f'{i+1}/{unique_uv[vt[t]]}/{unique_n[vn[j]]}'for i,t,j in f))
 out=P/'meshes'/f'SM_VelinFlatFile_{lod}.obj';out.write_text('\n'.join(lines)+'\n')
 return {'lod':lod,'parts':len(cs),'triangles':len(inds),'physical_vertices':len(verts),'bbox_min_m':np.min(verts,axis=0).tolist(),'bbox_max_m':np.max(verts,axis=0).tolist(),'components':cs,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'bytes':out.stat().st_size}
if __name__=='__main__':
 P.joinpath('meshes').mkdir(parents=True,exist_ok=True)
 summary=[write('Near',build()),write('Far',build(True))];(ROOT/'proof/source-mesh.json').write_text(json.dumps(summary,indent=2)+'\n')
 print([(s['lod'],s['parts'],s['triangles'],s['bytes'],s['bbox_min_m'],s['bbox_max_m'])for s in summary])
