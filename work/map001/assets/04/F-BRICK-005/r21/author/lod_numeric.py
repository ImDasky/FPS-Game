"""Numerical registered 51-perspective LOD silhouette masks; no actual visual output or optical inspection. Original source baseline and new candidate use exact same original camera metric and current generated geometry."""
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,binary_erosion
import numpy as np,json,os,hashlib,zipfile
P=Path(__file__).resolve().parents[1];arc=Path(os.environ['KILNMERE_ORIGINAL_ARCHIVE']);assert hashlib.sha256(arc.read_bytes()).hexdigest()=='3550995636f183a868889bc0a3fd2fd9586f804e2f589c8a1c2d2191654eaa6a';M=4;size=144*M;focal=1920/(2*np.tan(np.deg2rad(75)/2))
def obj(b):
 v=[];f=[]
 for l in b.decode().splitlines():
  if l.startswith('v '):v.append([float(i)for i in l.split()[1:]])
  elif l.startswith('f '):f.append([int(i.split('/')[0])-1 for i in l.split()[1:]])
 return np.asarray(v),np.asarray(f)
with zipfile.ZipFile(arc)as z:
 base='work/map001/assets/04/F-BRICK-005/r2/production/meshes/SM_URB_Kilnmere_';A=obj(z.read(base+'Near.obj'));B=obj(z.read(base+'Far.obj'))
C=obj((P/'production/meshes/SM_URB_Kilnmere_Far_BackFacetR21.obj').read_bytes());D=(B[0]*[.5,1,1],B[1])
def raster(body,h,v):
 xyz,idx=body;d=np.array([np.cos(h)*np.cos(v),np.sin(v),np.sin(h)*np.cos(v)]);eye=np.array([0,.022,0])+2.2*d;right=np.cross(d,[0,1,0]);right/=np.linalg.norm(right);up=np.cross(right,d);rel=xyz-eye;depth=-rel@d;uv=np.c_[rel@right/depth,-rel@up/depth]*focal*M+size/2;uv=np.rint(uv).astype('int32');im=Image.new('L',(size,size));draw=ImageDraw.Draw(im)
 for vs in idx:draw.polygon([tuple(x)for x in uv[vs]],fill=255)
 return np.array(im)!=0

def cmp(a,b):
 ea=a^binary_erosion(a);eb=b^binary_erosion(b);err=max(float(distance_transform_edt(~ea)[eb].max()),float(distance_transform_edt(~eb)[ea].max()))/M
 return float((a&b).sum()/(a|b).sum()),err
rows=[]
for el in [8,22,48]:
 for az in range(0,360,22):
  h,v=np.deg2rad([az,el]);a,b,c,d=[raster(g,h,v)for g in(A,B,C,D)];row=[az,el,*cmp(a,b),*cmp(a,c),*cmp(b,c),cmp(a,d)[0]];rows.append(row)
x=np.array(rows);o={'scope':'Numerical source mask comparison only at original registered perspective, no image output/visual inspection or GPU claim.','near_old_min_iou':float(x[:,2].min()),'near_old_max_edge_px':float(x[:,3].max()),'near_candidate_min_iou':float(x[:,4].min()),'near_candidate_max_edge_px':float(x[:,5].max()),'old_candidate_min_iou':float(x[:,6].min()),'old_candidate_max_edge_px':float(x[:,7].max()),'wrong_control_median_iou':float(np.median(x[:,8])),'registered_gate':'Near/candidate IoU > .95, max edge <2 px, wrong control median IoU <.8. Preserve within 0.25 px of baseline max drift and old/candidate IoU>.98.','views':rows}
o['passes']=bool(o['near_candidate_min_iou']>.95 and o['near_candidate_max_edge_px']<2 and o['wrong_control_median_iou']<.8 and o['near_candidate_max_edge_px']<=o['near_old_max_edge_px']+.25 and o['old_candidate_min_iou']>.98);(P/'proof/numerical-lod-outline.json').write_text(json.dumps(o,indent=2)+'\n');print('KILNMERE_R21_LOD_NUMERIC',[(k,v)for k,v in o.items()if k!='views'],flush=True);assert o['passes']
