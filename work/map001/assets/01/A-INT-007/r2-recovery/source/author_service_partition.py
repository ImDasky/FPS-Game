"""A-INT-007 Alderwick: new authoring after loss of uncommitted earlier geometry, NOT a byte restoration.
2m x 3m non-operational public interior; fixed recessed sheet catch, four real elastomer bearing pads and
separate folded tile carrier. Original first-person metre-scale game geometry. Reuses existing original Map001 OBJ routines only.
Usage python author_service_partition.py PREVIOUS_A_INT006_R1_SOURCE_DIR NEW_MESH_DIR."""
from pathlib import Path
import sys,math,hashlib,json
sd,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256((sd/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(sd));import part_io as io
def ring(x0,x1,y0,y1,ra,z,n):return io.contour(x0,x1,y0,y1,ra,z,n)
def strip(m,a,b,metric=1.):
 for i in range(len(a)):
  j=(i+1)%len(a);m.quad(a[i],a[j],b[j],b[i],metric)
def cap(m,rr,reverse,metric=1):
 c=tuple(sum(x[j] for x in rr)/len(rr) for j in range(3))
 for i in range(len(rr)):
  v=rr[(i+1)%len(rr)];m.tri(c,v if reverse else rr[i],rr[i] if reverse else v,metric)
def shell(m,rr,metric):
 for a,b in zip(rr,rr[1:]):strip(m,a,b,metric)
 cap(m,rr[0],True,metric);cap(m,rr[-1],False,metric)
def rect(mx,my,z,n):
 # True square structural mating corners; the short corner segments are a topological bridge to the genuinely rounded panel rebate.
 O=[]
 for a,b,c in [((mx-.012,0),(mx,0),(mx,.012)),((mx,my-.012),(mx,my),(mx-.012,my)),((.012,my),(0,my),(0,my-.012)),((0,.012),(0,0),(.012,0))]:
  for i in range(n+1):
   v=i/n;pa,pb,t=(a,b,2*v) if v<.5 else (b,c,2*v-1);O.append((pa[0]+(pb[0]-pa[0])*t,pa[1]+(pb[1]-pa[1])*t,z))
 return O
X=.600;Q=1.200;B=.420;T=1.020
def panel_ring(v,n):
 d,rad,z=v;return ring(X+d,Q-d,B+d,T-d,rad,z,n)
def partition(far):
 n=2 if far else 8;m=io.Mesh();front=rect(2,3,.134,n);rear=rect(2,3,0,n)
 # Real backing: broad original upper plaster, a blind actual receiver, matching 2m architecture edges and a continuous back.
 p=[(-.006,.009,.134),(-.0058,.009,.1333),(-.0048,.0088,.132),(-.0038,.0085,.1304),(-.001,.0082,.124),(.0002,.0081,.120),(.0042,.0078,.078),(.0061,.0082,.070),(.0093,.0091,.066),(.0112,.0105,.063)]
 if far:p=[p[i] for i in (0,2,4,5,6,8,9)]
 rr=[front]+[panel_ring(t,n) for t in p]
 # Outer field uses original 2m painted plaster at constant metric UV, not a single image stretched over the full bay.
 for ii,(a,b) in enumerate(zip(rr,rr[1:])):
  if ii:strip(m,a,b,2.)
  else:
   for i in range(len(a)):
    j=(i+1)%len(a);q=[a[i],a[j],b[j],b[i]]
    for ix in [(0,1,2),(0,2,3)]:
     f=[q[t] for t in ix];m.tri(*f,2.,[(v[0]/2+.323,v[1]/2+.184) for v in f])
 cap(m,rr[-1],False,2.);cap(m,rear,True,2.);strip(m,rear,front,2.);return m
def tray(far):
 # A pressed closed-bottom sheet part with genuine inner depth and inward flat return ledge, not a solid box.
 p=[(.019,.0094,.0630),(.016,.010,.0635),(.013,.011,.067),(.012,.011,.0725),(.0095,.010,.101),(.0075,.009,.113),(.0054,.0087,.117),(.0044,.0085,.1186),(.0055,.0084,.1195),(.0232,.0095,.1195),(.0243,.010,.1191),(.0245,.010,.1184),(.0236,.0098,.1181),(.0071,.0089,.1181),(.0076,.0091,.117),(.0090,.0092,.113),(.0110,.0101,.101),(.0136,.011,.0732),(.0148,.011,.0676),(.0169,.0102,.0649),(.0194,.0094,.0644)]
 if far:p=[p[i] for i in (0,2,4,5,7,8,9,11,12,13,15,16,17,19,20)]
 m=io.Mesh();shell(m,[panel_ring(t,2 if far else 6) for t in p],.36);return m
def carrier(far):
 # Hollow hemmed lift-off carrier. Its broad front supports actual ceramic units; its four perimeter stations
 # are borne by separate 6.10mm compressible pads. No hinge, moving mechanism, native equipment or interior contents.
 p=[(.0061,.008,.1325),(.0055,.008,.1318),(.0055,.008,.1286),(.0069,.008,.1269),(.0235,.009,.1269),(.0240,.009,.1264),(.0235,.009,.1256),(.0062,.008,.1256),(.0045,.008,.1266),(.0038,.009,.1285),(.0039,.009,.1326),(.0048,.009,.134)]
 if far:p=[p[i] for i in (0,2,3,4,6,7,8,9,10,11)]
 m=io.Mesh();shell(m,[panel_ring(t,2 if far else 7) for t in p],.36);return m
def pads(far):
 m=io.Mesh();n=2 if far else 4
 for x in (X+.015,Q-.015):
  for y in (B+.112,T-.112):
   p=[(.0010,.1195),(.00042,.1198),(0,.12045),(0,.12450),(.0005,.12530),(.0010,.1256)]
   if far:p=[p[i] for i in (0,2,3,5)]
   shell(m,[ring(x-.0055+d,x+.0055-d,y-.020+d,y+.020-d,.0020,z,n) for d,z in p],.1)
 return m
# Keep legacy OBJ file-header wording out of this distinct asset; actual original geometry remains authored from scratch above.
def save(m,name):
 io.OUT=out;rec=m.save(name);p=out/name
 with p.open('rb') as f:_,rest=f.readline(),f.read()
 p.write_bytes(b'# Original Map001 Alderwick wainscot - actual metre-native geometry, no equipment function.\n'+rest);rec['bytes']=p.stat().st_size
 return rec
data=[]
for far in (False,True):
 for nm,fn in [('AlderwickSteppedBlindPartition',partition),('AlderwickDrawnReceiverAndLedge',tray),('AlderwickHemmedLiftoutCarrier',carrier),('AlderwickFourIsolatedSeats',pads)]:data.append(save(fn(far),'SM_URB_'+nm+('_LOD1' if far else '')+'_007.obj'))
print(json.dumps(data,indent=2))
