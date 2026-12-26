"""Pinned original organic soil intake and single physically registered crop for a 570x970mm game planting recess. No material claimed separately."""
from pathlib import Path
import json,hashlib,concurrent.futures,subprocess,tempfile,numpy as np
from PIL import Image
r=Path(__file__).resolve().parents[1];d=r/'source/inputs';o=r/'source/maps';o.mkdir(exist_ok=True);meta=json.loads((d/'info.json').read_text());catalog=json.loads((d/'files.json').read_text())
assert meta['authors']=={'Rob Tuytel':'All'} and abs(meta['dimensions'][0]-1300)<.1
def pull(k):
 fmt='jpg' if k=='arm' else 'png';src=catalog[k]['2k'][fmt];assert src['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Textures/'+fmt+'/2k/brown_mud/')
 p=d/src['url'].split('/')[-1]
 if not p.exists():subprocess.run(['curl','--max-time','110','--connect-timeout','15','-fsSL',src['url'],'-o',str(p)],check=True)
 b=p.read_bytes();assert len(b)==src['size'] and hashlib.md5(b).hexdigest()==src['md5']
 return k,(p,{'url':src['url'],'filename':p.name,'provider_md5':src['md5'],'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
with concurrent.futures.ThreadPoolExecutor(2)as ex:files=dict(ex.map(pull,['Diffuse','nor_gl','arm','Displacement']))
m=meta['dimensions'][0]/1000;dw=round(.570*2048/m);dh=round(.970*2048/m);cx=round(.52*2048);cy=round(.5*2048);box=(cx-dw//2,cy-dh//2,cx-dw//2+dw,cy-dh//2+dh)
def cut(k):return Image.open(files[k][0]).crop(box)
def save(n,v):v.save(o/n,compress_level=7)
save('soil_color.png',cut('Diffuse').convert('RGB'));save('soil_normal_gl.png',cut('nor_gl').convert('RGB'));packed=np.array(cut('arm').convert('RGB'));original_unused_blue=[int(packed[:,:,2].min()),int(packed[:,:,2].max())];packed[:,:,2]=0;save('soil_orm.png',Image.fromarray(packed))
with tempfile.TemporaryDirectory()as td:
 tmp=Path(td)/'original.tif';subprocess.run(['gdal_translate','-q','-of','GTiff','-b','1','-srcwin',str(box[0]),str(box[1]),str(dw),str(dh),str(files['Displacement'][0]),str(tmp)],check=True);hi=np.asarray(Image.open(tmp))
 # Provider original specifies 8-bit grayscale height. Preserve actual bit depth without selling it as 16-bit.
 assert hi.dtype==np.dtype('uint8')
 save('soil_height8.png',Image.fromarray(hi))
 assert np.array_equal(np.array(Image.open(o/'soil_height8.png')),hi)
doc={'asset':'D-SIDEWALK-005','source':'Brown Mud, Rob Tuytel, https://polyhaven.com/a/brown_mud / CC0 https://polyhaven.com/license','scope':'Original unmodified registered single non-repeating bounded photographic region from published PBR material; no survey claim. Not K-DIRT-MUD new slot.','source_m':m,'source_rect_top_left_px':box,'original_study_width_height_m':[.570,.970],'actual_px':[dw,dh],'roughness_AO':'R and G from the author’s official same-2k registered JPG ARM (PNG endpoints unavailable); used losses have no declared reconstruction. B set zero because organic soil is dielectric, not a metal asset.', 'provider_unused_blue_range':original_unused_blue,'height_source_precision_bits':8,'source_height_range':[int(hi.min()),int(hi.max())],'raw':{k:v[1]for k,v in files.items()},'derived':{p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(o.glob('*.png'))}}
(r/'evidence/soil-source.json').write_text(json.dumps(doc,indent=2)+'\n'); print(doc['actual_px'],doc['source_height_range'],sum(a[1]['bytes']for a in files.values()))
