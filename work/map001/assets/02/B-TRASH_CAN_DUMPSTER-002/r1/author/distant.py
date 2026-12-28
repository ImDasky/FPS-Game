"""Physical long-distance LOD: keep 18 real holes and hollow mouth, but drop the minute emblem and undercut returns that are subpixel past 12 m. Five visible material draws. Snap interface and colliders remain identical to Near/Far."""
import geometry as g,math,numpy as np,json
from collections import defaultdict
g.FAR=False
def mantle():
 # Ring-sector mesh with a true six-sided punch per cell and Euclidean welded boundaries.
 p=g.Part('Distant_18_real_sleeve_apertures','enamel');rad=222.8;pitch=math.tau*rad/18;half=pitch/2;H=65.
 for k in range(18):
  t=k*math.tau/18.
  angles=sorted(set([i*math.tau/8 for i in range(8)]+[math.atan2(s*H,b*half)%math.tau for s in (-1,1) for b in (-1,1)]))
  def at(x,y,r):return p.at(g.pt(t+x/rad,r,702+y))
  loops=[[],[],[],[]];coords=[]
  for a in angles:
   c=math.cos(a);s=math.sin(a);rr=min(half/max(abs(c),1e-9),H/max(abs(s),1e-9));x0=c*rr;y0=s*rr;coords.append((x0,y0));rr=g.rayround(c,s,11.55,43.1,8.7);x=c*rr;y=s*rr;x+=.095*y
   for ring,pt in zip(loops,((x0,y0,rad),(x,y,rad),(x,y,rad-2.4),(x0,y0,rad-2.4))):ring.append(at(*pt))
  for a,b in zip(loops,loops[1:]):p.bridge(a,b)
  for i,(x1,y1) in enumerate(coords):
   j=(i+1)%len(coords);x2,y2=coords[j]
   if abs(abs(y1)-H)<.000001 and abs(y1-y2)<.000001:
    d,e=loops[0],loops[3];p.tri(d[j],e[j],e[i]);p.tri(d[j],e[i],d[i])
 return p
def flute(t,y):return -((1+math.cos(14*t-.11))/2)**1.7
pieces=[g.spin('Recessed_closed_shoe','rubber',[(150.5,0),(192.5,0),(193,7),(190,10),(150.5,10)],24),
 g.spin('Tapered_cast_with_14_vertical_flutes','stone',[(150.4,9),(193,9),(204,21),(208,47),(212,131,6.85),(219.9,435,6.85),(221.7,477),(224.2,618),(222.8,637),(211,637),(184,65),(150.4,47)],42,flute),
 mantle(),g.spin('Pressed_vessel_open_at_mouth','liner',[(0,74),(152,75),(158,91),(191,735),(198,740),(196,747),(190,745),(188,734),(156,88),(145,77),(0,76.5)],24),
 g.spin('Returned_crown_and_throat','zinc',[(220,765),(229.6,773),(228,782),(220,786.65),(187,780),(153,765),(150,757),(150,743),(153,741.5),(154,758),(157,765),(189,778),(220,783.5),(226,781),(227,776),(220,769)],28)]
out=g.output('Distant',pieces)
g.R.joinpath('proof/distant.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out['triangles'],out['role_counts'])
