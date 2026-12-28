"""Subpixel CPU diagnostic from the actual OBJ faces. Does not represent native GPU pixels or frame time. 1920x1080, 70° vertical FOV, both eye and low inspection angles."""
from pathlib import Path
import sys,math,json
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt,binary_erosion
r=Path(sys.argv[1]);out=r/'proof';q=r/'previews';q.mkdir(exist_ok=True);d=r/'production/Map001/Props/C-TABLE-004/meshes'
def faces(tier):
 vs=[];fs=[];roles=['tray','frame','rubber']+([] if tier=='Distant' else ['zinc'])
 for role in roles:
  v=[];f=[];off=len(vs)
  for ln in (d/f'SM_Tressa_R2_{role}_{tier}.obj').open():
   if ln.startswith('v '):v.append([float(x) for x in ln.split()[1:]])
   elif ln.startswith('f '):f.append([int(x.split('/')[0])+off-1 for x in ln.split()[1:]])
  vs.extend(v);fs.extend(f)
 return np.asarray(vs),np.asarray(fs,dtype=np.int32)
tiers={n:faces(n)for n in ['Near','Far','Distant']}
ss=12;px=68;focal=1080./2/math.tan(math.radians(35));c=np.array([0,.264,0])
def silhouette(geo,ang,dist,yeye):
 v,f=geo
 delta=np.array([math.cos(ang),0,math.sin(ang)])*dist;cam=c+delta;cam[1]=yeye;fw=c-cam;fw/=np.linalg.norm(fw);right=np.cross(fw,[0,1.,0]);right/=np.linalg.norm(right);up=np.cross(right,fw);v=v-cam;scale=focal/(v@fw);xy=(np.stack([v@right,-v@up],axis=1)*scale[:,None]+px*.5)*ss;xy=np.round(xy).astype(np.int32)
 im=Image.new('1',(px*ss,px*ss));dr=ImageDraw.Draw(im)
 for tri in xy[f].reshape(-1,6).tolist():dr.polygon(tri,fill=1)
 return np.asarray(im,dtype=bool)
rows=[]
for distance in [13.,23.]:
 for camh in [1.55,.21]:
  for angle in range(0,360,30):
   ref=silhouette(tiers['Near'],math.radians(angle+11),distance,camh);a=silhouette(tiers['Far'],math.radians(angle+11),distance,camh);b=silhouette(tiers['Distant'],math.radians(angle+11),distance,camh)
   rb=distance_transform_edt(~(ref^binary_erosion(ref)));bb=distance_transform_edt(~(b^binary_erosion(b)))
   dr=np.r_[rb[b^binary_erosion(b)],bb[ref^binary_erosion(ref)]]/ss
   rows.append({'distance_m':distance,'camera_y_m':camh,'azimuth_deg':angle+11,'near_target_px2':int(ref.sum())/ss**2,'intersection_over_union_distant':float((ref&b).sum()/(ref|b).sum()),'intersection_over_union_detail':float((ref&a).sum()/(ref|a).sum()),'max_symmetric_outline_px':float(dr.max()),'p99_symmetric_outline_px':float(np.quantile(dr,.99))})
   if distance==13 and camh==1.55 and angle==30:
    shape=ref.shape;display=np.full((*shape,3),246,np.uint8);display[ref&b]=[50,62,69];display[ref&~b]=[203,77,43];display[b&~ref]=[13,138,166];Image.fromarray(display).save(q/'13m-supersampled-actual-geometry-overlay.png')
summary={'samples':len(rows),'camera_heights_m':[.21,1.55],'distances_m':[13,23],'subpixels_per_px':ss,'screen_px':[1920,1080],'vertical_fov_deg':70,'triangle_counts':{n:len(x[1])for n,x in tiers.items()},'iou_minimum':min(x['intersection_over_union_distant']for x in rows),'p99_outline_worst_px':max(x['p99_symmetric_outline_px'] for x in rows),'maximum_outline_worst_px':max(x['max_symmetric_outline_px'] for x in rows)}
summary['accept_bound']=summary['iou_minimum']>=.94 and summary['p99_outline_worst_px']<=.5 and summary['maximum_outline_worst_px']<=1.0
(out/'distant-projection.json').write_text(json.dumps({'scope':'Exact CPU mathematical projection of original mesh triangles for LOD only. Buffer occupancy/edge test, not GPU screenshot or frame-time measurement. Lower tier retains form; hidden detailed screw and bore deliberately omitted. Orange/blue overlay is supersampled diagnostic, not beauty evidence.','summary':summary,'probes':rows},indent=2)+'\n');print(summary)
