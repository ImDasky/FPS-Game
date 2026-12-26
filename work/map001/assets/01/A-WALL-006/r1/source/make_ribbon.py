"""A-WALL-006: original four-metre contemporary workshop ribbon frontage.
Authoring outputs: physical through-wall aperture, double-stepped masonry reveal, three
individually bedded cast noses with a real downward drip, and original metal glazing profiles.
Game scenery only. All lengths metres; +Y up, +Z street, right x=4 touches next wall x=0.
"""
from pathlib import Path
from math import sin,cos,pi,hypot,sqrt
import json,sys
OUT=Path(sys.argv[1]) if __name__=="__main__" and len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'native';OUT.mkdir(parents=True,exist_ok=True)
class Mesh:
 def __init__(self):self.p={};self.u={};self.n={};self.f=[]
 @staticmethod
 def add(d,x):return d.setdefault(tuple(round(v,7) for v in x),len(d)+1)
 def tri(self,a,b,c,tex=1.4,uv=None):
  d=[b[i]-a[i] for i in range(3)];e=[c[i]-a[i] for i in range(3)];n=(d[1]*e[2]-d[2]*e[1],d[2]*e[0]-d[0]*e[2],d[0]*e[1]-d[1]*e[0]);ln=sqrt(sum(x*x for x in n))
  assert ln>1e-10,(a,b,c);n=tuple(q/ln for q in n)
  def proj(p):
   if abs(n[1])>=max(abs(n[0]),abs(n[2])):return (p[0]/tex,-p[2]/tex)
   if abs(n[0])>=abs(n[2]):return (-p[2]/tex if n[0]>0 else p[2]/tex,p[1]/tex)
   return (p[0]/tex if n[2]>0 else -p[0]/tex,p[1]/tex)
  us=uv or [proj(p) for p in (a,b,c)]
  self.f.append([(self.add(self.p,p),self.add(self.u,u),self.add(self.n,n)) for p,u in zip([a,b,c],us)])
 def quad(self,a,b,c,d,tex=1.4):self.tri(a,b,c,tex);self.tri(a,c,d,tex)
 def save(self,name):
  p=OUT/name
  def st(a):return ' '.join((('%.7f'%x).rstrip('0').rstrip('.') if x else '0') for x in a)
  with p.open('w') as f:
   f.write('# Original Map001 ribbon exterior part, Godot metre coords\no '+p.stem+'\n')
   for typ,d in [('v',self.p),('vt',self.u),('vn',self.n)]:
    for x in d:f.write(typ+' '+st(x)+'\n')
   for t in self.f:f.write('f '+' '.join('/'.join(map(str,row)) for row in t)+'\n')
  return {'file':name,'triangles':len(self.f),'positions':len(self.p),'bytes':p.stat().st_size}
def contour(x0,x1,y0,y1,r,z,segments):
 # Counterclockwise front-facing (+Z), exact geometric tangency between quarter radii and straights.
 pts=[]
 for x,y,a in [(x1-r,y0+r,-pi/2),(x1-r,y1-r,0),(x0+r,y1-r,pi/2),(x0+r,y0+r,pi)]:
  for j in range(segments+1):
   t=a+pi*.5*j/segments;pts.append((x+r*cos(t),y+r*sin(t),z))
 return pts
def through(far):
 ne=2 if far else 6
 # All 4 depth stations are actual stepped through geometry. There is NO panel painted on
 # the wall and no full backing cube behind the glazed lights.
 outer0=contour(0,4,0,4,.004,.250,ne)
 outer1=contour(0,4,0,4,.004,0.,ne)
 # Final modular sides must meet fully, so square the four outer corners; split straight
 # perimeter stations map exactly onto the opposing round aperture samples without clipping corners.
 def square(z):
  out=[]
  for idx,side in enumerate([(4,0),(4,4),(0,4),(0,0)]):
   # Parameterize neighbouring right-angled end points with small supporting planar strips,
   # rather than project all arc coordinates onto one repeated corner.
   x,y=side;prev=[(3.99,0),(4,3.99),(.01,4),(0,.01)][idx];nex=[(4,.01),(3.99,4),(0,3.99),(.01,0)][idx]
   for j in range(ne+1):
    t=j/ne;q=(prev,(x,y),2*t) if t<=.5 else ((x,y),nex,2*t-1)
    out.append((q[0][0]+q[2]*(q[1][0]-q[0][0]),q[0][1]+q[2]*(q[1][1]-q[0][1]),z))
  return out
 ext=square(.25);rear=square(0.)
 stations=[(.273,3.727,1.314,2.602,.022,.250),(.278,3.722,1.319,2.597,.018,.246),(.299,3.701,1.334,2.578,.014,.186),(.310,3.690,1.345,2.567,.009,.176),(.342,3.658,1.361,2.547,.006,.176),(.342,3.658,1.361,2.547,.006,.064),(.315,3.685,1.343,2.575,.011,.026),(.310,3.690,1.338,2.580,.014,0)]
 rings=[ext]+[contour(*r,ne) for r in stations]+[rear]
 M=Mesh();N=len(ext)
 for k in range(len(rings)-1):
  a,b=rings[k:k+2]
  for j in range(N):
   h=(j+1)%N
   # Front ring runs along perimeter then inward; back annulus naturally reverses.
   M.quad(a[j],a[h],b[h],b[j],2.)
 for j in range(N):
  h=(j+1)%N;M.quad(ext[j],rear[j],rear[h],ext[h],2.)
 return M
def sill(far):
 m=Mesh()
 # Distinct closed stone casts. Nose fillet, undercut kerf and continuous bearing return,
 # not a stack of independent faces. Section is (front-depth,world-Y), end-capped.
 # Geometry deliberately smooth where cast, crisply angular at the physical drip recess.
 prof=[(.105,1.307),(.182,1.306),(.244,1.306),(.272,1.302),(.289,1.301),(.292,1.314),(.300,1.314),(.303,1.300),(.314,1.300),(.319,1.302),(.322,1.306),(.322,1.370),(.321,1.373),(.318,1.375),(.286,1.379),(.170,1.391),(.142,1.394),(.140,1.397),(.140,1.403),(.083,1.403),(.083,1.327),(.105,1.324)]
 # Fill ear-bearing ends deliberately to same 150-ish nominal jamb return datum.
 # Ear points DO NOT touch one another across the 6 mm open sealant bed.
 intervals=[(.215,1.370),(1.376,2.624),(2.630,3.785)]
 # Ear triangulation via standard simple-polygon ear clipping (concave undercut stays empty).
 def tris(poly):
  from math import copysign
  def area(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
  index=list(range(len(poly)));out=[]
  if sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in index)<0:index.reverse()
  while len(index)>3:
   ok=False
   for k,j in enumerate(index):
    i=index[k-1];l=index[(k+1)%len(index)];a,b,c=poly[i],poly[j],poly[l]
    if area(a,b,c)<=1e-11:continue
    if any(id not in (i,j,l) and min(area(a,b,poly[id]),area(b,c,poly[id]),area(c,a,poly[id]))>=-1.e-10 for id in index):continue
    out.append((i,j,l));index.remove(j);ok=True;break
   if not ok:raise ValueError('Invalid/crossed original sill section')
  return out+[tuple(index)]
 if far:prof=[prof[k] for k in (0,2,3,4,5,6,7,8,10,11,13,15,18,19,20,21)]
 T=tris(prof)
 for left,right in intervals:
  l=[(left,y,z) for z,y in prof];r=[(right,y,z) for z,y in prof]
  # For a front-depth/Y polygon CCW, (0,dy,dz) tangent winding points to -X.
  for i,j,k in T:m.tri(l[i],l[j],l[k]);m.tri(r[k],r[j],r[i])
  for i in range(len(prof)):
   j=(i+1)%len(prof);m.quad(l[i],r[i],r[j],l[j])
 return m
if __name__=='__main__':
 out=[]
 for far in (False,True):
  suff='_LOD1' if far else ''
  for n,fn in [('ThroughRibbonWall',through),('ThreeCastWeatherSills',sill)]:out.append(fn(far).save('SM_URB_'+n+suff+'_006.obj'))
 print(json.dumps(out,indent=2))
