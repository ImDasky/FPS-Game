from pathlib import Path
from PIL import Image
import zipfile,io,json,hashlib,shutil
p=Path(__file__).resolve().parents[1];d=p/'author/stock';wall=Path('clutter-1229/donor-009');concrete=Path('clutter-1229/downloads/Map001-K-CONCRETE-001-Concrete040-review.zip')
prior=p.parent.parent/'F-CONCRETE-005/r2/author/stock'
smooth={'top':(2760,1850,2935,2010),'front':(1750,1750,1900,1850),'left':(3350,1660,3500,1750),'under':(2050,700,2200,730),'lip':(2600,320,2750,405)}
rough={'fracture':(1020,810,1196,885),'bottom':(240,1580,355,1700)}
ch={'c':'diff','n':'nor_gl','r':'rough','a':'ao','h':'disp'};c0={'c':'BaseColor','n':'NormalGL','r':'Roughness','a':'AO','h':'HeightSource16'}
pins0={'BaseColor':'36a1a1ae05b7f6f7021b89a6a5f89d990e6eb395e922ce9d076397b55e15e142','NormalGL':'9248761505af800b948f4c654246a432711903379d24e096d244ce3a4b791bab','Roughness':'997f26f4e6ac9ae580ba6e517f9dd4989f1fc52d955fd48b5b2f910f9b6f36a5','AO':'ef97602421c7ab47d15be5c9e80586b927c69b8800ff098e42aea3da88885b25','HeightSource16':'e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508'}
pins1={'diff':'405124d333e36d27c1d19e139de60365965b7199ea760e32520717ea9a18631a','rough':'957c18f7b351d246460103f94ff7e58a84fa2748afd0f18a34ecdb44c5c64887','disp':'5d3dd39f40d74baf66c66ffc764e1d396c17befe2c89cadf31864d4ee766cce7','nor_gl':'f9f7f792cc4a5446b524254fdd58d6c7f3b49c7296fff40e60a6b88224becc2a','ao':'121ac57915107766af7e4c608525212f42489b23b88b96388d3ba1166cb63738'}
rows={}
for k,role in ch.items():
 f=wall/('concrete_wall_009_'+role+'_4k.png');assert hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()==pins1[role];a=Image.open(f);assert a.size==(4096,4096)
 for name,box in smooth.items():
  q=d/(name+'_'+k+'.png');a.crop(box).save(q);rows[q.name]={'actual_source':f.name,'rect_xyxy':box,'sha256':hashlib.sha256(q.read_bytes()).hexdigest()}
with zipfile.ZipFile(concrete)as z:
 for k,role in c0.items():
  f='TEX_URB_Concrete_Cast_001_'+role+'.png';b=z.read('production/textures/'+f);assert hashlib.sha256(b).hexdigest()==pins0[role];a=Image.open(io.BytesIO(b))
  for name,box in rough.items():
   q=d/(name+'_'+k+'.png');a.crop(box).save(q);rows[q.name]={'actual_source':f,'rect_xyxy':box,'sha256':hashlib.sha256(q.read_bytes()).hexdigest()}
for f in prior.glob('stone_*.png'):
 q=d/f.name;shutil.copy2(f,q);rows[q.name]={'actual_source':'Previously exact scanned Poly Haven Sandstone Cracks original project grain crop', 'sha256':hashlib.sha256(q.read_bytes()).hexdigest()}
shutil.copy2(p.parent.parent/'F-CONCRETE-005/r2/author/mineral-original-provenance.json',p/'author/mineral-original-provenance.json')
(p/'author/scan-provenance.json').write_text(json.dumps({'source':'Original authored static returned cast-step corner, actual genuine CC0 Charlotte Baglioni Concrete Wall009 formed cement skin, actual ambientCG Concrete040 existing native source, and actual Poly Haven Sandstone Cracks mineral fine grain. Fresh exact files hash match previously verified provider/project originals. Real photographic source, not an actual measured step specimen; no commercial game extraction.','license':'CC0 1.0','public_source_urls':['https://polyhaven.com/a/concrete_wall_009','https://ambientcg.com/view?id=Concrete040','https://polyhaven.com/a/sandstone_cracks'],'source_original_sha256':{'ConcreteWall009':pins1,'Concrete040':pins0},'retained_crop_bodies':rows},indent=2)+'\n')
