"""Cresset Yard A-WALL-009 editable source. Native metres +Y up and +Z toward street.
Build with Python 3, numpy, scipy, Pillow. Point --height at *original* K-BRICK-001
2048x1024 16-bit height. Output only this asset; it never edits the receiver.
"""
from pathlib import Path
import argparse,math,json,hashlib
import numpy as np
from PIL import Image
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates,gaussian_filter

parser=argparse.ArgumentParser();parser.add_argument('--height',required=True,type=Path);parser.add_argument('--output',required=True,type=Path);args=parser.parse_args();out=args.output;out.mkdir(exist_ok=True,parents=True)
donor=args.height.read_bytes();assert hashlib.sha256(donor).hexdigest()=='beaa3e41feeaafbf7e0b9fc757a0ad56f0ff550c9beddab3448f5f4ce12779cf'
H=np.asarray(Image.open(args.height)).astype('f8')/65535;assert H.shape==(1024,2048)
generator={}
def area(P): return .5*sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,P[1:]+P[:1]))
def ear(P):
 # Triangulate simple rectilinear/concave cross-sections; excludes points on external supporting lines.
 order=list(range(len(P)));rr=[]
 def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
 while len(order)>3:
  for j,b in enumerate(order):
   a,c=order[j-1],order[(j+1)%len(order)]
   if cross(P[a],P[b],P[c])<=1e-10:continue
   if any(min(cross(P[a],P[b],P[i]),cross(P[b],P[c],P[i]),cross(P[c],P[a],P[i]))>=-1e-10 for i in order if i not in [a,b,c]):continue
   rr.append((a,b,c));order.pop(j);break
  else:raise ValueError(('cannot triangulate cross-section',P,order))
 rr.append(tuple(order));return rr
class Geo:
 def __init__(self,name):self.name=name;self.vertices=[];self.faces=[];self.uvs=[];self.aux={}
 def vert(self,v):self.vertices.append(tuple(v));return len(self.vertices)-1
 def tri(self,t,uv=None):
  vs=np.array([self.vertices[v] for v in t]);n=np.cross(vs[1]-vs[0],vs[2]-vs[0]);nn=np.linalg.norm(n);assert nn>1e-10,(self.name,t);self.faces.append(tuple(t))
  if uv is None:
   a=np.argmax(abs(n));u=(vs[:,0] if a!=0 else -vs[:,2]);v=(vs[:,1] if a!=1 else -vs[:,2]);uv=np.column_stack((u,v))/1.4
  self.uvs.append(np.array(uv))
 def section(self,axis,lo,hi,ring):
  # The (u,v) plane's positive normal is the direction of extrusion. Sections are authored, not shader offsets.
  if area(ring)<0:ring=list(reversed(ring))
  ix=[(1,2),(2,0),(0,1)][axis];low=[];high=[]
  for pos,lst in [(lo,low),(hi,high)]:
   for u,v in ring:
    vtx=[0.]*3;vtx[axis]=pos;vtx[ix[0]]=u;vtx[ix[1]]=v;lst.append(self.vert(vtx))
  cap=ear(ring)
  for a,b,c in cap:self.tri((low[c],low[b],low[a]));self.tri((high[a],high[b],high[c]))
  for i in range(len(ring)):
   j=(i+1)%len(ring);self.tri((low[i],low[j],high[j]));self.tri((low[i],high[j],high[i]))
 def write(self,filename):
  p=out/filename;lut={};uvs=[];fu=[]
  for tt in self.uvs:
   tr=[]
   for x,y in tt:
    k=(round(float(x),7),round(float(y),7))
    if k not in lut:lut[k]=len(uvs)+1;uvs.append(k)
    tr.append(lut[k])
   fu.append(tr)
  with p.open('w') as f:
   f.write('# Cresset Yard. Original solid profile or source-registered scan relief, metre Y-up.\no '+self.name+'\n')
   for x,y,z in self.vertices:f.write(f'v {x:.7f} {y:.7f} {z:.7f}\n')
   for u,v in uvs:f.write(f'vt {u:.7f} {v:.7f}\n')
   # Not one hard planar normal per triangle on the brick face. Smooth only the scanned front; top/back remain sharp.
   smooth=None
   for j,((a,b,c),(u,v,w)) in enumerate(zip(self.faces,fu)):
    m='1' if j<self.aux.get('front_faces',0) else 'off'
    if m!=smooth:f.write('s '+m+'\n');smooth=m
    f.write(f'f {a+1}/{u} {b+1}/{v} {c+1}/{w}\n')
  v=np.array(self.vertices);return dict(file=filename,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),vertices=len(v),triangles=len(self.faces),minimum_m=v.min(0).round(6).tolist(),maximum_m=v.max(0).round(6).tolist(),**self.aux)
# Cast front piers with a drafted exposed edge, angled face-to-return and deep rear shoulders.
# End plates share the 0m/4m modular planes. Piers step around a 0.87m depression.
upr=Geo('CastCheeks'); lx,rx=.637,3.412
def pier(left,front,inner,inset0,inset1):
 if left:X=lambda a:a;outer=0
 else:X=lambda a:4-a;outer=0
 ring=[(X(outer),front),(X(inner-.032),front),(X(inner-.012),front-.009),(X(inner),front-.027),(X(inner),-.187),(X(inner+inset0),-.213),(X(inner+inset0),-.742),(X(inner+inset0+inset1),-.777),(X(inner+inset0+inset1),-1.017),(X(outer),-1.017)]
 return [(z,x) for x,z in ring]
upr.section(1,0,3.093,pier(True,.018,lx,.026,.022));upr.section(1,0,3.093,pier(False,.018,4-rx,.026,.022))
# Precast front head profile: plumb back, lower chamfer incl. moulded genuine 12x12mm drip recess under nose.
hd=Geo('DrippedPortalHead')
hd.section(0,0,4,[(3.055,-1.017),(3.055,-.057),(3.050,-.040),(3.034,-.020),(3.028,.011),(3.028,.047),(3.041,.051),(3.041,.061),(3.028,.064),(3.028,.094),(3.043,.106),(3.302,.106),(3.325,.083),(3.343,.014),(3.362,-.301),(3.355,-1.017)])
# Upper structural breast and topped coping with sloping weathering ledge (stays below standard 4m datum).
up=Geo('WeatheredUpperBand')
up.section(0,0,4,[(3.334,-1.017),(3.334,-.003),(3.348,.011),(3.776,.011),(3.795,-.003),(3.795,-1.017)])
cp=Geo('WatershedCoping')
cp.section(0,0,4,[(3.771,-1.017),(3.767,-.005),(3.749,.033),(3.749,.065),(3.761,.080),(3.865,.080),(3.880,.066),(4.000,-1.017)])
# Integrated bed/support: flat 0m front socket; shallow actual 11mm upslope to back; closed underside.
fl=Geo('RecessedApron')
fl.section(0,lx-.013,rx+.013,[(-.12,-.932),(-.12,.018),(-.006,.018),(0,.009),(.011,-.817),(.011,-.932)])
# Deliberately behind, not in front of, the 800mm-deep recess.
pl=Geo('RearKicker')
pl.section(0,lx-.009,rx+.009,[(.010,-.957),(.010,-.710),(.239,-.710),(.263,-.729),(.271,-.752),(.275,-.955)])
# Deep two-sided shoulders and flat infill substrates physically occlude the rear.
# The brick is backed; back face and boundary rims are generated in the same solid with positive volume.
con={'CastCheeks':upr,'DrippedPortalHead':hd,'WeatheredUpperBand':up,'WatershedCoping':cp,'RecessedApron':fl,'RearKicker':pl}
def brick(tier):
 g=Geo('ScanRegisteredInfill'+tier);x0,x1=.621,3.433;y0,y1=.252,3.084
 # Published source pitch 2.4 x 1.2 m; include a register shift, not vertical stretching.
 ux=.127;vy=.413
 def sample(x,y):
  uv=np.column_stack((x/2.4+ux,y/1.2+vy)); pix=np.vstack((((1-uv[:,1])*1024-.5)%1024,(uv[:,0]*2048-.5)%2048))
  h=map_coordinates(H,pix,order=1,mode='grid-wrap')
  return -.830+.060*(h-.75),uv
 # Progressive error-directed refinement in actual measured source, on a fine sampling grid.
 # This is not a nominal whole-level millimetre grid. All tiers retain exact perimeter corners.
 fx=np.linspace(x0,x1,239);fy=np.linspace(y0,y1,243);xx,yy=np.meshgrid(fx,fy);pts=np.column_stack((xx.ravel(),yy.ravel()));z,uv=sample(pts[:,0],pts[:,1])
 sel=np.zeros(xx.shape,bool);stride=7 if tier=='Near' else 13
 sel[::stride,::stride]=True
 for row in [0,-1]:sel[row,::stride]=True;sel[row,-1]=True
 for col in [0,-1]:sel[::stride,col]=True;sel[-1,col]=True
 seeds=np.flatnonzero(sel.ravel())
 maxnew=[5200,4400,2600] if tier=='Near' else [1150,700]
 for take in maxnew:
  dt=Delaunay(pts[seeds]);sid=dt.find_simplex(pts);assert np.all(sid>=0)
  tx=dt.transform[sid];bary=np.einsum('ijk,ik->ij',tx[:,:2],pts-tx[:,2]);wr=np.column_stack((bary,1-bary.sum(axis=1)))
  pred=np.sum(wr*z[seeds[dt.simplices[sid]]],axis=1);err=np.abs(z-pred);err[seeds]=-1
  # One error peak per contributing triangle, not an entire clustered row of nearly duplicate points.
  top=np.argsort(-err,kind='stable');hit=np.unique(sid[top],return_index=True)[1];top=top[np.sort(hit)];keep=top[err[top]>(.00065 if tier=='Near' else .00135)][:take]
  seeds=np.unique(np.r_[seeds,keep])
 dt=Delaunay(pts[seeds]);v=pts[seeds];zs=z[seeds];uvs=uv[seeds]
 for (x,y),zz in zip(v,zs):g.vert((x,y,zz))
 for tri in dt.simplices:g.tri(tuple(tri),uvs[tri])
 g.aux['front_faces']=len(g.faces)
 # Find all real hull edges, ordered edge by edge, so front, side and back share actual point indices.
 edge={}
 for t in dt.simplices:
  for a,b in [(t[0],t[1]),(t[1],t[2]),(t[2],t[0])]:
   key=(min(a,b),max(a,b))
   if key in edge:del edge[key]
   else:edge[key]=(a,b)
 outer={a:b for a,b in edge.values()};start=next(iter(outer));loop=[start]
 while outer[loop[-1]]!=start:loop.append(outer[loop[-1]])
 assert len(outer)==len(loop);back={i:g.vert((v[i,0],v[i,1],-1.017)) for i in loop};center=g.vert(((x0+x1)/2,(y0+y1)/2,-1.017))
 for a,b in zip(loop,loop[1:]+loop[:1]):g.tri((b,a,back[a]));g.tri((b,back[a],back[b]));g.tri((back[b],back[a],center))
 sid=dt.find_simplex(pts);tx=dt.transform[sid];ba=np.einsum('ijk,ik->ij',tx[:,:2],pts-tx[:,2]);wr=np.column_stack((ba,1-ba.sum(axis=1)));pred=np.sum(wr*z[seeds[dt.simplices[sid]]],axis=1)
 g.aux.update(scan_front_points=len(seeds),scan_profile_span_mm=round((zs.max()-zs.min())*1000,3),source_error_mean_mm=round(np.abs(z-pred).mean()*1000,3),source_error_p95_mm=round(np.percentile(np.abs(z-pred),95)*1000,3),tested_height_stations=len(z),height_gain_m_per_normalized_unit=.06)
 return g
for name,geo in con.items():generator[name]=geo.write('SM_URB_Cresset'+name+'_009.obj')
for tier in ['Near','Far']:generator['Infill'+tier]=brick(tier).write('SM_URB_CressetResealedInfill'+('' if tier=='Near' else '_LOD1')+'_009.obj')
(out/'source-dimensions.json').write_text(json.dumps({'asset':'A-WALL-009','name':'Cresset Yard infilled loading alcove','engine_space':'m; +Y up, +Z street; lower-left joint at origin, nominal 4m x 4m service section','source_height':'K-BRICK-001 exact 16-bit source '+hashlib.sha256(donor).hexdigest(),'scope':'Geometry and UVs, not native test or art approval. Frame true solid drip profile, back wall source-registered relief and less dense alternate, no door or new gameplay.','roles':generator},indent=2)+'\n')
print([(k,z['triangles']) for k,z in generator.items()])
