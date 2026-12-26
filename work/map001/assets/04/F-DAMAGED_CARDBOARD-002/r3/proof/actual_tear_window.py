"""Measure the torn window at 3D ray sites, from the player-visible liner toward the opposite liner."""
from pathlib import Path
from collections import Counter
import numpy as np,json,sys,hashlib
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'author'));from form import pos,nor,tip,seam_tear
def mesh(base):
 tri=[];role=[];pins={}
 for p in sorted((base/'production/meshes').glob('Near_*.obj')):
  v=[];f=[];r=p.stem[5:];pins[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
  for row in p.read_text().splitlines():
   if row.startswith('v '):v.append(list(map(float,row.split()[1:])))
   elif row.startswith('f '):f.append([int(x.split('/')[0])-1 for x in row.split()[1:]])
  tri.extend(np.array(v)[np.array(f)]);role.extend([r]*len(f))
 tri=np.array(tri);return tri,tri.min(axis=1),tri.max(axis=1),np.array(role),pins
def first(ray,d,data,remove_core=False):
 tri,low,hi,roles,pins=data;b=ray+d*.026;select=((low<=np.maximum(ray,b)).all(axis=1)&(hi>=np.minimum(ray,b)).all(axis=1))
 if remove_core:select&=(roles!='Core')
 t=tri[select];r=roles[select]
 if not len(t):return ('miss',-1.)
 e1=t[:,1]-t[:,0];e2=t[:,2]-t[:,0];h=np.cross(d,e2);a=(e1*h).sum(axis=1);j=abs(a)>1e-13
 if not j.any():return ('miss',-1.)
 e1,e2,h,a,tt,rr=e1[j],e2[j],h[j],a[j],t[j],r[j];ss=ray-tt[:,0];u=(ss*h).sum(axis=1)/a;q=np.cross(ss,e1);v=(q*d).sum(axis=1)/a;z=(q*e2).sum(axis=1)/a
 j=(u>=0)&(v>=0)&(u+v<=1)&(z>=0)&(z<=.026)
 if not j.any():return ('miss',-1.)
 j0=np.flatnonzero(j)[np.argmin(z[j])];return(str(rr[j0]),float(z[j0]))
r2=mesh(P.parent/'carton');r3=mesh(P);sets={}
for name,us in [('torn_window',np.linspace(.708,.807,21)),('untouched_controls',np.r_[np.linspace(.58,.657,7),np.linspace(.858,.91,7)])]:
 counts=[Counter() for _ in range(3)];adv=[];roles=[]
 for u in us:
  for dm in [.0009,.00215,.0032]:
   t=2-dm/tip(0,u);n=nor(0,u,t);start=pos(0,u,t)-n*.011
   trio=[first(start,n,r2),first(start,n,r3),first(start,n,r3,True)]
   for c,(who,ds) in zip(counts,trio):c[who]+=1
   if trio[0][0]=='Inner' and trio[1][0]=='Core':adv.append((trio[1][1]-trio[0][1])*1000)
   roles.append([round(u,5),dm]+[t[0] for t in trio])
 sets[name]={'ray_sites':len(roles),'R2_actual_first_material':dict(counts[0]),'R3_actual_first_material':dict(counts[1]),'R3_removed_medium_control':dict(counts[2]),'registered_extra_depth_to_exposed_core_mm_range':[min(adv),max(adv)] if adv else None,'site_roles':roles}
for k,d in sets.items():print(k,{i:v for i,v in d.items() if i!='site_roles'})
(P/'proof'/'matched-physical-tear-window.json').write_text(json.dumps({'source':'Exact R2 and R3 Near OBJ triangles, finite segment intersections; diagnostic removes Core intersections only. Not graphical Godot or art approval.','R2_pins':r2[-1],'R3_pins':r3[-1],'measurements':sets},indent=2)+'\n')
