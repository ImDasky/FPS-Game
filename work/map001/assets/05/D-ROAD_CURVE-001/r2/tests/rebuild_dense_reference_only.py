"""Older deliberately dense comparative tessellation; not an additional shipping asset."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"source"))
import build_curve as b
from build_curve import np,math,collections,clip
def subd(v,f,n):
 out=[];tris=[];index={};ct=collections.Counter();step=4/n
 def vid(a):
  r=np.round(a,8);k=tuple(r)
  i=index.get(k)
  if i is None:i=len(out);out.append(r);index[k]=i
  return i
 def add(a,b,c):
  # Cut points exactly on the source plane or at shared corners can duplicate.
  if np.linalg.norm(np.cross(b[:3]-a[:3],c[:3]-a[:3]))<1.5e-14:ct['zero_cut_caps']+=1;return
  tris.append([vid(a),vid(b),vid(c)])
 for face in f:
  tri=v[face];lo,hi=min(tri[:,2]),max(tri[:,2]);start=int(math.floor(-hi/step+1.e-8));end=int(math.ceil(-lo/step-1.e-8))-1
  if start>=end:add(*tri);continue
  for i in range(start,end+1):
   poly=clip(clip(tri,-i*step,False),-(i+1)*step,True)
   for j in range(1,len(poly)-1):add(poly[0],poly[j],poly[j+1])
 return np.asarray(out),np.asarray(tris,dtype='<u4'),ct

if __name__=="__main__":
 b.subd=subd;b.main()
