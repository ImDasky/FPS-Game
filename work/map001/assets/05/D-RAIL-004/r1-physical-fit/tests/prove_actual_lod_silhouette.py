"""Independent raster union of actual emitted triangles at bounded camera distances, no render shader/GPU inference. Compare Near/Far true modular panel + terminal + start covers at actual designed LOD transition."""
from pathlib import Path
import math,struct,json,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion,distance_transform_edt
r=Path(sys.argv[1]);reg=json.loads((r/'evidence/Hollinwick-source-register.json').read_text())
def vertices(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);raw=b[n+28:];arr=[]
 def ac(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];di={'SCALAR':1,'VEC3':3}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*di,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,di)
 for node in j['nodes']:
  if 'mesh' not in node:continue
  for q in j['meshes'][node['mesh']]['primitives']:
   p=ac(q['attributes']['POSITION']);ix=ac(q['indices']).reshape(-1,3);v=p[ix][:,:,[0,2,1]].astype(float);v[:,:,1]*=-1;arr.append(v)
 return np.concatenate(arr)
x={}
for T in ['Near','Far']:
 x[T]=np.concatenate([vertices(r/'production'/('Hollinwick'+q+'-'+T+'.glb'))+np.array([2,0,0]if q=='Terminal'else[0,0,0])for q in ['Panel','Terminal','StartCaps']])
W,H=1600,900;focal=W/2/math.tan(math.radians(55)/2);look=np.array([1.,0.,.475]);zz=np.array([0.,0.,1.])
def image(tris,pos):
 forward=look-pos;forward/=np.linalg.norm(forward);right=np.cross(forward,zz);right/=np.linalg.norm(right);up=np.cross(right,forward)
 a=tris-pos;z=a@forward;assert np.min(z)>0;x=W/2+(a@right)*focal/z;y=H/2-(a@up)*focal/z;xy=np.stack((x,y),axis=-1)
 im=Image.new('1',(W,H));d=ImageDraw.Draw(im)
 for tri in xy:d.polygon([tuple(map(float,v))for v in tri],fill=1)
 return np.asarray(im,dtype=bool)
rows=[]
for distance in [8.,16.,28.]:
 for yaw in [0.,35.,70.,105.,140.,175.]:
  for elev in [-.04,.16]:
   a=math.radians(yaw);camera=look+distance*np.array([math.sin(a),-math.cos(a),elev])
   A=image(x['Near'],camera);B=image(x['Far'],camera);inter=np.sum(A&B);union=np.sum(A|B);iou=float(inter/union)
   # Actual raster boundary Hausdorff at fixed pixel resolution; no anti-alias assumption.
   ae=A^binary_erosion(A);be=B^binary_erosion(B);h1=distance_transform_edt(~ae)[be].max();h2=distance_transform_edt(~be)[ae].max();edge=float(max(h1,h2))
   rows.append({'camera_distance_m':distance,'azimuth_degrees':yaw,'elevation_factor':elev,'near_far_actual_raster_silhouette_IoU':iou,'actual_boundary_max_pixel_distance':edge})
at=[q for q in rows if q['camera_distance_m']==16.]
result={'actual_triangle_projection_scope':'Real source emitted mesh triangles, union masks, no scene shader, native GPU or hardware performance claim. 1600x900 55-degree horizontal FOV. Renders are separately actual CPU source.','comparison_count':len(rows),'all_actual_min_IoU':min(v['near_far_actual_raster_silhouette_IoU']for v in rows),'all_actual_max_pixel_edge':max(v['actual_boundary_max_pixel_distance']for v in rows),'at_declared_16m_switch_min_IoU':min(v['near_far_actual_raster_silhouette_IoU']for v in at),'at_declared_16m_switch_max_pixel_edge':max(v['actual_boundary_max_pixel_distance']for v in at),'actual_checks':rows}
(r/'evidence/independent-actual-LOD-silhouette.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if not isinstance(v,list)})
assert result['at_declared_16m_switch_min_IoU']>.85 and result['at_declared_16m_switch_max_pixel_edge']<=2.1
