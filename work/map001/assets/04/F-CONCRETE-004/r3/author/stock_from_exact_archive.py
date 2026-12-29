from pathlib import Path
from PIL import Image
import io,zipfile,json,hashlib,shutil,os
base=Path('clutter-1229/published/work/map001/assets/04');p=base/'F-CONCRETE-004/r1';d=p/'author/stock';prev=base/'F-BRICK-004/r2/author'
zipf=Path('clutter-1229/downloads/Map001-K-CONCRETE-001-Concrete040-review.zip')
crop={'top':[442,116,716,188],'bottom':[1140,510,1414,582],'front':[119,718,393,787],'back':[1010,1410,1284,1480],'left':[1703,410,1776,480],'right':[1400,920,1473,990]}
tags=dict(c='BaseColor',r='Roughness',n='NormalGL',a='AO',h='HeightSource16')
known={'BaseColor':'36a1a1ae05b7f6f7021b89a6a5f89d990e6eb395e922ce9d076397b55e15e142','NormalGL':'9248761505af800b948f4c654246a432711903379d24e096d244ce3a4b791bab','Roughness':'997f26f4e6ac9ae580ba6e517f9dd4989f1fc52d955fd48b5b2f910f9b6f36a5','AO':'ef97602421c7ab47d15be5c9e80586b927c69b8800ff098e42aea3da88885b25','HeightSource16':'e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508'}
records={}
with zipfile.ZipFile(zipf) as z:
 m=z.read('screen/Concrete040_2K-PNG.zip')
 print('original archive SHA',hashlib.sha256(m).hexdigest())
 for t,name in tags.items():
  b=z.read(f'production/textures/TEX_URB_Concrete_Cast_001_{name}.png');assert hashlib.sha256(b).hexdigest()==known[name]
  a=Image.open(io.BytesIO(b));assert a.size==(2048,2048)
  for chart,box in crop.items():q=d/(chart+'_'+t+'.png');a.crop(box).save(q);records[q.name]={'source_channel':name,'original_sha256':known[name],'register_xyxy':box,'crop_sha256':hashlib.sha256(q.read_bytes()).hexdigest()}
for q in (prev/'stock').glob('*.png'):
 f=d/('stone_'+q.name);shutil.copy2(q,f);records[f.name]={'source':'Poly Haven Sandstone Cracks original registered crop transferred exactly from Wyndley R2','crop_sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
shutil.copy2(prev/'secondary-scan-provenance.json',p/'author/stone-original-provenance.json')
(p/'author/scan-provenance.json').write_text(json.dumps({'source':'ambientCG Concrete040 CC0 source from repository original K-CONCRETE-001 production material, nominal 1.4m sampling per 2K. Authored precast corner offcut is not an actual specimen scan. Secondary genuine mineral fracture donor by Rob Tuytel CC0. No generated noise as a stand-in for photographs.','license':'https://creativecommons.org/publicdomain/zero/1.0/','concrete':'https://ambientcg.com/view?id=Concrete040','stone':'https://polyhaven.com/a/sandstone_cracks','original_inner_archive_sha256':hashlib.sha256(m).hexdigest(),'source_members':records},indent=2)+'\n')
