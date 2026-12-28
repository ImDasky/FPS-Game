from pathlib import Path
import numpy as np,json,os
from PIL import Image,ImageDraw
from scipy.ndimage import binary_erosion,distance_transform_edt
P=Path(__file__).resolve().parents[1];old=Path(os.environ.get("HALDEN_ORIGINAL",str(P.parent/("r1" if (P.parent/"r1/production").is_dir() else "Halden")/"production"))) /'mesh';new=P/'production/mesh'
def obj(p):
 v=[];t=[]
 for r in p.read_text().splitlines():
  if r.startswith('v '):v.append([float(x) for x in r.split()[1:]])
  if r.startswith('f '):t.append([int(x.split('/')[0])-1 for x in r.split()[1:]])
 return np.array(v),np.array(t)
def unit(x):return x/np.linalg.norm(x)
def surface(m,eye,ctrl=False):
 v,f=m
 if ctrl:v=v.copy();v[:,1]*=.8
 view=unit(np.array([0,.025,0])-eye);r=unit(np.cross(view,[0,1,0]));u=unit(np.cross(r,view));q=v-eye
 xy=np.rint(np.stack((q@r,-q@u),axis=1)*(3840/(q@view))[:,None]+[208,100]).astype('i4')
 im=Image.new('1',(416,204));d=ImageDraw.Draw(im)
 for tri in xy[f].reshape(-1,6).tolist():d.polygon(tri,fill=1)
 return np.asarray(im)
def met(n,c):
 a=n^binary_erosion(n);b=c^binary_erosion(c)
 return {'iou':round(float(np.sum(n&c)/np.sum(n|c)),6),'max_boundary_delta_px':round(max(distance_transform_edt(~a)[b].max(),distance_transform_edt(~b)[a].max())/4.,5),'fraction_of_union_different':round(float(np.sum(n^c)/np.sum(n|c)),6)}
a=obj(old/'SM_Halden_Near.obj');b=obj(old/'SM_Halden_Far.obj');c=obj(new/'SM_Halden_Far.obj')
out=[]
for tilt in (3,11,19,34,48,66):
 for ang in range(11,360,30):
  q,z=np.deg2rad([ang,tilt]);eye=3.8*np.array([np.sin(q)*np.cos(z),np.sin(z),np.cos(q)*np.cos(z)])+[0,.025,0];n=surface(a,eye)
  out.append(dict(azimuth=ang,tilt=tilt,old=met(n,surface(b,eye)),candidate=met(n,surface(c,eye)),deliberately_flat=met(n,surface(c,eye,True))))
summary={}
for k in ('old','candidate','deliberately_flat'):
 for stat in ('iou','max_boundary_delta_px'):
  v=[r[k][stat]for r in out];summary[k+'_'+stat]={'min':min(v),'median':float(np.median(v)),'max':max(v)}
print(summary)
(P/'proof/actual-held-out-lod-outline.json').write_text(json.dumps({'scope':'72 untuned azimuth/elevation pairs, 3.8m 90-degree H-FOV at 1920 screen width, 4x supersampled geometric masks from actual indexed triangles. Not native rendering, postprocessing or GPU timing.','results':summary,'views':out},indent=2)+'\n')
