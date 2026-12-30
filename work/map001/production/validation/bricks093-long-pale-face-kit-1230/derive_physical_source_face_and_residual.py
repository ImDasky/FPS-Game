# Author local actual photo-source metric diagnostic geometry (not a full wall or assembly).
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
p=Path(__file__).resolve().parent
root=p.parents[4]
src=root/'work/map001/assets/04/F-BRICK-004/r1/author/stock'
dst=root/'work/map001/assets/03/K-BRICK-003/draft01/native'
pix=2.1/4096;gain=.0064;step=4
rows=[];checks=[]
def norm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def gate(k,v,f=None):checks.append(dict(check=k,passed=bool(v),fact=f))
def sample_tri(grid,X,Y,x,y):
 ix=np.clip(np.searchsorted(X,x,side='right')-1,0,len(X)-2)
 iy=np.clip(np.searchsorted(Y,y,side='right')-1,0,len(Y)-2)
 a=(x-X[ix])/(X[ix+1]-X[ix]);b=(y-Y[iy])/(Y[iy+1]-Y[iy])
 # Native triangles a,c,b and b,c,d along shared (x1,y0)-(x0,y1) diagonal.
 islower=a+b<=1.
 g00=grid[iy,ix];g10=grid[iy,ix+1];g01=grid[iy+1,ix];g11=grid[iy+1,ix+1]
 if grid.ndim==3:a=a[...,None];b=b[...,None];islower=islower[...,None]
 return np.where(islower,(1-a-b)*g00+a*g10+b*g01,(a+b-1)*g11+(1-b)*g10+(1-a)*g01)
for id,prefix in [('Light','stocklight'),('Warm','stockwarm'),('Mortar','mortar0')]:
 hs=np.array(Image.open(src/(prefix+'_h.png')),float)/65535
 normal_code=np.array(Image.open(src/(prefix+'_n.png')),dtype=np.int32)
 raw=normal_code/255.*2-1
 valid=((2*normal_code[:,:,:2]-255)**2).sum(2)<=255**2
 target=np.dstack([raw[:,:,:2],np.sqrt(np.maximum(1-(raw[:,:,:2]**2).sum(2),0))])
 target=norm(target)
 H,W=hs.shape;X=np.r_[np.arange(0,W,step),W].astype(float);Y=np.r_[np.arange(0,H,step),H].astype(float)
 dy,dx=np.gradient(hs,pix)
 slopes=np.stack([-raw[:,:,0]/np.maximum(.2,raw[:,:,2]),raw[:,:,1]/np.maximum(.2,raw[:,:,2])],2)
 g=np.stack([dx,dy],2);inner=np.s_[2:-2,2:-2]
 fit=float((g[inner]*slopes[inner]).sum()/(g[inner]**2).sum())
 cos=float((g[inner]*slopes[inner]).sum()/np.sqrt((g[inner]**2).sum()*(slopes[inner]**2).sum()))
 gate(id+' source RG all valid and coherent height-normal slope calibration',np.all(valid) and .0055<=fit<=.0075 and cos>.90,[fit,cos])
 h=(hs-np.median(hs))*gain
 xx,yy=np.meshgrid(X,Y)
 near=map_coordinates(h,[yy-.5,xx-.5],mode='nearest',order=1)
 dz,dx=np.gradient(near,Y*pix,X*pix)
 geom=norm(np.stack([-dx,dz,np.ones_like(dx)],2)) # flat tangent basis x,+UV up,normal; world up Y and source image +Z.
 world=geom[:,:,[0,2,1]].copy();world[:,:,2]*=-1
 # Editable actual vertex format and exact allocated metric UV domain. No geometry beyond this source face coupon.
 f=dst/f'SM_URB_LongPaleMasonry_{id}_SourceNear.obj'
 lines=['# Actual source-calibrated local 6.4mm/normalized displacement; not measured real product scale.','o LongPaleMasonry'+id,'s 1']
 for x,y,z in zip(xx.ravel()*pix,near.ravel(),yy.ravel()*pix):lines.append(f'v {x:.8f} {y:.8f} {z:.8f}')
 for x,y in zip(xx.ravel()/W,1-yy.ravel()/H):lines.append(f'vt {x:.9f} {y:.9f}')
 for x,y,z in world.reshape(-1,3):lines.append(f'vn {x:.8f} {y:.8f} {z:.8f}')
 cols=len(X)
 for j in range(len(Y)-1):
  for i in range(cols-1):
   a=j*cols+i+1;b=a+1;c=a+cols;d=c+1
   lines.append('f '+' '.join(f'{v}/{v}/{v}' for v in (a,c,b)))
   lines.append('f '+' '.join(f'{v}/{v}/{v}' for v in (b,c,d)))
 f.write_text('\n'.join(lines)+'\n')
 # Pixel-centre reconstruction uses the exact piecewise triangle interpolation and authored smooth normals.
 y,x=np.mgrid[0:H,0:W];x=x+.5;y=y+.5
 hnear=sample_tri(near,X,Y,x,y)
 e=abs(hnear-h)
 smoothN=norm(sample_tri(geom,X,Y,x,y))
 T=norm(np.stack([smoothN[:,:,2],np.zeros((H,W)),-smoothN[:,:,0]],2))
 B=norm(np.cross(smoothN,T))
 residual=norm(np.stack([(target*T).sum(2),(target*B).sum(2),(target*smoothN).sum(2)],2))
 assert residual[:,:,2].min()>0
 q=np.rint((residual+1)*127.5).astype(np.uint8)
 val=((2*q[:,:,:2].astype(np.int32)-255)**2).sum(2)<=255**2
 assert np.all(val),id
 nn=q[:,:,:2].astype(float)/255*2-1
 res=np.dstack([nn,np.sqrt(np.maximum(1-(nn**2).sum(2),0))])
 restored=norm(T*res[:,:,0,None]+B*res[:,:,1,None]+smoothN*res[:,:,2,None])
 angle=np.degrees(np.arccos(np.clip((restored*target).sum(2),-1,1)))
 tex=dst/f'TEX_URB_LongPaleMasonry_{id}_ResidualNormalGL.png';Image.fromarray(q,'RGB').save(tex,optimize=True)
 gate(id+' source actual mesh sample significant physical relief, original source remains intact',np.ptp(near)>.0004 and e.max()<.0015,[float(np.ptp(near)),float(e.max())])
 gate(id+' residual normal positive hemisphere, exact valid RG and reconstructed source direction p95 <1deg, max <2deg',np.all(val) and np.percentile(angle,95)<1 and angle.max()<2,[float(np.percentile(angle,95)),float(angle.max())])
 width=W*pix;height=H*pix
 flat=dst/f'SM_URB_LongPaleMasonry_{id}_RawFlatControl.obj'
 flat.write_text(f'o RawFlatControl{id}\nv 0 0 0\nv {width:.8f} 0 0\nv {width:.8f} 0 {height:.8f}\nv 0 0 {height:.8f}\nvt 0 1\nvt 1 1\nvt 1 0\nvt 0 0\nvn 0 1 0\nf 1/1/1 4/4/1 2/2/1\nf 2/2/1 4/4/1 3/3/1\n')
 rows.append({'role':id,'original_crop':prefix,'physical_crop_extent_m':[width,height],'actual_source_samples':[W,H],'source_calibrated_gain_m_per_unit':fit,'source_height_normal_gradient_cosine':cos,'authored_shared_gain_m_per_unit':gain,'source_height_micro_sample_p2p_mm':float(np.ptp(h)*1000),'actual_near_p2p_mm':float(np.ptp(near)*1000),'actual_source_height_interpolation_error_mm_p95':float(np.percentile(e,95)*1000),'actual_source_height_interpolation_error_mm_max':float(e.max()*1000),'residual_source_direction_error_deg_p95':float(np.percentile(angle,95)),'residual_source_direction_error_deg_max':float(angle.max()),'actual_near_triangles':int(2*(len(X)-1)*(len(Y)-1)),'native_near_mesh_bytes':f.stat().st_size,'actual_unique_residual_bytes':tex.stat().st_size,'near_mesh_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'residual_sha256':hashlib.sha256(tex.read_bytes()).hexdigest()})
result={'scope':'Source-relative true metric local face relief, source calibrated common 6.4mm/normalized height units diagnostic not supplier physical measured depth. Raw full original source normal for separately modeled non-displaced face; derived residual maps only for exact generated near surface and native tangent verification. No whole source tile, actual real structure, gameplay, optics, quality or GPU claim.','rows':rows,'checks':checks,'passed':sum(x['passed'] for x in checks),'total':len(checks)}
(p/'actual-source-metric-relief-and-residual.json').write_text(json.dumps(result,indent=2)+'\n')
print('ACTUAL SOURCE FACE RELIEF',result['passed'],'/',result['total'],sum(x['native_near_mesh_bytes']+x['actual_unique_residual_bytes'] for x in rows))
for c in checks:
 if not c['passed']:print(c)
raise SystemExit(0 if result['passed']==result['total'] else 1)
