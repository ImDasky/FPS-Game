"""Registered actual CC0 limestone donor face crops; four original assembled 1m strips at source metric scale."""
from PIL import Image
from pathlib import Path
import numpy as np,hashlib,json
from scipy.ndimage import gaussian_filter
root=Path(__file__).resolve().parents[1];donor=root/'limestone-donor';out=root/'production/textures';out.mkdir(exist_ok=True)
files={'Base':'diff','NormalGL':'nor_gl','Roughness':'rough','AO':'ao'}
rects={'A':(896,1064,1176,1272,False),'B':(636,454,852,656,True),'C':(614,1780,835,2016,True),'D':(942,1784,1190,1992,False),'E':(206,173,426,378,False)}
orders=[list('BACDE'),list('DCBEA'),list('EADBC'),list('CBEAD')]
offsets=[0,17,35,48];overlap=20;band=205;gutter=25
def lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a):return np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)
def norm(x):
 d=np.linalg.norm(x,axis=2,keepdims=True);return x/np.maximum(d,1e-8)
receipt={'provider':'Poly Haven Medieval Blocks 05, Rob Tuytel, CC0 actual chiseled limestone photo-based donor; 2m full 2048² coverage (~0.9766mm px), geometry curb is original, not scanned curb','source_rectangles_xyxy_top_left':{k:list(v) for k,v in rects.items()},'orders':orders,'longitudinal_offsets_px':offsets,'overlap_px':overlap,'each_band_m':[1,.2],'atlas_resolution':[1024,1024],'band_height_px':band,'slot_height_px':256,'gutter_px':gutter,'maps':{},'method':'Actual face-only aligned rectangular source patches, exact source texel scale. Different order/crop offsets per 1m strip; narrow linear-color/cross-channel blends; rotated GL tangent XY and renormalized normals; cross-face mirrored/edge-padded gutters. No donor mortar or photo source claim of complete curb.'}
for role,suffix in files.items():
 src=donor/f'medieval_blocks_05_{suffix}_2k.png';im=Image.open(src)
 ar=np.asarray(im).astype(np.float32)
 if role in ('Base','NormalGL'):
  if ar.ndim==2:ar=np.repeat(ar[:,:,None],3,axis=2)
  ar=ar[:,:,:3]/(65535 if np.asarray(im).dtype==np.uint16 else 255)
  if role=='Base':ar=lin(ar)
  else:ar=norm(ar*2-1)
 else:
  if ar.ndim==3:ar=ar[:,:,0]
  ar=ar[:,:,None]/(65535 if np.asarray(im).dtype==np.uint16 else 255)
 atlas=[]
 for slot,order in enumerate(orders):
  patches=[]
  for key in order:
   x0,y0,x1,y1,rot=rects[key];a=ar[y0:y1,x0:x1].copy()
   if rot:
    a=np.rot90(a,1).copy()
    if role=='NormalGL':
     old=a.copy();a[:,:,0]=-old[:,:,1];a[:,:,1]=old[:,:,0]
   # offset the cross-face crop slightly per slot without changing physical sample scale.
   extra=a.shape[0]-band;shift=0 if extra<=0 else (slot*3+ord(key))%(extra+1)
   patches.append(a[shift:shift+band])
  stripe=patches[0]
  for a in patches[1:]:
   t=(.5-.5*np.cos(np.linspace(0,np.pi,overlap)))[None,:,None].astype(np.float32)
   seam=(1-t)*stripe[:,-overlap:]+t*a[:,:overlap]
   if role=='NormalGL':seam=norm(seam)
   stripe=np.concatenate([stripe[:,:-overlap],seam,a[:,overlap:]],axis=1)
  start=offsets[slot];assert stripe.shape[1]>=start+1024
  stripe=stripe[:,start:start+1024]
  stripe=np.pad(stripe,((gutter,256-band-gutter),(0,0),(0,0)),mode='edge')
  atlas.append(stripe)
 ar2=np.concatenate(atlas,axis=0)
 if role=='Base':
  # Actual donor comes from weathered wall stone: reduce only the broad 30mm-scale
  # stain contrast for dressed contemporary curb, keeping original registered grain/pits.
  # Work band-by-band to prevent cross-slot contamination; one common source-derived median.
  common=np.median(np.concatenate([a[25:230].reshape(-1,3) for a in atlas],axis=0),axis=0)
  corrected=[]
  for band_image in atlas:
   low=gaussian_filter(band_image,(30,30,0),mode='nearest')
   corrected.append(np.clip(band_image+0.62*(common[None,None,:]-low),0,1))
  ar2=srgb(np.concatenate(corrected,axis=0))
  receipt['base_color_derivation']='Original donor source, dampen broad ~30mm stain contrast 62% toward shared actual median in linear color only. Fine source variation and normal/roughness/AO unchanged; not a calibrated scan of curb.'
 elif role=='NormalGL':ar2=norm(ar2)*.5+.5
 q=np.clip(np.rint(ar2*255),0,255).astype(np.uint8)
 if q.shape[-1]==1:q=q[:,:,0]
 dest=out/f'TEX_URB_Curb_Limestone_001_{role}.png';Image.fromarray(q).save(dest)
 receipt['maps'][role]={'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'atlas_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_mode':im.mode}
(root/'evidence/limestone-atlas.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
