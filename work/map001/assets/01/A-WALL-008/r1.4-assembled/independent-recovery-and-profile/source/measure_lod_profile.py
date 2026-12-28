"""Quantify silhouette and closed role differences using the real paired native triangles at their authored
LOD change distances. Never use coverage plots as source photography, native GPU pixels or performance."""
from pathlib import Path
import math,json,sys,collections,subprocess,ctypes,hashlib
import numpy as np
from scipy import ndimage
cxx,raw,out,build=map(Path,sys.argv[1:]);assert not build.exists();build.mkdir(parents=True);so=build/'coverage.so';subprocess.run(['c++','-O3','-std=c++17','-shared','-fPIC',str(cxx),'-o',str(so)],check=True)
func=ctypes.CDLL(str(so.resolve())).coverage;vp=ctypes.c_void_p;func.argtypes=[vp,ctypes.c_int,vp,vp,ctypes.c_double,ctypes.c_int,ctypes.c_int,ctypes.c_double,vp];func.restype=None
idx=json.loads((raw/'LOD-native-index.json').read_text());by={(q['tier'],q['role']):q for q in idx}
W,H,S=1920,1212,2;f=W*32./36.;unit=lambda a:a/np.linalg.norm(a);roles=['SplayedOpeningShell','FixedPressedSides','RakedHeadstoneCourse','SegmentedStoneDoorReveals','Threshold'];rec=[]
def shape(a,b):
 U=np.logical_or(a,b);I=np.logical_and(a,b)
 if not U.any():return {'unresolved':True}
 yy,xx=np.where(U);x=max(0,xx.min()-3);y=max(0,yy.min()-3);sl=np.s_[y:yy.max()+4,x:xx.max()+4];a=a[sl].astype(bool);b=b[sl].astype(bool)
 ea=a^ndimage.binary_erosion(a);eb=b^ndimage.binary_erosion(b)
 if not ea.any() or not eb.any():return {'one_unresolved':True}
 d=np.r_[ndimage.distance_transform_edt(~ea)[eb],ndimage.distance_transform_edt(~eb)[ea]]/S
 return {'iou':round(float(I.sum()/U.sum()),7),'edge_max_native_px':round(float(d.max()),5),'edge95_native_px':round(float(np.percentile(d,95)),5),'xor_native_px_area':round(float((a^b).sum())/(S*S),3),'near_native_px_area':round(float(a.sum())/(S*S),3)}
def native(row):
 v=np.fromfile(raw/row['file'],dtype='<f4').reshape(-1,3,3);assert len(v)==row['native_triangles'];return v
for role in roles:
 nr=by['Near',role];fr=by['Far',role];distance=nr['authored_end_m'];assert distance==fr['authored_begin_m'];N=native(nr);F=native(fr);bounds=[N.reshape(-1,3).min(0),N.reshape(-1,3).max(0)];center=(bounds[0]+bounds[1])*.5
 for eye_y in [.83,1.60,2.13]:
  for yaw in [-38.,-18.,0.,18.,38.]:
   ang=math.radians(yaw);plan=math.sqrt(distance**2-(eye_y-center[1])**2);eye=np.asarray([center[0]+math.sin(ang)*plan,eye_y,center[2]+math.cos(ang)*plan]);forward=unit(center-eye);right=unit(np.cross(forward,[0.,1.,0.]));up=unit(np.cross(right,forward));axes=np.ascontiguousarray([right,up,forward])
   def raster(tris,dx=0.):
    img=np.zeros((H,W),dtype=np.uint8);func(tris.ctypes.data,len(tris),eye.ctypes.data,axes.ctypes.data,f,W,H,dx,img.ctypes.data);return img
   near=raster(N);far=raster(F);ctrl=raster(F,.045);rec.append({'role':role,'actual_switch_distance_m':distance,'player_eye_y_m':eye_y,'azimuth_degrees':yaw,'native_pair':shape(near,far),'deliberate_far_offset_45mm':shape(near,ctrl)})
vals=[r['native_pair'] for r in rec];controls=[r['deliberate_far_offset_45mm'] for r in rec];assert all('iou' in d for d in vals+controls)
groups={r:{'pairs':len(cl:=[x for x in rec if x['role']==r]),'minimum_iou':min(d['native_pair']['iou'] for d in cl),'largest_edge_95px':max(d['native_pair']['edge95_native_px'] for d in cl),'largest_edge_px':max(d['native_pair']['edge_max_native_px'] for d in cl),'smallest_deliberate_maximum_edge_px':min(d['deliberate_far_offset_45mm']['edge_max_native_px'] for d in cl)} for r in roles}
d={'asset':'A-WALL-008','scope':'Geometric occupancy/profile measurement from actual native handles. No renderer image or material/motion/GPU/FPS claim. Separately compares non-occluded new primary roles to disallow a broad shell hiding a bad narrow highlight. Excludes prior steel door, generic glass, hidden backs and unchanged game objects.','nominal_frame_px':[960,606],'area_subsamples':4,'camera_physical_lens_mm_at_36mm_width':32,'native_geometry_manifest':hashlib.sha256((raw/'LOD-native-index.json').read_bytes()).hexdigest(),'paired_actual_poses':len(rec),'unresolved_pose_pairs':0,'groups':groups,'actual_pairs':rec};out.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(groups),flush=True)
