"""Original reusable metre-native mesh routines from this project’s A-WALL-006. No external meshes."""
from pathlib import Path
from math import sin,cos,pi,hypot,sqrt
import json,sys
OUT=Path(__file__).resolve().parents[1]/'native'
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
  us=uv if uv is not None else [proj(p) for p in (a,b,c)]
  self.f.append([(self.add(self.p,p),self.add(self.u,u),self.add(self.n,n)) for p,u in zip([a,b,c],us)])
 def quad(self,a,b,c,d,tex=1.4):self.tri(a,b,c,tex);self.tri(a,c,d,tex)
 def save(self,name):
  p=OUT/name
  def st(a):return ' '.join((('%.7f'%x).rstrip('0').rstrip('.') if x else '0') for x in a)
  with p.open('w') as f:
   f.write('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates\no '+p.stem+'\n')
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
