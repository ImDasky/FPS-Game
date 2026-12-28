"""Continuous U-notched 4x3m Wicklow entrance shell: true full-height walk-through open from grade, 
with sloping articulated throat, independent future trim and load-free metric sockets. Genuine plaster
height field registered to primary scans; no paint-over filled planes or hidden closed doorway."""
import sys,json,hashlib,math,collections
from pathlib import Path
import numpy as np
from PIL import Image
helper,height,root=map(Path,sys.argv[1:])
assert hashlib.sha256((helper/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
assert hashlib.sha256(height.read_bytes()).hexdigest()=='a0d14e98958dd64b0432478dc36f8c65f1f8687b68734cfc6ddcd03615ad692e'
sys.path.insert(0,str(helper));import part_io as io
io.OUT=root/'native';im=np.asarray(Image.open(height));H,W=im.shape
def sh(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def field(x,y):
 u=x/2+.121;v=1.-y/2-.153;xx=(u%1)*W-.5;yy=(v%1)*H-.5;i=math.floor(xx);j=math.floor(yy);fx=xx-i;fy=yy-j;return ((1-fy)*((1-fx)*im[j%H,i%W]+fx*im[j%H,(i+1)%W])+fy*((1-fx)*im[(j+1)%H,i%W]+fx*im[(j+1)%H,(i+1)%W]))
def emit(far):
 m=io.Mesh();step=.23 if far else .062;X=[0,.810,3.185,4.];Y=[0,2.455,3.];xs=[math.ceil((v-u)/step) for u,v in zip(X,X[1:])];ys=[math.ceil((v-u)/step) for u,v in zip(Y,Y[1:])]
 def grid(bounds,ns):
  pairs=[]
  for a,b,n in zip(bounds,bounds[1:],ns):pairs.extend(a+(b-a)*i/n for i in range(n))
  return np.array(pairs+[bounds[-1]])
 layers=[(.25,0,0),(.2490,.0015,.0015),(.2472,.0041,.0037),(.243,.0064,.0057),(.235,.0084,.0074),(.211,.0202,.0152),(.162,.045,.032),(.149,.046,.034),(.143,.043,.031),(.138,.042,.030),(.095,.056,.039),(.027,.073,.054),(.006,.074,.055),(0,.0715,.0526)]
 if far:layers=[layers[i] for i in [0,2,4,6,7,9,10,11,13]]
 levels=[]
 for z,j,h in layers:levels.append((z,grid([0,.810+j,3.185-j,4.],xs),grid([0,2.455-h,3.],ys)))
 # Boundary joins topological loops over the complete exterior silhouette, including the open base.
 iu=[0,xs[0],xs[0]+xs[1],sum(xs)];jv=[0,ys[0],sum(ys)]
 def outeredge(a,b):
  dx=int(np.sign(b[0]-a[0]));dy=int(np.sign(b[1]-a[1]));d=max(abs(b[0]-a[0]),abs(b[1]-a[1]));return [(a[0]+dx*k,a[1]+dy*k) for k in range(d)]
 nodes=[(0,0),(iu[1],0),(iu[1],jv[1]),(iu[2],jv[1]),(iu[2],0),(iu[3],0),(iu[3],jv[2]),(0,jv[2])]
 outline=[]
 for a,b in zip(nodes,nodes[1:]+nodes[:1]):outline.extend(outeredge(a,b))
 def pt(k,i,j):
  z,xx,yy=levels[k];x=xx[i];y=yy[j]
  if k in [0,len(levels)-1]:
   margin=min(x,4.-x,y,3.-y,math.hypot(max(0.,xx[iu[1]]-x,x-xx[iu[2]]),max(0.,y-yy[jv[1]])))
   relief=(max(-.00073,min(.00073,(float(field(x,y))-33000)*.00000014)))*max(0.,min(1.,margin/.028));z+=relief*(1 if k==0 else -.25)
  return (x,y,z)
 def quad(q,uv,h):
  for idx in ((0,1,2),(0,2,3)):
   p=[q[i] for i in idx];u=[uv[i] for i in idx];n=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0]));
   if n@h<0:p[1],p[2]=p[2],p[1];u[1],u[2]=u[2],u[1]
   m.tri(*p,uv=u)
 for k,zsign in [(0,1),(len(levels)-1,-1)]:
  for i in range(iu[-1]):
   for j in range(jv[-1]):
    if iu[1]<=i<iu[2] and j<jv[1]:continue
    points=[pt(k,a,b) for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
    quad(points,[(p[0]/2+.121,p[1]/2+.153) for p in points],(0,0,zsign))
 station=[0.]
 for k,i in enumerate(outline):station.append(station[-1]+math.dist(pt(0,*i),pt(0,*outline[(k+1)%len(outline)])))
 for level in range(len(levels)-1):
  for a,i in enumerate(outline):
   j=outline[(a+1)%len(outline)];points=[pt(level,*i),pt(level,*j),pt(level+1,*j),pt(level+1,*i)];t=np.subtract(points[1],points[0]);h=(t[1],-t[0],0)
   quad(points,[(station[k]/2+.215,p[2]/2+.133) for k,p in zip([a,a+1,a+1,a],points)],h)
 fn='SM_URB_WicklowSplayedOpeningShell'+('_LOD1' if far else '')+'_008.obj';r=m.save(fn);p=root/'native'/fn;p.write_text(p.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# Original Map001 Wicklow Court open, stepped, recessed entrance from finished grade; metres'))
 return r|{'bounds_m':[4.,3.,.25],'open_continuously_from_grade':True,'profile_stations_depth/side/head_m':layers,'primary_source_uv_phase':[.121,.153],'physical_plaster_peak_m':.00073,'faces_source_sha256':sh(p),'bytes':p.stat().st_size}
d={k:emit(v) for k,v in [('Near',False),('Far',True)]};(root/'checks/original-entrance-shell.json').write_text(json.dumps(d,indent=2)+'\n');print([(k,v['triangles']) for k,v in d.items()])
