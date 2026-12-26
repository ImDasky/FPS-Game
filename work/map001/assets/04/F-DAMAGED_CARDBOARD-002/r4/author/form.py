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
# Original R3 stock failure: a single diagonally torn inside liner segment, not generic noise.
TEAR_PROFILE=((.675,0),(.685,.0018),(.693,.0011),(.702,.0044),(.713,.0037),(.723,.0069),(.735,.0061),(.745,.0082),(.753,.0071),(.765,.0094),(.777,.0088),(.787,.0071),(.796,.0078),(.802,.0047),(.812,.0054),(.818,.0029),(.825,.0034),(.831,.0014),(.84,0))
def seam_tear(u):
 if u<=TEAR_PROFILE[0][0] or u>=TEAR_PROFILE[-1][0]:return 0.
 for (a,va),(b,vb) in zip(TEAR_PROFILE,TEAR_PROFILE[1:]):
  if u<=b:return va+(vb-va)*(u-a)/(b-a)
 return 0.
# A true scanned isolated tear residual only at one already peeled liner. No photo silhouette on a plane.
CUTSCAN=json.loads((P/'author/captured/physical-tear.json').read_text())['u_and_delta_m'];CUTU=np.asarray([v[0] for v in CUTSCAN]);CUTD=np.asarray([v[1] for v in CUTSCAN]);
def real_rag(u):return float(np.interp(u,CUTU,CUTD,left=0.,right=0.))
def score_press(i,u,t):
 # Point load at the corner spreads along the real scored fold. Strongest on its visible inner face.
 if i!=0:return 0.
 return .00074*ga(u,.745,.184)*ga(t,.995,.017)*(1+.075*sin(20*u))
def uv(i,u,t):
 # quadrants in outside print atlas; each side one uninterrupted blank running through its score.
 return ((i%2+.020+.96*u)*.5,(i//2+.020+.96*(.60*t if t<=1 else .60+.40*(t-1)))*.5)
class Mesh:
 def __init__(self):self.v=[];self.uv=[];self.f=[];self.parts=[];self.normal_groups=[];self.ng=None;self.vlayer=[];self.rimgap={}
 def vtx(self,p,uv,layer=None):self.v.append(p);self.uv.append(uv);self.vlayer.append(layer);return len(self.v)
 def face(self,a,b,c,d=None):
  self.f.append((a,b,c));self.normal_groups.append(self.ng)
  if d is not None:self.f.append((a,c,d));self.normal_groups.append(self.ng)
 def label(self,n):self.parts.append([len(self.f),n])
 def save(self,path):
  rows=['# Original F-DAMAGED_CARDBOARD-002; metres, +Y up']
  rows+=['v %.6f %.6f %.6f'%tuple(p) for p in self.v]
  # A thin paper edge still has finite material area. Assign return-specific UV corners without
  # splitting geometric vertices or breaking manifold adjacency. UV movement is proportional to
  # measured face-to-face caliper, roughly 2.4 UV units/metre on this registered stock.
  uvbook=list(self.uv);uid={};facuv=[]
  for fg,ng in zip(self.f,self.normal_groups):
   if ng is None or len(ng)<2 or ng[1]!='cut_edge':facuv.append(list(fg));continue
   lay=[self.vlayer[v-1] for v in fg];inds=next(([a,b] for a in range(3) for b in range(a+1,3) if lay[a]==lay[b]),None)
   assert inds is not None
   aa,bb=[np.asarray(self.uv[fg[i]-1]) for i in inds];v=bb-aa
   # Some authored factory-strip endcaps use a constant UV on both end points. Use a distinct
   # metric UV chart for such triangles; actual metric positions supply both nonzero axes.
   if np.linalg.norm(v)<1e-9:
    pp=np.array([self.v[t-1] for t in fg]);v1=unit(pp[1]-pp[0]);v2=unit(np.cross(np.cross(pp[1]-pp[0],pp[2]-pp[0]),v1));uvs=[tuple(np.asarray(self.uv[fg[0]-1])+np.array([(u-pp[0])@v1,(u-pp[0])@v2])*2.4) for u in pp];fi=[]
    for q in uvs:
     if q not in uid:uid[q]=len(uvbook)+1;uvbook.append(q)
     fi.append(uid[q])
    facuv.append(fi);continue
   if v[np.argmax(abs(v))]<0:v=-v
   direction=np.array([-v[1],v[0]])/np.linalg.norm(v);fi=[]
   for ix,layer in zip(fg,lay):
    if layer==0:fi.append(ix);continue
    key=(ix,tuple(np.round(direction,6)),ng)
    if key not in uid:
     q=np.asarray(self.uv[ix-1])+direction*max(.000045,self.rimgap.get(ix,.0002))*2.4;uid[key]=len(uvbook)+1;uvbook.append(q)
    fi.append(uid[key])
   facuv.append(fi)
  rows+=['vt %.8f %.8f'%tuple(q) for q in uvbook]
  starts=dict(self.parts)
  # Separate smoothing islands along the cut board rims. Without explicit normals, importers
  # averaged the thin side and the broad outside at the same vertex, inflating the whole flake.
  pts=np.array(self.v);tri=np.array(self.f)-1
  fn=np.cross(pts[tri[:,1]]-pts[tri[:,0]],pts[tri[:,2]]-pts[tri[:,0]])
  normals={}; ids={}
  for f,ng,n in zip(self.f,self.normal_groups,fn):
   for index in f:
    key=(index,ng)
    if key not in normals:normals[key]=n.copy();ids[key]=len(ids)+1
    else:normals[key]+=n
  rows+=['vn %.6f %.6f %.6f'%tuple(unit(n)) for n in normals.values()];rows.append('s 1')
  for j,f in enumerate(self.f):
   if j in starts:rows.append('g '+starts[j])
   rows.append('f '+' '.join(f'{x}/{u}/{ids[(x,self.normal_groups[j])]}' for x,u in zip(f,facuv[j])))
  path.write_text('\n'.join(rows)+'\n')
def shell(m,n,us,vs,fun,reverse=False,refined_tip=False):
 m.label(n);sides=[];layers=[]
 # Concentrate the photographed rag profile ONLY in the last torn row, not across the whole carton.
 rowu=[list(us) for v in vs]
 if refined_tip:rowu[-1]=sorted(set([*us,*[float(v) for v in CUTU]]))
 for layer in (0,1):
  m.ng=(n,'skin',layer);grid=[]
  for xs,v in zip(rowu,vs):
   grid.append([m.vtx(*fun(float(u),float(v),layer),layer=layer) for u in xs])
  sides.append(grid)
  for y in range(len(vs)-1):
   lo,hi=rowu[y],rowu[y+1];lb,ht=grid[y],grid[y+1];i=j=0
   while i<len(lo)-1 or j<len(hi)-1:
    a=lo[i+1] if i<len(lo)-1 else 2e4;b=hi[j+1] if j<len(hi)-1 else 2e4
    if abs(a-b)<1e-9:
     face=[lb[i],lb[i+1],ht[j+1],ht[j]];i+=1;j+=1
    elif a<b:face=[lb[i],lb[i+1],ht[j]];i+=1
    else:face=[lb[i],ht[j+1],ht[j]];j+=1
    if (layer==1)^reverse:face=[face[0],*face[:0:-1]]
    m.face(*face)
 for a,b in zip(sides[0],sides[1]):
  for ai,bi in zip(a,b):m.rimgap[ai]=m.rimgap[bi]=float(np.linalg.norm(m.v[ai-1]-m.v[bi-1]))
 ends=[(0,i,0,i+1,0,1) for i in range(len(rowu[0])-1)]+[(y,len(rowu[y])-1,y+1,len(rowu[y+1])-1,1,0) for y in range(len(vs)-1)]+[(len(vs)-1,i,len(vs)-1,i-1,0,-1) for i in range(len(rowu[-1])-1,0,-1)]+[(y,0,y-1,0,-1,0) for y in range(len(vs)-1,0,-1)]
 for y,x,yy,xx,dy,dx in ends:
  m.ng=(n,'cut_edge',dy,dx);a,b,c,d=sides[0][y][x],sides[0][yy][xx],sides[1][yy][xx],sides[1][y][x]
  m.face(a,b,c,d) if reverse else m.face(a,d,c,b)
def unique(vals):return sorted(set(round(float(v),6) for v in vals if 0<=v<=2))
def build(tier):
 near=tier=='Near'; meshes={k:Mesh() for k in ('Outer','Inner','Core','Tape')}
 # Each tab extends from one wall in its own scored, bent board blank.
 for i in range(4):
  us=unique(list(np.linspace(0,1,13 if near else 4))+([.106,.218,.259,.74,.79,.84] if near else [.106,.79]))
  vs=unique(list(np.linspace(0,1,8 if near else 5))+[.991,1,1.015,1.035,1.065,1.32,1.68,2]) if near else unique([0,.50,1,1.055,1.45,2])
  if i==0 and near:
   us=unique(list(us)+[p[0] for p in TEAR_PROFILE]);vs=unique(list(vs)+[.960,.978,.987,.997,1.009,1.024,1.83,1.92,1.97])
  if i==0 and not near:us=unique(list(us)+[.68,.745,.765,.80,.84]);vs=unique(list(vs)+[.985,1.02,1.86])
  for name,sgn in [('Outer',1),('Inner',-1)]:
   def skin(u,t,side,sgn=sgn):
    # Retract just the upper, visible liner; the opposite liner and the corrugation still run to the old cut.
    tt=t
    if i==0 and sgn==-1 and t>1.83:tt=t-min(1,(t-1.83)/.17)*seam_tear(u)/tip(i,u)
    if near and i==0 and sgn==-1 and abs(t-2)<1e-8:tt+=real_rag(u)/tip(i,u)
    p=pos(i,u,tt); k=thick(i,u,tt); n=nor(i,u,tt)
    p=p+n*score_press(i,u,tt)*(.19 if sgn==1 else 1.)
    # independently closed outer and inner kraft liners, not painted edge stripes
    offset=sgn*(k*.5-(.00024 if side else 0))
    return p+n*offset,uv(i,u,tt)
   shell(meshes[name],f'{name}_blank_{i}',us,vs,skin,sgn<0,refined_tip=near and i==0 and sgn==-1)
  # Continuous corrugated medium, explicitly visible inside the outer 5.6mm of the sheared flap tip;
  # hidden core away from inspection is not generated. Fine geometry only on near LOD.
  waves=round(le[i]/.0067); cus=unique(np.linspace(0,1,waves*6+1) if near else np.linspace(0,1,5))
  # Sample both actual triangulated inward liner faces, rather than the continuous design surface.
  # Otherwise rounded/nonlinear flaps can cut through true-wave crests between coarse liner stations.
  inner_pair={}
  def sheets(u,t):
   if (u,t) not in inner_pair:
    p=pos(i,u,t); off=nor(i,u,t)*(thick(i,u,t)*.5-.00024);inner_pair[u,t]=np.array([p-off,p+off])
   return inner_pair[u,t]
  def interpolated_liners(u,t):
   ix=min(len(us)-2,max(0,int(np.searchsorted(us,u,side='right'))-1));iy=min(len(vs)-2,max(0,int(np.searchsorted(vs,t,side='right'))-1))
   u0,u1=us[ix:ix+2];v0,v1=vs[iy:iy+2];x=(u-u0)/(u1-u0);y=(t-v0)/(v1-v0)
   a,b,c,d=sheets(u0,v0),sheets(u1,v0),sheets(u1,v1),sheets(u0,v1)
   return a*(1-x)+b*(x-y)+c*y if y<=x else a*(1-y)+c*x+d*(y-x)
  def core(u,v,side):
   span=.0056+(seam_tear(u)*1.24 if i==0 else 0.);t=2-v*span/max(.07,tip(i,u)); lo,hi=interpolated_liners(u,t); width=np.linalg.norm(hi-lo);nn=unit(hi-lo)
   if near:
    lift=(.5*width-.000103)*sin(2*pi*waves*u+.42)
    return (lo+hi)*.5+nn*(lift+(.000074 if side==0 else -.000074)),(u*waves/10,v)
   return (hi if side==0 else lo)+nn*(-.000018 if side==0 else .000018),(u*waves/10,v)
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
 shell(meshes['Tape'],'Torn_kraft_closure_tape',(np.linspace(0,1,15) if near else [0,.28,.73,1]),(unique([0,.25,.49,.502,.535,.565,.72,.86,.94,1]) if near else [0,.45,.50,.55,.84,1]),tape)
 for n,m in meshes.items():m.save(out/f'{tier}_{n}.obj')
 return {n:{'vertices':len(m.v),'triangles':len(m.f),'closed_parts':len(m.parts)} for n,m in meshes.items()}
if __name__=='__main__':
 summary={t:build(t) for t in ('Near','Far')};print(json.dumps(summary));(P/'proof'/'mesh-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
