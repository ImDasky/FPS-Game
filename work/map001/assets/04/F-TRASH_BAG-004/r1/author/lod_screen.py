"""Compare projected silhouettes of the actual Near and Far OBJ at the authored 3.5m change, 1920x1080 reference camera / 75° horizontal FOV. Independent CPU geometry study, not Godot GPU timings or a hand-authored beauty image. Includes an honestly wrong half-length comparison to check sensitivity."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,binary_erosion
import numpy as np,math,json
p=Path(__file__).resolve().parents[1];M=4;size=224*M;focal=1920/(2*np.tan(np.deg2rad(75)/2))
def obj(name):
 v=[];f=[]
 for path in sorted((p/'production/meshes').glob('SM_URB_Brindle_'+name+'.obj')):
  offset=len(v)
  for l in path.read_text().splitlines():
   if l.startswith('v '):v.append([float(i)for i in l.split()[1:]])
   elif l.startswith('f '):f.append([int(i.split('/')[0])-1+offset for i in l.split()[1:]])
 return np.array(v),np.array(f)
A,B=obj('Near'),obj('Far');C=(B[0]*[.5,1,1],B[1])
def raster(body,h,v):
 xyz,idx=body;d=np.array([np.cos(h)*np.cos(v),np.sin(v),np.sin(h)*np.cos(v)]);eye=np.array([.0075,.071,0])+3.5*d
 right=np.cross(d,[0,1,0]);right/=np.linalg.norm(right);up=np.cross(right,d);rel=xyz-eye;depth=-rel@d
 uv=np.c_[rel@right/depth,-rel@up/depth]*focal*M+size/2;image=np.zeros((size,size),bool)
 # Actual triangle geometry sampled at supersampled pixel centres, no rounded projected vertex seams.
 for ids in idx:
  A,B,C=uv[ids];lo=np.maximum(np.floor(np.min([A,B,C],axis=0)).astype(int),0);hi=np.minimum(np.ceil(np.max([A,B,C],axis=0)).astype(int)+1,size)
  if hi[0]<=lo[0] or hi[1]<=lo[1]:continue
  y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]];x=x+.5;y=y+.5
  def c(a,b):return (b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])
  e0=c(A,B);e1=c(B,C);e2=c(C,A);inside=((e0>=-1e-9)&(e1>=-1e-9)&(e2>=-1e-9))|((e0<=1e-9)&(e1<=1e-9)&(e2<=1e-9));image[lo[1]:hi[1],lo[0]:hi[0]]|=inside
 return image
def cmp(a,b):
 ea=a^binary_erosion(a);eb=b^binary_erosion(b);err=max(float(distance_transform_edt(~ea)[eb].max()),float(distance_transform_edt(~eb)[ea].max()))/M
 return float((a&b).sum()/(a|b).sum()),err
results=[]
for el in [8,22,48]:
 for az in range(0,360,22):
  h,v=np.deg2rad([az,el]);a,b,c=[raster(t,h,v)for t in(A,B,C)];iou,px=cmp(a,b);wrong,_=cmp(a,c);results.append([az,el,iou,px,wrong])
x=np.array(results);met=bool(x[:,2].min()>.95 and x[:,3].max()<2 and np.median(x[:,4])<.8);o={'distance_m':3.5,'output_reference_resolution':'1920x1080','horizontal_fov_degrees':75,'sampling':'4x supersampled actual projected triangles sampled at subpixel centres without vertex rounding seams over asset window; not a GPU performance measurement. Wrong control: same Far body with actual authored x extents reduced to 50%.','minimum_IoU':float(x[:,2].min()),'maximum_silhouette_displacement_px':float(x[:,3].max()),'median_IoU':float(np.median(x[:,2])),'median_wrong_control_IoU':float(np.median(x[:,4])),'pass_thresholds':'min IoU >.95, maximum displacement <2px at native change, wrong control median <.8','passes':met,'views':results}
(p/'proof/lod-projection.json').write_text(json.dumps(o,indent=2)+'\n');print(o['minimum_IoU'],o['maximum_silhouette_displacement_px'],o['median_wrong_control_IoU'],met)
