"""A dry three-aspect game prop for an original urban environment. Sculptural shell, visible optics and support; no control logic, no electrical internals and no field design."""
import numpy as np,math,json
from pathlib import Path
from collections import defaultdict
from closed_mesh import Part,axial,elltube,contour,translate_box_levels
R=Path(__file__).resolve().parents[1];A=R/'production/Map001/Props/B-TRAFFIC_LIGHT-001';O=R/'proof'
def zbody(name,role,c,profiles,n):
 """A true square-to-round open channel: the face is a rounded frame around an actual aperture, not an image glued on a solid box."""
 p=Part(name,role);x0,y0,z0=c;ring=[];na=4 if n==4 else 2
 # Common cyclic ordering for rectangles and holes; project rectangle boundary toward its inscribed ring, retaining real signed shape.
 for z,w,h,rr,kind in profiles:
  q=contour(w,h,rr,n,na);pts=[]
  for x,y in q:
   if kind=='circle':
    l=math.hypot(x,y);x,y=x/l*w,y/l*w
   elif kind=='solid':pass
   pts.append((x+x0,y+y0,z+z0))
  ring.append(p.ring(pts))
 return p.seal(ring,True)
def rounded_panel(name,role,c,profile,n=4,na=4):
 p=Part(name,role);x0,y0,z0=c;rr=[]
 for zz,w,h,r in profile:
  rr.append(p.ring([(x+x0,y+y0,zz+z0) for x,y in contour(w,h,r,n,na)]) if w>0 else [p.vtx((x0,y0,z0+zz))])
 return p.seal(rr)
def hood(name,center,near):
 p=Part(name,'case');cx,cy,cz=center;ring=[];n=48 if near else 22
 # One continuous hollow visor wall. Lower sector is *open*; the front lip projects furthest at the crown, shortening steeply at each side.
 rows=[(.1030,0),(.1053,0),(.1080,.012),(.1080,.83),(.1080,.96),(.1072,1.),(.1049,1.),(.1031,.983),(.1029,.89),(.1029,.015)]
 for radius,s in rows:
  pts=[]
  for j in range(n+1):
   th=-math.radians(106)+math.radians(212)*j/n;co=math.cos(th);le=.040+.105*max(0,co+.20)**.72
   eased=.92+.08*max(0,co);x=(radius+(s*.0024))*math.sin(th);y=(radius+s*.003)*co
   pts.append((cx+x,cy+y,cz+le*s*eased))
  ring.append(p.ring(pts))
 for i,a in enumerate(ring):
  b=ring[(i+1)%len(ring)]
  for j in range(n):p.tri(a[j],a[j+1],b[j+1]);p.tri(a[j],b[j+1],b[j])
 # The planar end face is a narrow closed band, cap directly between the ordered outer and inner chains.
 for end in [0,-1]:
  ids=[v[end] for v in ring]
  center=np.array([p.v[i] for i in ids]).mean(axis=0);k=p.vtx(center)
  for j in range(len(ids)):
   nxt=(j+1)%len(ids)
   if end==0:p.tri(k,ids[j],ids[nxt])
   else:p.tri(k,ids[nxt],ids[j])
 return p
def lens(name,role,c,near):
 # Editable convex, authentic physical aperture; Fresnel-like fine rings face into the housing, with macro crown and an opaque rear, not a floating emissive plane.
 n=72 if near else 32;pro=[(-.010,0),(-.010,.081),(-.007,.092),(0.,.095),(.005,.0935)]
 if near:
  for radius in np.linspace(.091,.010,11):
   depth=.007+.019*(1-(radius/.095)**2)
   pro.extend([(depth,radius),(depth+.00055,radius-.0018)])
 else:
  for radius in [.089,.066,.039,.013]:
   pro.append((.007+.019*(1-(radius/.095)**2),radius))
 pro.append((.0262,0));return axial(name,role,c,(0,0,1),pro,n)
def make(tier):
 near=tier=='Near';n=5 if near else 3;a=32 if near else 16;parts=[];pole=(-.275,0,-.115)
 p=Part('Flat_square_municipal_plinth','zinc')
 rr=[]
 for y,w,d,rad in [(0,0,0,0),(0,.106,.103,.012),(.004,.111,.109,.014),(.018,.111,.109,.014),(.023,.105,.103,.011),(.023,0,0,0)]:
  rr.append([p.vtx((pole[0],y,pole[2]))] if w==0 else p.ring([(pole[0]+x,y,pole[2]+z)for x,z in contour(w,d,rad,2 if near else 1,4 if near else 2)]))
 parts.append(p.seal(rr))
 parts.append(axial('Folded_zinc_pole_shoulder_and_capped_shaft','zinc',pole,(0,1,0),[(.019,0),(.019,.071),(.025,.073),(.045,.068),(.068,.057),(.134,.048),(.195,.046),(2.97,.040),(3.002,.039),(3.005,.034),(3.005,0)],a))
 for x in (-.081,.081):
  for z in (-.079,.079):
   cc=(pole[0]+x,0,pole[2]+z);parts.append(axial('Plinth_visible_proprietary_head_'+str(x)+'_'+str(z),'zinc',cc,(0,1,0),[(.020,0),(.020,.011),(.024,.012),(.032,.010),(.032,0)],8 if near else 6))
 # A lightly radiused panel forms one hooded way; the rear ends of the bodies form three real recessed service covers.
 cy=[2.104,2.381,2.658];cols=['green','amber','red'];mp=5 if near else 3
 for i,(y,col) in enumerate(zip(cy,cols)):
  zero=(0,y,.025)
  parts.append(zbody(f'Chamber_{i+1}_drafted_perimeter_and_front_return','case',zero,[(-.125,.116,.126,.022,'solid'),(-.122,.121,.131,.026,'solid'),(-.105,.126,.134,.025,'solid'),(-.020,.132,.136,.024,'solid'),(.018,.132,.136,.023,'solid'),(.024,.129,.133,.022,'solid'),(.024,.103,.103,.024,'circle'),(.018,.100,.100,.024,'circle'),(-.015,.096,.096,.021,'circle'),(-.108,.096,.096,.021,'circle'),(-.125,.101,.101,.021,'circle')],mp))
  parts.append(rounded_panel(f'Chamber_{i+1}_dished_moulded_service_back','case',(0,y,-.099),[(-.024,0,0,0),(-.024,.061,.074,.035),(-.022,.078,.091,.038),(-.014,.105,.111,.023),(-.006,.116,.125,.022),(0.,.117,.126,.023),(.002,.113,.122,.021),(.002,0,0,0)],mp,4 if near else 2))
  parts.append(axial(f'Chamber_{i+1}_round_gasket_inner_rebate','seal',(0,y,.052),(0,0,1),[(-.010,.0935),(-.010,.102),(-.007,.105),(.002,.1053),(.005,.102),(.005,.094),(.002,.092)],48 if near else 22,True))
  parts.append(hood('Signed_open_visor_'+str(i+1),(0,y,.054),near))
  parts.append(lens('Molded_convex_optical_lens_'+col,col,(0,y,.054),near))
  for j,sy in enumerate((-.082,.082)):
   parts.append(rounded_panel(f'Chamber_{i+1}_joint_tab_{j+1}','case',(.128,y+sy,-.022),[(-.015,0,0,0),(-.015,.006,.014,.003),(-.012,.008,.016,.005),(.017,.008,.016,.005),(.020,.005,.013,.003),(.020,0,0,0)],1,3 if near else 2))
 # Two distinct opposing mounts: each is the visible intervention between the three-element head and its independent pole. Decorative only.
 for k,y in enumerate((2.144,2.606)):
  parts.append(axial(f'Wrap_collar_{k+1}','case',(pole[0],y,pole[2]),(0,1,0),[(-.016,.040),(-.016,.045),(-.012,.049),(.012,.049),(.016,.045),(.016,.040)],26 if near else 12,True))
  parts.append(elltube('Bent_support_arm_'+str(k+1),'case',[(pole[0]+.032,y,pole[2]),(-.206,y,-.114),(-.180,y,-.123),(-.151,y,-.136),(-.100,y,-.138),(-.066,y,-.129),(-.042,y,-.118),(-.037,y,-.104)],.012,.017,16 if near else 8))
  parts.append(rounded_panel(f'Back_return_boss_{k+1}','case',(-.036,y,-.106),[(-.019,0,0,0),(-.019,.020,.022,.007),(-.014,.026,.028,.008),(.006,.031,.031,.009),(.006,0,0,0)],2,3 if near else 2))
 # Signed rear carrier: three-cell assembly must not leave the centre housing suspended solely by its neighbours' silhouette. This folded spine is visible from the rear, with real open side returns and separate rounded saddle connections into every housing.
 rail=Part('Continuous_three_cell_folded_rear_carrier','case');x0=-.041
 profile=[(-.023,-.118),(-.023,-.137),(-.019,-.143),(.017,-.143),(.023,-.138),(.023,-.118),(.0175,-.118),(.0175,-.135),(.014,-.138),(-.014,-.138),(-.0175,-.134),(-.0175,-.118)]
 rr=[]
 for yy,fac,offset in [(2.063,.86,.002),(2.069,.98,.0004),(2.078,1.,0.),(2.683,1.,0.),(2.692,.98,.0004),(2.698,.86,.002)]:
  rr.append(rail.ring([(x0+x*fac,yy,z+offset)for x,z in profile]))
 rail.seal(rr)
 # Triangulate the bent strip section using its ordered front/back profile, never a planar polygon spanning the open throat.
 for first in [True,False]:
  f=rr[0]if first else rr[-1]
  for l in range(5):
   aa,bb,cc,dd=f[l],f[l+1],f[10-l],f[11-l]
   if first:rail.tri(aa,cc,bb);rail.tri(aa,dd,cc)
   else:rail.tri(aa,bb,cc);rail.tri(aa,cc,dd)
 parts.append(rail.seal([]))
 for i,y in enumerate(cy):
  parts.append(rounded_panel('Carrier_saddle_at_housing_'+str(i+1),'case',(x0,y,-.120),[(-.022,0,0,0),(-.022,.012,.021,.005),(-.018,.019,.029,.008),(-.013,.024,.032,.008),(.003,.029,.033,.008),(.007,.025,.028,.007),(.007,0,0,0)],2,4 if near else 2))
 return parts
def write():
 O.mkdir(parents=True,exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for p in make(tier):groups[p.role].append(p)
  for role,pp in groups.items():
   lines=['# Original Briar Court | decorative signal mesh bodies | metres Y-up +Z face'];vi=ti=0
   for p in pp:
    v,f,fn,vn,meta=p.compute();stats[tier].append(meta);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(a)for a in v];lines+=['vn %.7f %.7f %.7f'%tuple(a)for a in vn]
    for ff,nn in zip(f,fn):
     axis=np.argmax(np.abs(nn));uv=v[ff][:,[(2,1),(0,2),(0,1)][axis]]/(.22 if role in ['red','amber','green']else .42)
     lines+=['vt %.6f %.6f'%tuple(a)for a in uv];lines+=['f '+' '.join('%d/%d/%d'%(vi+int(j)+1,ti+k+1,vi+int(j)+1)for k,j in enumerate(ff))];ti+=3
    vi+=len(v)
   (A/'meshes'/f'SM_BriarCourt_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');print([(t,len(x),sum(p['triangles']for p in x))for t,x in stats.items()])
if __name__=='__main__':write()
