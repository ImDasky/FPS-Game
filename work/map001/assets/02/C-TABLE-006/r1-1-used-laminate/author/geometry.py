"""Linton Breakroom: original passive indoor utility table, distinct continuous two-loop sled geometry, real top/edge layers. Not structural engineering."""
from pathlib import Path
import math,json,numpy as np
from collections import defaultdict
from closed_mesh import Part,contour,translate_box_levels,axial
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/C-TABLE-006';O=R/'proof'
def solid(name,role,c,y0,y1,w,d,r,n,edge=.0016):
 return translate_box_levels(name,role,c,[(y0,0,0,0),(y0,w-edge,d-edge,max(.0006,r-edge)),(y0+edge,w,d,r),(y1-edge,w,d,r),(y1,w-edge,d-edge,max(.0006,r-edge)),(y1,0,0,0)],2 if n>2 else 1,n)
def ring(name,role,c,levels,n):
 p=Part(name,role);x0,y0,z0=c;rr=[]
 for y,w,d,r in levels:rr.append(p.ring([(x0+x,y0+y,z0+z)for x,z in contour(w,d,r,3 if n>2 else 1,n)]))
 return p.seal(rr,True)
def sled(name,x,near):
 # Continuous externally closed visible tubular bend; centerline is actual rounded-recangular loop in YZ plane.
 p=Part(name,'frame');profile=np.asarray(contour(.259,.334,.058,4 if near else 2,10 if near else 4))
 pts=np.asarray([(x,.363+y,z)for z,y in profile]);rs=[]
 for i,c in enumerate(pts):
  d=pts[(i+1)%len(pts)]-pts[(i-1)%len(pts)];d/=np.linalg.norm(d)
  u=np.array((1.,0.,0.));v=np.cross(d,u);v/=np.linalg.norm(v)
  rs.append(p.ring([c+.0142*math.cos(t)*u+.0162*math.sin(t)*v for t in np.linspace(0,2*math.pi,16 if near else 8,endpoint=False)]))
 return p.seal(rs,True)
def make(tier):
 near=tier=='Near';n=6 if near else 3;parts=[]
 # Actual distinct board/laminate thickness. Edge ring overlaps both while the top remains a fraction below the rounded lip.
 parts.append(solid('Actual_Pressed_Board_Substrate','board',(0,0,0),.713,.740,.467,.307,.036,n,.002))
 parts.append(solid('Separate_Thin_Warm_Laminate_Face','laminate',(0,0,0),.7389,.7416,.474,.314,.040,n,.00045))
 parts.append(ring('Continuous_Rolled_Charcoal_Edge_Band','edge',(0,0,0),[(.710,.467,.307,.035),(.710,.475,.315,.040),(.713,.480,.320,.043),(.716,.481,.321,.044),(.736,.481,.321,.044),(.741,.478,.318,.041),(.7425,.474,.314,.040),(.7425,.470,.310,.036),(.739,.469,.309,.035),(.714,.466,.306,.034)],n))
 for i,x in enumerate((-.34,.34)):
  k=('West','East')[i];parts.append(sled(k+'_Continuous_Curved_Loop_Sled',x,near))
  for j,z in enumerate((-.155,.155)):
   parts.append(solid(k+'_Molded_Runner_Shoe_'+str(j),'edge',(x,0,z),0.,.024,.028,.042,.010,n,.002))
 for j,z in enumerate((-.17,.17)):
  parts.append(solid('Upper_Continuous_Transverse_Support_'+str(j),'frame',(0,0,z),.685,.718,.359,.024,.008,n,.002))
  for i,x in enumerate((-.34,.34)):
   k=('West','East')[i]
   parts.append(solid(k+'_Upper_Load_Seat_Plate_'+str(j),'zinc',(x,0,z),.707,.719,.047,.036,.008,n,.0014))
   # visible decorative captive heads in the actual underside seat plate, no real engineering claim
   parts.append(axial(k+'_Underside_Captive_Head_'+str(j),'zinc',(x+.028, .711,z),(0,-1,0),[(0,0),(0,.006),(.003,.008),(.007,.008),(.009,.0065),(.009,0)],12 if near else 6))
 return parts
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  gs=defaultdict(list);stats[tier]=[]
  for p in make(tier):gs[p.role].append(p)
  for role,parts in gs.items():
   vi=ti=ni=0;lines=['# Linton original breakroom table | metres Y-up | real layer and loop-sled volumes.']
   for p in parts:
    v,f,fn,vn,m=p.compute();stats[tier].append(m);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q)for q in v];lines+=['vn %.7f %.7f %.7f'%tuple(q)for q in vn];n0=ni;ni+=len(v)
    for ff,nn in zip(f,fn):
     a=int(np.argmax(np.abs(nn)))
     if role=='laminate':
      # Unique metric face projection for restrained localized authentic use marks; geometry unchanged.
      uv=np.stack(((v[ff,0]+.474)/.948,(v[ff,2]+.314)/.628),axis=1)
     else:uv=v[ff][:,[(2,1),(0,2),(0,1)][a]]/(.48 if role=='board'else .30)
     lines+=['vt %.6f %.6f'%tuple(q)for q in uv]
     flat=(abs(nn[1])>.999999 and '_Loop_Sled' not in p.name)
     if flat:lines.append('vn %.7f %.7f %.7f'%tuple(nn));ni+=1
     lines+=['f '+' '.join('%d/%d/%d'%(vi+int(j)+1,ti+k+1,ni if flat else n0+int(j)+1)for k,j in enumerate(ff))];ti+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Linton_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print([(t,len(p),sum(q['triangles']for q in p))for t,p in stats.items()])
if __name__=='__main__':write()
