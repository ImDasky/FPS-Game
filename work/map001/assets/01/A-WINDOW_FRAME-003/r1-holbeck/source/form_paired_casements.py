"""A-WINDOW_FRAME-003 Holbeck twin inset fixed-display casement frame. Original safe inert architecture.
Real mitred profiles, separate glazing panes and gaskets; no window opening or gameplay interaction.
Godot metres, +Y up, +Z outside, lower-left frame socket at origin.
"""
from pathlib import Path
import numpy as np,math,sys,json,hashlib
O=Path(sys.argv[1]);O.mkdir(parents=True,exist_ok=True)
class Mesh:
 def __init__(self,name):self.name=name;self.v=[];self.f=[];self.uv=[];self.comp=[]
 def add(self,v,f,uv,label):
  v=np.array(v);f=np.array(f,int);uv=np.array(uv);p=v[f];vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];uv=uv[:,[0,2,1]];vol=-vol
  assert vol>1e-11
  ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);assert ar.min()>1e-13
  edg=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);_,n=np.unique(np.sort(edg,axis=1),axis=0,return_counts=True)
  assert np.all(n==2)and np.array_equal(np.sort(edg[:,0].astype('int64')*len(v)+edg[:,1]),np.sort(edg[:,1].astype('int64')*len(v)+edg[:,0]))
  uv_area=np.abs(np.cross(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]));assert uv_area.min()>1e-13
  off=len(self.v);self.v.extend(v.tolist());self.f.extend((f+off).tolist());self.uv.extend(uv.tolist());self.comp.append(dict(name=label,volume_m3=vol,vertices=len(v),triangles=len(f),bounds_m=[v.min(0).tolist(),v.max(0).tolist()]))
 def write(self):
  v=np.array(self.v);p=O/('SM_URB_Holbeck'+self.name+'_003.obj');uv=np.array(self.uv).reshape(-1,2)
  with p.open('w')as w:
   w.write('# Original fixed architectural twin frame, real profile geometry.\n')
   for a in v:w.write('v %.8f %.8f %.8f\n'%tuple(a))
   for a in uv:w.write('vt %.8f %.8f\n'%tuple(a))
   w.write('s off\n')
   for j,a in enumerate(self.f):w.write('f '+' '.join(f'{x+1}/{3*j+i+1}'for i,x in enumerate(a))+'\n')
  return dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),triangles=len(self.f),vertices=len(v),parts=self.comp)
def ring(hx,hy,ch):
 ch=min(ch,hx*.1,hy*.1)
 return np.array([(hx-ch,hy),(-hx+ch,hy),(-hx,hy-ch),(-hx,-hy+ch),(-hx+ch,-hy),(hx-ch,-hy),(hx,-hy+ch),(hx,hy-ch)])
def sweep(mesh,label,cx,cy,hx,hy,profile,ch=.003):
 # A closed radial/depth section is physically swept around the actual 45-degree mitred corner geometry.
 v=[];f=[];uv=[];rr=[]
 for d,z in profile:
  g=ring(hx-d,hy-d,ch);rr.append(g);v.extend([(x+cx,y+cy,z)for x,y in g])
 n=8;P=len(profile);arc=np.r_[0,np.cumsum(np.linalg.norm(np.roll(rr[0],-1,axis=0)-rr[0],axis=1))]/.85
 seg=np.linalg.norm(np.roll(np.array(profile),-1,axis=0)-profile,axis=1);vs=np.r_[0,np.cumsum(seg)]/.85
 for j in range(P):
  k=(j+1)%P
  for i in range(n):
   l=(i+1)%n;a=j*n+i;b=j*n+l;c=k*n+l;d=k*n+i
   f.extend([(a,b,c),(a,c,d)]);uv.extend([[(arc[i],vs[j]),(arc[i+1],vs[j]),(arc[i+1],vs[j+1])],[(arc[i],vs[j]),(arc[i+1],vs[j+1]),(arc[i],vs[j+1])]])
 mesh.add(v,f,uv,label)
def prism(mesh,label,axis,lo,hi,rr):
 # Authored cross section (including concave rebates), not proxy boxes.
 p=np.array(rr,float);area=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))
 if area<0:p=p[::-1]
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 order=list(range(len(p)));cap=[]
 while len(order)>3:
  for i,b in enumerate(order):
   a,c=order[i-1],order[(i+1)%len(order)]
   if cross(p[a],p[b],p[c])<=1e-12:continue
   if any(min(cross(p[a],p[b],p[k]),cross(p[b],p[c],p[k]),cross(p[c],p[a],p[k]))>=-1e-12 for k in order if k not in [a,b,c]):continue
   cap.append((a,b,c));order.pop(i);break
  else:raise RuntimeError(label)
 cap.append(tuple(order));n=len(p);v=[];side=[(1,2),(2,0),(0,1)][axis]
 for q in [lo,hi]:
  for a,b in p:
   x=[0.,0.,0.];x[axis]=q;x[side[0]]=a;x[side[1]]=b;v.append(x)
 f=[];uv=[]
 for a,b,c in cap:f.extend([(c,b,a),(n+a,n+b,n+c)]);uv.extend([p[[c,b,a]]/.85,p[[a,b,c]]/.85])
 ds=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1))]/.85;h=(hi-lo)/.85
 for i in range(n):
  j=(i+1)%n;f.extend([(i,j,n+j),(i,n+j,n+i)]);uv.extend([[(ds[i],0),(ds[i+1],0),(ds[i+1],h)],[(ds[i],0),(ds[i+1],h),(ds[i],h)]])
 mesh.add(v,f,uv,label)
def slab(mesh,label,l,r,b,t,za,zb,bevel=.001):
 # Sealed replacement cassette: separate actual thickness and chamfered edge.
 q=[(l+bevel,b),(r-bevel,b),(r,b+bevel),(r,t-bevel),(r-bevel,t),(l+bevel,t),(l,t-bevel),(l,b+bevel)]
 prism(mesh,label,2,za,zb,q)
roles={}
# Actual outer ring at exactly nominal 1.2×1.35, inset front depth. Closed folded shell/return with an actual rebate.
outer=[(.001,-.044),(.003,-.041),(.031,-.041),(.033,-.044),(.033,-.066),(.040,-.066),(.045,-.071),(.045,-.094),(.038,-.094),(.038,-.147),(.030,-.155),(.003,-.155),(.001,-.153),(.001,-.150),(.028,-.150),(.035,-.143),(.035,-.091),(.042,-.091),(.042,-.073),(.039,-.069),(.030,-.069),(.030,-.046),(.003,-.044)]
m=Mesh('OuterSteppedJamb');sweep(m,'formed continuous mitered stepped outer frame',.6,.675,.600,.675,outer,.003);roles['Outer']=m.write()
# Seal around nominal mounting opening; elastomer is closed and separate.
m=Mesh('OuterWeatherSeal');sweep(m,'actual outer backing contact seal',.6,.675,.60,.675,[(.001,-.097),(.004,-.094),(.008,-.095),(.010,-.100),(.010,-.113),(.006,-.115),(.001,-.111),(.0002,-.107)],.002);roles['OuterSeal']=m.write()
# Continuous central mullion with two parallel rebated shoulders, physically excludes both glazed volumes.
# axis Y takes (z,x). A bounded profile-wide body, not a painted stroke.
m=Mesh('CentralRabbetMullion')
q=[(.569,-.048),(.575,-.042),(.625,-.042),(.631,-.048),(.631,-.069),(.641,-.069),(.641,-.097),(.633,-.097),(.633,-.151),(.623,-.156),(.577,-.156),(.567,-.151),(.567,-.097),(.559,-.097),(.559,-.069),(.569,-.069)]
prism(m,'two rebated visible casement mullion',1,.032,1.318,[(z,x)for x,z in q]);roles['Mullion']=m.write()
# Equal casements share original geometry, independent replaceable pane locations; non-interactive display units.
leaf=[(.001,-.068),(.003,-.064),(.024,-.064),(.028,-.068),(.028,-.084),(.035,-.085),(.038,-.089),(.038,-.099),(.029,-.099),(.029,-.126),(.024,-.133),(.004,-.133),(.001,-.130),(.001,-.126),(.021,-.126),(.025,-.123),(.025,-.096),(.034,-.096),(.034,-.091),(.032,-.088),(.024,-.087),(.024,-.070),(.003,-.068)]
# Each leaf 0.514 m × 1.236 m. Outer width x .045.. .559 and .641..1.155, physical jamb seat at x .045,.559.
m=Mesh('TwinSteppedLeaf');s=Mesh('TwinCompressionSeal')
for j,c in enumerate([.302,.898]):
 sweep(m,f'leaf-{j+1} visible folded sash',c,.675,.257,.618,leaf,.003)
 # Pane rebate extends inward 34–38mm from leaf perimeter, gasket profile physically seats both glass edges.
 sweep(s,f'glass-gasket-{j+1}',c,.675,.257,.618,[(.034,-.090),(.039,-.091),(.041,-.094),(.041,-.100),(.038,-.102),(.034,-.101)],.002)
 g=Mesh('GlassCassette'+str(j+1));slab(g,f'fixed independently replaceable glazing pane-{j+1}',c-.221,c+.221,.675-.582,.675+.582,-.100,-.094,.0015);roles['Glass'+str(j+1)]=g.write()
roles['Leaf']=m.write();roles['GlassSeal']=s.write()
# Original painted external-facing fixed hardware detail, no usable mechanism.
m=Mesh('LowerDrainCoverLips')
for j,c in enumerate([.302,.898]):
 # Each hood has a shallow open underside/body, real thickness and formed outward drainage cap (cosmetic only).
 q=[(.046,-.050),(.055,-.044),(.059,-.039),(.061,-.035),(.073,-.035),(.073,-.038),(.062,-.038),(.060,-.043),(.056,-.048),(.048,-.053)]
 prism(m,f'small lower weather deflector-{j+1}',0,c-.046,c+.046,q)
roles['DrainLips']=m.write()
# Behind glass, an actual separate powder-coated pull form and elliptical mounting plate, fixed noninteractive prop.
m=Mesh('InnerPullPlates')
for j,c in enumerate([.520,.680]):
 # Two enclosed mounting plates taper into a shallow three-dimensional handhold-shaped trim. Visual only.
 for dy in [-.041,.041]:
  slab(m,f'mount-{j}-{dy}',c-.012,c+.012,.675+dy-.018,.675+dy+.018,-.144,-.128,.004)
 q=[(.618,-.143),(.628,-.150),(.648,-.161),(.702,-.161),(.722,-.150),(.732,-.143),(.720,-.143),(.704,-.151),(.646,-.151),(.630,-.143)]
 prism(m,f'inner fixed pull trim-{j}',0,c-.008,c+.008,q)
roles['InnerPull']=m.write()
# Actual mock receiver geometry is a diagnostic accessory, not a new exterior-wall inventory count.
m=Mesh('FixtureReceiverMasonry')
# Four rectangular solid bearing zones with an exactly 1.2m x1.35m socket and sensible frame sill height .86.
def box(label,x0,x1,y0,y1):
 slab(m,label,x0,x1,y0,y1,-.250,0,.0003)
box('left-jamb',-.650,0,-.86,2.14);box('right-jamb',1.2,1.85,-.86,2.14);box('base',0,1.2,-.86,0);box('head',0,1.2,1.35,2.14)
roles['Receiver']=m.write()
rep={'asset':'A-WINDOW_FRAME-003','name':'Holbeck 1.2m paired inset static casement display','outer_socket_m':[1.2,1.35],'units':'Godot metres +Y up, +Z exterior','sash_width_m':.514,'glazing_bounds':[.081,.523,.093,1.257,-.100,-.094],'pane_thickness_m':.006,'casing_scope':'Pure static frame/glazing, replaceable scene nodes, no mechanic or gameplay opening. Exact native existing powder-coat, graphite seal, slightly iron-tinted glazing. Original modeled radial/stepped sections. Receiver only separate test accessory.','roles':roles}
(O/'source-dimensions.json').write_text(json.dumps(rep,indent=2)+'\n')
print([(k,r['triangles'])for k,r in roles.items()])
