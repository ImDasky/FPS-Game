from pathlib import Path
import sys,hashlib,json,zipfile,numpy as np
from PIL import Image,ImageDraw,ImageFont
a,p=map(lambda x:Path(x).resolve(),sys.argv[1:3]);sha=lambda b:hashlib.sha256(b).hexdigest();f=a/'previews'
ar=np.array(Image.open(f/'01-actual-near-assembled.jpg').convert('RGB'),dtype=np.int16);br=np.array(Image.open(f/'02-matched-mixed-assembled.jpg').convert('RGB'),dtype=np.int16);d=np.abs(ar-br)
(f/'actual-source-image-delta.json').write_text(json.dumps({'scope':'Actual matched CPU source render pixel comparison (JPEG + shading/sampling and LOD effects), not intrinsic GPU quality grade. No concept, no performance claim.','absolute_rgb_DN_mean':float(d.mean()),'absolute_rgb_DN_p95':float(np.percentile(d,95)),'absolute_rgb_DN_p99':float(np.percentile(d,99)),'pixels_any_channel_gt20_fraction':float(np.any(d>20,axis=2).mean())},indent=2)+'\n')
im=Image.new('RGB',(930,1110),(23,27,28));dr=ImageDraw.Draw(im);font=lambda n,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',n)
dr.text((20,12),'CIVIC STREET',font=font(34,True),fill=(236,238,232));dr.text((310,27),'actual existing mixed-source assembly',font=font(20),fill=(204,211,202))
def put(n,x,y,w,h,label):
 im.paste(Image.open(f/n).convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y));dr.rectangle((x,y+h-25,x+w,y+h),fill=(25,30,30));dr.text((x+7,y+h-22),label,font=font(15),fill=(226,229,221))
put('01-actual-near-assembled.jpg',20,65,890,600,'Actual Near source assembly: curved foreground, gutter and grate receiver')
put('03-actual-visual-curb-mortar.jpg',20,680,435,294,'Actual unchanged stock curb mortar source')
put('04-matched-clay-curb-mortar.jpg',475,680,435,294,'Matched actual clay, no maps')
dr.text((20,985),'Native checks 900/900 ×2; direct source 6728/6732, one original mortar lip ×4 tiers.',font=font(17),fill=(225,229,221))
dr.text((20,1013),'Original visual lip = 0 mm; same native proxy = 67.99 mm at exact station.',font=font(17),fill=(225,229,221))
dr.text((20,1048),'Source inspection only. Held visual/collision discrepancy; no new baseline asset or AAA claim.',font=font(14),fill=(184,193,187))
pic=p/'CivicStreetMixed001-Actual-Source-Assembled-Review.jpg';im.save(pic,quality=86,subsampling=0,optimize=True)
files=[x for x in sorted(a.rglob('*'))if x.is_file()and x.name!='private-source-members.json' and x.suffix not in ['.pyc','.blend','.glb','.zip']]
assert all('textures'not in x.relative_to(a).parts for x in files)
register=a/'evidence/private-source-members.json';register.write_text(json.dumps({'scope':'New fixture, tests and actual evidence only. No previous donor/stock bodies duplicated.','members':[{'path':q.relative_to(a).as_posix(),'bytes':q.stat().st_size,'sha256':sha(q.read_bytes())}for q in files]},indent=2)+'\n');files.append(register)
zpath=p/'Map001-CivicStreetMixed001-Unique-Assembly-Source-and-Evidence.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_LZMA)as z:
 for x in files:z.write(x,str(x.relative_to(a)))
with zipfile.ZipFile(zpath)as z:assert z.testzip()is None and all(z.read(str(x.relative_to(a)))==x.read_bytes()for x in files)
print('unique assembly',zpath.stat().st_size,len(files),sha(zpath.read_bytes()),'preview',pic.stat().st_size,sha(pic.read_bytes()));assert zpath.stat().st_size<=500000 and pic.stat().st_size<=350000
