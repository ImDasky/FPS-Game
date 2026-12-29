"""Bounded physical source-derived edge and raked-joint study. No random noise or outward displacement.
Photographic color-segmented actual source-brick contours interpreted into small physical chips, supported by registered source-height edge samples.
Only explicitly selected rows 18..22, retaining original source PBR and bond.
"""
import math
import numpy as np
from scipy.ndimage import find_objects,gaussian_filter1d
from scipy.signal import find_peaks
L=H=None;S=None;cache={}
ROWS=set(range(18,23))
def configure(labels,height):
 global L,H,S
 L=labels;H=height;S=find_objects(labels);cache.clear()
def smooth(x):
 x=float(np.clip(x,0,1));return x*x*(3-2*x)
def source_candidates(c):
 if c['id'] in cache:return cache[c['id']]
 Y,X=S[c['id']-1];a=L[Y,X]==c['id'];out=[]
 for edge,arr in [('top',a),('bottom',a[::-1]),('left',a.T),('right',a.T[::-1])]:
  ok=arr.any(axis=0);raw=np.argmax(arr,axis=0);z=np.interp(np.arange(len(raw)),np.flatnonzero(ok),raw[ok]);z=gaussian_filter1d(z,1.3,mode='nearest')
  n=len(z);inner=z[int(n*.10):max(int(n*.90),int(n*.10)+1)];base=float(np.percentile(inner,25))
  dev=np.clip(z-base-1.1,0,8)
  # Select actual inward local maxima, suppress the crop's truncated corners.
  pk,_=find_peaks(dev,distance=max(4,int(n*.055)),prominence=1.0)
  for i in pk:
   f=i/(n-1)
   if not .08<=f<=.92 or dev[i]<2.7:continue
   d=int(raw[i])
   if edge=='top':py,px=Y.start+d+2,X.start+i
   elif edge=='bottom':py,px=Y.stop-1-d-2,X.start+i
   elif edge=='left':py,px=Y.start+i,X.start+d+2
   else:py,px=Y.start+i,X.stop-1-d-2
   val=float(H[int(np.clip(py,0,H.shape[0]-1)),int(np.clip(px,0,H.shape[1]-1))])
   support=float(np.clip((c['height_median']-val)/.12,0,1))
   score=float(dev[i])*(.75+.25*support)
   if score<2.65:continue
   a0=i;a1=i
   while a0>0 and dev[a0-1]>=dev[i]*.50:a0-=1
   while a1<n-1 and dev[a1+1]>=dev[i]*.50:a1+=1
   along=f if edge in ('top','bottom') else 1-f
   out.append(dict(edge=edge,along_fraction=along,raw_edge_source_pixel=[int(px),int(py)],source_inward_contour_px=float(dev[i]),source_height=val,source_face_median=float(c['height_median']),height_support=support,normalized_halfwidth=max(1.5,(a1-a0+1)/2)/(n-1),score=score,source_crop_id=c['id']))
 out.sort(key=lambda x:-x['score']);cache[c['id']]=out;return out
def chips_for(c,brick,ax):
 if brick['row'] not in ROWS:return []
 # At most two actual strongly supported source edge events per visible face. No artificial random selection.
 dim=np.array(brick['hi'])-np.array(brick['lo']);w=dim[0] if ax==2 else dim[2];h=dim[1]
 out=[]
 for q in source_candidates(c):
  if len(out)>=2:break
  if any(q['edge']==x['edge'] and abs(q['along_fraction']-x['along_fraction'])<.16 for x in out):continue
  q=dict(q);length=w if q['edge'] in ('top','bottom') else h
  q['halfwidth_m']=float(np.clip(q['normalized_halfwidth']*length,.0055,.0155))
  q['depth_m']=float(np.clip(q['score']*.00078,.0018,.0048));q['face']='front' if ax==2 else 'side';out.append(q)
 return out
def axis_positions(chips,brick,tier):
 lo=np.array(brick['lo']);hi=np.array(brick['hi']);dim=hi-lo;axes=[[],[],[]]
 for q in chips:
  ax=2 if q['face']=='front' else 0;haxis=0 if ax==2 else 2;edge=q['edge'];top=edge in ('top','bottom')
  along_axis=haxis if top else 1
  u=q['along_fraction'];c=(lo[along_axis]+u*dim[along_axis])
  if top and ax==0:c=hi[along_axis]-u*dim[along_axis]
  # Actual event peak and shoulders, bounded. Far retains only peak if strongly sized.
  pts=[(0,c),(2,c-q['halfwidth_m']*.68),(2,c+q['halfwidth_m']*.68)] if tier=='Near' else ([(0,c)] if q['depth_m']>.0032 else [])
  for priority,t in pts:
   if lo[along_axis]+.004<t<hi[along_axis]-.004:axes[along_axis].append((priority,float(t)))
  cross=1 if top else haxis
  if edge=='top' or (edge=='right' and ax==2) or (edge=='left' and ax==0):sign=-1
  else:sign=1
  if tier=='Near':
   t=(hi[cross]-.012 if sign<0 else lo[cross]+.012);axes[cross].append((1,float(t)))
 # Merge near-coincident source stations, retaining approximately 2mm separation in actual face coordinates.
 return axes
def merge_axis(base,extra,tier):
 # Peak-first bounded shape conditioning: interposed interior grid stations stay 9mm Near / 20mm Far apart.
 # Preserve true bevel edge/tangent vertices; a nearby unlocked regular interior station can be shifted
 # to a source feature if both neighboring intervals remain large enough.
 arr=list(base);locked=set();sep=.009 if tier=='Near' else .020
 for priority,x in sorted(extra):
  k=int(np.argmin(np.abs(np.asarray(arr)-x)));old=arr[k]
  if abs(old-x)>sep:
   arr.append(x);locked.add(x);continue
  if priority==0 and old not in locked and min(old-base[0],base[-1]-old)>.006:
   rest=[v for i,v in enumerate(arr) if i!=k]
   if min(abs(x-y) for y in rest)>sep:
    arr[k]=x;locked.add(x)
 return np.unique(np.round(np.asarray(arr),8))
def deform(p,v,lo,hi,rad,chips):
 if not chips:return v
 dim=hi-lo;pos=np.zeros(3);neg=np.zeros(3)
 for q in chips:
  front=q['face']=='front';n=2 if front else 0;haxis=0 if front else 2
  frontweight=smooth((p[n]-(hi[n]-.020))/.020)
  if frontweight<=0:continue
  u=(p[0]-lo[0])/dim[0] if front else (hi[2]-p[2])/dim[2];w=(p[1]-lo[1])/dim[1]
  edge=q['edge'];top=edge in ('top','bottom')
  along=(u if top else w)*(dim[haxis] if top else dim[1]);center=q['along_fraction']*(dim[haxis] if top else dim[1])
  t=(along-center)/q['halfwidth_m']
  if abs(t)>=1:continue
  bump=(1-t*t)**2
  if edge=='top':dist=hi[1]-p[1];axis=1;direction=-1
  elif edge=='bottom':dist=p[1]-lo[1];axis=1;direction=1
  elif edge=='left':
   axis=haxis;direction=1 if front else -1;dist=p[axis]-lo[axis] if front else hi[axis]-p[axis]
  else:
   axis=haxis;direction=-1 if front else 1;dist=hi[axis]-p[axis] if front else p[axis]-lo[axis]
  w=frontweight*bump*smooth(1-dist/.015)
  d=q['depth_m']*w
  if direction>0:pos[axis]=max(pos[axis],d)
  else:neg[axis]=max(neg[axis],d)
  # Real front face material loss, feathered into the existing body; no outward displacement.
  neg[n]=max(neg[n],d*.58)
 return v+pos-neg
def mortar_target(name,beds,heads):
 if name.startswith('ActualBed'):
  i=int(name.removeprefix('ActualBedFront') if 'Front' in name else name.removeprefix('ActualBedSide'))
  y=(beds[i][0]+beds[i][1])*.5
  return 1.35<=y<=1.74
 if name.startswith('ActualHead'):
  i=int(name.removeprefix('ActualHeadFront') if 'Front' in name else name.removeprefix('ActualHeadSide'))
  return heads[i][-1] in ROWS
 return False
def raked_joint(mes,name,lo,hi,rect,chart,height):
 lo=np.array(lo,float);hi=np.array(hi,float);front='Front' in name;bed='Bed' in name
 ax=2 if front else 0;uax=0 if front else 2;du=hi[uax]-lo[uax];dv=hi[1]-lo[1];cross_len=dv if bed else du;long_len=du if bed else dv
 U=np.linspace(0,1,max(3,math.ceil(du/.033)+1) if bed else 5);V=np.linspace(0,1,5 if bed else max(3,math.ceil(dv/.016)+1))
 uu,vv=np.meshgrid(U,V);uv=chart(rect,uu.ravel(),vv.ravel());hs=height(uv);med=float(np.median(hs))
 # Actual measured photo-height variations applied only within a controlled trough.
 cross=vv.ravel() if bed else uu.ravel();long=uu.ravel() if bed else vv.ravel()
 taper=np.minimum(long,1-long)*long_len/.008;taper=np.clip(taper,0,1);taper=taper*taper*(3-2*taper)
 dep=(np.sin(np.pi*cross)**2)*taper*np.clip(.0025+.0016*(med-hs),.00185,.00315)
 q=hi[ax]-dep
 assert min(q)-lo[ax]>.0005,(name,min(q),lo[ax])
 v=[]
 for a,b,c in zip(uu.ravel(),vv.ravel(),q):
  if front:v.append((lo[0]+a*du,lo[1]+b*dv,c))
  else:v.append((c,lo[1]+b*dv,hi[2]-a*du))
 N=len(U);f=[];us=[];sm=[]
 for j in range(len(V)-1):
  for i in range(len(U)-1):
   a=j*N+i;b=a+1;c=a+N+1;d=a+N
   f.extend([(a,b,c),(a,c,d)]);us.extend([uv[[a,b,c]],uv[[a,c,d]]]);sm.extend([1,1])
 ed={}
 for a,b,c in f:
  for i,j in [(a,b),(b,c),(c,a)]:
   key=tuple(sorted((i,j)))
   if key in ed:del ed[key]
   else:ed[key]=(i,j)
 rim=sorted(set(i for e in ed.values() for i in e));back={i:len(v)+k for k,i in enumerate(rim)}
 for i in rim:w=list(v[i]);w[ax]=lo[ax];v.append(w)
 cen=len(v);w=(lo+hi)/2;w[ax]=lo[ax];v.append(w.tolist());cu=chart(rect,[.5],[.5])[0]
 for i,j in ed.values():
  L=float(np.linalg.norm(np.asarray(v[i])-np.asarray(v[j])));thick=hi[ax]-lo[ax]
  f.extend([(j,i,back[i]),(j,back[i],back[j]),(back[j],back[i],cen)])
  us.extend([[(L,0),(0,0),(0,thick)],[(L,0),(0,thick),(L,thick)],[uv[j],uv[i],cu]]);sm.extend([0,0,0])
 mes.add(v,f,us,sm,name)
 return dict(name=name,actual_rake_depth_range_mm=[float(dep.min()*1000),float(dep.max()*1000)],source_mortar_crop=rect,source_height_median=med,front=front,bed=bed)
