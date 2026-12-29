"""Rasterize actual two LOD OBJ silhouettes at the 6.0 m transition across a yaw ring with first-person pitch. This is a software contour comparison, not a rendered beauty, GPU cost claim or performance measurement."""
import numpy as np,json,math
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion,binary_fill_holes,distance_transform_edt,label,find_objects
from pathlib import Path
R=Path(__file__).resolve().parents[1];D=R/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-005/meshes'
def lod(t):
 vs=[];fs=[]
 for p in D.glob('*_'+t+'.obj'):
  verts=[];faces=[]
  for line in p.read_text().splitlines():
   if line.startswith('v '):verts.append(tuple(map(float,line.split()[1:])))
   elif line.startswith('f '):faces.append(tuple(int(s.split('/')[0])-1 for s in line.split()[1:]))
  fs.append(np.array(faces)+len(vs));vs.extend(verts)
 return np.array(vs),np.concatenate(fs)
tiers={t:lod(t) for t in ('Near','Far')};rows=[]
# central window at 2x sampling for a 1080-high first-person frame and 70deg vertical FOV. Plane is left unmodeled.
for a in range(0,360,15):
 theta=math.radians(a);e=np.array([6.0*math.cos(theta),1.60,6.0*math.sin(theta)]);tar=np.array([0,.4525,0]);z=tar-e;z/=np.linalg.norm(z);x=np.cross(z,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,z);m=[]
 for t,(v,f) in tiers.items():
  d=v-e;depth=d@z;xy=np.array([d@x,-d@y]).T/depth[:,None]*(1080/math.tan(math.radians(35))/2*2)+np.array([160.,205.]);ij=np.rint(xy).astype(int);pic=Image.new('1',(320,410));dr=ImageDraw.Draw(pic)
  # draw only triangle union, preserving open hand and wheel holes.
  for tri in ij[f]:dr.polygon([tuple(t)for t in tri],fill=1)
  m.append(np.asarray(pic,dtype=bool))
 n,f=m;union=n|f;both=n&f;j=float(both.sum()/union.sum());bn=n&~binary_erosion(n);bf=f&~binary_erosion(f);edge_px=float(max(distance_transform_edt(~bf)[bn].max(),distance_transform_edt(~bn)[bf].max())/2.)
 on=binary_fill_holes(n);of=binary_fill_holes(f);cn=on&~binary_erosion(on);cf=of&~binary_erosion(of)
 outer_edge_px=float(max(distance_transform_edt(~cf)[cn].max(),distance_transform_edt(~cn)[cf].max())/2.)
 occupied_difference=max(float(distance_transform_edt(~f)[n].max()),float(distance_transform_edt(~n)[f].max()))/2.
 nh,ncc=label(on&~n);fh,fcc=label(of&~f);near_holes=[int((nh==i).sum()) for i in range(1,ncc+1)];far_holes=[int((fh==i).sum()) for i in range(1,fcc+1)]
 rows.append(dict(camera_y_m=1.6,radial_distance_m=6.0,yaw_deg=a,iou=j,max_all_boundary_to_boundary_including_holes_frame_px=edge_px,outer_contour_edge_shift_frame_px=outer_edge_px,maximum_changed_occupancy_distance_frame_px=occupied_difference,near_hole_area_screen_pixels=sorted([k/4 for k in near_holes],reverse=True),far_hole_area_screen_pixels=sorted([k/4 for k in far_holes],reverse=True),near_coverage_subpixels=int(n.sum()),far_coverage_subpixels=int(f.sum())))
report={'scope':'Direct perspective silhouette from actual exported native OBJ positions; 70deg vertical FOV, 1080px frame, 2x inspection sampling, 24 evenly spaced azimuths. Static geometric image test, not a GPU screenshot or gameplay performance claim.','rows':rows,'minimum_iou':min(r['iou']for r in rows),'max_boundary_distance_including_disappearing_holes':max(r['max_all_boundary_to_boundary_including_holes_frame_px'] for r in rows),'max_outer_contour_pixel_shift':max(r['outer_contour_edge_shift_frame_px'] for r in rows),'max_changed_occupancy_distance_frame_px':max(r['maximum_changed_occupancy_distance_frame_px'] for r in rows)}
(R/'proof/actual-near-far-silhouette.json').write_text(json.dumps(report,indent=2)+'\n');print('BRANWICK_24_LODS',report['minimum_iou'],report['max_boundary_distance_including_disappearing_holes'],report['max_outer_contour_pixel_shift'],report['max_changed_occupancy_distance_frame_px'])
