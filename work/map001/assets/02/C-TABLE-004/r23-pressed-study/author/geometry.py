"""Tressa C-TABLE-004 new R2 recovery: editable original compact game furnishing.
The retired R1 bytes are unknown. Millimetre-parameterized forms export in Godot metres (+Y up).
No commercial-game content, structural ratings or real equipment specifications."""
from pathlib import Path
from collections import defaultdict
import json,math,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'production/Map001/Props/C-TABLE-004/meshes'
ROLES=['tray','frame','zinc','rubber']
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def slerp(a,b,t):return a+(b-a)*t
class Part:
 def __init__(self,n,role):self.n=n;self.role=role;self.v=[];self.f=[]
 def add(self,p):self.v.append(np.asarray(p,dtype=float));return len(self.v)-1
 def tri(self,a,b,c):self.f.append((a,b,c))
 def connect(self,L,R):
  if len(L)==1:
   for i in range(len(R)):self.tri(L[0],R[(i+1)%len(R)],R[i])
  elif len(R)==1:
   for i in range(len(L)):self.tri(L[i],L[(i+1)%len(L)],R[0])
  else:
   assert len(L)==len(R);n=len(L)
   for i in range(n):
    j=(i+1)%n;self.tri(L[i],L[j],R[j]);self.tri(L[i],R[j],R[i])
 def audit(self):
  v=np.asarray(self.v,dtype=float)*.001;f=np.asarray(self.f,dtype=int);assert np.isfinite(v).all()
  tris=v[f];cross=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]);mag=np.linalg.norm(cross,axis=1)
  assert mag.min()>1e-13,(self.n,'degenerate',mag.min())
  vol=(tris[:,0]*np.cross(tris[:,1],tris[:,2])).sum()/6
  if vol<0:f=f[:,[0,2,1]];cross=-cross;vol=-vol
  edges=defaultdict(list)
  for face in f:
   for a,b in zip(face,np.roll(face,-1)):edges[tuple(sorted((int(a),int(b))))].append(a<b)
  assert all(len(k)==2 and k[0]!=k[1] for k in edges.values()),self.n+' not consistently closed'
  assert vol>1e-12
  return v,f,cross/np.linalg.norm(cross,axis=1)[:,None],{'faces':len(f),'volume_cm3':vol*1e6,'bounds_m':[v.min(0).tolist(),v.max(0).tolist()],'closed_manifold_edges':len(edges)}
def lathe(name,role,profile,segments,mapper=None):
 p=Part(name,role);rings=[];conv=mapper if mapper is not None else lambda q:q
 for rad,y in profile:
  ring=[p.add(conv([0,y,0]))] if rad==0 else [p.add(conv([rad*math.cos(i*math.tau/segments),y,rad*math.sin(i*math.tau/segments)]))for i in range(segments)];rings.append(ring)
 for i in range(len(rings)-1):p.connect(rings[i],rings[i+1])
 if len(rings[0])!=1 or len(rings[-1])!=1:p.connect(rings[-1],rings[0])
 return p
# A folded physical sheet, including both sides of the rolled U. At y496mm the nominal air between inner vertical faces is 2.70mm.
def tray_profile(far):
 # A single shallow, pressed annulus 241–255mm from centre, not random distress. Interior working plane, external rim and structural fixtures stay fixed. Reverse underside follows the same rise; this is a physical raised bead, not a painted ring.
 sample=np.linspace(241.,255.,5 if far else 9)
 bead=[(float(x),.56*(1.-math.cos(math.tau*(x-241.)/14.))) for x in sample]
 profile=[(0,505.2),(180,505.2)]+[(x,505.2+b)for x,b in bead]+[(257.55,505.2)]
 k=3 if far else 5
 for t in np.linspace(0,math.pi/2,k+1)[1:]:profile.append((257.55+2.8*math.sin(t),502.4+2.8*math.cos(t)))
 profile.append((260.35,495.5))
 for t in np.linspace(0,-math.pi,2*k+1)[1:]:profile.append((258+2.35*math.cos(t),495.5+2.35*math.sin(t)))
 profile.append((255.65,497.4))
 for t in np.linspace(math.pi,0,k+1)[1:]:profile.append((256.15+.5*math.cos(t),497.4+.5*math.sin(t)))
 profile.append((256.65,495.5))
 for t in np.linspace(-math.pi,0,2*k+1)[1:]:profile.append((258+1.35*math.cos(t),495.5+1.35*math.sin(t)))
 profile.append((259.35,502.4))
 for t in np.linspace(math.pi/2,0,k+1)[1:]:profile.append((257.55+1.8*math.sin(t),502.4+1.8*math.cos(t)))
 profile+= [(x,504.2+b)for x,b in reversed(bead)]+[(180,504.2),(0,504.2)];return profile
def basis(i):
 t=i*math.tau/3+.18
 return np.array([math.cos(t),0,math.sin(t)]),np.array([0,1,0]),np.array([-math.sin(t),0,math.cos(t)])
def loc(i,r,y,t):
 R,U,T=basis(i);return R*r+U*y+T*t
def cubic(p0,p1,p2,p3,n):
 p0,p1,p2,p3=map(np.asarray,[p0,p1,p2,p3])
 return [(1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3 for t in np.linspace(0.,1.,n+1)]
def ctrline(far):
 k=3 if far else 8
 segments=[((217,7,13),(215,52,12.4),(194,286,8.2),(188,365,6)),((188,365,6),(183.5,423,4.2),(186,455,3),(173,471,.8)),((173,471,.8),(165.4,480.4,0),(156,487.1,0),(148,487.1,0)),((148,487.1,0),(139,487.1,0),(119,487.1,0),(100,487.1,0))]
 pts=[]
 for si,ss in enumerate(segments):pts.extend(cubic(*ss,k)[0 if si==0 else 1:])
 return np.asarray(pts)
def tube(i,far):
 p=Part('continuous_bent_tubular_leg_'+str(i+1),'frame');R,U,T=basis(i);local=ctrline(far);cent=np.asarray([loc(i,*q)for q in local]);n=10 if far else 20
 frames=[]
 for j,c in enumerate(cent):
  dr=cent[min(len(cent)-1,j+1)]-cent[max(0,j-1)];dr/=np.linalg.norm(dr);e=T-dr*(T@dr);e/=np.linalg.norm(e);f=np.cross(dr,e);frames.append((e,f))
 def ring(j,rad):
  c=cent[j];e,f=frames[j];return [p.add(c+rad*(math.cos(q*math.tau/n)*e+math.sin(q*math.tau/n)*f))for q in range(n)]
 # Both real walls. Annular ends connect without fake caps.
 rings=[ring(j,8.20)for j in range(len(cent))]+[ring(j,6.50)for j in reversed(range(len(cent)))]
 for j in range(len(rings)):p.connect(rings[j],rings[(j+1)%len(rings)])
 return p
def roundrect_rad(du,dv,half_w,bottom,top,rounding):
 # Radius from bore centre to the rounded outer shoulder. Flat journal seat top, not a solid bounding box.
 mid=(top+bottom)*.5;half_h=(top-bottom)*.5
 def dist(r):
  x=abs(du*r)-half_w+rounding;y=abs(dv*r-mid)-half_h+rounding
  return math.hypot(max(x,0),max(y,0))+min(max(x,y),0)-rounding
 a,b=0.,58.
 for _ in range(32):
  m=(a+b)*.5
  if dist(m)>0:b=m
  else:a=m
 return (a+b)*.5
def sleeve(i,far):
 p=Part('formed_bearing_collar_'+str(i+1),'frame');n=20 if far else 48;arr=[];cy=487.1
 # Exact 16.6 mm cylindrical OPEN bore from radial 113 to 143; tube OD16.4. Mount top y504.2.
 for dist,bevel,hole in [(113,1.,False),(114,0,False),(142,0,False),(143,1,False),(143,0,True),(141.8,-.35,True),(114.2,-.35,True),(113,0,True)]:
  ring=[]
  for j in range(n):
   a=j*math.tau/n;du,dv=math.cos(a),math.sin(a)
   rr=(8.65+bevel)if hole else roundrect_rad(du,dv,15.8-bevel,-10.15+bevel,17.10-bevel,3.1)
   ring.append(p.add(loc(i,dist,cy+rr*dv,rr*du)))
  arr.append(ring)
 for j in range(len(arr)):p.connect(arr[j],arr[(j+1)%len(arr)])
 return p
def bary_foot(i):
 L=ctrline(False);t=(loc(i,*L[1])-loc(i,*L[0]));return t/np.linalg.norm(t)
def foot(i,far):
 # The rubber shoe bridges an angled tube end; its sole stays horizontal and actually meets y=0.
 pos=loc(i,217,0,13);R,U,T=basis(i)
 return lathe('pressed_rubber_foot_'+str(i+1),'rubber',[(0,0),(7.00,0),(9.38,.62),(10.1,1.55),(10.20,2.4),(10.15,5.65),(9.8,6.35),(8.23,6.75),(8.18,7.84),(6.32,7.84),(6.32,16.7),(5.9,17.4),(0,17.4)],12 if far else 24,lambda v:pos+R*v[0]+U*v[1]+T*v[2])
def terminal(i,far):
 # A light black press-in ring plug caps the otherwise exposed end of the inner horizontal leg.
 R,U,T=basis(i)
 return lathe('inboard_tube_plug_'+str(i+1),'rubber',[(0,-.82),(6.7,-.82),(7.95,-.48),(8.16,0),(6.28,.50),(6.28,5.4),(0,5.4)],10 if far else 20,lambda v:loc(i,100+v[1],487.1+v[2],v[0]))
def ear(i,sgn,far):
 # Welded ears partly overlap the cast neck by design; the upper plane sits flush to tray underside.
 u=20.7*sgn
 return lathe('welded_countersunk_ear_'+str(i+1)+'_'+('L' if sgn<0 else 'R'),'frame',[(2.25,504.2),(8.45,504.2),(9.0,503.8),(9.25,503.1),(9.25,500.75),(8.8,500.05),(4.3,500.05),(2.25,502.18)],12 if far else 28,lambda v:loc(i,128+v[0],v[1],u+v[2]))
def screw(i,sgn,far):
 # Geometric open six-lobed socket on the UNDERSIDE; the top is not perforated by the screw. Each head has a real inner wall.
 p=Part('recessed_captive_head_'+str(i+1)+'_'+('L' if sgn<0 else 'R'),'zinc');n=12 if far else 36;u=20.7*sgn;phase=.37*i+sgn*.09
 rings=[]
 for radius,y,form in [(0,501.65,'s'),(1.36,501.65,'lobes'),(1.43,501.53,'lobes'),(1.62,499.64,'lobes'),(1.77,499.48,'lobes'),(3.51,499.48,'s'),(3.82,499.77,'s'),(3.94,500.16,'s'),(2.0,502.18,'s'),(2.0,503.8,'s'),(0,503.8,'s')]:
  ring=[]
  for j in range(1 if radius==0 else n):
   a=j*math.tau/n;rr=radius*(1+.14*math.cos(6*(a+phase)))if form=='lobes' else radius
   # R2.1: measured R2 countersinks held 0.233–0.264 mm radial air. Slide only the six independently authored heads axially, without enlarging any ear or touching the unperforated top.
   ring.append(p.add(loc(i,128+rr*math.cos(a),y+.265,u+rr*math.sin(a))))
  rings.append(ring)
 for j in range(len(rings)-1):p.connect(rings[j],rings[j+1])
 return p
def pieces(far):
 p=[lathe('spun_top_with_double_sided_rolled_return','tray',tray_profile(far),44 if far else 128)]
 for i in range(3):p+=[tube(i,far),sleeve(i,far),foot(i,far),terminal(i,far)];p.extend(ear(i,s,far) for s in (-1,1));p.extend(screw(i,s,far) for s in (-1,1))
 return p
def save(tier,parts):
 records=[];stats={};OUT.mkdir(parents=True,exist_ok=True)
 for role in ROLES:
  v0=[];uv={};norm={};faces=[];sumt=0
  for pp in [p for p in parts if p.role==role]:
   v,f,ns,r=pp.audit();r['component']=pp.n;r['role']=role;records.append(r);adj=defaultdict(list)
   for fi,face in enumerate(f):
    for vi in face:adj[int(vi)].append(fi)
   off=len(v0);v0.extend(v);corners=[];goal={'tray':.175,'frame':.12,'rubber':.055,'zinc':.045}[role]
   for fi,face in enumerate(f):
    edge=ns[fi];dominant=int(np.argmax(np.abs(edge)));axes=((2,1),(0,2),(0,1))[dominant]
    group=[]
    for vi in face:
     p=v[vi];near=ns[adj[int(vi)]];nv=near[(near@edge)>.72].sum(0);nv/=np.linalg.norm(nv)
     u=(round(float(p[axes[0]]/goal),6),round(float(p[axes[1]]/goal),6))
     n=tuple(round(float(x),6)for x in nv)
     if u not in uv:uv[u]=len(uv)+1
     if n not in norm:norm[n]=len(norm)+1
     group.append((off+int(vi)+1,uv[u],norm[n]))
    corners.append(group)
   faces.append((pp.n,corners));sumt+=len(f)
  lines=['# Tressa R2 recovery, original editable furniture; metre-local OBJ: '+role];lines+=['v %.7f %.7f %.7f'%tuple(pt)for pt in v0];lines+=['vt %.6f %.6f'%t for t in uv];lines+=['vn %.6f %.6f %.6f'%t for t in norm]
  for label,ff in faces:
   lines.append('# component '+label);lines+=['f '+' '.join('%d/%d/%d'%corner for corner in tris)for tris in ff]
  dest=OUT/f'SM_Tressa_R2_{role}_{tier}.obj';dest.write_text('\n'.join(lines)+'\n');stats[role]={'bytes':dest.stat().st_size,'sha256':h(dest),'triangles':sumt}
 return {'tier':tier,'parts':records,'exports':stats,'triangles':sum(s['triangles']for s in stats.values())}
if __name__=='__main__':
 Q=ROOT/'proof';Q.mkdir(exist_ok=True);x=[save('Near',pieces(False)),save('Far',pieces(True))];result={'asset':'C-TABLE-004 Tressa explicitly new R2 recovery, not the missing 39-file R1','axis':'Y up, metres, pivot centre at finished floor','artwork':'Original formed-steel compact civilian furnishing. No third party meshes or textures.','tiers':x};(Q/'source-geometry.json').write_text(json.dumps(result,indent=2)+'\n');print([(a['tier'],a['triangles'],len(a['parts']))for a in x])
