"""Identify changed pixels in matched Cycles A/B using projected, depth-tested original shipped triangles, not hand-painted masks."""
import sys,json,pathlib,numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion,binary_dilation
r=pathlib.Path(__file__).resolve().parents[1];base=r.parents[1];out=r/'previews';ev=r/'evidence';doc=json.loads((out/'source-cameras-and-frames.json').read_text())
files=['01-original-brushed-crown.png','02-independent-turned-crown.png'];frames={t['file']:t for t in doc['frames']};a,b=[frames[n]for n in files]
for k in ['camera_m','target_m','lens_mm','raster','lighting','studio','exposure_ev','light_powers_W','world_strength','key_location','flag_location']:assert a[k]==b[k]
rgb=np.array([np.asarray(Image.open(out/f).convert('RGB')).astype(float) for f in files]);H,W=rgb.shape[1:3]
cam=np.array(a['camera_m']);fw=np.array(a['target_m'])-cam;fw/=np.linalg.norm(fw);R=np.cross(fw,[0,0,1]);R/=np.linalg.norm(R);U=np.cross(R,fw);f=W*a['lens_mm']/36
depth=np.full((H,W),-np.inf);ids=np.zeros((H,W),np.uint8)
def project(q):
 w=np.column_stack([q[:,0],-q[:,2],q[:,1]])-cam;z=w@fw;return np.column_stack([W*.5+f*(w@R)/z,H*.5-f*(w@U)/z,1./z])
def render_tri(file,g):
 p=[];fs=[]
 for s in file.read_text().splitlines():
  if s.startswith('v '):p.append(list(map(float,s.split()[1:4])))
  if s.startswith('f '):fs.append([int(x.split('/')[0])-1 for x in s.split()[1:]])
 projected=project(np.array(p))
 for tri in projected[np.array(fs)]:
  x,y,inv=tri.T;ox=max(0,int(np.floor(x.min())));ex=min(W-1,int(np.ceil(x.max())));oy=max(0,int(np.floor(y.min())));ey=min(H-1,int(np.ceil(y.max())))
  if ex<ox or ey<oy:continue
  denominator=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
  if abs(denominator)<.00000001:continue
  j,i=np.mgrid[oy:ey+1,ox:ex+1];i=i+.5;j=j+.5
  aa=((y[1]-y[2])*(i-x[2])+(x[2]-x[1])*(j-y[2]))/denominator
  bb=((y[2]-y[0])*(i-x[2])+(x[0]-x[2])*(j-y[2]))/denominator;cc=1-aa-bb
  z=aa*inv[0]+bb*inv[1]+cc*inv[2];region=depth[oy:ey+1,ox:ex+1];hit=(aa>=0)&(bb>=0)&(cc>=0)&(z>region)
  region[hit]=z[hit];ids[oy:ey+1,ox:ex+1][hit]=g
render_tri(base/'production/SM_URB_Beryl_Escutcheon_Near.obj',1);render_tri(base/'production/SM_URB_Beryl_Heads_Near.obj',2)
hmask=binary_erosion(ids==2,iterations=1)
face=(ids==1)&~binary_dilation(ids==2,iterations=5);face=binary_erosion(face,iterations=2)
diff=np.abs(rgb[1]-rgb[0]).mean(-1);l=rgb@np.array([.2126,.7152,.0722])
def stat(mask):
 return {'pixels':int(mask.sum()),'mean_absolute_rgb_code_value_change':float(diff[mask].mean()),'95th_percentile_abs_rgb_change':float(np.percentile(diff[mask],95)),'mean_luma_original':round(float(l[0][mask].mean()),3),'mean_luma_paired':round(float(l[1][mask].mean()),3),'fraction_with_rgb_changes_over_8':float((diff[mask]>8).mean())}
m={'foreground_crown':stat(hmask),'original_plate_outside_crown_guard':stat(face),'original_receiver_outside_fitted_plate':stat(~binary_dilation(ids>0,iterations=3)),'same_camera_lighting_exposure':True,'native_import_is_separate':'This is the actual source mesh and PBR in CPU Cycles; it is not an in-game GPU capture or whole-asset quality certification.','physical_crown_centers_in_frame_px':project(np.array([[-.025,.075,.002431],[.025,.075,.002431]]))[:,:2].tolist()}
assert m['foreground_crown']['pixels']>350 and m['original_plate_outside_crown_guard']['pixels']>30000
(E:=ev/'registered-crowns-optical-AB.json').write_text(json.dumps(m,indent=2)+'\n')
print(json.dumps(m,indent=1))
