"""Direct actual exported Near/Far software contour measurement, not rendered GPU performance."""
import numpy as np,json,math
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion,binary_fill_holes,distance_transform_edt
from pathlib import Path
R=Path(__file__).resolve().parents[1];D=R/'production/Map001/Props/B-STREETLIGHT-003/meshes'
def obj(t):
 vs=[];fs=[]
 for p in D.glob('*_'+t+'.obj'):
  a=[];f=[]
  for l in p.read_text().splitlines():
   if l.startswith('v '):a.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('f '):f.append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
  fs.append(np.array(f)+len(vs));vs.extend(a)
 return np.array(vs),np.concatenate(fs)
tiers={k:obj(k)for k in ('Near','Far')};rows=[]
for a in range(0,360,15):
 t=math.radians(a);eye=np.array([7*math.cos(t),-1.04,7*math.sin(t)]);tar=np.array([0,.05,.22]);d=tar-eye;d/=np.linalg.norm(d);x=np.cross(d,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,d);m=[]
 for k,(v,f) in tiers.items():
  q=v-eye;xy=np.array([q@x,-q@y]).T/(q@d)[:,None]*(1080/math.tan(math.radians(35)))+np.array([205.,205.]);ij=np.rint(xy).astype(int);im=Image.new('1',(410,410));dr=ImageDraw.Draw(im)
  for tri in ij[f]:dr.polygon([tuple(p)for p in tri],fill=1)
  m.append(np.asarray(im,bool))
 n,f=m;bn=n&~binary_erosion(n);bf=f&~binary_erosion(f);edge=float(max(distance_transform_edt(~bf)[bn].max(),distance_transform_edt(~bn)[bf].max())/2.)
 no=binary_fill_holes(n);fo=binary_fill_holes(f);an=no&~binary_erosion(no);af=fo&~binary_erosion(fo);outer=float(max(distance_transform_edt(~af)[an].max(),distance_transform_edt(~an)[af].max())/2.)
 rows.append(dict(yaw_deg=a,eye_relative_y_m=-1.04,radius_m=7.,iou=float((n&f).sum()/(n|f).sum()),max_boundary_shift_frame_px=edge,max_outer_contour_shift_frame_px=outer,max_occupancy_shift_frame_px=float(max(distance_transform_edt(~f)[n].max(),distance_transform_edt(~n)[f].max())/2.)))
report={'scope':'Actual exported geometry perspective triangle rasterization, 24 equally spaced azimuths at 7m, 1080px 70deg vertical FOV, 2x software witness; pure geometric contour, no actual target frame time. Mount at 2.69m with eye 1.65m.','rows':rows,'minimum_iou':min(q['iou']for q in rows),'maximum_boundary_px':max(q['max_boundary_shift_frame_px']for q in rows),'maximum_outer_px':max(q['max_outer_contour_shift_frame_px']for q in rows),'maximum_occupancy_px':max(q['max_occupancy_shift_frame_px']for q in rows)}
(R/'proof/actual-near-far-silhouette.json').write_text(json.dumps(report,indent=2)+'\n');print('BROOKMERE_24_LODS',report['minimum_iou'],report['maximum_boundary_px'],report['maximum_outer_px'])
