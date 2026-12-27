"""A-WALL-005 Sablewick shopfront R4: new original editable 4m + short return glazed listel, not recovered R3b.
Every bar has moulded ogee/cavetto section and positive thickness. The corner is one uncut swept kiln piece that
genuinely wraps a 160mm masonry corner, rather than two overlapping boxes or a normal-mapped painted strip.
Mating faces are perpendicular to measured developed length. Finish atlas selects different registered windows per unit."""
from pathlib import Path
import math,sys,json,hashlib,bisect
src,out,rec=map(Path,sys.argv[1:4]);assert hashlib.sha256((src/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240';sys.path.insert(0,str(src));import part_io as io
io.OUT=out;out.mkdir(parents=True,exist_ok=True);R=.16;S=3.84;B=S+R*math.pi/2;END=B+.59;loY=1.03;H=.114;th=.0035
# Outer projection in millimetres at each normalized proﬁle station; lips are formed with smooth, bounded cubic slopes.
K=[(0,11.6),(.028,16.6),(.082,21.4),(.14,23.5),(.197,22.1),(.24,19.3),(.298,18.7),(.355,20.4),(.435,29.7),(.535,36.9),(.61,38.2),(.68,35.8),(.742,31.1),(.792,30.9),(.854,35.8),(.903,36.9),(.947,34.8),(.980,29.4),(1.,23.2)]
def pchip(t):
 i=min(len(K)-2,max(0,bisect.bisect_right([x for x,y in K],t)-1));k1,k2=K[i],K[i+1];dur=k2[0]-k1[0];u=(t-k1[0])/dur
 def slope(j):
  if j==0:return (K[1][1]-K[0][1])/(K[1][0]-K[0][0])
  if j==len(K)-1:return (K[-1][1]-K[-2][1])/(K[-1][0]-K[-2][0])
  a=(K[j][1]-K[j-1][1])/(K[j][0]-K[j-1][0]);b=(K[j+1][1]-K[j][1])/(K[j+1][0]-K[j][0]);return 0 if a*b<=0 else 2*a*b/(a+b)
 return .001*((2*u**3-3*u*u+1)*k1[1]+(u**3-2*u*u+u)*dur*slope(i)+(-2*u**3+3*u*u)*k2[1]+(u**3-u*u)*dur*slope(i+1))
def plan(s):
 if s<S:return (s,.25,0.,1.)
 if s<B:
  a=(s-S)/R;return (S+R*math.sin(a),.09+R*math.cos(a),math.sin(a),math.cos(a))
 return (4.,.09-(s-B),1.,0.)
def pt(s,y,q):
 x,z,nx,nz=plan(s);return(x+q*nx,y,z+q*nz)
def hint(s,tip=False,k=1):
 x,z,nx,nz=plan(s);return (nz*k,0.,-nx*k) if tip else (nx*k,0.,nz*k)
def trim(cut0,cut1,id,n,far):
 geo=io.Mesh();a=cut0+.00165;b=cut1-.00165;L=b-a;idx=(7*id+3*(id//5)+2)%16;col=idx%4;row=idx//4
 ss={a,a+.00036,a+.00115,a+.0021,b-.0021,b-.00115,b-.00036,b}
 for st,en,step in [(a,min(b,S),.11 if not far else .24),(max(a,S),min(b,B),.009 if not far else .032),(max(a,B),b,.09 if not far else .22)]:
  if en>st:
   div=math.ceil((en-st)/step);ss.update(st+(en-st)*k/div for k in range(div+1))
 ss=sorted(ss);yy=sorted(set(round(i/24,8) for i in range(25))|set(y for y,q in K)) if not far else sorted(set(y for y,q in K))
 def surf(s,t,face=True):
  ed=min(s-a,b-s);v=min(1,ed/.0021);v=1-(1-v)*(1-v);rv=.00105*(1-v);y=loY+(H-.0009*(1-v))*t+.00045*(1-v);return pt(s,y,pchip(t)-rv if face else th), (pchip(t)-rv if face else th)
 # Metrically developed surface charts: a round return becomes physically longer out on its two bead crowns.
 # All wrapped faience uses a 0.394m photographed field per crop; narrow units no longer stretch a square scan width.
 def alen(lo,hi,q):return hi-lo+max(0.,min(hi,B)-max(lo,S))*q/R
 steps=256;ar=[0.]
 for kk in range(steps):
  a0=kk/steps;a1=(kk+1)/steps;ar.append(ar[-1]+math.hypot((a1-a0)*H,pchip(a1)-pchip(a0)))
 def developed_height(t):
  fi=t*steps;k=min(steps-1,int(fi));return ar[k]+(ar[k+1]-ar[k])*(fi-k)
 field=.394;u_span=alen(a,b,.039)/field;v_span=ar[-1]/field;assert u_span<.99 and v_span<.75
 offu=.008+(.984-u_span)*(((id*11+3)%23)/22.);offv=.008+(.984-v_span)*(((id*7+2)%19)/18.)
 def atlas(uv):return ((col+offu+uv[0]*u_span)/4,(row+offv+uv[1]*v_span)/4)
 def tri(points,uvv,hn):
  x,y,z=points;v=[y[j]-x[j] for j in range(3)];w=[z[j]-x[j] for j in range(3)];cross=(v[1]*w[2]-v[2]*w[1],v[2]*w[0]-v[0]*w[2],v[0]*w[1]-v[1]*w[0])
  if sum(u*j for u,j in zip(cross,hn))<0:points=(x,z,y);uvv=(uvv[0],uvv[2],uvv[1])
  geo.tri(*points,uv=[atlas(i) for i in uvv])
 def quad(points,uvv,hn):tri(points[:3],uvv[:3],hn);tri((points[0],points[2],points[3]),(uvv[0],uvv[2],uvv[3]),hn)
 for i,(s0,s1) in enumerate(zip(ss,ss[1:])):
  for t0,t1 in zip(yy,yy[1:]):
   uv=[((s-a)/L,t) for s,t in [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]]
   for face in (True,False):
    pts=[surf(s,t,face)[0] for s,t in [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]]
    actual=[(alen(a,s,pchip(t) if face else th)/(u_span*field),developed_height(t)/(v_span*field) if face else t*H/(v_span*field)) for s,t in [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]]
    quad(pts,actual,hint((s0+s1)*.5,k=1 if face else -1))
  for t in (0.,1.):
   st=[(s0,True),(s1,True),(s1,False),(s0,False)];vals=[surf(s,t,f) for s,f in st];quad([v[0] for v in vals],[((s-a)/L,(v[1]-.003)/.038) for (s,f),v in zip(st,vals)],(0,1 if t else -1,0))
 for s in (a,b):
  for t0,t1 in zip(yy,yy[1:]):
   st=[(t0,True),(t1,True),(t1,False),(t0,False)];vals=[surf(s,t,f) for t,f in st];quad([v[0] for v in vals],[((v[1]-.003)/.038,t) for (t,f),v in zip(st,vals)],hint(s,True,-1 if s==a else 1))
 return geo,{'id':id,'true_start_end_m':[a,b],'length_m':L,'continuous_around_corner':a<S and b>B,'longitudinal_stations':len(ss),'profile_stations':len(yy),'master_atlas_cell':idx,'metric_donor_coverage_m':field,'registered_optical_chart_fractions':[u_span,v_span]}
# Sixteen front pieces, one long purpose-cast corner and two return pieces; no sub-40mm slivers.
sa=S-.024;sb=B+.031;cuts=[sa*i/16 for i in range(17)]+[sb,sb+(END-sb)/2,END];tiers={}
for far in (False,True):
 combined=io.Mesh();unit=[];total=0
 for idx,(a,b) in enumerate(zip(cuts,cuts[1:])):
  part,row=trim(a,b,idx,0,far);mp={v:k for k,v in part.p.items()};mu={v:k for k,v in part.u.items()}
  for f in part.f:combined.tri(*(mp[v[0]] for v in f),uv=[mu[v[1]] for v in f])
  total+=len(part.f);unit.append(row)
 nm='SM_URB_SablewickFormedListel'+('_LOD1' if far else '')+'_005.obj';outcome=combined.save(nm);obj=out/nm;txt=obj.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# Original Map001 Sablewick R4 actual manufactured ceramic listels; true metric Godot coordinates');obj.write_text(txt)
 tiers['Far' if far else 'Near']={'file':nm,'triangles':total,'independent_fired_parts':len(unit),'source_SHA256':hashlib.sha256(obj.read_bytes()).hexdigest(),'bytes':obj.stat().st_size,'parts':unit}
assert all(sum(q['continuous_around_corner'] for q in d['parts'])==1 for d in tiers.values())
rec.write_text(json.dumps({'asset':'A-WALL-005 Sablewick R4 NEW (not recoverable R3b)','part':'Salt-slip moulded double-rolled course at the juncture of plaster and recessed green shop plinth','bench':'0.160m outside true bend; continuous fired corner unit, 3.3mm designed armature/grout joints, 0.0035m actual rear bearing, recorded cold source positions. Complete facade/optics/verification pending; no modern finished asset claim.','tiers':tiers},indent=2)+'\n');print([(p,d['independent_fired_parts'],d['triangles'],d['bytes']) for p,d in tiers.items()])
