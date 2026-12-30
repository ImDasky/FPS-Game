"""Direct source triangle raster contour witness, not engine GPU or frame cost."""
from pathlib import Path
import json,math,os
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion,binary_fill_holes,distance_transform_edt
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('HAVEN_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-005/meshes'
def obj(t):
 vs=[];fs=[]
 for p in A.glob('*_'+t+'.obj'):
  v=[];f=[]
  for l in p.read_text().splitlines():
   if l.startswith('v '):v.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('f '):f.append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
  fs.append(np.array(f)+len(vs));vs.extend(v)
 return np.array(vs),np.concatenate(fs)
tiers={k:obj(k)for k in ('Near','Far')};rows=[]
for angle in range(0,360,15):
 a=math.radians(angle);eye=np.array([8*math.cos(a),-1.05,8*math.sin(a)]);tar=np.array([0,0,.250]);d=tar-eye;d/=np.linalg.norm(d);x=np.cross(d,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,d);m=[]
 for k,(v,f)in tiers.items():
  q=v-eye;xy=np.array([q@x,-q@y]).T/(q@d)[:,None]*(1080/math.tan(math.radians(35)))+np.array([175.,120.]);ij=np.rint(xy).astype(int);im=Image.new('1',(350,240));dr=ImageDraw.Draw(im)
  for face in ij[f]:dr.polygon([tuple(q)for q in face],fill=1)
  m.append(np.asarray(im,bool))
 n,f=m;bn=n&~binary_erosion(n);bf=f&~binary_erosion(f);no=binary_fill_holes(n);fo=binary_fill_holes(f);an=no&~binary_erosion(no);af=fo&~binary_erosion(fo)
 rows.append(dict(yaw_deg=angle,relative_eye_y_m=-1.05,radius_m=8.,iou=float((n&f).sum()/(n|f).sum()),max_boundary_px=float(max(distance_transform_edt(~bf)[bn].max(),distance_transform_edt(~bn)[bf].max())/2.),max_outer_px=float(max(distance_transform_edt(~af)[an].max(),distance_transform_edt(~an)[af].max())/2.),max_changed_occupancy=float(max(distance_transform_edt(~f)[n].max(),distance_transform_edt(~n)[f].max())/2.)))
out={'scope':'Actual exported native OBJ triangles, 24 evenly spaced azimuths at 8m, mounted y2.70 with 1.65m eye. 1080px 70degree vertical FOV 2x sample software triangle union; detached geometry, not GPU cost.','rows':rows,'min_iou':min(q['iou']for q in rows),'max_boundary_px':max(q['max_boundary_px']for q in rows),'max_outer_px':max(q['max_outer_px']for q in rows)}
(R/'proof/actual-near-far-silhouette.json').write_text(json.dumps(out,indent=2)+'\n');print('HAVENCROSS_LOD',out['min_iou'],out['max_boundary_px'],out['max_outer_px'])
