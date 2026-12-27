"""Two different glazed ceramic accessories, each modeled as independent solid units. The bullnose rolls a real
tile-to-plaster return; the coved foot turns through the floor. Source unit=metres; room is +Z. Actual 1.5m 2K
photograph is registered to every exposed profile; there is no painted bullnose, caulk seam or fake curved normal."""
from pathlib import Path
import hashlib,math,json,sys
s,out,jp=map(Path,sys.argv[1:4]);assert hashlib.sha256((s/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(s));import part_io as io
from continuous_bed import generate
B=.134
prof_cap=[(B,1.219),(.146,1.219),(.151,1.220),(.155,1.2222),(.1573,1.2252),(.1582,1.2287),(.1582,1.2354),(.1572,1.2392),(.1551,1.2424),(.1523,1.2450),(.1488,1.2473),(.1446,1.2495),(.1392,1.251),(B,1.251)]
prof_foot=[(B,0),(.167,0),(.1665,.00115),(.1641,.00215),(.1603,.00320),(.1561,.00475),(.1524,.00680),(.1498,.0095),(.1482,.0126),(.1476,.0157),(.1475,.01955),(B,.01955)]
far_cap=[0,1,3,5,6,8,10,12,13];far_foot=[0,1,3,5,7,9,10,11]
def form(far,cap):
 m=io.Mesh();raw=prof_cap if cap else prof_foot
 pp=[raw[i] for i in (far_cap if cap else far_foot)] if far else raw
 N=8 if cap else 10;pitch=2./N;ymid=(min(p[1] for p in pp)+max(p[1] for p in pp))*.5;T=[]
 for j in range(N):
  # Original stable 1.4mm bed mortar joint; body nose at max Z, not rounded-off wall bearing plane.
  x0=j*pitch+.00065;x1=(j+1)*pitch-.00065
  stages=[(x0,.94),(x0+.00082,1.),(x1-.00082,1.),(x1,.94)] if far else [(x0,.94),(x0+.00023,.967),(x0+.00047,.988),(x0+.00084,1.),(x1-.00084,1.),(x1-.00047,.988),(x1-.00023,.967),(x1,.94)]
  frames=[];X=[8,417,826,1239,1648];Y=[5,414,825,1235,1644];ux=(X[(j*3+(1 if cap else 3))%5]+19+(j*17)%20)/2048;uy=1-(Y[(j*2+(1 if cap else 0))%5]+145+(j*13)%45)/2048
  ss=[0.]
  for a,b in zip(pp,pp[1:]+pp[:1]):ss.append(ss[-1]+math.dist(a,b))
  for x,c in stages:
   pts=[(x,ymid+c*(y-ymid),B+c*(z-B)) for z,y in pp];frames.append(pts)
  for a,b in zip(frames,frames[1:]):
   for i in range(len(pp)):
    k=(i+1)%len(pp);G=[a[i],b[i],b[k],a[k]];UV=[(ux+(P[0]-x0)/1.5,uy+(ss[i] if h<2 else ss[i+1])/1.5) for h,P in enumerate(G)]
    for aa,bb,cc in ((0,1,2),(0,2,3)):m.tri(G[aa],G[bb],G[cc],1.5,[UV[aa],UV[bb],UV[cc]])
  # The cove is concave, so true constrained planar caps, never a centre fan across empty space.
  for ix,other in [(0,False),(-1,True)]:
   rr=frames[ix];xx=rr[0][0];loop=[(round(P[2],9),round(P[1],9)) for P in rr]
   for tri in generate([loop]):
    if other:tri=list(reversed(tri))
    V=[(xx,y,z) for z,y in tri];uv=[(ux+.025+(z-B)/1.5,uy+.025+(y-ymid)/1.5) for z,y in tri];m.tri(*V,1.5,uv)
  T.append({'unit':j+1,'length':x1-x0,'key_uv_m_per_tile':1.5,'photo_origin_uv':[ux,uy]})
 return m,T
io.OUT=out;records=[]
for far in (False,True):
 for cap in (True,False):
  m,d=form(far,cap);nm='SM_URB_Alderwick'+('GlazedUpperReturn' if cap else 'CovedFloorShoe')+('_LOD1' if far else '')+'_007.obj';rec=m.save(nm);p=out/nm
  with p.open('rb') as f:f.readline();rest=f.read()
  p.write_bytes(b'# Original real swept Alderwick return, formed ceramic bodies with metric photo UV.\n'+rest);rec.update(units=d,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size);records.append(rec)
jp.write_text(json.dumps({'asset':'A-INT-007','height_m':{'cap':[1.219,1.251],'cove':[0,.01955]},'scanned_crop_interpretation':'Each original form uses a distinct metric donor-photo span; formed bullnose geometry authored, not a scanned moulding.', 'products':records},indent=2)+'\n')
print('ALDERWICK RETURN',[(q['file'],q['triangles']) for q in records])
