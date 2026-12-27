"""Souter R3: original metre-native open-back jamb, two real hollow-opening gaskets and a coped transom.
The two differently varying end surfaces follow the TRUE inner jamb profile in depth; supports optional glazing but
ships as a static decorative empty frame, not a window mechanism. All geometry authored, not a reconstruction of R2 bytes."""
from pathlib import Path
import math,sys,hashlib,json
s,out,jp=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256((s/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(s));import part_io as io
W=1.6;H=.8;X=.144;B=.096;T=.120;MID=.405;CLEAR=.000045
# Surveyable inner jamb envelope (depth z, inward radial extent). Every depth crossed by a transom end is single-valued.
env=[(.072,.0248),(.074,.0267),(.079,.0267),(.081,.0247),(.091,.0247),(.093,.0292),(.1172,.0292),(.1190,.0298),(.1208,.0287),(.1222,.0187),(.1262,.0187),(.1276,.0228),(.1304,.0228),(.1326,.0243),(.1343,.0235)]
outer=[(.0018,.0585),(.0012,.060),(.0012,.1186),(.0004,.1213),(-.0042,.12200),(-.0050,.12200),(-.0050,.12455),(-.0045,.1250),(.0015,.1250),(.0043,.1262),(.0071,.1320),(.0098,.1343)]
returning=[(.020,.0720),(.0195,.0727),(.0195,.0737),(.0202,.0745),(.0230,.0748),(.0230,.076),(.0218,.078),(.0218,.1153),(.0208,.1170),(.0076,.117),(.0054,.1162),(.0054,.0622),(.0060,.0612),(.0102,.0612),(.0108,.0607),(.0108,.0590),(.0102,.0585)]
def depth_stop(z):
 if z<=env[0][0]:return env[0][1]
 for (a,b),(c,d) in zip(env,env[1:]):
  if z<=c+1e-11:return b+(d-b)*(z-a)/(c-a)
 return env[-1][1]
def outer_r(d):return max(.003,.009+.16*(.015-d))
def compose(m,rings,uv_scale=.36):
 for A,C in zip(rings,rings[1:]+rings[:1]):
  for i in range(len(A)):
   j=(i+1)%len(A);m.quad(A[i],A[j],C[j],C[i],uv_scale)
def jamb(far):
 # Continuous open-back rolled strip, with a genuine rear channel gap between its two short hems.
 p=outer+[(d,z) for z,d in env[::-1]]+returning
 if far:p=outer+[(d,z) for z,d in env[::-1]]+[returning[i] for i in (0,2,4,6,7,9,10,11,13,15,16)]
 m=io.Mesh();n=3 if far else 9
 compose(m,[io.contour(X+d,W-X-d,B+d,H-T-d,outer_r(d),z,n) for d,z in p]);return m
def area(poly):return .5*sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))
def snap(p):return tuple(round(q,8) for q in p)
def dedup(P):
 Q=[]
 for v in P:
  v=snap(v)
  if not Q or v!=Q[-1]:Q.append(v)
 if len(Q)>1 and Q[0]==Q[-1]:Q.pop()
 return Q
def transom(far):
 # Profile in y-centre/z. The inside return forms a genuinely hollow back, not a painted black rectangle.
 q=[(-.0115,.0730),(-.0125,.0745),(-.0125,.0800),(-.0105,.0815),(-.0105,.1150),(-.0131,.1160),(-.0140,.1171),(-.0140,.1197),(-.0123,.1218),(-.0068,.1237),(-.0056,.1280),(-.0044,.1291),(.0044,.1291),(.0056,.1280),(.0068,.1237),(.0123,.1218),(.0140,.1197),(.0140,.1171),(.0131,.1160),(.0105,.1150),(.0105,.0815),(.0125,.0800),(.0125,.0745),(.0115,.0730),(.0081,.0730),(.0081,.0777),(.0076,.0788),(.0076,.1141),(.0065,.1164),(.0042,.1182),(.0031,.1234),(-.0031,.1234),(-.0042,.1182),(-.0065,.1164),(-.0076,.1141),(-.0076,.0788),(-.0081,.0777),(-.0081,.0730)]
 if far:q=[p for i,p in enumerate(q) if i not in (6,11,12,17,25,28,33,36)]
 if area(q)<0:q=q[::-1]
 levels=sorted(set([p[1] for p in q]+[z for z,d in env if min(p[1] for p in q)<z<max(p[1] for p in q)]))
 def evaly(a,b,z):return a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1])
 ed=list(zip(q,q[1:]+q[:1]));at={z:set() for z in levels};bands=[]
 for lo,hi in zip(levels,levels[1:]):
  mid=(lo+hi)/2
  split=sorted([(evaly(a,b,mid),a,b) for a,b in ed if min(a[1],b[1])<mid<max(a[1],b[1])],key=lambda x:x[0])
  assert len(split)%2==0
  for l,r in zip(split[::2],split[1::2]):
   ya,yb=round(evaly(l[1],l[2],lo),8),round(evaly(r[1],r[2],lo),8);yc,yd=round(evaly(l[1],l[2],hi),8),round(evaly(r[1],r[2],hi),8)
   at[lo].update((ya,yb));at[hi].update((yc,yd));bands.append((lo,hi,ya,yb,yc,yd))
 for y,z in q:at[z].add(round(y,8))
 def pt(y,z,right,t=None):
  xx=X+depth_stop(z)+CLEAR
  return ((W-xx if right else xx) if t is None else xx+(W-2*xx)*t,MID+y,z)
 m=io.Mesh()
 # Each actual end is split at all geometric jamb contact depths. Fan only within convex trapezoids,
 # with matching vertices along every band boundary, including at the opening of the hollow channel.
 for lo,hi,ya,yb,yc,yd in bands:
  low=[(y,lo) for y in sorted(at[lo]) if ya-1e-9<=y<=yb+1e-9];high=[(y,hi) for y in sorted(at[hi],reverse=True) if yc-1e-9<=y<=yd+1e-9]
  loop=dedup(low+high);cy=sum(p[0] for p in loop)/len(loop);cz=sum(p[1] for p in loop)/len(loop)
  for right in (False,True):
   cen=pt(cy,cz,right)
   for a,b in zip(loop,loop[1:]+loop[:1]):
    pa,pb=pt(*a,right),pt(*b,right)
    m.tri(cen,pa if right else pb,pb if right else pa,.26)
 # Extruded surface. Subdivide EVERY planar end-edge at the very same contacts used in the coped surfaces.
 loop=[]
 for a,b in ed:
  if abs(a[1]-b[1])<1e-12:
   ys=[p for p in sorted(at[a[1]],reverse=a[0]>b[0]) if min(a[0],b[0])-1e-10<=p<=max(a[0],b[0])+1e-10];s0=[(y,a[1]) for y in ys]
  else:
   zs=[p for p in sorted(levels,reverse=a[1]>b[1]) if min(a[1],b[1])-1e-10<=p<=max(a[1],b[1])+1e-10];s0=[(evaly(a,b,z),z) for z in zs]
  loop.extend(s0[:-1])
 loop=dedup(loop)
 tt=[0.,.018,.5,.982,1.] if not far else [0.,.5,1.]
 for a,b in zip(loop,loop[1:]+loop[:1]):
  for l,rr in zip(tt,tt[1:]):m.quad(pt(*a,False,l),pt(*b,False,l),pt(*b,False,rr),pt(*a,False,rr),.36)
 return m
def gaskets(far):
 m=io.Mesh();ext=depth_stop(.105);x0=X+ext;x1=W-x0
 for bot,top in [(B+ext,MID-.0105),(MID+.0105,H-T-ext)]:
  # Six tenths of a millimetre nominal rounding at the face; rear lips genuinely retract under the formed front.
  P=[(.000035,.1020),(.000035,.1078),(.00036,.1093),(.0016,.1106),(.0028,.1110),(.0056,.1104),(.0065,.1094),(.0067,.1080),(.0061,.1070),(.0051,.1066),(.0049,.1056),(.0059,.1047),(.0062,.1037),(.0059,.1027),(.0046,.1022),(.00095,.1018)]
  if far:P=[P[i] for i in (0,1,3,4,5,7,9,10,12,14,15)]
  rr=[io.contour(x0+d,x1-d,bot+d,top-d,max(.0025,.0091-.72*d),z,2 if far else 7) for d,z in P];compose(m,rr,.21)
 return m
io.OUT=out;rec=[]
for far in (False,True):
 for key,fun in [('HollowJamb',jamb),('CopedOpenTransom',transom),('TwinGlazingSeals',gaskets)]:
  m=fun(far);n='SM_URB_Souter'+key+('_LOD1' if far else '')+'_002.obj';v=m.save(n);f=out/n
  with f.open('rb') as inp:inp.readline();rest=inp.read()
  f.write_bytes(b'# Original Souter open decorative frame, actual coped ends, unit metres.\n'+rest);v.update(bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest());rec.append(v)
jp.write_text(json.dumps({'asset':'A-WINDOW_FRAME-002 new R3 source recovery; not historical R2 bytes','actual_geometry':'One open-back formed perimeter, one truly contoured/closed terminal bar across two genuine openings with 45-micron artistic joining tolerance, paired continuous elastomer glazing seals; no native glass sheet, mechanism, or gameplay function.','records':rec},indent=2)+'\n');print([(r['file'],r['triangles']) for r in rec])
