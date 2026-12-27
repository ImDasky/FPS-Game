"""Read same-source Cycles PNGs, publish lossless WebP equivalents and a compact review sheet.
Usage: python inspect_fixed_views.py RENDER_DIR PRODUCTION_DIR OUTPUT_PREVIEWS. Pixel metrics are
display-referred AgX image values, not physical photometry or native Godot measurements."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,sys,json,hashlib,shutil
src,prod,out=map(lambda s:Path(s).resolve(),sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
read=lambda p:np.asarray(Image.open(p).convert('RGB'));sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=json.loads((src/'source-render-verify.json').read_text());assert len(meta['images'])==7;a={};names=[]
for q in meta['images']:
 n=q['view'];p=src/(n+'.png');assert sh(p)==q['sha256'];a[n]=read(p);names.append(n);fp=out/(n+'.webp');Image.fromarray(a[n]).save(fp,lossless=True,method=6);assert np.array_equal(a[n],read(fp))
W,H=a[names[0]].shape[1],a[names[0]].shape[0];station=np.array([.76,1.48,.25]);ref=meta['images'][1];mask=read(prod/'TX_URB_VarrisStairIndex04_Control.png')
def norm(v):return v/np.sqrt(np.sum(v*v))
def screen(uv,cam):
 X=(uv[:,0]-.5)*.418;Y=(.5-uv[:,1])*.150+.078;Z=np.full_like(X,.007)
 v=np.column_stack((X,Y,Z))+station;eye=np.array(cam['eye']);F=norm(np.array(cam['target'])-eye);R=norm(np.cross(F,[0.,1.,0.]));U=np.cross(R,F);d=v-eye;z=d@F;f=cam['lens_mm']*W/36
 return np.column_stack((.5*W+f*(d@R)/z,.5*H-f*(d@U)/z))
def sample_sel(mask_indices):
 yy,xx=np.nonzero(mask_indices);uv=np.stack([(xx+.5)/mask.shape[1],(yy+.5)/mask.shape[0]],-1);s=np.rint(screen(uv,ref)).astype(int);s=s[(s[:,0]>0)&(s[:,0]<W-1)&(s[:,1]>0)&(s[:,1]<H-1)];return np.unique(s[:,1]*W+s[:,0])
cc=[0.2126,.7152,.0722];L=lambda a:np.asarray(a).astype(float)@cc
active=L(a['02-dim-active']);dorm=L(a['03-dim-dormant']);color_delta=active-dorm
near_mask=(mask[:,:,0]>247)&(mask[:,:,2]>247);printed_band=(mask[:,:,1]>215)&(mask[:,:,0]<10);body=(mask.max(axis=-1)<4)
mask_regions={'numeral interiors':near_mask,'non-emitting keylines':printed_band,'dark body':body}
cal={}
for key,region in mask_regions.items():
 ids=sample_sel(region);y,x=np.divmod(ids,W);cal[key]={'sample_pixels':len(y),'active_median_display_luma':float(np.median(active[y,x])),'dormant_median_display_luma':float(np.median(dorm[y,x])),'median_activation_luma_delta':float(np.median(color_delta[y,x]))}
ry,rx=np.divmod(sample_sel(np.ones_like(body)),W);region=np.zeros((H,W),bool);region[ry,rx]=True;look={}
for prefix,on,maskout in [('left','04-left-cover','05-left-no-cover'),('right','06-right-cover','07-right-no-cover')]:
 delta=L(a[on])-L(a[maskout]);valid=delta[region];threshold=max(10.,float(np.percentile(valid,85)));yy,xx=np.nonzero(region&(delta>=threshold))
 look[prefix]={'p85_threshold_display_luma':threshold,'selected_pixels':int(len(xx)),'x_centroid':float(np.mean(xx)) if len(xx)else None,'y_centroid':float(np.mean(yy))if len(yy)else None,'median_absolute_shell_delta':float(np.median(np.abs(valid))),'largest_delta':float(np.max(valid))}
W2,H2=1004,890;im=Image.new('RGB',(W2,H2),(27,32,37));draw=ImageDraw.Draw(im)
def txt(x,y,s,size=15,b=False):draw.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',size),fill='#ECEDF1')
def put(name,pt,wh):
 raw=Image.fromarray(a[name]);raw.thumbnail(wh,Image.Resampling.LANCZOS);im.paste(raw,pt)
txt(19,12,'VARRIS 04    /    A BACKPRINT BENEATH A CLEAR FACE',22,True)
txt(19,44,'Actual project wall and source geometry. These are Blender CPU views, not Godot game pixels.',15)
put('01-service-wall-eye',(20,83),(506,303));txt(20,389,'Installed study   /   1.62 m eye',16,True)
put('02-dim-active',(546,83),(222,136));put('03-dim-dormant',(774,83),(210,136))
txt(547,224,'Active',14,True);txt(775,224,'Dormant',14,True)
txt(546,267,'The numeral and locator emit.',16);txt(546,297,'The carrier and registration marks do not.',16)
txt(20,448,'ONE FIXED CAMERA, TWO POSITIONS OF A REAL RECTANGULAR LIGHT',16,True)
put('04-left-cover',(20,487),(470,282));put('06-right-cover',(510,487),(470,282))
txt(20,779,'Light left  /  original cover and backprint',15);txt(510,779,'Light right  /  same geometry and emission',15)
txt(20,836,'Cover-off and dormant controls are separate lossless views; native engine and target-hardware review remain open.',14)
im.save(out/'Varris-04-actual-source-study.webp',quality=93,method=6)
record={'asset':'O-EMISSIVE_PRESET-002 Varris recovery R4','source_render_receipt':meta,'native_mask_sha256':sh(prod/'TX_URB_VarrisStairIndex04_Control.png'),'lossless_published_views':{n:sh(out/(n+'.webp'))for n in names},'dim_matched_masks':cal,'cover_movement_versus_actual_cover_off':look,'scope':'Each published full view contains exactly the decoded RGB bytes of the original source PNG. Backplate and geometry physically present. Original R3 images not reused, no native game screenshot or hardware/AAA claim. Missing original R2/R3 bytes unchanged.'}
(out.parent/'evidence/registered-visual-gate.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({'mask':cal,'covered_shell':look},indent=2))
