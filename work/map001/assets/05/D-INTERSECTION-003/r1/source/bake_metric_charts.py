"""Metric light-map charts for bent original street pieces; source-axis grouped per connected physical face before the turn. No projection overlap between islands/surfaces."""
from collections import defaultdict
import numpy as np,math
def add_charts(parts):
 charts=[];tree=[]
 for si,(pre,prod,f) in enumerate(parts):
  # Weld identical physical positions for adjacency only. Render normals/UV/tangents remain split exactly as authored.
  pts=np.round(pre[:,:3],7);_,ids=np.unique(pts,axis=0,return_inverse=True);pid=ids[f];cross=np.cross(pts[f[:,1]]-pts[f[:,0]],pts[f[:,2]]-pts[f[:,0]]);axis=np.argmax(abs(cross),axis=1);labels=axis*2+(cross[np.arange(len(f)),axis]<0);root=np.arange(len(f))
  def find(k):
   while root[k]!=k:root[k]=root[root[k]];k=root[k]
   return int(k)
  edges={}
  for k,(p,q,s) in enumerate(pid):
   a=int(labels[k])
   for aa,bb in [(p,q),(q,s),(s,p)]:
    if aa==bb:continue
    key=(a,int(min(aa,bb)),int(max(aa,bb)));other=edges.setdefault(key,k)
    if other!=k:
     m,n=find(k),find(other)
     if m!=n:root[max(m,n)]=min(m,n)
  groups=defaultdict(list)
  for k in range(len(f)):groups[find(k)].append(k)
  byface=np.full(len(f),-1,dtype=np.int32)
  for member in groups.values():
   ix=np.asarray(member);norm=int(axis[member[0]]);dim=[[1,2],[0,2],[0,1]][norm];ii=np.unique(f[ix]);lo=pre[ii][:,dim].min(axis=0);hi=pre[ii][:,dim].max(axis=0);ext=hi-lo; assert min(ext)>1e-10,(si,member[0],ext)
   byface[ix]=len(charts);charts.append((dim,lo,ext))
  tree.append(byface)
 area=sum(e[0]*e[1] for d,l,e in charts);pad=max(.001,2.5*math.sqrt(area)/1024)
 rect=sorted([(max(e),min(e),i)for i,(_,_,e)in enumerate(charts)],reverse=True)
 options=[]
 for w in np.linspace(max(rect[0][0]+2*pad,math.sqrt(area)*.75),max(rect[0][0]+2*pad,math.sqrt(area)*2),17):
  shelves=[];place={}
  for a,b,i in rect:
   aw=a+2*pad;bh=b+2*pad
   poss=[(y,ii)for ii, (x,y,h)in enumerate(shelves)if h+1.e-12>=bh and w-x+1.e-12>=aw]
   if poss:
    _,ii=min(poss);x,y,h=shelves[ii];shelves[ii]=[x+aw,y,h]
   else:y=sum(p[2]for p in shelves);x=0;shelves.append([aw,y,bh])
   place[i]=(x+pad,y+pad)
  h=sum(p[2] for p in shelves);options.append((max(w,h),w*h,dict(place)))
 size,_,place=min(options,key=lambda a:(a[0],a[1]));new=[];minuv=5.
 for (pre,prod,ff),byface in zip(parts,tree):
  vv=[];out=[];index={}
  for fn,face in enumerate(ff):
   ci=int(byface[fn]);dim,lo,e=charts[ci];cx,cy=place[ci];b=[]
   for ix in face:
    key=(int(ix),ci);k=index.get(key)
    if k is None:
     uv=pre[ix,dim]-lo
     if e[0]<e[1]:uv=uv[::-1]
     k=len(vv);index[key]=k;vv.append(np.r_[prod[ix],(uv+[cx,cy])/size])
    b.append(k)
   out.append(b)
  v=np.asarray(vv,dtype='<f4');f=np.asarray(out,dtype='<u4');t=v[:,12:14];q=t[f[:,1]]-t[f[:,0]];s=t[f[:,2]]-t[f[:,0]];ua=abs(q[:,0]*s[:,1]-q[:,1]*s[:,0]);minuv=min(float(ua.min()),minuv)
  if not (t.min()>=0 and t.max()<=1.000001 and np.all(ua>0)):raise ValueError(('invalid UV2',ua.min(),(ua==0).sum(),t.min(),t.max()))
  new.append((v,f))
 return new,{'axis_connected_metric_charts':len(charts),'minimum_doubled_uv_triangle_area':minuv,'chart_inset_at_1024px':pad*1024/size,'atlas_metric_size_m':size,'nonoverlap_scope':'Charts packed into separate rectangles across both material surfaces; all triangle UV areas nonzero.'}
