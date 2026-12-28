"""Actual projective silhouettes from shipped mesh triangles, screen-space geometric proxy, not GPU pixels."""
from pathlib import Path
import numpy as np, json, math
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,binary_erosion
P=Path(__file__).resolve().parents[1]
def mesh(t):
 vv=[];tt=[];off=0
 for p in sorted((P/'production/mesh').glob('SM_Halden_'+t+'.obj')):
  av=[];at=[]
  for l in p.read_text().splitlines():
   if l.startswith('v '):av.append(list(map(float,l.split()[1:])))
   if l.startswith('f '):at.append([int(w.split('/')[0])-1+off for w in l.split()[1:]])
  vv+=av;tt+=at;off+=len(av)
 return np.array(vv),np.array(tt)
def unit(v):return v/np.linalg.norm(v)
def render(m,eye,flat=False):
 v,f=m;q=v.copy() if flat else v
 if flat:q[:,1]*=.80
 t=unit(np.array([0.,.025,.0])-eye);r=unit(np.cross(t,[0,1,0]));u=unit(np.cross(r,t));rel=q-eye
 xy=np.stack((rel@r,-rel@u),axis=1)*(960/(rel@t))[:,None]+np.array([160,110])
 xy=np.rint(xy).astype(int);im=Image.new('1',(320,220));d=ImageDraw.Draw(im)
 for a,b,c in xy[f].tolist():d.polygon([tuple(a),tuple(b),tuple(c)],fill=1)
 return np.asarray(im)
near=mesh('Near');far=mesh('Far');reports=[]
for tilt in (6,26):
 for ang in range(0,360,45):
  a,b=np.deg2rad([ang,tilt]);eye=np.array([math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b)])*3.8+np.array([0,.025,.0])
  n=render(near,eye);f=render(far,eye);bad=render(far,eye,True)
  def stats(x):
   an=n^binary_erosion(n);ax=x^binary_erosion(x)
   return {'IoU':round(float(np.sum(n&x)/np.sum(n|x)),5),'max_boundary_delta_px':round(max(float(distance_transform_edt(~ax)[an].max()),float(distance_transform_edt(~an)[ax].max())),4),'changed_pixels':int(np.sum(n^x))}
  reports.append(dict(azimuth=ang,elevation=tilt,near_far=stats(f),deliberate_20pct_flattened=stats(bad)))
print('real worst IoU/min and max px',min(t['near_far']['IoU'] for t in reports),max(t['near_far']['max_boundary_delta_px'] for t in reports),'bad max/min',max(t['deliberate_20pct_flattened']['IoU'] for t in reports),min(t['deliberate_20pct_flattened']['max_boundary_delta_px'] for t in reports))
(P/'proof'/'actual-lod-outline.json').write_text(json.dumps({'scope':'1920-wide 90-degree horizontal-FOV geometric outline from serialized Near/Far, camera 3.8m from reference optical center; 16 views. No native graphics, distance material/lighting/AA, hardware timings or live gameplay.','views':reports},indent=2)+'\n')
