"""Intersect *returned Godot visual triangles*, independently of author deformations or collision simplifications."""
from pathlib import Path
import json,sys,math,numpy as np
d=Path(sys.argv[1]);report={};fail=[]
def graph(lv,m):
 a=json.loads((d/(lv+'-'+m+'.readback.json')).read_text());return np.array(a['p'])[np.array(a['idx']).reshape(-1,3)]
def sections(tr,h):
 # Slice actual surface with a horizontal plane away from vertex heights.
 out=[]
 for q in tr[(tr[:,:,1].min(1)<h)&(tr[:,:,1].max(1)>h)]:
  hits=[]
  for a,b in zip(q,np.roll(q,-1,axis=0)):
   if (a[1]<h)!=(b[1]<h):
    p=a+(h-a[1])/(b[1]-a[1])*(b-a);hits.append(p[[0,2]])
  if len(hits)==2:out.append(hits)
 return np.array(out)
def blocks(seg,r,k=0.):
 vals=seg[:,:,0]-k*(seg[:,:,1]+.325);mx=vals.max(1);mn=vals.min(1)
 return np.array([bool(np.any((mn<p)&(mx>p))) for p in r])
def groups(mask):
 return int(mask[0])+int(np.sum((~mask[:-1])&mask[1:]))
def front(seg,x):
 a=seg[:,0];b=seg[:,1];ok=(np.minimum(a[:,0],b[:,0])<=x)&(np.maximum(a[:,0],b[:,0])>=x)&(np.abs(b[:,0]-a[:,0])>1e-10)
 t=(x-a[ok,0])/(b[ok,0]-a[ok,0]);return (a[ok,1]+t*(b[ok,1]-a[ok,1])).max()
for lv in ('Near','Far'):
 fin=sections(graph(lv,'Fins'),1.537);st=np.linspace(2.642,3.719,1041);fr={};allb=[]
 for ang in (-40,-23,0,23,40):
  mask=blocks(fin,st,math.tan(math.radians(ang)));fr[str(ang)]={'blocked':int(mask.sum()),'clear':int((~mask).sum()),'blocked_intervals':groups(mask),'clear_intervals':groups(~mask)}
 # Reject a representative flat occluder at real screen height.
 flat=np.array([[[2.61,-.325],[3.75,-.325]],[[3.75,-.332],[2.61,-.332]]]);bad=blocks(flat,st);allclear=~blocks(np.empty((0,2,2)),st);assert bad.all() and allclear.all()
 if fr['0']['blocked_intervals']!=7 or fr['0']['clear']<=200 or fr['0']['blocked']<=200 or abs(fr['-40']['clear']-fr['40']['clear'])<300:fail.append(lv+' segmented profile/oblique reading')
 dec={'screen_incidence':fr,'stations_per_angle':len(st),'wrong_flat_blocks_all':int(bad.sum()),'omitted_fins_clear_all':int(allclear.sum())}
 # Average crest->trough in each intentional moulded cast panel. Geometry, not a guessed texture.
 apron=graph(lv,'Apron');sec=sections(apron,.431);head=sections(apron,.875);vals=[];ends=[]
 for a,b in [(.153,1.3775),(1.3825,2.6175),(2.6225,3.847)]:
  pitch=(b-a-.16)/8;half=.435*pitch
  for j in range(8):
   c=a+.08+(j+.5)*pitch;l=c-1.04*half
   vals.append(float(front(sec,l)-front(sec,c)));ends.append(float(abs(front(head,l)-front(head,c))))
 dec['cast_reed_samples']=len(vals);dec['front_recess_min_mm']=min(vals)*1000;dec['front_recess_max_mm']=max(vals)*1000;dec['upper_smooth_band_max_variation_mm']=max(ends)*1000
 if min(vals)<.0148 or max(vals)>.0162 or max(ends)>.0003:fail.append(lv+' true cast reed relief w flat upper margin')
 report[lv]=dec
r={'asset_id':'A-BALCONY-002','source':'native visual readback; real sections, with wrong flat/removed screen controls','levels':report,'errors':fail,'pass':not fail}
(d/'physical-witnesses.json').write_text(json.dumps(r,indent=2)+'\n'); print(json.dumps(r));exit(0 if not fail else 1)
