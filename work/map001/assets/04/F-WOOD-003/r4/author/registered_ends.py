"""Avenwood R4; two transverse UV islands only. No reconstructed mesh or palm-sized ring noise.
Usage: python registered_ends.py --previous-maps .../r1/production/maps --photograph .../Tree.ring.arp.jpg .
The JPEG is a public-domain directional wood cross-section photograph, not a multi-channel scan.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
P=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--previous-maps',type=Path,required=True);ap.add_argument('--photograph',type=Path,required=True);args=ap.parse_args()
out=P/'production/maps';out.mkdir(parents=True,exist_ok=True);proof=P/'proof';proof.mkdir(exist_ok=True)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
pins={'Color':'9fed31767576365dbd8605e2292801d5b5dedb79073c63971dff66d13064d19d','Roughness':'6080cdd3e136d19a0c81a2177c38521d03212fcc276d0483db4e8a2b5c1d3e62','NormalGL':'417525b700a571eee3951e08adbe4efc8327325b2be4626d704c967bac6381fb'}
assert digest(args.photograph)=='9de99faaa19c54b3b24923c6d190be98c0b83d7a84bcb71867e70d8425144b87'
photo=np.array(Image.open(args.photograph).convert('L'),dtype=float)
base={}
for key,pin in pins.items():
 p=args.previous_maps/('Avenwood_'+key+'.png');assert digest(p)==pin;base[key]=np.array(Image.open(p).convert('RGB'))
result={key:img.copy() for key,img in base.items()}
slots=[('sawn',16,403,(1050,685),286,15,5),('torn',168,403,(705,689),335,20,-14)]
H,W=27,132
mask=np.zeros((512,512),bool); report={}
for label,x,y,(cx,cy),dw,dh,slope in slots:
 # Map across the wood, not across the photographic trunk. A slightly oblique sampling line
 # follows continuous bands; at neither end is one small texture repeated left-to-right.
 v,u=np.mgrid[0:H,0:W];U=(u+.5)/W-.5;V=(v+.5)/H-.5
 # Photographic anti-aliasing before anisotropic resampling, not decorative synthetic noise.
 tex=map_coordinates(gaussian_filter(photo,(.45,.68)),[cy+slope*U+dh*V,cx+dw*U],order=1,mode='nearest')
 mid=np.quantile(tex,.55);scale=np.quantile(tex,.87)-np.quantile(tex,.17)
 # Local illumination separation; retain natural, nonuniform ring intervals and cross checks.
 r=(tex-.58*gaussian_filter(tex,(8.,11.))-.42*mid)/max(scale,18.)
 r=np.clip(r,-1.35,1.15)
 # Real longitudinal R1 color palette, mixed to represent a fresh(ish) timber break;
 # grade a true transverse field rather than presenting the weathered gray reference as this board's albedo.
 neutral=np.array([156.,111.,72.]) if label=='torn' else np.array([145.,102.,63.])
 contrast=np.array([23.,21.,17.]) if label=='torn' else np.array([19.,18.,14.])
 color=np.clip(np.rint(neutral[None,None,:]+r[...,None]*contrast),0,255).astype('uint8')
 # Modelled matte response. These fields are documentation-bound approximations, not measured BRDF/normals.
 rough=np.clip(np.rint(211.-8.*r-(3. if label=='sawn' else 0)),188,226).astype('uint8')
 # Authored micro-relief for the end only: +/-0.06 mm, limited slope. No new geometric or photogrammetric claim.
 height=.00005*np.tanh(r)
 dy,dx=np.gradient(height, .0048/H, .094/W)
 nx=np.clip(-dx,-.18,.18);ny=np.clip(dy,-.18,.18)
 norm=np.dstack([nx,ny,np.ones_like(nx)]);norm/=np.linalg.norm(norm,axis=2,keepdims=True)
 normal=np.clip(np.rint((norm*.5+.5)*255),0,255).astype('uint8')
 for key,data in [('Color',color),('Roughness',np.dstack([rough]*3)),('NormalGL',normal)]:
  result[key][y-4:y+H+4,x-4:x+W+4]=np.pad(data,((4,4),(4,4),(0,0)),mode='edge')
 mask[y-4:y+H+4,x-4:x+W+4]=True
 report[label]={'atlas_pixel_rect':[x,y,W,H],'pad_pixels':4,'photo_center_xy':[cx,cy],'sample_width_px':dw,'sample_height_px':dh,'left_to_right_photo_y_delta_px':slope,'photo_luma_percentiles':np.quantile(tex,[.05,.5,.95]).round(3).tolist(),'authored_color_5_50_95':np.quantile(color,[.05,.5,.95],axis=(0,1)).round(3).tolist(),'authored_roughness_5_50_95':np.quantile(rough,[.05,.5,.95]).tolist(),'max_authored_height_um':float(1e6*np.abs(height).max())}
checks={}
for k,img in result.items():
 assert np.array_equal(img[~mask],base[k][~mask]); p=out/('Avenwood_'+k+'.png');Image.fromarray(img).save(p,optimize=True)
 changed=(img!=base[k]).any(2);assert changed.any() and not changed[~mask].any()
 checks[k]={'new_sha256':digest(p),'base_sha256':pins[k],'changed_texels':int(changed.sum()),'protected_texels_exact':int((~mask).sum()),'padded_transverse_texels_total':int(mask.sum())}
(proof/'transverse-register.json').write_text(json.dumps({'asset_id':'F-WOOD-003','revision':'R4','source_registration':'Source pigment pattern from photographic reference; color grade and normal/roughness are authored, not measured. Source grain is not a certified species or exact physical-scale match.','preserved':'R3 geometry, primary longitudinal face, reverse, long-edge UVs and all remaining atlas texels.','islands':report,'checks':checks},indent=2)+'\n')
print(json.dumps(checks))
