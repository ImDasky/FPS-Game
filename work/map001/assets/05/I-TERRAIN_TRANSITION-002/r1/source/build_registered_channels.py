"""Prepare a bounded 1x2m, native-scale, registered edge from a genuine CC0 3x3m mineral sample.
No cloning, synthetic grain, mosaic, rotation, wrapping or artistic amplification in textures.
"""
from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile,numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];raw=ROOT/'inputs';out=Path(os.getenv("MAP001_TERRAIN_TEXTURE_DIR",str(ROOT/'source/textures')));out.mkdir(parents=True,exist_ok=True)
pin=json.loads((ROOT/'evidence/source-intake.json').read_text())
for q in pin['files']:
 p=raw/q['file']; assert len(p.read_bytes())==q['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256']
roi=(round(.16*2048),round(.15*2048),round((.16+1/3)*2048),round((.15+2/3)*2048));w=roi[2]-roi[0];h=roi[3]-roi[1]
def crop(role):return Image.open(raw/f'gravel_ground_01_{role}_2k.png').crop(roi)
def img(im,name):im.save(out/name,compress_level=7)
img(crop('diff').convert('RGB'),'gravel_edge_color.png');img(crop('nor_gl').convert('RGB'),'gravel_edge_normal_gl.png')
a=np.array(crop('ao').convert('L'));rough=np.array(crop('rough').convert('L'));img(Image.fromarray(np.dstack((a,rough,np.zeros_like(a)))),'gravel_edge_orm.png')
with tempfile.TemporaryDirectory() as tmp:
 tmp=Path(tmp)/'linear.tif'
 subprocess.run(['gdal_translate','-q','-of','GTiff','-b','1','-srcwin',str(roi[0]),str(roi[1]),str(w),str(h),str(raw/'gravel_ground_01_disp_2k.png'),str(tmp)],check=True)
 height=np.array(Image.open(tmp));assert height.dtype in (np.dtype('uint16'),np.dtype('int32')) and height.max()>255
 # Keep the physical original as 16-bit grayscale source; pack HI/LO losslessly in 8-bit RGB for the native loader.
 img(Image.fromarray(height.astype('uint16')),'gravel_edge_height16_source.png')
 packed=np.dstack((height>>8,height&255,np.zeros_like(height))).astype('uint8');img(Image.fromarray(packed),'gravel_edge_height16_rg.png')
 r=np.array(Image.open(out/'gravel_edge_height16_rg.png')).astype('uint16'); assert np.array_equal(r[:,:,0]*256+r[:,:,1],height)
doc={'asset':'I-TERRAIN_TRANSITION-002','source_sha':{q['role']:q['sha256'] for q in pin['files']},'crop_ltrb':roi,'size_px':[w,h],'source_m':[1,2],'height_16bit_range':[int(height.min()),int(height.max())],'height_rg_bytes_verified':int(height.size)*2,'outputs':{},'provenance':'Rob Tuytel / Poly Haven, Gravel Ground 01, CC0; clip at original scale, no reconstruction. Other registered source Asphalt033 ambientCG CC0 from exact existing D-ROAD-001.'}
for p in sorted(out.glob('*.png')):doc['outputs'][p.name]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(ROOT/'evidence/registered-crop.json').write_text(json.dumps(doc,indent=2)+'\n');print(w,h,doc['height_16bit_range'])
