"""Original register counter in-tray for imaginary civic office. Main formed floor, true pierced slots, bent wire sides, moulded nesting seats and original removable paper label, static environmental art. Metres in final geometry."""
from pathlib import Path
import math,json,hashlib
import numpy as np
from collections import defaultdict
base=Path(__file__).resolve().parents[1];out=base/'project/Map001/Props/C-BOX_CONTAINER-001/meshes';pi=math.pi
def norm(p):
 p=np.asarray(p,float);v=np.linalg.norm(p);assert v>1e-9;return p/v
class Solid:
 def __init__(s,name,role):s.name=name;s.role=role;s.v=[];s.f=[]
 def ring(s,pts):n=len(s.v);s.v+=np.asarray(pts,float).tolist();return list(range(n,len(s.v)))
 def tri(s,face):s.f.append(list(face))
 def quad(s,a,b,c,d):s.tri([a,b,c]);s.tri([a,c,d])
 def band(s,a,b):
  for i in range(len(a)):
   j=(i+1)%len(a);s.quad(a[i],a[j],b[j],b[i])
 def cap(s,r,ctr,rev):
  k=s.ring([ctr])[0]
  for i,a in enumerate(r):
   b=r[(i+1)%len(r)];s.tri([k,b,a]if rev else[k,a,b])
 def done(s):
  v=np.asarray(s.v);f=np.asarray(s.f);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
  if vol<0:f=f[:,::-1];vol=-vol
  k=np.unique(f);r=np.full(len(v),-1);r[k]=np.arange(len(k));s.v=v[k];s.f=r[f];assert vol>.001,(s.name,vol);return s
def cl(t):return max(0.,min(1.,float(t)))
def smooth(t):t=cl(t);return t*t*(3.-2.*t)
def rounded(depth,width,rad,arc,straight):
 # measured path around XZ rectangle; [front] has positive z, native Y up
 hx=width*.5;hz=depth*.5;cs=[((hx-rad,hz-rad),0),((-hx+rad,hz-rad),pi/2),((-hx+rad,-hz+rad),pi),((hx-rad,-hz+rad),1.5*pi)]
 pts=[]
 for i,(c,t0) in enumerate(cs):
  here=[]
  for j in range(arc+1):
   t=t0+pi/2*j/arc;here.append([c[0]+rad*math.cos(t),c[1]+rad*math.sin(t)])
  pts+=here;c2,t1=cs[(i+1)%4];end=np.array(here[-1]);nextstart=np.array([c2[0]+rad*math.cos(t1),c2[1]+rad*math.sin(t1)])
  n=straight[i]if isinstance(straight,list) else straight
  for j in range(1,n):pts.append((end+(nextstart-end)*j/n).tolist())
 return np.asarray(pts)
def floor_height(x,z):
 # Two formed lengthwise beads really raise the register above the central sheet.
 # Narrow constant bearing crown, soft bead shoulders, tapered interruptions at the ends.
 beadr=abs(abs(x)-55.5)
 b=(1-smooth((beadr-1.25)/4.9))*(1-smooth((abs(z)-93.5)/22.0))
 side=smooth((abs(x)-109.)/6.7);back=smooth((abs(z)-151.5)/5.35)
 return 11.60 + .98*b + 1.08*(1.-(1-side)*(1-back))
def floorpart(near):
 q=Solid('pressed_floor_two_true_open_slots_and_two_load_beads','coat')
 W,H=116.,157.;r=8.
 def hz(x):
  dx=max(abs(x)-(W-r),0);return H-r+math.sqrt(max(0,r*r-dx*dx))
 xs=set([-116,-115.7,-114.9,-113.,-111.,-108.,-101.,-97.,-72.,-66.,-63.,-61.7,-60.,-58.8,-56.8,-55.5,-54.2,-52.2,-50.8,-49.1,-47.8,-44.,-37.,-18.,0.])
 if not near:xs=set([-116,-115.15,-112.,-108.,-97.,-70.,-61.5,-57.7,-55.5,-53.3,-49.5,-25.,0.])
 xs|={-x for x in xs}
 nCap=8 if near else 4
 for center in [-85.,85.]:xs.update([center-7.5,center,center+7.5] if near else [center-7.5,center+7.5])
 # Width of template rect: 15mm; long axis endpoints ±75mm. Build patch by angular cap
 # mapping to semicircular slot edges. Physical bore remains clear in the finished mesh.
 zs=set([-157.,-156.7,-155.8,-154.,-152.5,-150.,-114.,-104.,-94.,-75.,0])
 if not near:zs=set([-157.,-155.3,-150.,-114.,-94.,-75.,0.])
 zs|={-z for z in zs};X=sorted(xs);Z=sorted(zs);N=len(Z);upper=[];lower=[]
 for x in X:
  for z0 in Z:
   z=hz(x)*z0/H;h=floor_height(x,z);edge=min(W-abs(x),hz(x)-abs(z));b=.19*max(0,1-edge/.60)**2
   upper.append([x,h-b,z]);lower.append([x,h-1.18+b,z])
 up=q.ring(upper);lo=q.ring(lower);holes=[]
 for cx in [-85.,85.]:holes.append([X.index(cx-7.5),X.index(cx+7.5),Z.index(-75.),Z.index(75.),cx])
 for i in range(len(X)-1):
  for j in range(N-1):
   if any(a<=i<b and c<=j<d for a,b,c,d,cx in holes):continue
   a=i*N+j;b=(i+1)*N+j;c=b+1;d=a+1;q.quad(up[a],up[b],up[c],up[d]);q.quad(lo[d],lo[c],lo[b],lo[a])
 # Native orientation along boundary of the XZ domain, with reverse lower surface.
 edge=[i*N for i in range(len(X))]+[(len(X)-1)*N+j for j in range(1,N)]+[i*N+N-1 for i in range(len(X)-2,-1,-1)]+[j for j in range(N-2,0,-1)]
 # Mesh above winds in X→Z; horizontal normal points −Y and will be globally reversed at completion.
 for k,a in enumerate(edge):
  b=edge[(k+1)%len(edge)];q.quad(up[b],up[a],lo[a],lo[b])
 # The curved hole cap subdivisions stay local. A transition to the coarser surrounding
 # formed sheet avoids extruding dozens of redundant vertex lines across flat steel.
 def join(A,B,reverse=False):
  # Two counterclockwise boundary loops share identical corner parameters in [0,4].
  # Triangulate the annulus without a hole or a T junction, despite unequal vertex counts.
  aa=A+[(4.,A[0][1])];bb=B+[(4.,B[0][1])];i=j=0
  while i<len(A)or j<len(B):
   ta=aa[i+1][0]if i<len(A)else 5.;tb=bb[j+1][0]if j<len(B)else 5.
   if abs(ta-tb)<1e-8:
    ts=[[aa[i][1],aa[i+1][1],bb[j+1][1]],[aa[i][1],bb[j+1][1],bb[j][1]]];i+=1;j+=1
   elif ta<tb:ts=[[aa[i][1],aa[i+1][1],bb[j][1]]];i+=1
   else:ts=[[aa[i][1],bb[j+1][1],bb[j][1]]];j+=1
   for tr in ts:q.tri(tr[::-1]if reverse else tr)
 def planejoin(A,B,flip):
  # Each convex-or-concave bridge sector is triangulated in its actual plane. This avoids a
  # long cap fan cutting across the curved lip when a sparse outer edge meets a finer semicircle.
  A=A+[(4.,A[0][1])];B=B+[(4.,B[0][1])]
  for section in range(4):
   poly=[i for t,i in A if section<=t<=section+1]+[i for t,i in B[::-1]if section<=t<=section+1]
   vs=np.asarray([[q.v[i][0],q.v[i][2]]for i in poly]);ii=list(range(len(poly)));cross=lambda a,b:a[0]*b[1]-a[1]*b[0]
   if sum(cross(a,b)for a,b in zip(vs,np.roll(vs,-1,axis=0)))<0:ii.reverse()
   tr=[]
   while len(ii)>3:
    for it,b in enumerate(ii):
     a=ii[it-1];c=ii[(it+1)%len(ii)];v0,v1,v2=vs[[a,b,c]]
     if cross(v1-v0,v2-v1)<1e-8:continue
     if any(cross(v1-v0,vs[t]-v0)>=-1e-8 and cross(v2-v1,vs[t]-v1)>=-1e-8 and cross(v0-v2,vs[t]-v2)>=-1e-8 for t in ii if t not in [a,b,c]):continue
     tr.append([poly[a],poly[b],poly[c]]);ii.pop(it);break
    else:raise ValueError('slot sector triangulation')
   tr.append([poly[i]for i in ii])
   for tri in tr:q.tri(tri[::-1] if flip else tri)
 for i0,i1,j0,j1,cx in holes:
  p0=[((X[i]-(cx-7.5))/15.,i*N+j0)for i in range(i0,i1)]+[(1+(Z[j]+75.)/150.,i1*N+j)for j in range(j0,j1)]+[(2+(cx+7.5-X[i])/15.,i*N+j1)for i in range(i1,i0,-1)]+[(3+(75.-Z[j])/150.,i0*N+j)for j in range(j1,j0,-1)]
  last=[(t,up[i]) for t,i in p0];params=[j/nCap for j in range(nCap)]+[1.,1.5]+[2+j/nCap for j in range(nCap)]+[3.,3.5]
  for rad,dy in [(3.65,0.),(3.32,-.17),(3.22,-.36),(3.22,-.85),(3.34,-1.05),(3.64,-1.18)]:
   pts=[]
   for t in params:
    if t<1.:
     ang=pi+t*pi;x=cx+rad*math.cos(ang);z=-64.+rad*math.sin(ang)
    elif t<2.:x=cx+rad;z=-64.+(t-1)*128
    elif t<3.:
     ang=(t-2.)*pi;x=cx+rad*math.cos(ang);z=64.+rad*math.sin(ang)
    else:x=cx-rad;z=64.-(t-3.)*128
    pts.append([x,floor_height(x,z)+dy,z])
   now=list(zip(params,q.ring(pts)))
   if dy==0.:planejoin(last,now,False)
   else:join(last,now)
   last=now
  planejoin([(t,lo[i])for t,i in p0],last,True)
 return q.done()
def tube(nm,role,path,radii,seg,closed):
 p=np.asarray(path,float);q=Solid(nm,role);rs=[];tans=[]
 for i,pt in enumerate(p):
  if closed:d=norm(p[(i+1)%len(p)]-p[(i-1)%len(p)])
  else:d=norm(p[min(len(p)-1,i+1)]-p[max(0,i-1)])
  tans.append(d)
 # Parallel-transported radial frame; centred relative to tangent, twist-minimizing along curved wire.
 d=tans[0];ref=np.array([0.,1.,0.]) if abs(d[1])<.90 else np.array([0.,0.,1.]);A=norm(ref-d*(ref@d));B=norm(np.cross(d,A))
 for i,(pt,t) in enumerate(zip(p,tans)):
  u=norm(A-t*(A@t));w=norm(np.cross(t,u));A=u;B=w;ri=radii if np.isscalar(radii)else radii[i]
  pts=[pt+ri*(u*math.cos(2*pi*k/seg)+w*math.sin(2*pi*k/seg))for k in range(seg)];rs.append(q.ring(pts))
 for a,b in zip(rs[:-1],rs[1:]):q.band(a,b)
 if closed:q.band(rs[-1],rs[0])
 else:q.cap(rs[0],p[0],True);q.cap(rs[-1],p[-1],False)
 return q.done()
def lathe(name,role,x,z,prof,n):
 q=Solid(name,role);rings=[]
 for rad,y in prof:rings.append(q.ring([[x+rad*math.cos(2*pi*h/n),y,z+rad*math.sin(2*pi*h/n)]for h in range(n)]))
 for a,b in zip(rings[:-1],rings[1:]):q.band(a,b)
 q.cap(rings[0],[x,prof[0][1],z],True);q.cap(rings[-1],[x,prof[-1][1],z],False)
 return q.done()
def top_h(x,z):
 # Lower front reach only, side/back rails remain high for documents.
 weight=smooth((z-126.)/17.0);middle=1-smooth((abs(x)-57.)/43.)
 return 72.1-38.2*weight*middle
def plate(name,role,outline,zs):
 q=Solid(name,role);r=[]
 for z in zs:r.append(q.ring([[x,y,z]for x,y in outline]))
 for a,b in zip(r[:-1],r[1:]):q.band(a,b)
 # Outlines used here are all convex rectangles with true edge bends, except separate folded channel.
 ctr=np.mean(outline,axis=0);q.cap(r[0],[*ctr,zs[0]],True);q.cap(r[-1],[*ctr,zs[-1]],False);return q.done()
def whole(near):
 part=[floorpart(near)];cs=8 if near else 6
 for name,wi,de,ra,seg in [('continuous_top_wire_with_front_hand_cut',239.5,323.0,2.25,10 if near else 7),('lower_retaining_wire',234.7,317.0,1.60,8 if near else 6)]:
  fronts=(26 if near else 16) if name.startswith('continuous') else (14 if near else 8)
  pp=rounded(de,wi,12.0,6 if near else 4,[fronts,2,2,2]if near else[fronts,1,1,1])
  yy=[top_h(x,z) if name.startswith('continuous') else(25.7-5.8*smooth((z-126)/17)*(1-smooth((abs(x)-62)/39)))for x,z in pp]
  part.append(tube(name,'coat',[[x,y,z]for (x,z),y in zip(pp,yy)],ra,seg,True))
 # Each continuous bent wire runs along the outside of the coated pan and into an upper rim.
 # The foot and top wire joints are inside the shell/rails instead of floating ornamental sticks.
 for side in [-1.,1.]:
  for k,z in enumerate([-131.,-86.,-42.,3.,49.,93.,132.]):
   top=top_h(side*119.75,z);a=side;pts=[[a*113.8,11.25,z-4.],[a*115.8,12.4,z-3.9],[a*116.6,15.4,z-3.55],[a*117.2,25.5,z-2.8],[a*118.7,top-6.8,z-.6],[a*119.75,top-.1,z]]
   part.append(tube(('left' if side<0 else 'right')+'_formed_upright_%02d'%(k+1),'coat',pts,1.48,cs,False))
 for k,x in enumerate([-93.,-55.,-18.,19.,57.,94.]):
  pts=[[x-3.,11.2,-154.5],[x-2.8,13.4,-156.4],[x-2.7,25.7,-158.5],[x-.6,64.8,-161.2],[x,72.,-161.5]]
  part.append(tube('rear_formed_upright_%02d'%(k+1),'coat',pts,1.48,cs,False))
 for k,x in enumerate([-97.,-75.,-45.,-13.,21.,48.2,75.8,98.]):
  hi=top_h(x,161.5);pts=[[x,11.1,154.8],[x,13.,156.6],[x,20.8,158.3],[x,hi-.5,161.5]]
  part.append(tube('front_short_form_%02d'%(k+1),'coat',pts,1.35,cs,False))
 # Four matching, actually nesting cup/pins at exactly the same horizontal coordinates in each tray.
 for si,x in enumerate([-110.,110.]):
  for sj,z in enumerate([-151.,151.]):
   stem=('left' if si==0 else 'right')+('_back'if sj==0 else '_front')
   part.append(lathe(stem+'_soft_stack_foot','foot',x,z,[(3.70,0.),(4.16,.25),(4.42,1.),(5.0,4.60),(5.38,4.80),(7.74,4.80),(8.05,5.12),(8.20,7.14),(7.40,8.02),(6.05,8.10),(6.05,11.9)],24 if near else 12))
   # Solid open cup with genuine blind inner floor and outward return; ornamental feet seat onto
   # the annular rim of a second tray at exactly 70.4mm vertical instance pitch.
   part.append(lathe(stem+'_nest_receiver','nest',x,z,[(5.72,66.0),(7.52,67.42),(8.55,68.38),(8.55,74.47),(8.28,75.2),(6.55,75.2),(6.20,74.76),(5.98,70.0),(5.72,69.84)],24 if near else 12))
 # Stamped label channel half-laps onto the front wire; a real recessed card is held behind two
 # bent upper/lower lips. Original insert separate from its dark mounting plate.
 part.append(plate('civic_label_carrier','coat',[(44.,23.8),(79.2,23.8),(80.,24.65),(80.,36.1),(79.2,37.1),(44.,37.1),(43.1,36.1),(43.1,24.65)],[163.25,164.00]))
 part.append(plate('paper_label_insert','label',[(45.3,25.06),(77.9,25.06),(77.9,35.85),(45.3,35.85)],[163.98,164.33]))
 for nx in [48.2,75.8]:
  part.append(plate('formed_card_join_'+str(int(nx)),'coat',[(nx-1.42,27.2),(nx+1.42,27.2),(nx+1.42,30.8),(nx-1.42,30.8)],[158.8,163.5]))
 for title,y,sgn in [('lower',24.55,1),('upper',36.55,-1)]:
  q=Solid('formed_'+title+'_label_lip','nest');profile=[(y-.33*sgn,163.42),(y-.35*sgn,164.87),(y+.0*sgn,165.24),(y+1.12*sgn,165.24),(y+1.12*sgn,164.76),(y+.56*sgn,164.72),(y+.45*sgn,163.42)]
  # Cross-section is slightly concave; bridge a real folded strip and triangulate its two end caps.
  pp=[]
  for x in [43.6,79.45]:pp.append(q.ring([[x,a,b]for a,b in profile]))
  q.band(pp[0],pp[1])
  # Explicit fan only for the narrow L-shaped section, triangulated from point 5 inside the folded bar.
  for ids,rev in [(pp[0],True),(pp[1],False)]:
   for ii in [(0,1,5),(0,5,6),(1,2,5),(2,3,5),(3,4,5)]:
    cc=[ids[i]for i in ii];q.tri(cc[::-1]if rev else cc)
  part.append(q.done())
 return part
def coords(v,n,part):
 x,y,z=v;ax=np.argmax(abs(n));r=part.role
 if r=='label':
  u=(x-44.0)/36 if ax!=0 else (z-163.5)/2.3
  t=(y-24)/13. if ax!=1 else (z-163.5)/2.3
  return (.868+.120*u,.03+.94*t)
 if r=='foot':
  a=(x+125)/250 if ax!=0 else (z+165)/330;b=(z+165)/330 if ax==1 else y/80
  return (.746+.051*a,.03+.94*b)
 if r=='nest':
  a=(x+125)/250 if ax!=0 else (z+165)/330;b=(z+165)/330 if ax==1 else y/80
  return (.805+.054*a,.03+.94*b)
 if part.name.startswith('pressed_floor') and n[1]>.45:
  return (.008+.610*(x+119)/238,.022+.956*(z+160)/320.)
 a=(x+125)/250 if ax!=0 else (z+165)/330;b=(z+165)/330 if ax==1 else y/80
 return (.628+.108*a,.032+.936*b)
def save(near):
 parts=whole(near);vs=[];ts=[];ns=[];ti={};ni={};gr=[];metrics={}
 def idx(d,ls,v):
  v=tuple(np.round(v,7))
  if v not in d:d[v]=len(ls)+1;ls.append(v)
  return d[v]
 for part in parts:
  v=part.v;f=part.f;ofs=len(vs)+1;vs+=v.tolist();norms=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);lens=np.linalg.norm(norms,axis=1);assert lens.min()>1e-6,(part.name,lens.min())
  fn=norms/lens[:,None];adj=defaultdict(list)
  for j,face in enumerate(f):
   for k,i in enumerate(face):
    a=norm(v[face[k-1]]-v[i]);c=norm(v[face[(k+1)%3]]-v[i]);adj[i].append((j,math.acos(np.clip(a@c,-1,1))))
  fs=[]
  for j,face in enumerate(f):
   cs=[]
   for i in face:
    # Smooth tube/rounded returned edges; keep broad stamped sheet and card face truly planar.
    n=norm(sum(fn[q]*w for q,w in adj[i]if fn[q]@fn[j]>.75))
    if np.max(abs(fn[j]))>.999999 and (part.name.startswith('pressed')or part.role=='label'):n=fn[j]
    cs.append((i+ofs,idx(ti,ts,coords(v[i],fn[j],part)),idx(ni,ns,n)))
   fs.append(cs)
  gr.append((part.name,fs));metrics[part.name]={'triangles':len(f),'bounds_mm':[v.min(0).round(4).tolist(),v.max(0).round(4).tolist()]}
 tier='Near'if near else'Far';path=out/('SM_Registry_InTray_'+tier+'.obj')
 with path.open('w',newline='\n')as fp:
  fp.write('# Original on-desk registry tray. Metres; Y up. Native editable source.\no Registry_InTray_'+tier+'\n')
  for v in np.asarray(vs)*.001:fp.write('v %.8f %.8f %.8f\n'%tuple(v))
  for t in ts:fp.write('vt %.7f %.7f\n'%t)
  for n in ns:fp.write('vn %.7f %.7f %.7f\n'%n)
  for group,fs in gr:
   fp.write('# part '+group+'\n')
   for cs in fs:fp.write('f '+' '.join('%d/%d/%d'%v for v in cs)+'\n')
 return {'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'tris':sum(x['triangles']for x in metrics.values()),'parts':metrics,'bounds_mm':[np.min(vs,axis=0).round(5).tolist(),np.max(vs,axis=0).round(5).tolist()]}
if __name__=='__main__':
 result={k:save(v)for k,v in [('Near',True),('Far',False)]};(base/'proof/geometry.json').write_text(json.dumps(result,indent=2)+'\n');print({k:(a['tris'],a['bytes'],len(a['parts']),a['bounds_mm'])for k,a in result.items()})
