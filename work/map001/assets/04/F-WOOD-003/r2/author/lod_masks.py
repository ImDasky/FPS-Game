"""Actual near/far silhouette occupancy at the authored transition, not target-GPU pixels."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,binary_erosion
import numpy as np,math,json
P=Path(__file__).resolve().parents[1]
def mesh(t):
 v=[];f=[]
 for l in (P/'production/meshes'/f'SM_Avenwood_{t}.obj').read_text().splitlines():
  if l.startswith('v '):v.append(tuple(map(float,l[2:].split())))
  if l.startswith('f '):f.append(tuple(int(z.split('/')[0])-1 for z in l[2:].split()))
 return np.array(v),np.array(f)
A=mesh('Near');B=mesh('Far');S=3;W,H=220,180;CX=np.array([0.0,.018,0.0]);F=1920/2/math.tan(math.radians(75)/2)
def mask(data,n,dist):
 v,tri=data;camera=CX+n*dist;z=-n;x=np.cross(z,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,z);p=v-camera;z2=p@z
 pt=np.stack((W/2+(p@x/z2)*F,H/2-(p@y/z2)*F),axis=1);im=Image.new('1',(W*S,H*S));d=ImageDraw.Draw(im);p2=pt*S
 for tri2 in p2[tri]:d.polygon([tuple(q)for q in tri2],fill=1)
 return np.asarray(im,bool)
res=[]
for az in range(0,360,22):
 for el in [12,35,69]:
  aa=math.radians(az);ee=math.radians(el);n=np.array([math.cos(aa)*math.cos(ee),math.sin(ee),math.sin(aa)*math.cos(ee)])
  a=mask(A,n,2.65);b=mask(B,n,2.65);ea=a^binary_erosion(a);eb=b^binary_erosion(b);d1=distance_transform_edt(~ea)[eb]/S;d2=distance_transform_edt(~eb)[ea]/S
  res.append({'azimuth_deg':az,'elev_deg':el,'iou':float((a&b).sum()/(a|b).sum()),'max_nearest_boundary_px':float(max(d1.max(),d2.max())),'p95_nearest_boundary_px':float(np.quantile(np.r_[d1,d2],.95))})
out={'scope':'Independent supersampled geometric silhouette mask at 2.65m, horizontal fov75,1920px camera, 51 held-out perspectives; no native temporal shading or GPU proof.','minimum_iou':min(x['iou']for x in res),'maximum_boundary_px':max(x['max_nearest_boundary_px']for x in res),'max_p95_boundary_px':max(x['p95_nearest_boundary_px']for x in res),'views':res}
(P/'proof/lod-mask-metrics.json').write_text(json.dumps(out,indent=2)+'\n');print(out['minimum_iou'],out['maximum_boundary_px'],out['max_p95_boundary_px'])
