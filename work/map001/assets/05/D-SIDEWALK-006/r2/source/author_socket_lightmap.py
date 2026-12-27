"""Secondary lightmap UVs for both tiny actual lifting liners. Avoids losing real sub-mm folded
triangles in automatic unwrap. Equivalent transfer interface to the primary lid authoring helper."""
from pathlib import Path
import sys,json,hashlib
from collections import Counter,defaultdict
import numpy as np
def go(p,dst,r):
 vs=[];uv=[];no=[];fc=[]
 for l in p.read_text().splitlines():
  a=l.split()
  if not a:continue
  if a[0]=='v':vs.append(list(map(float,a[1:])))
  elif a[0]=='vt':uv.append(list(map(float,a[1:])))
  elif a[0]=='vn':no.append(list(map(float,a[1:])))
  elif a[0]=='f':fc.append([int(v.split('/')[0])-1 for v in a[1:]])
 vs=np.array(vs);uses={};out=[];ii=[];boxes={};area=defaultdict(list);cross=defaultdict(set)
 centers=[(.922,2.712),(1.338,3.208)];hx=.02472;ht=.00824;lo=.08530;up=.09562
 for fs in fc:
  v=vs[fs];c=v.mean(0);slot=0 if c[0]<1.13 else 1;x0,t0=centers[slot];xx=v[:,0];ts=-v[:,2];y=v[:,1]
  ymin,ymax=round(float(min(y)),7),round(float(max(y)),7)
  if abs(ymax-ymin)<1e-7 and abs(ymin-lo)<.00001:kind='bottom'
  elif abs(ymax-ymin)<1e-7 and abs(ymin-.08704)<.00001:kind='floor'
  elif ymin>=.09494:kind='lip'
  else:
   outer=ymin<.086
   side=(2 if -c[2]>t0 else 0)if np.ptp(xx)>=np.ptp(ts) else (1 if c[0]>x0 else 3)
   kind=('outer'if outer else'inner')+str(side)
  row=[]
  for idx in fs:
   x,y,z=vs[idx];dx,dt=x-x0,-z-t0;ox,oy=.006+.497*slot,.008
   if kind in ['bottom','floor','lip']:
    ranks={'lip':0,'floor':1,'bottom':2};box=(ox,oy+ranks[kind]*.17,.482,.153);a,b=(dx/hx+1)/2,(dt/ht+1)/2
   else:
    side=int(kind[-1]);outer=kind.startswith('outer');box=(ox,.522+(.235 if not outer else 0)+.056*side,.482,.045)
    a=(dx/hx+1)/2 if side in [0,2]else (dt/ht+1)/2;b=(y-lo)/(up-lo)
   k=(idx,slot,kind);boxes[(slot,kind)]=box;lmu,lmv=box[0]+a*box[2],box[1]+b*box[3]
   if k not in uses:
    uses[k]=len(out);u,w=uv[idx];out.append([*vs[idx],*no[idx],u,1-w,lmu,lmv])
   row.append(uses[k])
  au=np.array([out[j][-2:]for j in row]);a,b=au[1]-au[0],au[2]-au[0];det=a[0]*b[1]-a[1]*b[0]
  assert abs(det)>1e-12,(kind,vs[fs].tolist());kk=(slot,kind);area[kk].append(abs(det)*.5);cross[kk].add(1 if det>0 else -1);ii.extend([row[0],row[2],row[1]])
 assert all(len(s)==1 for s in cross.values())
 for k,a in boxes.items():
  for j,b in boxes.items():
   if j==k:continue
   assert a[0]+a[2]<=b[0]or b[0]+b[2]<=a[0]or a[1]+a[3]<=b[1]or b[1]+b[3]<=a[1]
 dst.write_text(json.dumps({'v':out,'i':ii},separators=(',',':')));r.write_text(json.dumps({'input':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'faces':len(fc),'vertices':len(out),'indices':len(ii),'charts':{str(k):{'rect':boxes[k],'faces':len(a),'min_area':min(a),'folds':0}for k,a in area.items()},'uv_area_sum':sum(sum(a)for a in area.values()),'scope':'Positive nonoverlapping projected second UV charts; same authored surface geometry and primary normals/UV.'},indent=2)+'\n');print(p.name,len(fc),len(out),len(area))
if __name__=='__main__':go(*map(Path,sys.argv[1:4]))
