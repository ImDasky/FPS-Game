"""Map001 A-WALL-007 Ridgemere. Two separate shouldered, throated cast weather sills for contemporary
replacement residential sashes. Real quarry profiles, sloping wash and physical continuous drip grooves;
original design, no reproduced external architecture. Editable metre-native OBJ across independent LODs."""
from pathlib import Path
import math,sys,hashlib,json
src,out,receipt=map(Path,sys.argv[1:4]);assert hashlib.sha256((src/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(src));import part_io as io
io.OUT=out;out.mkdir(parents=True,exist_ok=True)
# yz section described as (streetward depth, height relative to 925mm bottom-sash seat).
# There is intentionally no bridge over the capillary notch. Its left/right downstands are separately real.
sect=[(.128,.015,.0007),(.153,.015,.0012),(.153,.025,.00125),(.174,.025,.0011),(.174,.017,.0008),
 (.3195,.002,.0024),(.3285,-.0005,.0014),(.3340,-.0075,.0021),(.334,-.0325,.0025),
 (.329,-.043,.0020),(.324,-.0485,.0013),(.314,-.0505,.0015),(.3082,-.0505,.0008),
 (.3078,-.0442,.00085),(.3054,-.0405,.0009),(.3026,-.0405,.0009),(.3003,-.0436,.0008),(.2998,-.0505,.0008),
 (.256,-.0505,.0013),(.2520,-.0460,.0008),(.252,-.016,.0008),(.128,-.016,.001)]
openings=[(1.02,1.78),(2.13,2.89)]
def q(z):return round(z,8)
def fillet(P,steps):
 pts=[]
 for i,(x,y,d) in enumerate(P):
  before=P[i-1][:2];after=P[(i+1)%len(P)][:2];p=(x,y);l=math.dist(before,p);r=math.dist(p,after)
  off=min(d,.22*l,.22*r);a=tuple(q(z+(w-z)*off/l) for z,w in zip(p,before));b=tuple(q(z+(w-z)*off/r) for z,w in zip(p,after))
  for n in range(steps+1):
   t=n/steps;pts.append(tuple(q((1-t)**2*j+2*(1-t)*t*k+t*t*v) for j,k,v in zip(a,p,b)))
 return pts
def ears(P):
 active=list(range(len(P)));result=[]
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 wind=1 if sum(p[0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*p[1] for i,p in enumerate(P))>0 else -1
 while len(active)>3:
  for k,b in enumerate(active):
   a,c=active[k-1],active[(k+1)%len(active)]
   if wind*cross(P[a],P[b],P[c])<1e-12:continue
   if any(all(wind*cross(P[i],P[j],P[v])>=-1e-13 for i,j in [(a,b),(b,c),(c,a)]) for v in active if v not in (a,b,c)):continue
   result.append((a,b,c));del active[k];break
  else:raise ValueError("non-simple cast cross section")
 result.append(tuple(active));return result
def tri(m,p,uv,h):
 a,b,c=p;d=[b[i]-a[i] for i in range(3)];e=[c[i]-a[i] for i in range(3)]
 cr=[d[1]*e[2]-d[2]*e[1],d[2]*e[0]-d[0]*e[2],d[0]*e[1]-d[1]*e[0]]
 if sum(a*b for a,b in zip(h,cr))<0:p=[a,c,b];uv=[uv[0],uv[2],uv[1]]
 m.tri(*p,uv=uv)
def quad(m,p,u,h):tri(m,p[:3],u[:3],h);tri(m,[p[0],p[2],p[3]],[u[0],u[2],u[3]],h)
def sill(m,a,b,seq,far):
 pts=fillet(sect,1 if far else 4);az=[0.]
 for i,p in enumerate(pts):az.append(az[-1]+math.dist(p,pts[(i+1)%len(pts)]))
 lo=a-(.065 if seq==0 else .071);hi=b+(.073 if seq==0 else .067);L=hi-lo
 # Each end arris tapers over the last 3.4mm, not an invisible boolean bevel or sharp extrusion.
 ss=[(lo,.88),(lo+.0012,.965),(lo+.0034,1.)]+[(lo+(hi-lo)*j/(3 if far else 12),1.) for j in range(1,3 if far else 12)]+[(hi-.0034,1.),(hi-.0012,.965),(hi,.88)]
 def pt(x,k,zy):
  z,y=zy;return(x,.925-.011+(y+.011)*k,.231+(z-.231)*(1.-(1.-k)*.19))
 sign=1 if sum(p[0]*pts[(i+1)%len(pts)][1]-p[1]*pts[(i+1)%len(pts)][0] for i,p in enumerate(pts))>0 else -1
 for (x0,k0),(x1,k1) in zip(ss,ss[1:]):
  for i,(z0,y0) in enumerate(pts):
   j=(i+1)%len(pts);z1,y1=pts[j];vh=[(x0,k0,i),(x1,k1,i),(x1,k1,j),(x0,k0,j)];vs=[pt(x,k,pts[idx]) for x,k,idx in vh]
   tx=[(x0/1.6,az[i]/1.6),(x1/1.6,az[i]/1.6),(x1/1.6,az[i+1]/1.6),(x0/1.6,az[i+1]/1.6)]
   quad(m,vs,tx,(0,-sign*(z1-z0),sign*(y1-y0)))
 for (x,scale),sg in [(ss[0],-1),(ss[-1],1)]:
  for ix in ears(pts):
   v=[pt(x,scale,pts[i]) for i in ix];tri(m,v,[(p[2]/1.6,p[1]/1.6) for p in v],(sg,0,0))
 return {'aperture_x':[a,b],'sill_x':[lo,hi],'cast_cross_section_points':len(pts),'sweep_stations':len(ss),'cast_length_m':L,'backdam_z':[.153,.174],'wash_grade':(.017-.002)/(.3195-.174),'drip_width_at_mouth_mm':8.4,'clear_bottom_m':.8745,'positive_throat_relief_mm':10.0}
report={'asset':'A-WALL-007','original':'Ridgemere pair of actual weathered precast sash sills, with stopped horns, slope, continuous formed capillary throats and raised backdams. Not either earlier ribbon or basement hopper.','tiers':{}}
for far in [False,True]:
 m=io.Mesh();units=[sill(m,a,b,i,far) for i,(a,b) in enumerate(openings)];name='SM_URB_RidgemereTwinWeatherSills'+('_LOD1' if far else '')+'_007.obj';r=m.save(name);f=out/name
 f.write_text(f.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# Original Map001 A-WALL-007 Ridgemere paired residential weather sills, metric editable source'));r['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();r['bytes']=f.stat().st_size;r['units']=units;report['tiers']['Far' if far else 'Near']=r
receipt.write_text(json.dumps(report,indent=2)+'\n');print([(n,r['triangles'],r['bytes']) for n,r in report['tiers'].items()])
