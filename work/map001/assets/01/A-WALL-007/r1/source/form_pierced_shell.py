"""Single continuous 4 x 3 x .25 metre residential wall with two truly through-cut narrow sashes and deep
manufactured plaster returns. Connected lattice/cavity rings, not loose boxwork; correct through-holes from
both sides and texture-registered weather relief. Mesh includes actual inner dimensions, no lens trick."""
from pathlib import Path
import sys,math,json,hashlib
import numpy as np
from PIL import Image
lib,out,height,report=map(Path,sys.argv[1:5]);assert hashlib.sha256((lib/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
assert hashlib.sha256(height.read_bytes()).hexdigest()=='a0d14e98958dd64b0432478dc36f8c65f1f8687b68734cfc6ddcd03615ad692e'
sys.path.insert(0,str(lib));import part_io as io
io.OUT=out;im=np.asarray(Image.open(height),dtype=float);assert im.ndim==2;med=float(np.median(im))
X=(0.,1.02,1.78,2.13,2.89,4.);Y=(0.,.914,2.45,3.)
def bil(x,y):
 ux=((x/2.0)%1)*im.shape[1]-.5;uy=((-y/2.0)%1)*im.shape[0]-.5;i=math.floor(ux);j=math.floor(uy);tx=ux-i;ty=uy-j
 a=im[j%im.shape[0],i%im.shape[1]];b=im[j%im.shape[0],(i+1)%im.shape[1]];c=im[(j+1)%im.shape[0],i%im.shape[1]];d=im[(j+1)%im.shape[0],(i+1)%im.shape[1]]
 return ((a*(1-tx)+b*tx)*(1-ty)+(c*(1-tx)+d*tx)*ty)
def drect(x,y,a,b,l,t):
 return math.hypot(max(0.,a-x,x-b),max(0.,l-y,y-t))
def Q(m,pts,uv,normal):
 def tr(idx):
  p=[pts[k] for k in idx];u=[uv[k] for k in idx];a,b,c=np.array(p);cr=np.cross(b-a,c-a)
  if cr@normal<0:p=[p[0],p[2],p[1]];u=[u[0],u[2],u[1]]
  m.tri(*p,uv=u)
 tr((0,1,2));tr((0,2,3))
def gs(v,n):
 arr=[];cuts=[0]
 for a,b,k in zip(v,v[1:],n):
  arr.extend([a+(b-a)*j/k for j in range(k)]);cuts.append(cuts[-1]+k)
 return arr+[v[-1]],cuts
def shifted(hx,low,high):
 return [0.,X[1]+hx,X[2]-hx,X[3]+hx,X[4]-hx,4.],[0.,Y[1]+low,Y[2]-high,3.]
def build(far):
 m=io.Mesh();dist=.205 if far else .052;nx=[math.ceil((b-a)/dist) for a,b in zip(X,X[1:])];ny=[math.ceil((b-a)/dist) for a,b in zip(Y,Y[1:])]
 # (depth, each side inset, bottom inset, upper inset); cast lining folds toward independent recessed seat.
 layers=[(.25,0,0,0),(.2482,.0022,.0015,.00225),(.245,.0043,.0028,.0049),(.236,.0063,.0041,.0064),
 (.166,.028,.014,.026),(.148,.030,.016,.028),(.140,.030,.016,.028),(.138,.024,.013,.023),(.087,.024,.013,.023),(.0045,.023,.012,.022),(.0015,.0205,.0108,.020),(.0,.0185,.0095,.0185)]
 if far:layers=[layers[i] for i in (0,2,4,5,6,7,8,10,11)]
 levels=[]
 for z,hx,l,t in layers:
  x,y=shifted(hx,l,t);a,xc=gs(x,nx);b,yc=gs(y,ny);levels.append((z,a,b,xc,yc))
 def pos(lev,i,j,relief=False):
  z,x,y,xc,yc=levels[lev];a=x[i];b=y[j]
  if relief:
   d=min(a,4.-a,b,3.-b,drect(a,b,x[xc[1]],x[xc[2]],y[yc[1]],y[yc[2]]),drect(a,b,x[xc[3]],x[xc[4]],y[yc[1]],y[yc[2]]))
   fade=min(1.,max(0.,d/.035));r=max(-.00084,min(.00084,(bil(a,b)-med)*.00000015));z+=r*fade*(1. if lev==0 else -.35)
  return (a,b,z)
 for lev,sg in [(0,1),(len(levels)-1,-1)]:
  z,x,y,xc,yc=levels[lev]
  for i in range(len(x)-1):
   for j in range(len(y)-1):
    if yc[1]<=j<yc[2] and (xc[1]<=i<xc[2] or xc[3]<=i<xc[4]):continue
    ids=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];pp=[pos(lev,u,v,True) for u,v in ids];Q(m,pp,[(p[0]/2.,p[1]/2.) for p in pp],(0,0,sg))
 def outline(ia,ib,ja,jb):return [(i,ja) for i in range(ia,ib)]+[(ib,j) for j in range(ja,jb)]+[(i,jb) for i in range(ib,ia,-1)]+[(ia,j) for j in range(jb,ja,-1)]
 xc=levels[0][3];yc=levels[0][4]
 for ia,ib,ja,jb,outside in [(0,xc[-1],0,yc[-1],True),(xc[1],xc[2],yc[1],yc[2],False),(xc[3],xc[4],yc[1],yc[2],False)]:
  loop=outline(ia,ib,ja,jb);stations=[0.]
  for k,a in enumerate(loop):stations.append(stations[-1]+math.dist(pos(0,*a),pos(0,*loop[(k+1)%len(loop)])))
  use=[0,len(levels)-1] if outside else list(range(len(levels)))
  for lo,hi in zip(use,use[1:]):
   for k,p in enumerate(loop):
    v=loop[(k+1)%len(loop)];pp=[pos(lo,*p),pos(lo,*v),pos(hi,*v),pos(hi,*p)];d=np.array(pp[1])-pp[0];sg=1 if outside else -1;h=np.array([d[1]*sg,-d[0]*sg,0.])
    Q(m,pp,[(stations[k]/2.,pp[0][2]/2.),(stations[k+1]/2.,pp[1][2]/2.),(stations[k+1]/2.,pp[2][2]/2.),(stations[k]/2.,pp[3][2]/2.)],h)
 name='SM_URB_RidgemerePiercedRenderedShell'+('_LOD1' if far else '')+'_007.obj';r=m.save(name);f=out/name;f.write_text(f.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# Original Map001 Ridgemere R1 continuous two-sash pierced residence shell in Godot metric coordinates'))
 return {**r,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size,'side_profiles':layers,'sampled_relief_sha256':hashlib.sha256(height.read_bytes()).hexdigest(),'clear_street_openings':[list(p) for p in [(X[1],X[2],Y[1],Y[2]),(X[3],X[4],Y[1],Y[2])]],'through_cavities':2,'profile_depth_mm':250,'front_maximum_abs_scan_displacement_mm':.84}
r={n:build(f) for n,f in [('Near',False),('Far',True)]};report.write_text(json.dumps(r,indent=2)+'\n');print([(k,v['triangles'],v['bytes']) for k,v in r.items()])
