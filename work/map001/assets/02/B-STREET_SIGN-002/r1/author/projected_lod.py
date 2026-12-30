"""Actual exported source triangle silhouettes at 9m. Software contour proof, no target GPU/CPU frame-time claim."""
from pathlib import Path
import os,json,math
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion,binary_fill_holes,distance_transform_edt
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('CANAL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-002/meshes'
def obj(t):
 vs=[];fs=[]
 for q in A.glob('*_'+t+'.obj'):
  v=[];f=[]
  for l in q.read_text().splitlines():
   if l.startswith('v '):v.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('f '):f.append(tuple(int(a.split('/')[0])-1 for a in l.split()[1:]))
  fs.append(np.array(f)+len(vs));vs.extend(v)
 return np.array(vs),np.concatenate(fs)
tiers={k:obj(k)for k in ('Near','Far')};rows=[]
for a in range(0,360,15):
 t=math.radians(a);eye=np.array([9*math.cos(t),1.65,9*math.sin(t)]);tar=np.array([0,.96,0]);d=tar-eye;d/=np.linalg.norm(d);x=np.cross(d,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,d);m=[]
 for k,(v,f)in tiers.items():
  z=v-eye;uv=np.array([z@x,-z@y]).T/(z@d)[:,None]*(1080/math.tan(math.radians(35)))+np.array([155.,205.]);ij=np.rint(uv).astype(int);im=Image.new('1',(310,410));dr=ImageDraw.Draw(im)
  for face in ij[f]:dr.polygon([tuple(j)for j in face],fill=1)
  m.append(np.asarray(im,bool))
 n,f=m;bn=n&~binary_erosion(n);bf=f&~binary_erosion(f);no=binary_fill_holes(n);fo=binary_fill_holes(f);an=no&~binary_erosion(no);af=fo&~binary_erosion(fo)
 rows.append(dict(yaw_deg=a,eye_height_m=1.65,radius_m=9.0,iou=float((n&f).sum()/(n|f).sum()),max_boundary_px=float(max(distance_transform_edt(~bf)[bn].max(),distance_transform_edt(~bn)[bf].max())/2.),max_outer_px=float(max(distance_transform_edt(~af)[an].max(),distance_transform_edt(~an)[af].max())/2.)))
out={'scope':'Actual exported two native OBJ mesh tiers, 24 azimuths, 9m at 1.65m eye, 1080px 70-degree vertical FOV 2x software triangle union. Not native GPU or actual target performance.','rows':rows,'min_iou':min(q['iou']for q in rows),'max_boundary_px':max(q['max_boundary_px']for q in rows),'max_outer_px':max(q['max_outer_px']for q in rows)}
(R/'proof/actual-near-far-silhouette.json').write_text(json.dumps(out,indent=2)+'\n');print('CANALWALK_LOD',out['min_iou'],out['max_boundary_px'],out['max_outer_px'])
