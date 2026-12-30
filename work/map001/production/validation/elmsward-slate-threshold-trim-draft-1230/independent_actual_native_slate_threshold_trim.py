# Independent readback of written exact source atlas, actual native shared triangle/frame arrays, and bounded guard arithmetic.
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
from scipy.ndimage import gaussian_filter
p=Path(__file__).resolve().parent;r=p.parents[4]
data=r/'actual-native-arrays'
src=r/'work/map001/assets/03/K-STONE-004/r1/licensed'
out=r/'work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-004/draft01/native'
new=r/'work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-004/draft02-dielectric-role/native'
auth=json.loads((p/'actual-atlas-source-pixel-and-geometry-receipt.json').read_text())
native=json.loads((p/'actual-native-trim-atlas-guard-and-shared-mesh.json').read_text())
hashes=next(x['native_arrays_transient_sha256']for x in native['native_geometry']if x['role']=='Near')
def read(k,parts,dt):
 b=(data/('Near.'+k)).read_bytes()
 assert hashlib.sha256(b).hexdigest()==hashes[k]
 return np.frombuffer(b,dtype=dt).reshape(-1,parts)
V=read('xyz',3,'<f4').astype(float);N=read('normal',3,'<f4').astype(float);uv=read('uv',2,'<f4').astype(float)*512;T=read('tangent',4,'<f4').astype(float);F=read('index',3,'<i4')
atlas={k:np.array(Image.open(out/f'TEX_URB_SlateThresholdTrimAtlas_{k}_004.png'))for k in ['Color','RawNormalGL','ResidualNormalGL','ORM','HeightSource16']}
raw_orm_atlas=atlas['ORM'].copy()
atlas['ORM']=np.array(Image.open(new/'TEX_URB_SlateThresholdTrimAtlas_ORM_Dielectric_004.png'))
r11=r/'work/map001/assets/03/K-STONE-004/r1.1'
rawstock={k:np.asarray(Image.open(src/f'slab_tiles_{code}_2k.{ext}')) for k,code,ext in [('Color','diff','jpg'),('RawNormalGL','nor_gl','jpg'),('ARM','arm','jpg'),('HeightSource16','disp','png')]}
dielectric=np.asarray(Image.open(r11/'production/TEX_Elmsward_ORM.png'))
cutmask=np.asarray(Image.open(r11/'production/TEX_Elmsward_AuthoredMortarCutMask.png'))
cal=json.loads((r11/'evidence/true-physical-material.json').read_text())
gain=cal['geometry_calibration_mm_per_unit']/1000
smoothed=gaussian_filter(rawstock['HeightSource16'].astype(float)/65535,1.10,mode='wrap')
def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
checks=[];results=[]
def gate(k,c,f=None):checks.append(dict(check=k,passed=bool(c),fact=f))
regions=auth['regions']
for i,row in enumerate(regions):
 name=row['region'];W,H=row['source_crop_px'];x0,y0,x1,y1=row['content_xyxy'];band0,band1=row['band_y']
 a,b,c,d=row['original_stock_crop_xyxy'];sel=np.s_[b:d,a:c]
 source={k:v[sel] for k,v in rawstock.items()}
 source['ORM']=dielectric[sel]
 gate(name+' actual source 16px guard original authored mortar cut zero',not cutmask[b-16:d+16,a-16:c+16].any())
 gate(name+' active exact dielectric ORM original AO/Rough sample identity and original raw false-metal native source retained',np.array_equal(source['ARM'][:,:,:2],source['ORM'][:,:,:2]) and not source['ORM'][:,:,2].any() and np.array_equal(raw_orm_atlas[y0:y1,x0:x1],source['ARM']) and np.any(source['ARM'][:,:,2]>0))
 source['ResidualNormalGL']=atlas['ResidualNormalGL'][y0:y1,x0:x1].copy()
 ix=np.clip(np.arange(512)-x0,0,W-1);iy=np.clip(np.arange(band0,band1)-y0,0,H-1)
 for k in atlas:
  gate(name+' '+k+' actual PNG source-region and full edge-extension exact',np.array_equal(atlas[k][y0:y1,x0:x1],source[k]) and np.array_equal(atlas[k][band0:band1],source[k][iy[:,None],ix[None,:]]))
 # Actual imported indices belonging entirely to one authored atlas UV rectangle.
 q=uv-[x0,y0];mask=(q[:,0]>=-.03)&(q[:,0]<=W+.03)&(q[:,1]>=-.03)&(q[:,1]<=H+.03)
 faces=F[np.all(mask[F],axis=1)]
 step=5
 X=np.r_[np.arange(0,W,step),W].astype(float);Y=np.r_[np.arange(0,H,step),H].astype(float)
 xi=np.argmin(abs(q[:,0,None]-X),axis=1);yi=np.argmin(abs(q[:,1,None]-Y),axis=1)
 cells={}
 for f in faces:
  a=int(xi[f].min());b=int(yi[f].min())
  assert xi[f].max()==a+1 and yi[f].max()==b+1
  cells.setdefault((a,b),[]).append(f)
 gate(name+' actual native atlas region whole cell triangulation',len(cells)==(len(X)-1)*(len(Y)-1) and all(len(c)==2 for c in cells.values()),[len(faces),len(cells)])
 py,px=np.mgrid[:H,:W];px=px+.5;py=py+.5
 P=np.zeros((H,W,3));no=np.zeros_like(P);tan=np.zeros((H,W,4));hit=np.zeros((H,W),bool)
 for (a,b),fs in cells.items():
  sx=slice(int(X[a]),int(X[a+1]));sy=slice(int(Y[b]),int(Y[b+1]));pts=np.stack([px[sy,sx],py[sy,sx]],-1)
  for f in fs:
   a0,b0,c0=q[f];e=b0-a0;g=c0-a0;den=e[0]*g[1]-e[1]*g[0];d=pts-a0
   u=(d[:,:,0]*g[1]-d[:,:,1]*g[0])/den;v=(e[0]*d[:,:,1]-e[1]*d[:,:,0])/den
   ok=(u>=-.0001)&(v>=-.0001)&(u+v<=1.0001)&(~hit[sy,sx])
   weights=np.stack([1-u-v,u,v],-1)
   P[sy,sx][ok]=(weights@V[f])[ok];no[sy,sx][ok]=(weights@N[f])[ok];tan[sy,sx][ok]=(weights@T[f])[ok];hit[sy,sx]|=ok
 gate(name+' actual source pixel centres all hit imported native shared physical triangles',bool(hit.all()),int(hit.sum()))
 n=norm(no);t=norm(tan[:,:,:3]-n*(tan[:,:,:3]*n).sum(2,keepdims=True));b=norm(np.cross(n,t))*np.sign(tan[:,:,3,None])
 res=source['ResidualNormalGL'].astype(float)/255*2-1
 rr=np.dstack([res[:,:,:2],np.sqrt(np.maximum(1-(res[:,:,:2]**2).sum(2),0))])
 raw=source['RawNormalGL'].astype(float)/255*2-1
 normal=np.dstack([raw[:,:,:2],np.sqrt(np.maximum(1-(raw[:,:,:2]**2).sum(2),0))])
 target=normal[:,:,[0,2,1]];target[:,:,2]*=-1;target=norm(target)
 actual=norm(t*rr[:,:,0,None]+b*rr[:,:,1,None]+n*rr[:,:,2,None])
 angle=np.degrees(np.arccos(np.clip((actual*target).sum(2),-1,1)))
 h=smoothed[sel].copy();h=(h-np.median(h))*gain+row['physical_mesh_local_origin_m'][1]
 err=abs(P[:,:,1]-h)
 p95=float(np.percentile(angle,95));amax=float(angle.max());maxh=float(err.max())
 gate(name+' residual actual imported native tangent basis source normal reconstruction p95<1deg max<2deg',p95<1 and amax<2,[p95,amax])
 gate(name+' actual native source triangle local height error <1.5mm',maxh<.0015,maxh)
 results.append({'region':name,'actual_native_source_pixels_hit':int(hit.sum()),'actual_native_height_error_mm_p95':float(np.percentile(err,95)*1000),'actual_native_height_error_mm_max':maxh*1000,'actual_native_residual_angle_p95_deg':p95,'actual_native_residual_angle_max_deg':amax})
sh=(new/'SH_URB_SlateThresholdTrimAtlas_ExplicitMipGuard_004.gdshader').read_text()
gate('explicit new guarded shader numeric LOD source clamps both bounds, same actual shared atlas role',all(q in sh for q in ['dFdx(UV)*512.0','dFdy(UV)*512.0','clamp(log2(max(footprint,0.000001)),0.0,clamp(guarded_max_lod,0.0,4.0))','textureLod(atlas_color,UV,lod)','textureLod(atlas_normal,UV,lod)','textureLod(atlas_orm,UV,lod)']))
cases=np.geomspace(1e-6,1e5,1024)
for setting in [-4,0,1.5,4,9]:
 lod=np.clip(np.log2(cases),0,np.clip(setting,0,4))
 # Trilinear neighboring levels restricted to the safe generated interval.
 gate(f'guarded numeric derivative footprint settings {setting} produce only 0..4 trilinear neighbor levels',np.all(np.floor(lod)>=0) and np.all(np.ceil(lod)<=4),[float(lod.min()),float(lod.max())])
gate('actual native all 80 safe isolated band mips exact and actual beyond-safe negative observed',sum(q['actual_safe_band_mip_exact_count']for q in native['actual_mip_band_controls'])==80 and any(q['pass'] and 'unguarded' in q['check']for q in native['checks']))
gate('actual full original source native ORM R/G exact raw source, B=0 and raw candidate failed source preserved',np.array_equal(dielectric[:,:,:2],rawstock['ARM'][:,:,:2]) and not dielectric[:,:,2].any() and auth['passed']==36 and auth['total']==40 and all(x['passed'] or 'metallic channel' in x['check'] for x in auth['checks']))
gate('actual active native dielectric all ten mip levels zero B and original raw negative retained',sum(1 for x in native['checks'] if x['pass'] and 'active corrected dielectric B zero actual native mip' in x['check'])==10 and any(x['pass'] and 'raw failed native ORM preserved' in x['check'] for x in native['checks']))
report={'scope':'Independent written exact PNG pixel, guarded arithmetic and actual native imported shared mesh tangent reconstruction. Actual GPU/optical/performance/far sampling unverified. Native arrays transient source reproducible, no separate payload custody.','actual_source_regions':results,'checks':checks,'passed':sum(x['passed']for x in checks),'total':len(checks)}
(p/'actual-independent-native-atlas-pixels-and-residual-reconstruction.json').write_text(json.dumps(report,indent=2)+'\n')
print('ACTUAL INDEPENDENT TRIM ATLAS',report['passed'],'/',report['total'],results)
for c in checks:
 if not c['passed']:print(c)
raise SystemExit(0 if report['passed']==report['total']else 1)
