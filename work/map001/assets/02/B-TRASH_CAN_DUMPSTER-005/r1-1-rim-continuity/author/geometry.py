"""Original passive Branwick Square cast rainhood receptacle, SI, +Y up/front +Z.
Geometry is explicitly manufactured-profile art, not engineering for real equipment."""
import math,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from closed_mesh import Part,contour,axial
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-005';O=R/'proof'
def loft(name,role,c,levels,n,loop=False,ns=2,axis='y'):
    p=Part(name,role);x0,y0,z0=c;rr=[]
    for a,w,d,r in levels:
      coords=contour(w,d,r,ns,n) if w else [(0.,0.)]
      if axis=='y':q=[(x0+x,y0+a,z0+z)for x,z in coords]
      elif axis=='z':q=[(x0+x,y0+z,z0+a)for x,z in coords]
      else:q=[(x0+a,y0+z,z0+x)for x,z in coords]
      rr.append(p.ring(q))
    return p.seal(rr,loop)
def block(name,role,c,y0,y1,w,d,r,n,edge=.002,axis='y'):
    return loft(name,role,c,[(y0,0,0,0),(y0,w-edge,d-edge,r-edge),(y0+edge,w,d,r),(y1-edge,w,d,r),(y1,w-edge,d-edge,r-edge),(y1,0,0,0)],n,axis=axis)
def body(name,role,bottom,top,w0,d0,w1,d1,n,thick):
    # Closed signed sheet with actual bottom and turned lip, taper and true inner wall.
    return loft(name,role,(0,0,0),[
       (bottom,0,0,0),(bottom,w0-.003,d0-.003,.028),(bottom+.003,w0,d0,.031),
       (bottom+.025,w0+.001,d0+.001,.032),
       (top-.026,w1-.002,d1-.001,.037),(top-.005,w1,d1,.038),
       (top,w1-.002,d1-.002,.036),(top,w1-thick,d1-thick,.032),
       (top-.006,w1-thick,d1-thick,.032),(bottom+.021,w0-thick,d0-thick,.026),
       (bottom+.014,w0-thick-.003,d0-thick-.003,.024),(bottom+.014,0,0,0)],n)
def make(tier):
 near=tier=='Near';n=7 if near else 3;heads=24 if near else 10;out=[]
 # Grade-seated separate cast plinth, with raised smooth return and a definite 6 mm shadow line.
 out.append(block('Cast_Grade_Plinth','cast',(0,0,0),0,.045,.207,.194,.032,n,.004))
 out.append(block('Hidden_Raised_Seat','cast',(0,0,0),.040,.079,.183,.168,.024,n,.003))
 out.append(body('Tapered_Pressed_Outer_Shell','shell',.074,.664,.192,.176,.218,.203,n,.0045))
 # Deep polymer bucket is an actual hollow volume, tapering separately and seated on inner floor.
 out.append(body('Deep_Independent_Empty_Liner','liner',.086,.674,.186,.170,.213,.198,n,.006))
 # Single continuous cast lip returns outward from the visible opening; throat stays physically hollow.
 out.append(loft('Cast_Returned_Upper_Opening_Rim','zinc',(0,0,0),[
   (.647,.212,.197,.033),(.653,.220,.205,.039),(.666,.225,.210,.041),
   (.676,.224,.209,.040),(.681,.221,.206,.037),(.681,.201,.186,.032),
   (.677,.197,.182,.030),(.664,.197,.182,.030),(.657,.202,.187,.033),
   (.657,.211,.196,.033),(.649,.211,.196,.033)],n,True))
 # Two full-depth cast side cheeks, tapering smoothly toward the hood seat; front/back openings remain empty.
 for i,x in enumerate((-.191,.191)):
   out.append(loft('Cast_Canopy_Cheek_'+str(i),'cast',(x,0,0),[
    (.672,0,0,0),(.672,.028,.174,.009),(.676,.032,.179,.012),
    (.690,.031,.179,.012),(.708,.026,.168,.011),(.783,.024,.156,.010),
    (.805,.025,.157,.012),(.829,.025,.145,.012),(.842,.023,.138,.010),(.842,0,0,0)],n))
 # Shallow smoothly returned hollow cast lid. Top and inner crown are real separate surfaces of the same closed part.
 outer=[(.813,.235,.223,.035),(.817,.241,.229,.040),(.822,.242,.230,.041),
        (.830,.242,.230,.041),(.836,.240,.228,.040),(.843,.235,.223,.039),
        (.855,.222,.210,.040),(.871,.196,.187,.039),(.887,.150,.148,.035),
        (.899,.099,.099,.028),(.904,.048,.048,.020),(.905,.011,.011,.008),(.905,0,0,0)]
 if not near:outer=[outer[k] for k in (0,1,3,5,7,9,10,12)]
 inner=[(.813,.229,.217,.031),(.818,.225,.213,.032),(.826,.220,.208,.034),
        (.846,.190,.182,.034),(.868,.140,.138,.032),(.882,.087,.087,.024),
        (.888,.036,.035,.015),(.889,0,0,0)]
 # Start at interior center, then return around lower skirt and follow outer rise to top center.
 out.append(loft('Shallow_Domed_Cast_Rain_Cover','cast',(0,0,0),list(reversed(inner))+outer,n))
 # Front/rear service plates are geometrically distinct welded/returned flanges, not flush decals.
 for i,zsign in enumerate((1,-1)):
   z=zsign*.201
   out.append(block('Small_Enamel_Lettering_Backing_'+str(i),'cast',(0,.56,z),-.005,.005,.084,.029,.006,n,.0015,axis='z'))
   out.append(block('Original_Civic_Label_'+str(i),'label',(0,.56,zsign*.207),-.0025,.0025,.074,.022,.004,n,.001,axis='z'))
   for j,x in enumerate((-.079,.079)):
    out.append(axial('Civic_Badge_Rounded_Head_'+str(i)+str(j),'zinc',(x,.56,zsign*.204),(0,0,zsign),[(0,0),(0,.0037),(.002,.0037),(.003,.003),(.003,0)],heads))
 # Real discreet side access plates, shoulder and low flanged metal heads. Static display only, no mechanism.
 for i,xs in enumerate((-1,1)):
   x=xs*.210
   out.append(block('Side_Stamped_Service_Plate_'+str(i),'zinc',(x,.49,-.016),-.006,.005,.025,.043,.006,n,.0015,axis='x'))
   for j,y in enumerate((.462,.518)):
    out.append(axial('Service_Plate_Rounded_Head_'+str(i)+str(j),'zinc',(xs*.213,y,-.016),(xs,0,0),[(0,0),(0,.0043),(.002,.0043),(.003,.0034),(.003,0)],heads))
 return out
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for p in make(tier):groups[p.role].append(p)
  for role,parts in groups.items():
   vi=ti=ni=0;lines=['# Original Branwick Square asset; SI metric Y-up front +Z; actual closed signed surface roles']
   for p in parts:
    v,f,fn,vn,meta=p.compute();stats[tier].append(meta);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q)for q in v]
    # Stable ring parameterization by real perimeter and cross-sectional arc length.
    ring_uv=None
    if p.name=='Cast_Returned_Upper_Opening_Rim':
      # make() uses n=7/3 with ns=2 for every rim ring.
      cols=36 if tier=='Near' else 20
      verts=v.reshape(-1,cols,3)
      perim=verts[2]
      dl=np.linalg.norm(np.roll(perim,-1,axis=0)-perim,axis=1)
      u=np.r_[0.,np.cumsum(dl)]
      cross=np.linalg.norm(np.roll(verts,-1,axis=0)-verts,axis=2).mean(axis=1)
      vs=np.r_[0.,np.cumsum(cross)]
      ring_uv=(cols,len(verts),u,vs)
    for ff,nn in zip(f,fn):
     # Broad manufactured panels need planar face-normal treatment, not diagonal triangle-fan gradients.
     axis=int(np.argmax(np.abs(nn)))
     vv=v[ff];nrm=vn[ff].copy()
     if ring_uv is None and abs(nn[axis])>.995 and (axis==1 or (p.name!='Shallow_Domed_Cast_Rain_Cover' and not p.name.startswith('Civic_Badge_Rounded_Head'))):
       nrm[:]=nn
     lines+=['vn %.7f %.7f %.7f'%tuple(q)for q in nrm]
     if ring_uv is not None:
      cols,nrings,u,vs=ring_uv
      i=ff%cols;j=ff//cols
      i=np.where((i==0)&(i.max()==cols-1),cols,i)
      j=np.where((j==0)&(j.max()==nrings-1),nrings,j)
      uv=np.stack((u[i]/u[-1]*round(u[-1]/.42),vs[j]/.42),axis=1)
     elif role=='label':
      uv=np.stack(((vv[:,0]*(1 if p.name.endswith("_0") else -1)+.074)/.148,(vv[:,1]-.56+.022)/.044),axis=1)
     elif role=='shell' and axis!=1:
      # Unique physical-width atlas front/back and the two side panels. Same finish field at contour seams.
      side=(0 if nn[2]>0 else 1) if axis==2 else (2 if nn[0]>0 else 3)
      # Meter coordinates mapped into 4 equal square-width blocks. Reverse opposite sides to keep printed drips vertical.
      horizontal=(vv[:,0] if axis==2 and nn[2]>0 else -vv[:,0] if axis==2 else -vv[:,2] if nn[0]>0 else vv[:,2])
      uv=np.stack(((horizontal+.25+side*.5)/2.,(vv[:,1]-.060)/.625),axis=1)
     else:
      axes=[(2,1),(0,2),(0,1)][axis];uv=vv[:,axes]/(.34 if role=='cast'else .42)
     lines+=['vt %.6f %.6f'%tuple(q)for q in uv]
     lines+=['f '+' '.join('%d/%d/%d'%(vi+int(j)+1,ti+k+1,ni+k+1)for k,j in enumerate(ff))];ti+=3;ni+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Branwick_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n')
 print('BRANWICK_GEOMETRY',[(k,len(v),sum(q['triangles'] for q in v))for k,v in stats.items()])
if __name__=='__main__':write()
