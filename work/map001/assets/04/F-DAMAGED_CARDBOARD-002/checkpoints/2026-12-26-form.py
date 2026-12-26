"""Harrow shipping carton. Original editable millimetre-pattern to mesh model. Godot metres +Y up."""
from pathlib import Path
from math import sin,cos,pi,radians,exp,floor
import numpy as np, json
P=Path(__file__).resolve().parents[1]; out=P/'production'/'meshes'; out.mkdir(parents=True,exist_ok=True)
base=np.array([[-.190,0,.128],[.190,0,.128],[.190,0,-.128],[-.190,0,-.128]])
delta=np.array([[-.005, .184, -.002],[-.029, .138, -.027],[.004,.178,.000],[-.005,.183,-.003]])
U=np.array([0.,1.,0.]); normals=np.array([[0,0,1],[1,0,0],[0,0,-1],[-1,0,0]],float)
le=[.38,.256,.38,.256]; fl=[.116,.105,.123,.107]
def ga(x,a,w):return exp(-((x-a)/w)**2)
def unit(p): return p/max(1e-12,float(np.linalg.norm(p)))
def wall(i,u,t):
 j=(i+1)%4; c=base[i]*(1-u)+base[j]*u
 # Measured independent corner heights plus one locally pinched front/right panel.
 shift=delta[i]*(1-u)**2.1+delta[j]*u**2.1
 b=delta[i,1]*(1-u)+delta[j,1]*u
 edge=(sin(pi*u) if 0<u<1 else 0.); top=0 if i not in (0,1) else .018*edge
 c=c+np.array([shift[0]*t**1.6,(b+top)*t,shift[2]*t**1.6])
 s=(u if i==0 else (1-u if i==1 else .0))
 ridge=0.
 if i in (0,1):
  diag=.22+.71*s; tent=max(0.,1.-abs(t-diag)/.26)
  ridge=-(.025 if i==0 else .016)*tent*s**1.3*edge
 bulge=(.004*edge*sin(t*pi) if i in (2,3) else -.011*edge*sin(t*pi)*(.25+s))
 return c+normals[i]*(ridge+bulge)
def fold_angle(i,u,s):
 a=[112+19*u+9*sin(pi*u),62+25*(1-u)+10*sin(1.4*pi*u),-20+13*sin(pi*(u-.08)),72+12*sin(pi*(u+.07))][i]
 return radians(a+([14,-8,13,7][i])*s)
def tip(i,u):
 q=fl[i]*(.98+.02*sin(pi*(u+.14)))
 if i==1:
  q-=.019*max(0.,1-abs(u-.106)/.102)+.008*max(0.,1-abs(u-.218)/.041)
 if i==0:q-=.006*max(0.,1-abs(u-.79)/.05)
 return q
def pos(i,u,t):
 if t<=1:return wall(i,u,t)
 s=t-1; # cardboard flaps separated by a conventional die-slot at either end of the hinge
 widthin=.0027*min(1.,s/.035)
 uu=u+(1-2*u)*widthin/le[i]; hinge=wall(i,uu,1)
 length=tip(i,u)*s; theta=fold_angle(i,u,s); bend=.0052
 # Rounded scored hinge; then gently twisted free panel with a crushed high corner.
 if length<bend:
  a=theta*length/bend; normal=bend*(1-cos(a))/theta; up=bend*sin(a)/theta
 else:
  normal=bend*(1-cos(theta))/theta+(length-bend)*sin(theta)
  up=bend*sin(theta)/theta+(length-bend)*cos(theta)
 up+=s*s*([-.009*ga(u,.84,.18),-.014*ga(u,.12,.18),.004*ga(u,.65,.25),-.005*ga(u,.13,.21)][i])
 return hinge+normals[i]*normal+U*up
def nor(i,u,t):
 h=.00015
 a=pos(i,min(1,u+h),t)-pos(i,max(0,u-h),t)
 b=pos(i,u,min(2,t+h))-pos(i,u,max(0,t-h))
 n=unit(np.cross(a,b))
 # miter shared corners for a continuous body instead of protruding sharp tongues
 if t<1:
  if u<=.000001:n=unit(n+normals[(i+3)%4])
  if u>=.999999:n=unit(n+normals[(i+1)%4])
 return n
def thick(i,u,t):
 # caliper of 2.72 mm, compressed at top score and pinched diagonal
 s=u if i==0 else 1-u
 return .00272-.00135*ga(t,1,.029)-((.00067*ga(t,.22+.71*s,.046)*s*sin(pi*u)) if i in (0,1) else 0.)
def uv(i,u,t):
 # quadrants in outside print atlas; each side one uninterrupted blank running through its score.
 return ((i%2+.020+.96*u)*.5,(i//2+.020+.96*(.60*t if t<=1 else .60+.40*(t-1)))*.5)
class Mesh:
 def __init__(self):self.v=[];self.uv=[];self.f=[];self.parts=[]
 def vtx(self,p,uv):self.v.append(p);self.uv.append(uv);return len(self.v)
 def face(self,a,b,c,d=None):self.f.append((a,b,c)); self.f.append((a,c,d)) if d is not None else None
 def label(self,n):self.parts.append([len(self.f),n])
 def save(self,path):
  rows=['# Original F-DAMAGED_CARDBOARD-002; metres, +Y up']
  rows+=['v %.6f %.6f %.6f'%tuple(p) for p in self.v];rows+=['vt %.6f %.6f'%tuple(q) for q in self.uv]
  starts=dict(self.parts)
  rows.append('s 1')
  for j,f in enumerate(self.f):
   if j in starts:rows.append('g '+starts[j])
   rows.append('f '+' '.join(f'{x}/{x}' for x in f))
  path.write_text('\n'.join(rows)+'\n')
def shell(m,n,us,vs,fun,reverse=False):
 m.label(n)
 sides=[]
 for side in (0,1):
  grid=[[m.vtx(*fun(u,v,side)) for u in us] for v in vs]; sides.append(grid)
  for y in range(len(vs)-1):
   for x in range(len(us)-1):
    a,b,c,d=grid[y][x],grid[y][x+1],grid[y+1][x+1],grid[y+1][x]
    m.face(a,d,c,b) if (side==1)^reverse else m.face(a,b,c,d)
 for y,x,dy,dx in [(0,x,0,1) for x in range(len(us)-1)]+[(y,len(us)-1,1,0) for y in range(len(vs)-1)]+[(len(vs)-1,x,0,-1) for x in range(len(us)-1,0,-1)]+[(y,0,-1,0) for y in range(len(vs)-1,0,-1)]:
  a,b,c,d=sides[0][y][x],sides[0][y+dy][x+dx],sides[1][y+dy][x+dx],sides[1][y][x]
  m.face(a,b,c,d) if reverse else m.face(a,d,c,b)
def unique(vals):return sorted(set(round(float(v),6) for v in vals if 0<=v<=2))
def build(tier):
 near=tier=='Near'; meshes={k:Mesh() for k in ('Outer','Inner','Core','Tape')}
 # Each tab extends from one wall in its own scored, bent board blank.
 for i in range(4):
  us=unique(list(np.linspace(0,1,18 if near else 9))+([.004,.106,.166,.218,.259,.74,.79,.84,.996] if near else [.106,.79]))
  vs=unique(list(np.linspace(0,1,10 if near else 6))+[.991,1,1.015,1.035,1.065,1.32,1.68,2]) if near else unique([0,.3,.6,.8,.98,1,1.05,1.4,2])
  for name,sgn in [('Outer',1),('Inner',-1)]:
   def skin(u,t,side,sgn=sgn):
    p=pos(i,u,t); k=thick(i,u,t); n=nor(i,u,t)
    # independently closed outer and inner kraft liners, not painted edge stripes
    offset=sgn*(k*.5-(.00024 if side else 0))
    return p+n*offset,uv(i,u,t)
   shell(meshes[name],f'{name}_blank_{i}',us,vs,skin,sgn<0)
  # Continuous corrugated medium, explicitly visible inside the outer 5.6mm of the sheared flap tip;
  # hidden core away from inspection is not generated. Fine geometry only on near LOD.
  waves=round(le[i]/.0067); cus=unique(np.linspace(0,1,waves*8+1) if near else np.linspace(0,1,11))
  def core(u,v,side):
   t=2-v*.0056/max(.07,tip(i,u)); n=nor(i,u,t); pos0=pos(i,u,t)
   lift=(.5*thick(i,u,t)-.00030)*sin(2*pi*waves*u+.42)
   if near:return pos0+n*(lift+(.000075 if side==0 else -.000075)),(u*waves/10,v)
   return pos0+n*((.5 if side==0 else -.5)*thick(i,u,t)),(u*waves/10,v)
  shell(meshes['Core'],f'Cut_flute_{i}',cus,[0,1],core,True)
  # One axial cut presents a modest rolled liner edge on each side of each flap.
  for side_u in (0,1):
   def edge(u,v,side):
    t=1.045+.949*v;x=side_u+(1-2*side_u)*u*.0012/le[i]
    return pos(i,x,t)+nor(i,x,t)*((.00055 if side==0 else .00031)*(-1 if side_u else 1)),(v,u)
   shell(meshes['Core'],f'Cut_glue_line_{i}_{side_u}',[0,1],[0,.4,.7,1],edge)
 # The four physically overlapping folded bottom flaps. Lower end flaps 1.4mm below inner major flaps.
 for i in range(4):
  def bottom(u,v,side):
   t=.002 if i%2 else .00435; p=base[i]*(1-u)+base[(i+1)%4]*u
   inset=.109 if i%2 else .1278
   p=p-normals[i]*(.0004+v*inset);p[1]=t+(.0019 if side==0 else 0)+.0008*sin(pi*u)*v
   return p,uv(i,u,.23+.35*v)
  shell(meshes['Inner'],f'Base_fold_{i}',[0,.25,.65,1],[0,.22,.8,1],bottom)
 # Narrow manufacturer glue tab on internal front-right wall, with real tapered ends.
 def lap(u,v,side):
  t=.04+.90*v;x=(.0085+.014*u*(.78+.22*sin(pi*v)))/le[1];q=pos(1,x,t);n=nor(1,x,t)
  return q-n*(thick(1,x,t)*.5+.0001+.00038*side),uv(1,x,t)
 shell(meshes['Inner'],'Folded_factory_glue_lap',[0,1],[0,.10,.52,.91,1],lap)
 # One torn strip of pressure-sensitive paper left on the front flap; it does not bridge the mouth.
 def tape(u,v,side):
  end=.986+.014*sin(3*pi*u)+.014*sin(11*pi*u)
  t=.29+.71*v*end+.725*v # stops before flap tip
  x=.286+.109*u+.006*v
  q=pos(0,x,t);n=nor(0,x,t); lift=.0013*ga(u,.09,.19)*max(0,(v-.86)/.14)**2
  return q+n*(thick(0,x,t)*.5+.00006+(.000085 if side==0 else 0)+lift),(u,v)
 shell(meshes['Tape'],'Torn_kraft_closure_tape',np.linspace(0,1,15),unique([0,.25,.49,.502,.535,.565,.72,.86,.94,1]),tape)
 for n,m in meshes.items():m.save(out/f'{tier}_{n}.obj')
 return {n:{'vertices':len(m.v),'triangles':len(m.f),'closed_parts':len(m.parts)} for n,m in meshes.items()}
if __name__=='__main__':
 summary={t:build(t) for t in ('Near','Far')};print(json.dumps(summary));(P/'proof'/'mesh-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
