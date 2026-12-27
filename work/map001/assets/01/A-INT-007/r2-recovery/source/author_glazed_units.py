"""Original Alderwick removable nine-tile field and adjacent fixed wainscot. The editable 3-D chamfer, crown
and signed surface height exist in the native mesh. Every exposed face uses a distinct registered sub-crop of an
actual 2048x2048 K-CERAMIC_TILE-001 supplier plate at approximately 1.5m/2048px. No new synthetic material."""
from pathlib import Path
import sys,math,json,hashlib,collections
import numpy as np
from PIL import Image
s,out,hp,jp=map(Path,sys.argv[1:5]);out.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256((s/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(s));import part_io as io
data=hp.read_bytes();assert hashlib.sha256(data).hexdigest()=='a5e49db415d0f9b7ef048e8fed14bf922dc23e8f6054b0f4267ae36d4e2e03c8'
Z=np.asarray(Image.open(hp));assert Z.dtype==np.uint16 and Z.shape==(2048,2048)
X=[8,417,826,1239,1648,2056];Y=[5,414,825,1235,1644,2053];P=.20;Y0=.02;BACK=.134;corners=[(0,-1),(1,0),(0,1),(-1,0)]
near=[0,.003,.009,.06,.19,.32,.46,.61,.76,.89,.967,.989,.996,1.]
far=[0,.012,.988,1.];coarse=[0,.012,.988,1.]
def group(c,r):return 'none' if not (0<=c<10 and 0<=r<6) else 'panel' if 3<=c<=5 and 2<=r<=4 else 'fixed'
def profile(c,r):
 g=group(c,r);edge=[group(c+dx,r+dy) for dx,dy in corners]
 # Open perimeter between tile carrier and fixed wall. Centre bed backs against actual structural wall or metal plate.
 # Strictly avoid oversailing the angled structural opening at the freshly formed 4 corner units.
 sides=[(.0069 if g=='panel' else .00735) if e not in (g,'none') else .00180 for e in edge]
 exposed=[e not in (g,'none') for e in edge]
 return sides,exposed
def crop(c,r):
 # Preserve photo phase without identically repeating cropped grain across the sixty tiles.
 # Each wrap of the original five-by-five scan picks another interior with controlled offsets.
 k=(c+2*r+r//2)%5;j=(r+2*(c//3)+c)%5
 x=X[k]+12+(c*17+r*29+13)%94;y=Y[j]+13+(c*23+r*31+7)%99
 return (x,y,k,j)
def uv(c,r,u,v):
 x,y,_,_=crop(c,r);return ((x+267*u)/2048.,1-(y+267*(1-v))/2048.)
def grout_uv(c,r,u,v,edge=0):
 x,y,k,j=crop(c,r);n=X[k]+.4+(u-.5)*1.8;w=Y[j]+10+v*235+(c*7+r*11+edge*13)%110;return(n/2048.,1-w/2048.)
def height(uv0):
 x=(uv0[0]*2048)%2048;y=((1-uv0[1])*2048)%2048;i=int(x);j=int(y);sx=x-i;sy=y-j
 return ((1-sx)*(1-sy)*Z[j,i]+sx*(1-sy)*Z[j,(i+1)%2048]+(1-sx)*sy*Z[(j+1)%2048,i]+sx*sy*Z[(j+1)%2048,(i+1)%2048])/65535.
def top(c,r,u,v):return .1486+.0085*(height(uv(c,r,u,v))-.6341039)
def xy(c,r,u,v,marg,rr):
 # order bottom/right/top/left; trim special radii only at outside corners of the removable panel.
 x0=P*c+marg[3];x1=P*(c+1)-marg[1];y0=Y0+P*r+marg[0];y1=Y0+P*(r+1)-marg[2]
 xx=x0+(x1-x0)*u;yy=y0+(y1-y0)*v;k=(0 if v<.5 else 3) if u<.5 else (1 if v<.5 else 2)
 rad=rr[k];cx=x0+rad if u<.5 else x1-rad;cy=y0+rad if v<.5 else y1-rad
 dx=xx-cx;dy=yy-cy
 if ((u<.5 and dx<0) or (u>.5 and dx>0)) and ((v<.5 and dy<0) or (v>.5 and dy>0)) and math.hypot(dx,dy)>rad:
  fac=rad/math.hypot(dx,dy);xx=cx+dx*fac;yy=cy+dy*fac
 return xx,yy
def perimeter(t):return [(u,t[0]) for u in t[:-1]]+[(t[-1],v) for v in t[:-1]]+[(u,t[-1]) for u in t[:0:-1]]+[(t[0],v) for v in t[:0:-1]]
def params(t):return [side+u for side in range(4) for u in t[:-1]]
def eased_corner(c,r,j):
 # Form the real return at the four outside diagonal units, not a ceramic corner overhanging the wall rebate.
 return (c,r,j) in [(2,1,2),(6,1,3),(2,5,1),(6,5,0)]
def tile(mesh,c,r,lod):
 sides,ed=profile(c,r);st=far if lod else near
 def pt(u,v,k):
  extra=[.0001,0.,.00018,.00054,.0011][k];m=[x+extra for x in sides]
  rad=[(.0125 if eased_corner(c,r,corner) else .0098 if group(c,r)=='panel' and ed[j] and ed[k1] else .0015) + [.0,.00020,.00055,.00088,.0011][k] for corner,(j,k1) in enumerate([(0,3),(0,1),(2,1),(2,3)])]
  x,y=xy(c,r,u,v,m,rad);z=top(c,r,u,v);return x,y,[BACK,.1437,z-.00125,z-.00045,z][k]
 def stitch(a,pa,b,pb):
  nx,ny=len(a),len(b);i=j=0
  while i<nx or j<ny:
   xa=pa[i+1] if i+1<nx else 4 if i<nx else 10;xb=pb[j+1] if j+1<ny else 4 if j<ny else 10;u=i%nx;v=j%ny
   if abs(xa-xb)<1e-8:mesh.quad(a[u],a[(u+1)%nx],b[(v+1)%ny],b[v],1.5);i+=1;j+=1
   elif xa<xb:mesh.tri(a[u],a[(u+1)%nx],b[v],1.5);i+=1
   else:mesh.tri(a[u],b[(v+1)%ny],b[v],1.5);j+=1
 old=[pt(u,v,0) for u,v in perimeter(coarse)];ps=params(coarse);cen=(*xy(c,r,.5,.5,sides,[.001]*4),BACK)
 for i in range(len(old)):mesh.tri(cen,old[(i+1)%len(old)],old[i],1.5)
 for k,t in ([(2,coarse),(4,st)] if lod else [(1,coarse),(2,coarse),(3,st),(4,st)]):
  nx=[pt(u,v,k) for u,v in perimeter(t)];sn=params(t);stitch(old,ps,nx,sn);old,ps=nx,sn
 if lod:
  pp=perimeter(st)
  for i,q in enumerate(pp):
   s3=(q,pp[(i+1)%len(pp)],(.5,.5));mesh.tri(*(pt(*a,4) for a in s3),1.5,[uv(c,r,*a) for a in s3])
 else:
  for i in range(len(st)-1):
   for j in range(len(st)-1):
    qq=[(st[i],st[j]),(st[i+1],st[j]),(st[i+1],st[j+1]),(st[i],st[j+1])]
    for ids in (((0,1,3),(1,2,3)) if (i+2*j+c+r)%2 else ((0,1,2),(0,2,3))):
     z=[qq[k] for k in ids];mesh.tri(*(pt(*a,4) for a in z),1.5,[uv(c,r,*a) for a in z])
def mortar_field(g,lod):
 # A single physical solid for the fixed bed, another on the independent lift-out. Real geometric holes,
 # not individually butt-seamed cell boxes. The carrier shares no triangles with the fixed bed.
 import continuous_bed
 st=[0,.012,.035,.065,.45,.935,.965,.988,1.] if not lod else [0,.035,.965,1.]
 def prop_ring(x0,x1,y0,y1,ra):
  return [p[:2] for p in io.contour(x0,x1,y0,y1,ra,0,3 if lod else 9)]
 if g=='fixed':
  loops=[[(0.,Y0),(2.,Y0),(2.,1.22),(0.,1.22)],prop_ring(.5937,1.2063,.4137,1.0263,.009)]
 else:loops=[prop_ring(.6057,1.1943,.4257,1.0143,.009)]
 for r in range(6):
  for c in range(10):
   if group(c,r)!=g:continue
   sides,ed=profile(c,r)
   rad=[(.0121 if eased_corner(c,r,j) else .00935 if g=='panel' and ed[a] and ed[b] else .00115) for j,(a,b) in enumerate(((0,3),(0,1),(2,1),(2,3)))]
   loops.append([xy(c,r,u,v,[max(.0004,x-.00031) for x in sides],rad) for u,v in perimeter(st)])
 # All boundary phases lie on the same 0.1-micrometre lattice as the interchange mesh. No split round-off edges.
 loops=[[(round(x,7),round(y,7)) for x,y in L] for L in loops]
 def zz(p):
  x,y=p;c=max(0,min(9,int(x/.2)));r=max(0,min(5,int((y-Y0)/.2)))
  u=(x-.2*c)/.2;v=(y-Y0-.2*r)/.2;return .14513+.00024*(height(grout_uv(c,r,u,v))-.42)
 m=io.Mesh();T=continuous_bed.generate(loops)
 for tri in T:
  topv=[(*p,zz(p)) for p in tri];bottom=[(*p,BACK) for p in tri]
  # All faces keep a noncollapsing, metric optical registration; sample real supplier mortar, not tile centre pigment.
  x=sum(p[0] for p in tri)/3;y=sum(p[1] for p in tri)/3;c=max(0,min(9,int(x/.2)));r=max(0,min(5,int((y-Y0)/.2)))
  # One compact region in the photographed seam for each triangle. Project both coordinate axes to preserve orientation.
  uvs=[grout_uv(c,r,(p[0]-.2*c)/.2,(p[1]-Y0-.2*r)/.2) for p in tri]
  m.tri(*topv,1.5,uvs);m.tri(*list(reversed(bottom)),1.5)
 for n,L in enumerate(loops):
  if n:L=L[::-1]
  for a,b in zip(L,L[1:]+L[:1]):m.quad((*a,BACK),(*b,BACK),(*b,zz(b)),(*a,zz(a)),.2)
 return m
def save(m,name):
 io.OUT=out;rec=m.save(name);p=out/name
 with p.open('rb') as f:_,rest=f.readline(),f.read()
 p.write_bytes(b'# Actual Alderwick 0.2m glazed units and original signed photo-height. Editable metre-native mesh.\n'+rest);rec['bytes']=p.stat().st_size;return rec
rows=[];datah=[];cells=[]
for lod in [False,True]:
 suffix=('_LOD1' if lod else '')+'_007.obj';pm=io.Mesh()
 for row in range(6):
  wm=io.Mesh()
  for col in range(10):
   k=group(col,row);tile(pm if k=='panel' else wm,col,row,lod)
   if not lod:
    cells.append([col,row,k,crop(col,row)])
    datah += [top(col,row,u,v) for u in near for v in near]
  rows.append(save(wm,'SM_URB_AlderwickFixedGlazeRow'+str(row+1)+suffix))
 rows.append(save(pm,'SM_URB_AlderwickNineCarrierTiles'+suffix))
 for k in ('panel','fixed'):rows.append(save(mortar_field(k,lod),'SM_URB_Alderwick'+('CarrierMortar' if k=='panel' else 'FixedMortar')+suffix))
j={'asset':'A-INT-007 original new recovery, ceramic fields in progress','raw_height_sha256':hashlib.sha256(data).hexdigest(),'src_metric_m':1.5,'tile_metric_m':.2,'original_photographic_cells':len(set((i[3][2],i[3][3]) for i in cells)),'different_photographic_subcrops':len(set(tuple(i[3]) for i in cells)),'surveyed_height_samples':len(datah),'relief_mm_p01_p99':float((np.quantile(datah,.99)-np.quantile(datah,.01))*1000),'fixed_count':51,'removable_count':9,'cells':cells,'files':rows}
jp.write_text(json.dumps(j,indent=2)+'\n');print('ALDERWICK FIRINGS',j['fixed_count'],j['removable_count'],j['original_photographic_cells'],j['different_photographic_subcrops'],j['relief_mm_p01_p99'])
