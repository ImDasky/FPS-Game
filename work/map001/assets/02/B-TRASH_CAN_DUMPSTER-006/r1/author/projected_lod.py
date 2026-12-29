"""Actual exported triangle silhouettes including visible holes, not GPU cost or performance claim."""
from pathlib import Path
import os,math,json
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion,binary_fill_holes,distance_transform_edt,label
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('KINSL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-006/meshes'
def obj(t):
 vs=[];fs=[]
 for path in A.glob('*_'+t+'.obj'):
  v=[];f=[]
  for l in path.read_text().splitlines():
   if l.startswith('v '):v.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('f '):f.append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
  fs.append(np.array(f)+len(vs));vs.extend(v)
 return np.array(vs),np.concatenate(fs)
tiers={k:obj(k)for k in ('Near','Far')};rows=[]
for deg in range(0,360,15):
 a=math.radians(deg);eye=np.array([6*math.cos(a),1.65,6*math.sin(a)]);tar=np.array([0,.339,0]);d=tar-eye;d/=np.linalg.norm(d);x=np.cross(d,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,d);m=[]
 for k,(v,f) in tiers.items():
  q=v-eye;xy=np.array([q@x,-q@y]).T/(q@d)[:,None]*(1080/math.tan(math.radians(35)))+np.array([190.,190.]);ij=np.rint(xy).astype(int);im=Image.new('1',(380,380));dr=ImageDraw.Draw(im)
  for tri in ij[f]:dr.polygon([tuple(g)for g in tri],fill=1)
  m.append(np.asarray(im,bool))
 n,f=m;bn=n&~binary_erosion(n);bf=f&~binary_erosion(f);no=binary_fill_holes(n);fo=binary_fill_holes(f);bno=no&~binary_erosion(no);bfo=fo&~binary_erosion(fo)
 rows.append(dict(yaw_deg=deg,eye_height_m=1.65,radius_m=6.,iou=float((n&f).sum()/(n|f).sum()),boundary_px=float(max(distance_transform_edt(~bf)[bn].max(),distance_transform_edt(~bn)[bf].max())/2.),outer_px=float(max(distance_transform_edt(~bfo)[bno].max(),distance_transform_edt(~bno)[bfo].max())/2.),occupancy_px=float(max(distance_transform_edt(~f)[n].max(),distance_transform_edt(~n)[f].max())/2.),near_holes_visible=int(label(no&~n)[1]),far_holes_visible=int(label(fo&~f)[1])))
out={'scope':'Actual two exported OBJ tiers, perspective at 6m radius/1.65m eye, 1080px 70-degree vertical FOV, 2x software witness, all visible actual physical triangle silhouettes incl internal holes; liner occludes most through-holes in whole silhouette intentionally.','rows':rows,'min_iou':min(q['iou']for q in rows),'maximum_boundary_px':max(q['boundary_px']for q in rows),'maximum_outer_px':max(q['outer_px']for q in rows),'maximum_occupancy_px':max(q['occupancy_px']for q in rows)}
(R/'proof/actual-near-far-silhouette.json').write_text(json.dumps(out,indent=2)+'\n');print('KINSLEY_24_LODS',out['min_iou'],out['maximum_boundary_px'],out['maximum_outer_px'])
