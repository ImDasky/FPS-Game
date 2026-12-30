# Actual registered Slab Tiles stone-face source regions and reusable one-surface trim atlas.
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
p=Path(__file__).resolve().parent
r=p.parents[4];src=r/'work/map001/assets/03/K-STONE-004/r1/licensed';out=r/'work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-004/draft01/native'
A=512;AH=512;pix=2.37/2048
regions=[('slate_sill_face_A',224,96,448,80),('slate_threshold_face_B',224,832,448,80),('slate_coping_face_C',896,1376,448,80),('slate_short_return_top_D',1632,544,320,80)]
pins=json.loads((p/'remote-stock-exact-pins.json').read_text())
for row in pins['paths']:
 f=r/row['path'];body=f.read_bytes();assert hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==row['sha'],row['path']
r11=r/'work/map001/assets/03/K-STONE-004/r1.1'
prov=json.loads((r11/'evidence/official-photography.json').read_text())
for row in prov['files'].values():
 f=src/row['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'] and hashlib.md5(f.read_bytes()).hexdigest()==row['official_md5']
prev=json.loads((r11/'evidence/true-physical-material.json').read_text())
gain=prev['geometry_calibration_mm_per_unit']/1000
assert abs(gain-.023993955612182617)<1e-12
rawstock={k:np.asarray(Image.open(src/f'slab_tiles_{code}_2k.{ext}')) for k,code,ext in [('Color','diff','jpg'),('RawNormalGL','nor_gl','jpg'),('ARM','arm','jpg'),('HeightSource16','disp','png')]}
smoothed=gaussian_filter(rawstock['HeightSource16'].astype(float)/65535,1.10,mode='wrap')
cutmask=np.asarray(Image.open(r11/'production/TEX_Elmsward_AuthoredMortarCutMask.png'))
atlases={k:np.zeros((AH,A,3),np.uint8) for k in ['Color','RawNormalGL','ResidualNormalGL','ORM']}
atlases['HeightSource16']=np.zeros((AH,A),np.uint16)
rows=[];checks=[];verts={'Near':[],'Raw':[]};uvs={'Near':[],'Raw':[]};norms={'Near':[],'Raw':[]};faces={'Near':[],'Raw':[]}
def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def gate(k,v,obs=None):checks.append(dict(check=k,passed=bool(v),fact=obs))
def tri_sample(g,X,Y,x,y):
 ix=np.clip(np.searchsorted(X,x,side='right')-1,0,len(X)-2);iy=np.clip(np.searchsorted(Y,y,side='right')-1,0,len(Y)-2)
 a=(x-X[ix])/(X[ix+1]-X[ix]);b=(y-Y[iy])/(Y[iy+1]-Y[iy]);low=a+b<=1.
 q00=g[iy,ix];q10=g[iy,ix+1];q01=g[iy+1,ix];q11=g[iy+1,ix+1]
 if g.ndim==3:a=a[...,None];b=b[...,None];low=low[...,None]
 return np.where(low,(1-a-b)*q00+a*q10+b*q01,(a+b-1)*q11+(1-b)*q10+(1-a)*q01)
band=0;zoff=0.
for i,(name,xsrc,source_y,w,hpx) in enumerate(regions):
 box=np.s_[source_y:source_y+hpx,xsrc:xsrc+w]
 s={k:v[box] for k,v in rawstock.items()}
 s['AO']=s['ARM'][:,:,0];s['Rough']=s['ARM'][:,:,1]
 guard=cutmask[source_y-16:source_y+hpx+16,xsrc-16:xsrc+w+16]
 gate(name+' actual existing authored mortar-cut mask zero in full source crop +16px padding, stone face only (not restyled mortar)',not guard.any(),[int(guard.max()),[xsrc,source_y,w,hpx]])
 H,W=s['HeightSource16'].shape
 # aligned bands (16px) and completely edge-extended both axes, no arbitrary background.
 bh=128
 end=band+bh if i<len(regions)-1 else AH
 x0=32;y0=band+16
 assert end<=AH and x0+W+16<=A and band%16==0 and end%16==0
 h=smoothed[box].copy()
 raw=s['RawNormalGL'].astype(float)/255*2-1
 valid=((2*s['RawNormalGL'][:,:,:2].astype(np.int32)-255)**2).sum(2)<=255**2
 target=norm(np.dstack([raw[:,:,:2],np.sqrt(np.maximum(1-(raw[:,:,:2]**2).sum(2),0))]))
 dy,dx=np.gradient(h,pix);g=np.stack([dx,dy],2);sl=np.stack([-raw[:,:,0]/np.maximum(.2,raw[:,:,2]),raw[:,:,1]/np.maximum(.2,raw[:,:,2])],2)
 ss=np.s_[2:-2,2:-2];fit=float((g[ss]*sl[ss]).sum()/(g[ss]**2).sum());cos=float((g[ss]*sl[ss]).sum()/np.sqrt((g[ss]**2).sum()*(sl[ss]**2).sum()))
 gate(name+' actual original normal RG valid; local source slope evidence reported, existing global source gain retained unmodified',valid.all() and .020<fit<.045 and cos>.60,[fit,cos,gain])
 h=(h-np.median(h))*gain
 step=5
 X=np.r_[np.arange(0,W,step),W].astype(float);Y=np.r_[np.arange(0,H,step),H].astype(float)
 x,y=np.meshgrid(X,Y)
 near=map_coordinates(h,[y-.5,x-.5],mode='nearest',order=1)
 # Separate metric source-role diagnostic strips, four true source-connected stone top finish strips at same baseline; no invented cut-edge surface or nose.
 ybase=0
 hy,hx=np.gradient(near,Y*pix,X*pix)
 G=norm(np.stack([-hx,hy,np.ones_like(hx)],2))
 world=G[:,:,[0,2,1]].copy();world[:,:,2]*=-1
 ypx,xpx=np.mgrid[:H,:W];xpx=xpx+.5;ypx=ypx+.5
 N=norm(tri_sample(G,X,Y,xpx,ypx))
 T=norm(np.stack([N[:,:,2],np.zeros((H,W)),-N[:,:,0]],2))
 B=norm(np.cross(N,T))
 residual=norm(np.stack([(T*target).sum(2),(B*target).sum(2),(N*target).sum(2)],2))
 q=np.rint((residual+1)*127.5).astype(np.uint8)
 rv=((2*q[:,:,:2].astype(np.int32)-255)**2).sum(2)<=255**2
 assert rv.all() and residual[:,:,2].min()>0
 v=q[:,:,:2].astype(float)/255*2-1
 v=np.dstack([v,np.sqrt(np.maximum(1-(v**2).sum(2),0))])
 reconstructed=norm(T*v[:,:,0,None]+B*v[:,:,1,None]+N*v[:,:,2,None])
 a=np.degrees(np.arccos(np.clip((target*reconstructed).sum(2),-1,1)))
 eh=abs(tri_sample(near,X,Y,xpx,ypx)-h)
 gate(name+' actual slate stone source dielectric; unchanged source metallic channel',not s['ARM'][:,:,2].any(),int(s['ARM'][:,:,2].max()))
 gate(name+' real displaced near mesh and residual source reconstitution',np.ptp(near)>.0007 and eh.max()<.0015 and np.percentile(a,95)<1 and a.max()<2,[float(np.ptp(near)),float(eh.max()),float(np.percentile(a,95)),float(a.max())])
 sr={'Color':s['Color'],'RawNormalGL':s['RawNormalGL'],'ResidualNormalGL':q,'ORM':np.dstack([s['AO'],s['Rough'],s['ARM'][:,:,2]]),'HeightSource16':s['HeightSource16']}
 # Independent per-band edge extension across full atlas width and all band gutter rows.
 ix=np.clip(np.arange(A)-x0,0,W-1);iy=np.clip(np.arange(band,end)-y0,0,H-1)
 for role,img in sr.items():
  atlas=atlases[role];atlas[band:end]=img[iy[:,None],ix[None,:]]
  gate(name+' '+role+' original/derived atlas exact unscaled source pixel rectangle',np.array_equal(atlas[y0:y0+H,x0:x0+W],img))
 # One authored single shared near mesh (all strips), one shared raw control: same metric placements and UV regions.
 offsets={}
 for tag in ['Near','Raw']:
  off=len(verts[tag]);startface=len(faces[tag])
  if tag=='Near':
   v=np.stack([x*pix,near+ybase,y*pix+zoff],2).reshape(-1,3)
   uv=np.stack([(x0+x)/A,1-(y0+y)/AH],2).reshape(-1,2)
   no=world.reshape(-1,3)
   f=[]
   cols=len(X)
   for j in range(len(Y)-1):
    for q0 in range(cols-1):
     aa=j*cols+q0;bb=aa+1;cc=aa+cols;dd=cc+1
     f.extend([[aa,cc,bb],[bb,cc,dd]])
  else:
   v=np.array([[0,ybase,zoff],[W*pix,ybase,zoff],[W*pix,ybase,zoff+H*pix],[0,ybase,zoff+H*pix]])
   uv=np.array([[x0/A,1-y0/AH],[(x0+W)/A,1-y0/AH],[(x0+W)/A,1-(y0+H)/AH],[x0/A,1-(y0+H)/AH]])
   no=np.tile([0,1,0],(4,1));f=[[0,3,1],[1,3,2]]
  verts[tag].extend(v.tolist());uvs[tag].extend(uv.tolist());norms[tag].extend(no.tolist());faces[tag].extend([[off+k for k in t0]for t0 in f])
  offsets[tag]={'first_vertex':off,'vertex_count':len(v),'first_triangle':startface,'triangle_count':len(f)}
 # All mip kernel/linear-filter samples using content range must remain inside aligned band.
 margins=[]
 for level in range(5):
  block=2**level
  lo=int(np.floor(y0/block-.5));hi=int(np.floor((y0+H)/block-.5))+1
  margins.append([level,(lo*block)-band,end-(hi+1)*block])
 gate(name+' level0..4 bilinear guarded source band footprints disjoint',all(m[1]>=0 and m[2]>=0 for m in margins),margins)
 rows.append(dict(region=name,source_crop_px=[W,H],source_metric_extent_m=[W*pix,H*pix],band_y=[band,end],content_xyxy=[x0,y0,x0+W,y0+H],source_uv_xyxy=[x0/A,y0/AH,(x0+W)/A,(y0+H)/AH],original_stock_crop_xyxy=[xsrc,source_y,xsrc+W,source_y+H],physical_mesh_local_origin_m=[0,ybase,zoff],physical_near_grid_shape=[len(X),len(Y)],native_offsets=offsets,gutter_margins_level0_to4_px=margins,actual_source_gain_fit_m=fit,actual_source_slope_cosine=cos,source_near_relief_mm=float(np.ptp(near)*1000),actual_source_height_error_p95_mm=float(np.percentile(eh,95)*1000),actual_source_height_error_max_mm=float(eh.max()*1000),actual_source_residual_angle_p95_deg=float(np.percentile(a,95)),actual_source_residual_angle_max_deg=float(a.max())))
 band+=bh;zoff+=H*pix+.002
for k,v in atlases.items():
 Image.fromarray(v).save(out/f'TEX_URB_SlateThresholdTrimAtlas_{k}_004.png',optimize=True)
for tag in ['Near','Raw']:
 lines=['# One source-registered shared atlas diagnostic mesh; separate metric physical strip samples.','o SlateThresholdTrim'+tag,'s 1']
 for a in verts[tag]:lines.append('v '+' '.join(f'{v:.7f}'for v in a))
 for a in uvs[tag]:lines.append('vt '+' '.join(f'{v:.9f}'for v in a))
 for a in norms[tag]:lines.append('vn '+' '.join(f'{v:.7f}'for v in a))
 for t in faces[tag]:lines.append('f '+' '.join(f'{v+1}/{v+1}/{v+1}'for v in t))
 (out/f'SM_URB_SlateThresholdTrimAtlas_{tag}_Diagnostic.obj').write_text('\n'.join(lines)+'\n')
result={'scope':'Actual licensed photographic slate stone source crops, unscaled PBR atlas raw roles and physical diagnostic residuals. Edge padded per aligned16px source bands; levels0..4 bilinear inclusion only, actual native import and rendering still must be proved. No arbitrary tiling, cut-edge or manufacturing geometry or full quality claim. Shared physical sample mesh authored in metres, one native single-material surface per raw/near control.','atlas_dimensions':[A,AH],'source_physical_pixel_m':pix,'authored_shared_source_gain_m':gain,'existing_original_source_sigma_px':1.10,'remaining_local_fit_variation_not_new_gain':True,'regions':rows,'checks':checks,'passed':sum(k['passed']for k in checks),'total':len(checks),'actual_unique_atlas_output_bytes':sum(f.stat().st_size for f in out.glob('*.png')),'actual_unique_mesh_source_bytes':sum(f.stat().st_size for f in out.glob('*.obj')),'mesh_vertex_counts':{k:len(v)for k,v in verts.items()},'mesh_triangle_counts':{k:len(v)for k,v in faces.items()}}
(p/'actual-atlas-source-pixel-and-geometry-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print('ACTUAL SOURCE TRIM ATLAS',result['passed'],'/',result['total'],result['actual_unique_atlas_output_bytes'],result['actual_unique_mesh_source_bytes'])
for x in checks:
 if not x['passed']:print(x)
raise SystemExit(0 if result['passed']==result['total']else 1)
