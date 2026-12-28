"""Deterministic, texture-free, perspective projection of the exact exported OBJ triangles. Compare the occupied silhouette at each native handoff, independent of the samples or lights in source beauty photographs. This is not a GPU or frame-time measurement."""
from pathlib import Path
import numpy as np,scipy.ndimage as nd,math,json
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1];A=R/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-002/meshes'
def meshes(lv):
 p0=[];V=[];tri=[]
 for p in sorted(A.glob('*_'+lv+'.obj')):
  q=[];ff=[]
  for line in p.open():
   if line.startswith('v '):q.append(list(map(float,line.split()[1:])))
   elif line.startswith('f '):ff.append([int(i.split('/')[0])-1 for i in line.split()[1:]])
  a=np.array(q);f=np.array(ff);tri.append(f+len(V));V.extend(q)
 return np.array(V),np.concatenate(tri)
G={k:meshes(k)for k in ['Near','Far','Distant']};S=3;w=220;size=w*S;foc=(1080/2)/math.tan(math.radians(61.)/2)
def picture(lv,horiz,yaw,eye_y):
 v,tri=G[lv];eye=np.array([horiz*math.sin(yaw),eye_y,horiz*math.cos(yaw)]);aim=np.array([0,.393,0]);f=aim-eye;f/=np.linalg.norm(f);right=np.cross(f,[0,1,0]);right/=np.linalg.norm(right);up=np.cross(right,f);p=v-eye;n=p@f;xy=np.stack([p@right/n,-p@up/n],axis=1)*foc*S+size/2
 q=np.rint(xy).astype(int)[tri];cross=(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]);q=q[cross<0].reshape(-1,6)
 im=Image.new('L',(size,size));draw=ImageDraw.Draw(im)
 for pts in q.tolist():draw.polygon(pts,fill=255)
 x=np.asarray(im)>0;return x
rows=[]
for aa,bb,dist in [('Near','Far',4.5),('Far','Distant',12.)]:
 for j in range(9):
  yaw=(j+.2)*math.tau/9.
  for y in [.39,1.60]:
   a=picture(aa,dist,yaw,y);b=picture(bb,dist,yaw,y);c=a&b;u=a|b;diff=a^b
   skin_a=a^nd.binary_erosion(a);skin_b=b^nd.binary_erosion(b);dd=max(nd.distance_transform_edt(~skin_a)[skin_b].max(),nd.distance_transform_edt(~skin_b)[skin_a].max())/S
   rows.append({'pair':[aa,bb],'eye_m':y,'dist_horizontal_m':dist,'azimuth_deg':round(math.degrees(yaw),2),'iou':float(c.sum()/u.sum()),'max_outer_edge_px':float(dd),'pixel_equivalent_changed_area':float(diff.sum()/S**2)})
result={'horizontal_FOV_note':'61 degree vertical field of view, 1080p high; quoted pixels use final display grid not supersample grid','method':'All original projected triangle silhouettes, front-face only; subpixel coverage at 3x. Body silhouette IoU does not by itself validate the icon or side perforations, which have separate native controls.','poses':len(rows),'worst_edge_px':max(i['max_outer_edge_px']for i in rows),'lowest_iou':min(i['iou']for i in rows),'rows':rows}
(R/'proof/lod-silhouette.json').write_text(json.dumps(result,indent=2)+'\n');print(result['poses'],result['lowest_iou'],result['worst_edge_px'])
