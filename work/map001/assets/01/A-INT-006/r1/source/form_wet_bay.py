"""Dovebank public washroom wall. Four metres by three, 250 mm nominal. All geometry is authored for original game art; no product or installation specification."""
from pathlib import Path
import math,sys,json
from part_io import Mesh,contour
import part_io
L,R,B,T=1.25,2.75,.95,1.85
def border(x0,x1,y0,y1,z,n):
 out=[]
 for a,b,c in [((x1-.018,y0),(x1,y0),(x1,y0+.018)),((x1,y1-.018),(x1,y1),(x1-.018,y1)),((x0+.018,y1),(x0,y1),(x0,y1-.018)),((x0,y0+.018),(x0,y0),(x0+.018,y0))]:
  for j in range(n+1):
   u=j/n;p=((a,b,u*2) if u<.5 else (b,c,u*2-1));out.append((p[0][0]+(p[1][0]-p[0][0])*p[2],p[0][1]+(p[1][1]-p[0][1])*p[2],z))
 return out
def ring(x0,x1,y0,y1,r,z,n):return contour(x0,x1,y0,y1,r,z,n)
def band(m,a,b,tex=1.5,inverse=False,uv=False):
 assert len(a)==len(b);N=len(a)
 for i in range(N):
  j=(i+1)%N;Q=[a[i],a[j],b[j],b[i]]
  for ij in [(0,1,2),(0,2,3)]:
   t=[Q[k] for k in (ij if not inverse else ij[::-1])];m.tri(*t,tex,[(p[0]/2+.287,p[1]/2-.173) for p in t] if uv else None)
def cap(m,a,c,tex,rev=False):
 for i in range(len(a)):j=(i+1)%len(a);m.tri(c,a[j] if rev else a[i],a[i] if rev else a[j],tex)
def solid(m,profiles,tex,flip=False):
 # profile starts on back, moves round convex/rounded side, then upper face; clockwise back, CCW front
 for a,b in zip(profiles,profiles[1:]):band(m,a,b,tex)
 for i,rev in [(0,True),(-1,False)]:
  v=profiles[i];ctr=tuple(sum(p[k] for p in v)/len(v) for k in range(3));cap(m,v,ctr,tex,rev)
def core(far):
 m=Mesh();n=2 if far else 8;front=border(0,4,0,3,.237,n);rear=border(0,4,0,3,0,n)
 # X side and upper cut splay into a deeper pasted-plaster alcove; bottom is the *actual* 960mm sill bearing.
 # Native donated paint sampled at project metric scale across the broad field, not stretched to fit a thumbnail.
 ps=[(-.0002,-.0002,-.0002,.010,.237),(.0022,.0021,.0029,.009,.2357),(.0055,.0060,.0070,.008,.2311),(.009,.010,.0120,.008,.225),(.010,.010,.0130,.008,.218),(.013,.010,.016,.008,.115),(.014,.010,.017,.008,.103),(.017,.0128,.020,.008,.095),(.023,.019,.026,.008,.087),(.032,.025,.035,.008,.084)]
 if far:ps=[ps[i] for i in (0,2,3,4,5,6,8,9)]
 rings=[front]+[ring(L+d,R-d,B+bot,T-top,rad,z,n) for d,bot,top,rad,z in ps]
 for i,(a,b) in enumerate(zip(rings,rings[1:])):band(m,a,b,2.,uv=i==0)
 cap(m,rings[-1],(2,1.40,.084),2.);cap(m,rear,(2,1.5,0),2.,True);band(m,rear,front,2.)
 return m
def bezel(far):
 # Original extruded edge protector. Intentionally not a second, decorative door frame:
 # a 9mm round external tile-termination bead and a genuinely folded return on visible facets.
 n=2 if far else 7;m=Mesh()
 dims=[(-.001,.2445,.009),(-.003,.2465,.0095),(-.003,.24955,.010),(-.00265,.25035,.010),(-.0018,.25082,.010),(.0002,.2510,.010),(.00155,.25055,.0096),(.0025,.24965,.0092),(.0031,.2480,.0090),(.0031,.242,.009),(.0061,.2350,.008),(.0105,.2301,.008),(.0129,.2252,.008),(.0133,.2237,.008),(.0121,.22325,.008),(.0116,.225,.008),(.0094,.2291,.008),(.0051,.2344,.008),(.0018,.2415,.009),(.0017,.2450,.009)]
 if far:dims=[dims[i] for i in (0,1,2,4,5,7,8,9,11,13,14,16,18,19)]
 rr=[ring(L+d,R-d,B+d,T-d,rad,z,n) for d,z,rad in dims]
 for a,b in zip(rr,rr[1:]+rr[:1]):band(m,a,b,.32)
 return m
def sill(far):
 # Ceramic sill is individually modeled; its underside meets the true structural shelf y=.960 between .12 and .216.
 # Glazed nose projects 19 mm beyond tile face; tapered drainage slope is physical, not a painted shadow stripe.
 m=Mesh();S=[(.107,.968),(.115,.961),(.1214,.960),(.214,.960),(.222,.961),(.232,.965),(.265,.965),(.268,.966),(.2691,.968),(.2690,.9715),(.2672,.9736),(.2635,.9743),(.236,.9749),(.205,.9760),(.150,.978),(.111,.979),(.107,.977)]
 if far:S=[S[i] for i in (0,1,2,3,5,6,8,10,12,14,15,16)]
 # Each prism is one real fired sill unit; three serviceable returns with two recessed 3 mm splices.
 for x0,x1 in [(1.274,1.7315),(1.7345,2.2655),(2.2685,2.726)]:
  # cap shape is nonconvex due to actual underside; triangulate in Z,Y
  tang=list(range(len(S)));tris=[]
  def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
  assert sum(S[i][0]*S[(i+1)%len(S)][1]-S[(i+1)%len(S)][0]*S[i][1] for i in range(len(S)))>0
  while len(tang)>3:
   for j,z in enumerate(tang):
    a=tang[j-1];b=tang[(j+1)%len(tang)]
    if cross(S[a],S[z],S[b])<=1e-11:continue
    if any(k not in (a,z,b) and min(cross(S[a],S[z],S[k]),cross(S[z],S[b],S[k]),cross(S[b],S[a],S[k]))>=-1e-12 for k in tang):continue
    tris.append((a,z,b));tang.remove(z);break
   else:raise AssertionError('sill hulling failed')
  tris.append(tuple(tang));lo=[(x0,y,z) for z,y in S];hi=[(x1,y,z) for z,y in S]
  for a,b,c in tris:m.tri(lo[a],lo[b],lo[c],1.5);m.tri(hi[c],hi[b],hi[a],1.5)
  for i in range(len(S)):
   j=(i+1)%len(S);m.quad(lo[j],lo[i],hi[i],hi[j],1.5)
 return m
# Plaque-style mirror has separate dielectric sheet and silvered back, not an invented reflection map.
XM=(1.318,2.682);YM=(1.012,1.786)
def glass(far):
 m=Mesh();n=2 if far else 7;pr=[(.0015,.1112,.009),(.00045,.1119,.010),(0,.1131,.0105),(0,.1152,.0105),(.0005,.11645,.0104),(.00155,.1173,.010)]
 if far:pr=[pr[i] for i in (0,2,3,5)]
 solid(m,[ring(XM[0]+d,XM[1]-d,YM[0]+d,YM[1]-d,rad,z,n) for d,z,rad in pr],1.);return m
def backing(far):
 m=Mesh();n=2 if far else 6;pr=[(.003,.10945,.009),(.0019,.1098,.0095),(.0017,.11072,.010),(.0017,.1112,.010)]
 if far:pr=[pr[i] for i in (0,1,3)]
 solid(m,[ring(XM[0]+d,XM[1]-d,YM[0]+d,YM[1]-d,rad,z,n) for d,z,rad in pr],1.);return m
def mount(far):
 # Four compressible pads physically meet the wall back and the silvered plate. Recess maintains visible shallow shadow all around.
 m=Mesh();n=2 if far else 5
 for x in (1.418,2.582):
  for y in (1.112,1.686):
   pr=[(.005,.084),(.0014,.0862),(0,.0897),(0,.1068),(.0017,.10945)]
   if far:pr=[pr[i] for i in (0,2,4)]
   solid(m,[ring(x-.042+d,x+.042-d,y-.037+d,y+.037-d,.008,z,n) for d,z in pr],.32)
 return m
if __name__=='__main__':
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);part_io.OUT=out;res=[]
 for far in (False,True):
  for name,fn in [('BlindSanitaryWall',core),('RolledTileEdgeTermination',bezel),('ThreeFiredReturnSills',sill),('SealedBackSilver',backing),('PolishedMirrorFrontSheet',glass),('FourMirrorSupportPads',mount)]:res.append(fn(far).save('SM_URB_'+name+('_LOD1' if far else '')+'_006.obj'))
 print(json.dumps(res,indent=2))
