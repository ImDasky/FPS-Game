"""Independent physical surface comparison of written indexed old vs new OBJ triangles.
Actual faces used explicitly, no substitute retriangulation.
Same original donor height + photographed pointing seat, offset stations independent of refinement.
"""
from pathlib import Path
import numpy as np,json,hashlib,sys
from PIL import Image
from scipy.ndimage import gaussian_filter,label,distance_transform_edt,map_coordinates
import matplotlib.tri as tri
B,A,R=map(Path,sys.argv[1:]);cfg=json.loads((R/'source/config.json').read_text());old=json.loads((R/'native/R1-source-dimensions-control.json').read_text());new=json.loads((R/'native/source-pointing.json').read_text())
def src(tag,sha):
 p=B/f'TEX_URB_Brick_Aged_001_{tag}.png';assert hashlib.sha256(p.read_bytes()).hexdigest()==sha;return np.asarray(Image.open(p))
H=src('HeightSource16','beaa3e41feeaafbf7e0b9fc757a0ad56f0ff550c9beddab3448f5f4ce12779cf').astype(float)/65535
rgb=src('BaseColor','a2b7b831f3e64e2882d315e6ea490027a1bee185aae60536ff59826a3d196836').astype(float)
neutral=gaussian_filter(rgb[:,:,0]-rgb[:,:,1],1.0,mode='wrap')<23.5;labs,_=label(neutral);ids=np.unique(labs[neutral.mean(axis=1)>.82]);m=np.isin(labs,ids[ids>0]);pad=np.pad(m,32,mode='wrap');sdf=gaussian_filter((distance_transform_edt(pad)-distance_transform_edt(~pad))[32:-32,32:-32],.55,mode='wrap')
x0,x1,y0,y1=[cfg[k]for k in ['x0','x1','y0','y1']];xx=np.linspace(x0,x1,188);yy=np.linspace(y0,y1,240);x=(xx[:-1]+xx[1:])/2;y=(yy[:-1]+yy[1:])/2
X,Y=np.meshgrid(x,y);p=np.column_stack([X.ravel(),Y.ravel()]);p[:,0]+=(x1-x0)/187*.13*np.sin(p[:,1]*10.317);p[:,1]+=(y1-y0)/239*.11*np.cos(p[:,0]*12.163)
uv=p/[2.4,1.2]+[cfg['u0'],cfg['v0']];px=np.vstack(((1-uv[:,1])*1024-.5,uv[:,0]*2048-.5));h=map_coordinates(H,px,order=1,mode='grid-wrap');sd=map_coordinates(sdf,px,order=1,mode='grid-wrap')
u=np.clip((sd+3.6)/8.4,0,1);target=cfg['q0']+.060*(h-.75)-.0028*u*u*(3-2*u);joint=abs(sd)<7
def load(f):
 v=[];faces=[];uv=[];fu=[]
 for s in f.read_text().splitlines():
  if s.startswith('v '):v.append(list(map(float,s.split()[1:])))
  elif s.startswith('vt '):uv.append(list(map(float,s.split()[1:])))
  elif s.startswith('f '):
   w=[tuple(map(int,i.split('/')[:2]))for i in s.split()[1:]];faces.append([i[0]-1 for i in w]);fu.append([i[1]-1 for i in w])
 v=np.array(v);faces=np.array(faces);uv=np.array(uv);fu=np.array(fu)
 qr=v[:,[0,2]]-cfg['org'];loc=np.column_stack((qr@np.array(cfg['tangent']),v[:,1],qr@np.array(cfg['normal'])))
 ed=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]);_,cnt=np.unique(np.sort(ed,axis=1),axis=0,return_counts=True);assert np.all(cnt==2)
 assert np.array_equal(np.sort(ed[:,0].astype('i8')*len(v)+ed[:,1]),np.sort(ed[:,1].astype('i8')*len(v)+ed[:,0]))
 fmask=(loc[faces,2]>cfg['back']+.004).all(1);ff=faces[fmask];used=np.unique(ff);vv=loc[used];inv=np.full(len(v),-1);inv[used]=range(len(used));ft=inv[ff]
 # Native OBJ triangles orientation is arbitrary for older generator. Matplotlib requires CCW in local sample plane.
 ab=vv[ft[:,1],:2]-vv[ft[:,0],:2];ac=vv[ft[:,2],:2]-vv[ft[:,0],:2];area=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0];assert abs(area).min()>1e-12;ft[area<0]=ft[area<0][:,[0,2,1]]
 m=tri.Triangulation(vv[:,0],vv[:,1],ft);pred=tri.LinearTriInterpolator(m,vv[:,2])(p[:,0],p[:,1]);assert not np.any(pred.mask)
 err=np.abs(pred.data-target)*1000
 return dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),actual_front_triangles=int(len(ft)),station_count=len(err),mean_mm=float(err.mean()),p95_mm=float(np.percentile(err,95)),max_mm=float(err.max()),joint_mean_mm=float(err[joint].mean()),joint_p95_mm=float(np.percentile(err[joint],95)),min_actual_front_q_mm=float(vv[:,2].min()*1000),max_actual_front_q_mm=float(vv[:,2].max()*1000),closed_manifold_edges=int(len(cnt)))
rows=[]
for tier in ['Near','Far']:
 a=load(A/'native'/cfg['original_mesh_files'][tier]);b=load(R/'native'/new['roles'][tier]['file']);rows.append({'tier':tier,'old':a,'corrected':b})
report={'asset':cfg['asset'],'scope':'Actual written indexed source geometry compared at independent offset station points to unchanged original photographic height + 2.8mm pointing seat. All mesh edge orientation/manifold checks, no GPU or art certification.','rows':rows}
(R/'checks/actual-written-surface-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
