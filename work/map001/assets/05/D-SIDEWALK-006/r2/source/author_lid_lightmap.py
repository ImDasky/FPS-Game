"""Author a non-overlapping second UV layout for the near Larkspur lid from its editable OBJ.
No geometric simplification: top/bottom, four outer returns, two pocket floors and eight pocket
walls use disjoint padded charts. Original normals, UV0 and every face are retained. Output
only a transfer buffer for Godot's native SurfaceTool, not a second asset count."""
from pathlib import Path
import json,math,sys,collections,hashlib
import numpy as np
def go(p,dst,receipt):
 CX=1.13;CT=2.96;HX=.3275;HT=.3735;slotx=.025;slott=.0085;sl=[(-.208,-.248),(.208,.248)]
 pos=[];uv=[];norm=[];fs=[];tag=None
 for l in p.read_text().splitlines():
  a=l.split()
  if not a:continue
  if a[0]=='v':pos.append([float(x) for x in a[1:4]])
  elif a[0]=='vt':uv.append([float(x) for x in a[1:3]])
  elif a[0]=='vn':norm.append([float(x) for x in a[1:4]])
  elif a[0]=='f':
   ids=[[int(q)-1 for q in v.split('/')] for v in a[1:4]];assert all(k[0]==k[1]==k[2]for k in ids);fs.append([k[0] for k in ids])
 pos=np.array(pos);uv=np.array(uv);norm=np.array(norm);fs=np.array(fs);pts=pos[fs];fg=collections.Counter();uses={};out=[];ind=[];boxes={};uvareas=collections.defaultdict(list);cross=collections.defaultdict(set)
 def project(ch,v):
  x,y,z=v;dx=x-CX;dt=-z-CT
  if ch=='Top':return ((dx/HX+1)*.5,(dt/HT+1)*.5),(.007,.007,.578,.712)
  if ch=='Underside':return ((dx/HX+1)*.5,(dt/HT+1)*.5),(.601,.009,.383,.432)
  if ch.startswith('Outer'):
   side=int(ch[-1]);a=dx/HX if side in [0,2]else dt/HT;return ((a+1)*.5,(y-.0713)/.0305),(.009,.731+.066*side,.977,.054)
  slot=int(ch[4]);xx,tt=sl[slot];q=dx-xx;w=dt-tt;off=.60+slot*.200
  if ch.endswith('Floor'):return ((q/slotx+1)*.5,(w/slott+1)*.5),(off,.452,.185,.067)
  side=int(ch[-1]);a=q/slotx if side in [0,2]else w/slott;return ((a+1)*.5,(y-.0845)/.0175),(off,.535+.046*side,.185,.033)
 for f,vs in zip(fs,pts):
  cen=vs.mean(0);xv=vs[:,0];ys=vs[:,1];ts=-vs[:,2];dx=cen[0]-CX;dt=-cen[2]-CT
  if np.ptp(ys)<1e-7 and abs(cen[1]-.0716)<.00007:ch='Underside'
  else:
   slix=next((k for k,(px,pt)in enumerate(sl)if abs(dx-px)<=slotx+.00001 and abs(dt-pt)<=slott+.00001),None)
   if slix is not None and np.max(ys)<=.08521:ch='Slot'+str(slix)+'Floor'
   elif slix is not None and np.min(ys)<.086:
    px,tt=sl[slix];s=(2 if dt>tt else 0)if np.ptp(xv)>=np.ptp(ts)else(1 if dx>px else 3);ch='Slot'+str(slix)+'Edge'+str(s)
   elif np.min(ys)<.095:
    s=(2 if dt>=0 else 0)if np.ptp(xv)>=np.ptp(ts)else (1 if dx>=0 else 3);ch='Outer'+str(s)
   else:ch='Top'
  xx=[]
  for ii in f:
   xy,b=project(ch,pos[ii]);boxes[ch]=b;at=(round(b[0]+xy[0]*b[2],8),round(b[1]+xy[1]*b[3],8));assert min(at)>=0 and max(at)<=1,(ch,at)
   k=(int(ii),ch)
   if k not in uses:
    uses[k]=len(out);u,v=uv[ii];out.append([*pos[ii],*norm[ii],u,1.-v,*at])
   xx.append(uses[k])
  ar=np.array([out[i][-2:] for i in xx]);ab=ar[1]-ar[0];ac=ar[2]-ar[0];det=ab[0]*ac[1]-ab[1]*ac[0]
  if abs(det)<1e-12:raise ValueError((ch,'zero UV2 face',vs.tolist(),ar.tolist()))
  uvareas[ch].append(abs(det)*.5);cross[ch].add(1 if det>0 else -1);fg[ch]+=1
  ind.extend([xx[0],xx[2],xx[1]]) # Godot uses clockwise native front faces.
 assert len(cross)==16 and all(len(s)==1 for s in cross.values()),cross
 # Each planar/star-shaped chart has a monotone coordinate and constant triangle orientation.
 # Ensure every complete chart lives in its own exclusive padded rectangle.
 for a,aa in boxes.items():
  for b,bb in boxes.items():
   if a==b:continue
   assert aa[0]+aa[2]<=bb[0]or bb[0]+bb[2]<=aa[0]or aa[1]+aa[3]<=bb[1]or bb[1]+bb[3]<=aa[1],(a,b)
 dst.write_text(json.dumps({'v':out,'i':ind},separators=(',',':')))
 rec={'input':p.name,'obj_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'faces':len(fs),'native_rows':len(out),'native_indices':len(ind),'chart_count':len(boxes),'charts':{k:{'rect':v,'triangles':fg[k],'uv_area':sum(uvareas[k]),'min_triangle_uv_area':min(uvareas[k]),'folds':len(cross[k])-1}for k,v in sorted(boxes.items())},'sum_nonoverlapping_uv_area':sum(sum(v)for v in uvareas.values()),'notes':'Art-authored lightmap-only layout. All sixteen chart rectangles are disjoint, every triangle has positive area and consistent winding within its chart; source geometry/normals and UV0 are identical. Not an actual baked lightmap or target GPU result.'}
 receipt.write_text(json.dumps(rec,indent=2)+'\n');print('authored secondary UV',len(fs),len(out),len(cross))
if __name__=='__main__':go(*map(Path,sys.argv[1:4]))
