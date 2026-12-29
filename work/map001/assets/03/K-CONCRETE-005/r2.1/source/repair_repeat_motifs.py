"""Bramwell R2.1 standalone matte photo revision only: repair the three most salient recurring deep dark holes by real, registered alternate actual surface pixels from the same CC0 scan. Preserve bounded R2 witness and unmodified outside channels exactly. No random dirt, no invented geometry."""
from pathlib import Path
import hashlib,json,numpy as np
from PIL import Image
import scipy.ndimage as nd
r=Path(__file__).resolve().parents[1];prior=r.parent/'repair-mortar-r2'/'production';P=r/'production';E=r/'evidence'
files={'albedo':'TEX_Bramwell_FloatedAlbedo.jpg','normal':'TEX_Bramwell_FloatedNormalGL.jpg','orm':'TEX_Bramwell_FloatedORM.png','height':'TEX_Bramwell_TrueHeight16.png'}
a={k:np.asarray(Image.open(prior/v)).copy()for k,v in files.items()};h,w=a['height'].shape
assert h==w==2048 and a['height'].dtype==np.uint16
lum=a['albedo'].mean(2);sm=nd.gaussian_filter(lum,30);dark=(lum<np.minimum(76,sm-36));dark=nd.binary_closing(dark,iterations=2);lab,n=nd.label(dark);sizes=np.bincount(lab.ravel());selected=np.argsort(sizes[1:])[::-1][:3]+1
# Coordinates are exact from connected components of genuine source luminance; choose localized sample repairs for the three biggest pinhole/stain group motifs. Nearby connected small defects naturally included by same measured dilation.
out={k:v.copy()for k,v in a.items()};occupied=np.zeros((h,w),bool);full=np.zeros((h,w),np.float32);record=[]
rgb=a['albedo'].astype(np.float32)/255;normal=a['normal'].astype(np.float32)/127.5-1;orm=a['orm'].astype(np.float32)/255;height=a['height'].astype(np.float32)
def lin(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,0)**(1/2.4)-.055)
def u8(x):return np.rint(np.clip(x,0,1)*255).astype('uint8')
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=2,keepdims=True),1e-9)
for k in selected:
 y,x=np.where(lab==k);pad=40;y0=max(0,y.min()-pad);y1=min(h,y.max()+pad+1);x0=max(0,x.min()-pad);x1=min(w,x.max()+pad+1);hh,ww=y1-y0,x1-x0
 # Real dark component envelope plus bounded 10mm feather. Edges of frame never edited.
 assert y0>0 and x0>0 and y1<h and x1<w
 comp=lab[y0:y1,x0:x1]==k;component_fill=nd.binary_fill_holes(comp);dist=nd.distance_transform_edt(~component_fill);v=np.clip((31-dist)/22,0,1);weight=(v*v*(3-2*v)).astype(np.float32);core=weight>.999;active=weight>0;ring=(dist>=30)&(dist<=37)
 target=rgb[y0:y1,x0:x1];tn=normal[y0:y1,x0:x1];to=orm[y0:y1,x0:x1];th=height[y0:y1,x0:x1]
 mean_t=target[ring].mean(0);rough_t=to[:,:,1][ring].mean();std_t=target[ring].std(0);scores=[]
 # Deterministically select one actual clean neighboring source region of matching cement/clay tone and fine texture, independent by target. No remap or random source data.
 for ny in range(35,h-hh-35,37):
  for nx in range(35,w-ww-35,37):
   if abs(ny-y0)<hh*1.4 and abs(nx-x0)<ww*1.4:continue
   if occupied[ny:ny+hh,nx:nx+ww].any():continue
   if dark[ny:ny+hh,nx:nx+ww][active].sum()>4:continue
   s=rgb[ny:ny+hh,nx:nx+ww];o=orm[ny:ny+hh,nx:nx+ww];u=height[ny:ny+hh,nx:nx+ww]
   # Retain naturally smooth surface, locally match measured boundary color, roughness, profile slope.
   c=float(np.mean(abs(s[ring].mean(0)-mean_t))+.5*np.mean(abs(s[ring].std(0)-std_t))+.45*abs(o[:,:,1][ring].mean()-rough_t))
   c+=.06*float(np.std((th-u)[ring])/65535)
   scores.append((c,ny,nx))
 assert scores
 score,ny,nx=min(scores);occupied[ny:ny+hh,nx:nx+ww]=True
 donor=rgb[ny:ny+hh,nx:nx+ww];dn=normal[ny:ny+hh,nx:nx+ww];doo=orm[ny:ny+hh,nx:nx+ww];dh=height[ny:ny+hh,nx:nx+ww]
 # Measured geometric level difference from ring; transfer genuine registered depth at exact original resolution, not albedo-derived relief. Fit only plane offset (not shape) to measured old boundary.
 Y,X=np.meshgrid(np.linspace(-1,1,hh),np.linspace(-1,1,ww),indexing='ij');design=np.stack([np.ones_like(X),X,Y],-1);plane=np.linalg.lstsq(design[ring],(th-dh)[ring],rcond=None)[0];adjusted=dh+np.einsum('ijk,k->ij',design,plane)
 blend=weight[...,None];dcol=u8(srgb(lin(target)*(1-blend)+lin(donor)*blend));dno=u8(.5*norm(tn*(1-blend)+dn*blend)+.5);dorm=u8(to*(1-blend)+doo*blend);dheight=np.rint(np.clip(th*(1-weight)+adjusted*weight,0,65535)).astype(np.uint16)
 for name,arr in [('albedo',dcol),('normal',dno),('orm',dorm),('height',dheight)]:
  patch=out[name][y0:y1,x0:x1];patch[active]=arr[active]
 full[y0:y1,x0:x1]=np.maximum(full[y0:y1,x0:x1],weight)
 record.append({'source_component_label':int(k),'actual_dark_pixels':int(len(x)),'target_bbox_px':[int(x0),int(y0),int(x1),int(y1)],'source_bbox_px':[int(nx),int(ny),int(nx+ww),int(ny+hh)],'registered_source_score':float(score),'edited_pixels':int(active.sum()),'body_physical_height_ring_offset_plane_code':list(map(float,plane)),'source_core_dark_pixels_before':int(np.sum(dark[y0:y1,x0:x1][core])),'source_core_dark_pixels_after':int(np.sum(dark[ny:ny+hh,nx:nx+ww][core]))})
assert 0<np.mean(full>0)<.025
for k in files:
 f=P/('TEX_Bramwell_R21_'+{'albedo':'Albedo','normal':'NormalGL','orm':'ORM','height':'Height16'}[k]+'.png');assert np.array_equal(a[k][full==0],out[k][full==0]);Image.fromarray(out[k]).save(f,compress_level=5)
Image.fromarray(u8(full)).save(P/'TEX_Bramwell_R21_SourceRepairMask.png',compress_level=5)
s=(prior/'MAT_Bramwell_Floated.tres').read_text().replace('TEX_Bramwell_FloatedAlbedo.jpg','TEX_Bramwell_R21_Albedo.png').replace('TEX_Bramwell_FloatedNormalGL.jpg','TEX_Bramwell_R21_NormalGL.png').replace('TEX_Bramwell_FloatedORM.png','TEX_Bramwell_R21_ORM.png').replace('Bramwell floated repair mortar | Floated','Bramwell floated mortar | R2.1 localized true photo recurrence refinement')
(P/'MAT_Bramwell_Floated_R21.tres').write_text(s)
proof={'same_slot':'K-CONCRETE-005 R2.1 standalone only; original R2 bounded witness and physical geometry left unchanged.','source_license':'Rob Tuytel Grey Plaster 03 CC0 Poly Haven; genuine source files and original exact 16-bit gray-alpha decoding in previous R2 archive. Supplier binder not independently chemically verified.','source_hashes':{k:hashlib.sha256((prior/v).read_bytes()).hexdigest() for k,v in files.items()},'edited_share':float(np.mean(full>0)),'untouched_source_pixels':int(np.sum(full==0)),'all_four_source_channels_byte_exact_outside':True,'localized_actual_photo_repairs':record,'scope':'Localized donor source photos for prominent repeats, no arbitrary noise/AI texture; native material candidate only. Other high-frequency motifs may still tile, visual repeat proof needed.'}
(E/'actual-localized-registered-photo-revision.json').write_text(json.dumps(proof,indent=2)+'\n');print(proof['edited_share'],proof['untouched_source_pixels'],record)
