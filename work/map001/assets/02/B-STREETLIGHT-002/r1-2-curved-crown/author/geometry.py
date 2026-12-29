"""Larkwell Court, original passive low pedestrian bollard art. Visible closed meshes only; no functional electrical devices."""
from pathlib import Path
import numpy as np,math,json
from collections import defaultdict
from scipy.interpolate import PchipInterpolator
from closed_mesh import Part,axial,contour
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-STREETLIGHT-002';O=R/'proof'
def axis(name,role,c,prof,n,closed=False):
 return axial(name,role,c,(0,1,0),prof,n,closed)
def fluted(name,role,c,prof,n,flutes):
 p=Part(name,role);cx,cy,cz=c;rs=[]
 for y,r,amp in prof:
  if r<=0:rs.append([p.vtx((cx,cy+y,cz))]);continue
  pts=[]
  for i in range(n):
   t=2*math.pi*i/n
   rr=r-amp*(.5+.5*math.cos(t*flutes))**2
   pts.append((cx+rr*math.cos(t),cy+y,cz+rr*math.sin(t)))
  rs.append(p.ring(pts))
 return p.seal(rs)
def upright(name,angle,near):
 # Each sculptural cast arch is a physically seated upright, not a painted grille.
 p=Part(name,'cast');u=np.array((math.cos(angle),0,math.sin(angle)));v=np.array((-math.sin(angle),0,math.cos(angle)));rings=[]
 prof=[(.732,.078,0.,0.,0),(.732,.078,.015,.010,.0035),(.738,.079,.016,.011,.004),(.757,.081,.013,.009,.0035),(.782,.082,.009,.0068,.0026),(.829,.085,.0085,.0065,.0025),(.853,.086,.0104,.0081,.0028),(.872,.089,.0135,.010,.0037),(.891,.087,.013,.010,.0036),(.894,.086,.011,.008,.003),(.894,.086,0.,0.,0)]
 for y,r,w,d,b in prof:
  co=u*r+np.array((0,y,0))
  rings.append(p.ring([co+v*x+u*z for x,z in contour(w,d,b,2 if near else 1,3 if near else 2)]) if w>0 else [p.vtx(co)])
 return p.seal(rings)
def make(tier):
 near=tier=='Near';n=72 if near else 24;parts=[]
 parts.append(axis('Grade_Flat_Flange_Plinth','zinc',(0,0,0),[(0,0),(0,.106),(.003,.111),(.006,.114),(.018,.114),(.023,.110),(.024,.103),(.024,0)],n))
 for i in range(4):
  t=math.pi/4+i*math.pi/2;r=.095;c=(r*math.cos(t),0,r*math.sin(t))
  # Ordinary decorative low-profile hexagonal head, attached to visible flange.
  parts.append(axis('Flange_Visible_Anchor_Head_'+str(i),'zinc',c,[(.022,0),(.022,.011),(.025,.011),(.026,.0088),(.033,.0088),(.036,.0075),(.036,0)],12 if near else 6))
 parts.append(fluted('Drafted_Six_Flute_Cast_Foot','cast',(0,0,0),[(.019,0,0),(.019,.076,0),(.023,.083,0),(.032,.086,.0007),(.041,.086,.0032),(.052,.085,.004),(.091,.076,.0028),(.112,.068,.0014),(.142,.063,0),(.151,.060,0),(.151,0,0)],n,6))
 parts.append(axis('Separate_Upper_Foot_Seat_Ring','zinc',(0,0,0),[(.138,.055),(.138,.063),(.140,.0645),(.148,.0645),(.151,.062),(.151,.055)],n,True))
 parts.append(axis('Tapered_Column_With_Actual_Rolled_Breaks','cast',(0,0,0),[(.144,0),(.144,.055),(.149,.059),(.161,.060),(.181,.061),(.184,.061),(.187,.059),(.192,.059),(.195,.061),(.203,.060),(.369,.0575),(.611,.0555),(.639,.057),(.645,.057),(.648,.055),(.653,.055),(.656,.0575),(.675,.059),(.684,.061),(.686,0)],n))
 # Independent shoulder casting forms a real supported rebate below the optical body.
 parts.append(axis('Head_Lower_Cast_Cup_Seat','cast',(0,0,0),[(.671,0),(.671,.058),(.676,.064),(.687,.067),(.699,.074),(.711,.081),(.722,.088),(.734,.089),(.744,.087),(.751,.083),(.751,.069),(.748,.067),(.739,.065),(.739,0)],n))
 parts.append(axis('Seated_Optic_Dark_Elastomer_Collar','seal',(0,0,0),[(.737,.048),(.737,.066),(.742,.068),(.746,.068),(.749,.064),(.750,.050)],n,True))
 # Sculptural opal body, physically closed (nontransparent renderer-friendly authored fixture appearance).
 parts.append(fluted('Recessed_Opal_Optic_With_Formed_Longitudinal_Flutes','opal',(0,0,0),[(.743,0,0),(.743,.054,0),(.747,.060,0),(.756,.062,.0003),(.771,.0628,.0008),(.806,.0628,.001),(.844,.0625,.0007),(.859,.059,0),(.863,.049,0),(.863,0,0)],n,18))
 for i in range(3):parts.append(upright('Open_Cast_Hood_Upright_'+str(i),i*math.pi*2/3,near))
 # Full annular lip and dished underside. Center of the ceiling is recessed upward, not a fake flat plane.
 underside=[(.892,0),(.892,.035),(.890,.059),(.882,.081),(.872,.102),(.861,.120),(.855,.127),(.853,.131),(.859,.134)]
 outer=[(.868,.133),(.884,.123),(.909,.107),(.930,.089),(.948,.061),(.957,.035),(.963,.017),(.964,0)]
 if near:
  # Add real surface rings for the physically curved visible crown. Interpolate monotone y(radius)
  # through every original crown control, preserving every original contact-region and end point.
  curve=PchipInterpolator([r for y,r in outer][::-1],[y for y,r in outer][::-1])
  smooth=[]
  for i,(_,r) in enumerate(outer[:-1]):
   next_r=outer[i+1][1]
   for x in np.linspace(r,next_r,4,endpoint=False):smooth.append((float(curve(x)),float(x)))
  smooth.append(outer[-1]);outer=smooth
 parts.append(axis('Shaped_Hollow_Underside_Canopy','cast',(0,0,0),underside+outer,n))
 # Thin return band wraps the actual canopy perimeter; no arbitrary shine on all edges.
 parts.append(axis('Canopy_Returned_Edge_Rim','zinc',(0,0,0),[(.854,.126),(.851,.129),(.852,.132),(.857,.1343),(.864,.134),(.866,.1318),(.860,.128),(.857,.126)],n,True))
 # Small top cast inspection disc seated into roof crown; purely visual.
 parts.append(axis('Crown_Decorative_Raised_Cap','cast',(0,0,0),[(.957,0),(.957,.013),(.959,.016),(.965,.016),(.967,.014),(.968,.010),(.968,0)],24 if near else 12))
 return parts
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for p in make(tier):groups[p.role].append(p)
  for role,parts in groups.items():
   vi=ti=ni=0;lines=['# Original Larkwell decorative pedestrian prop, metric Y-up; no functioning lights or systems.']
   for p in parts:
    v,f,fn,vn,meta=p.compute();stats[tier].append(meta);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q)for q in v];lines+=['vn %.7f %.7f %.7f'%tuple(q)for q in vn]
    ni0=ni;ni+=len(v)
    for ff,nn in zip(f,fn):
     # Opal vertical cylindrical projection at consistent scale (unwrap per triangle across wrap seam).
     if role=='opal':
      theta=np.arctan2(v[ff,2],v[ff,0])/math.tau
      if np.ptp(theta)>.5:theta=np.where(theta<0,theta+1,theta)
      uv=np.stack((theta,v[ff,1]/.34),axis=1)
     else:
      axisno=int(np.argmax(np.abs(nn)));uv=v[ff][:,[(2,1),(0,2),(0,1)][axisno]]/.32
     lines+=['vt %.6f %.6f'%tuple(q)for q in uv]
     planar=(abs(nn[1])>.999999 and role!='opal')
     if planar:lines.append('vn %.7f %.7f %.7f'%tuple(nn));ni+=1
     lines+=['f '+' '.join('%d/%d/%d'%(vi+int(j)+1,ti+k+1,ni if planar else ni0+int(j)+1)for k,j in enumerate(ff))];ti+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Larkwell_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print([(t,len(x),sum(p['triangles']for p in x))for t,x in stats.items()])
if __name__=='__main__':write()
