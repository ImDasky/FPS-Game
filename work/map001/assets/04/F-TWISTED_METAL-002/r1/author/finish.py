"""Build a real-scale two-sided enamel-sign stock atlas. All broad real wear/roughness/normal derives from registered CC0 paint source; no random dirt."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
import hashlib,json
P=Path(__file__).resolve().parents[1];inD=P/'author/captured';out=P/'production/maps';out.mkdir(parents=True,exist_ok=True)
W,H=576,512; sw,sh=544,216;fac=4096/2.5;scale=4;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
# Render original unbranded oversize painted numeral in metric letter space rather than putting a photographed sign on a generic card.
def arc(p0,p1,p2,p3,steps=24):
 t=np.linspace(0,1,steps)[:,None];return((1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3)).tolist()
def render_letter():
 m=Image.new('L',(sw*scale,sh*scale),0);dr=ImageDraw.Draw(m)
 xy=lambda q:(round((q[0]/1000+.165)*fac*scale),round(q[1]/1000*fac*scale))
 # A custom clipped rounded left numeral and center '2', before this sheet fragment came loose.
 out=arc((-123,28),(-151,28),(-163,34),(-164,61))+arc((-164,61),(-165,87),(-161,102),(-142,103))+arc((-142,103),(-117,106),(-109,94),(-106,70))+arc((-106,70),(-103,47),(-104,30),(-123,28))
 inn=arc((-130,41),(-145,40),(-148,45),(-150,65))+arc((-150,65),(-152,83),(-148,90),(-139,90))+arc((-139,90),(-124,91),(-121,80),(-120,64))+arc((-120,64),(-118,47),(-119,42),(-130,41))
 dr.polygon([xy(z)for z in out],fill=255);dr.polygon([xy(z)for z in inn],fill=0)
 path=arc((-56,42),(-43,25),(-20,18),(0,28))+arc((0,28),(17,36),(16,52),(5,66))+arc((5,66),(-3,75),(-20,84),(-27,91))+[(-26,92),(12,89),(14,103),(-48,107),(-51,96)]+arc((-51,96),(-47,82),(-30,71),(-18,63))+arc((-18,63),(-8,56),(-1,49),(-2,43))+arc((-2,43),(-3,36),(-15,34),(-26,38))+arc((-26,38),(-35,41),(-41,48),(-44,53))+[(-56,42)]
 dr.polygon([xy(z)for z in path],fill=255)
 # One small stencilling bridge cut: an intentional production mark, never an arbitrary scratch pattern.
 dr.polygon([xy(q)for q in [(-31,76),(-28,74),(-24,78),(-28,82)]],fill=0)
 return np.asarray(m.resize((sw,sh),Image.Resampling.LANCZOS),dtype=float)/255.
mask=render_letter(); yy,xx=np.mgrid[:sh,:sw];physx=xx/fac-.165;ss=yy/fac
atlases={k:np.zeros((H,W,3),dtype=np.uint8)for k in ('BaseColor','NormalGL','ORM')}
intro=json.loads((inD/'SOURCE.json').read_text())
for term in ('front','reverse'):
 arr={}
 for channel in ('diff','nor_gl','arm'):
  f=inD/f'{term}_{channel}.png';assert sha(f)==intro['crops'][f.name]['crop_sha256'];arr[channel]=np.asarray(Image.open(f).convert('RGB'),dtype=float)/255
 color,normal,orm=arr['diff'],arr['nor_gl'],arr['arm'];lum=color@np.array([.2126,.7152,.0722]);k=mask.copy()if term=='front' else np.zeros_like(mask)
 excess=(lum-gaussian_filter(lum,4));abrasion=np.clip((excess-.009)/.12,0,.78);crest=abs(physx-(.026+.25*(np.minimum(ss,.112)-.056)));registered_crease=np.exp(-(crest/.0022)**2)*np.clip((.067-ss)/.025,0,1)*np.clip((ss-.009)/.018,0,1)
 k*=1-np.clip(abrasion+.58*registered_crease,0,.95)
 # Printed mineral ink is warm ivory with captured variations transmitted, not a floating decal.
 ink=np.array([.733,.690,.526])[None,None,:]+(lum-gaussian_filter(lum,5))[:,:,None]*.38+(gaussian_filter(lum,9)-np.median(lum))[:,:,None]*.27
 c=np.clip(color*(1-k[:,:,None])+ink*k[:,:,None],0,1)
 # Only localized bending along the preexisting hinge lightens original blue finish on the reverse.
 if term=='reverse':
  strain=registered_crease*(.32+.50*np.clip((lum-gaussian_filter(lum,3))/.06,0,1));c=c*(1-strain[:,:,None])+np.array([.34,.355,.34])*strain[:,:,None]
 o=orm.copy();o[:,:,1]=np.clip(o[:,:,1]*(1-k)+(.58+.14*(lum-gaussian_filter(lum,4)))*k,0,1);o[:,:,2]=np.clip(o[:,:,2]*(1-k),0,1)
 # Atlas margins duplicate edge texels; there is strong spacing between the two face islands.
 oy=8+(238 if term=='reverse' else 0);lo=0 if term=='front' else 236;hi=236 if term=='front' else 467
 for name,data in [('BaseColor',c),('NormalGL',normal),('ORM',o)]:
  ix=np.clip(np.arange(W)-12,0,sw-1);iy=np.clip(np.arange(lo,hi)-oy,0,sh-1)
  atlases[name][lo:hi]=(np.clip(data[iy[:,None],ix],0,1)*255+.5).astype(np.uint8)
# Unpainted kerf on cut boundary only: neutral, relatively rough exposed metal, not shiny everywhere.
for name,rgb in [('BaseColor',(128,133,131)),('NormalGL',(128,128,255)),('ORM',(251,128,225))]:
 a=atlases[name];a[467:]=rgb;Image.fromarray(a,'RGB').save(out/f'TEX_Halden_{name}.png',optimize=False,compress_level=7)
(P/'proof/atlas-roles.json').write_text(json.dumps({'unfolded_scale_mm_per_pixel':2500/4096,'runtime_dimensions':[W,H],'source_ink_pixel_area_full_or_partial':int((mask>.03).sum()),'source_ink_opaque_pixel_area':int((mask>.98).sum()),'physical_description':'Original market number strip. Original deformed sign, no product logo. Front and reverse stored separately in one registered atlas. Actual exact crop pixels proven before printing. PBR roughness and normal derive from different true source channels.','roles':['front painted-and-printed steel','reverse painted stock, localized buckle distress','true naked cut boundary'], 'mesh_UVs':'v=1-y/512 so both Blender and Godot OBJ conventions sample original image top row correctly without flipping rendered graphics.'},indent=2)+'\n')
