"""Compare actual matched rendered pixels. Screen-space probes are interpolated from physical four-edge stations,
unbiased by changing the camera or relighting. Keep a surrounding unchanged field and nominal photo/control separate.
This is optical validation of an original, fictional in-game decorative edge only; not native GPU proof."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
d,out=map(Path,sys.argv[1:3]);result={}
for mode in ('closed','rake'):
 fs=[d/(mode+'-'+str(k)+'.png') for k in (0,1)];ar=[np.asarray(Image.open(f).convert('RGB'),float) for f in fs];H,W=ar[0].shape[:2]
 ca=np.array((.37,1.51,1.66) if mode=='closed' else (.30,1.29,.65));to=np.array((1.,.75,.135) if mode=='closed' else (.87,.984,.145))
 f=(to-ca)/np.linalg.norm(to-ca);rt=np.cross(f,[0,1,0]);rt/=np.linalg.norm(rt);up=np.cross(rt,f);scale=W*(32 if mode=='closed' else 40)/36
 def project(pt):
  v=np.array(pt)-ca;return W/2+scale*(v@rt)/(v@f)-.5,H/2-scale*(v@up)/(v@f)-.5
 def value(a,x,y):
  i=int(x);j=int(y);xb=x-i;yb=y-j;return ((1-xb)*(1-yb)*a[j,i]+xb*(1-yb)*a[j,i+1]+(1-xb)*yb*a[j+1,i]+xb*yb*a[j+1,i+1])@np.array([.2126,.7152,.0722])
 R={}
 for key,(x0,x1,y0,y1) in {'left':(.602,.602,.477,.963),'right':(1.198,1.198,.477,.963),'base':(.675,1.125,.422,.422),'head':(.675,1.125,1.018,1.018),'wall_field_untouched':(.34,.54,1.055,1.17)}.items():
  v=[]
  for i in range(47):
   t=i/46;x,y=project((x0+t*(x1-x0),y0+t*(y1-y0),.14404 if key!='wall_field_untouched' else .1486))
   if 2<x<W-2 and 2<y<H-2:v.append([value(a,x,y) for a in ar])
  v=np.asarray(v)
  if len(v):R[key]={'locations_in_frame':len(v),'old_display_luma_median':round(float(np.median(v[:,0])),2),'new_display_luma_median':round(float(np.median(v[:,1])),2),'paired_delta_median':round(float(np.median(v[:,1]-v[:,0])),2)}
 dif=np.max(abs(ar[0]-ar[1]),axis=2);yy,xx=np.where(dif>22)
 result[mode]={'size':[W,H],'registered_optical_station_display_luma_0_255':R,'pixels_max_channel_change_over_22':len(xx),'change_bounds':[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())],'two_frames_sha256':[hashlib.sha256(f.read_bytes()).hexdigest() for f in fs]}
out.write_text(json.dumps({'scope':'actual CPU source frames of the two five-millimetre offset profiles, measured at physically projected face stations. Not a score, target game render or GPU result.','comparisons':result},indent=2)+'\n')
for k,r in result.items():print(k,r['registered_optical_station_display_luma_0_255'])
