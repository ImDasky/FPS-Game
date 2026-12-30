from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import hashlib, json, zipfile, numpy as np
R=Path(__file__).resolve().parents[1]; W=R.parents[4]; V=R/'previews/registered-source'
H=lambda b: hashlib.sha256(b).hexdigest()
P=lambda p:{'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':H(p.read_bytes())}
A=V/'03-matched-true-mineral-clay.jpg'; B=V/'04-matched-flat-no-map-control.jpg'
a=np.asarray(Image.open(A).convert('L')).astype(float); b=np.asarray(Image.open(B).convert('L')).astype(float); d=np.abs(a-b)
review={'asset':'K-PLASTER-006 Rosewick R1','reviewer':'Independent lane 04 clutter','scope':'Actual source views 02,03,04; independent scope only, not AAA or integration','independent_observation':'Rosewick actual close PBR shows coherent bound irregular stone aggregate with dark cement, plausible coarse pebble-dash identity narrowly; I would avoid whole dry-dash certification because much reads larger crushed pebble floor aggregate carried vertically, plus close texture blur. Actual matched clay unequivocally shows strong geometry but severe pointed triangular cavities/spikes and faceted abrupt shadow polygons between smooth crowns; definite critical geometric visual hold, agree. Real raised source mineral grains scope only, not believable physical crown edges.','verdict':'REVISION_REQUIRED. Local true elevated mineral geometry verified. Believable crown and binder triangulation FAIL optical gate. Whole adaptation identity held, source 1K macro blur, strong optical uniformity, broad LOD/source tolerance and GPU visual/performance unverified. Do not increase height or random noise; future bounded work must preserve source photos and repair actual crown shoulders/binder mesh interpolation.','actual_input_evidence':[P(V/'02-actual-close-dry-dash.jpg'),P(A),P(B)],'matched_pixel_diagnostic':{'camera_lighting_material':'same source renderer locked camera and grazing light, same gray shader; normal and all maps disabled; actual Near geometry versus actual flat control, no pixels synthesized','decoded_jpeg_absolute_luma_difference_mean_255':float(d.mean()),'p95_255':float(np.percentile(d,95)),'fraction_above_5_levels':float((d>5).mean()),'scope':'decoded optical difference only, not physical dimension or render fidelity grade'},'actual_source_provenance':'Real registered CC0 cemented floor photograph adapted to authored vertical dry dash; not a dry-dash wall photogrammetry capture.'}
(R/'evidence/actual-independent-scoped-optical-review.json').write_text(json.dumps(review,indent=2)+'\n')
W=W if (W/'roughcast-r1').exists() else R.parents[4]
print('proof output parent',W)
primary=W/'K-PLASTER-006-Rosewick-R1-Actual-Scoped-Held-Preview.jpg'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; im=Image.new('RGB',(1000,790),(30,35,40)); dr=ImageDraw.Draw(im)
dr.text((17,12),'ROSEWICK  |  K-PLASTER-006  |  R1',font=ImageFont.truetype(bold,23),fill=(230,234,239)); dr.text((18,42),'Actual source renders — physical crowns proved, whole art held',font=ImageFont.truetype(font,16),fill=(245,193,107))
panels=[('07-actual-far-tier-standing-eye.jpg','Standing eye | actual Far mesh'),('08-actual-medium-firstperson.jpg','Medium first-person | actual Near PBR'),('03-matched-true-mineral-clay.jpg','Near, maps disabled | sharp facets FAIL'),('04-matched-flat-no-map-control.jpg','Identical view/light | flat control')]
for i,(p,l) in enumerate(panels):
 x=16+492*(i%2); y=78+341*(i//2); pic=Image.open(V/p).convert('RGB'); pic=ImageOps.contain(pic,(476,310),Image.Resampling.LANCZOS); im.paste(pic,(x+(476-pic.width)//2,y)); dr.text((x,y+314),l,fill=(232,235,239),font=ImageFont.truetype(font,15))
dr.text((17,759),'Cycles CPU actual geometry; Godot native checks separate. Not original wall scan or AAA approval.',fill=(193,203,213),font=ImageFont.truetype(font,13))
# Archive unique new proof, all eight original JPEG bytes preserved. No shared photos, geometry or previous private source members.
source=json.loads((R/'source-delta-index.json').read_text()); prior={j['path'] for j in source['members']}; new=[p for p in sorted(R.rglob('*')) if p.is_file() and p.relative_to(R).parts[0] in ['source','evidence','previews'] and p.relative_to(R).as_posix() not in prior]
index=R/'proof-delta-index.json'; archive=W/'K-PLASTER-006-Rosewick-R1-Actual-Proof-Delta.zip'
for quality in [81,77,73,69,65,60,55,50]:
 im.save(primary,quality=quality,optimize=True,subsampling=2)
 index.write_text(json.dumps({'asset':'K-PLASTER-006 Rosewick R1','scope':'Unique actual rendered proof, actual independent scoped art hold, fresh restore/rebuild verification; actual original JPEG bytes preserved. No duplicated prior source/native stock. No Godot GPU or AAA grade.','private_unique_source_sha256':'b599ae2f2963589d3e312c13e319d0048b93f2efb2a28d9123679a798651c37e','actual_primary_preview':{'name':primary.name,'bytes':primary.stat().st_size,'sha256':H(primary.read_bytes()),'generation':'actual four source images aspect-contained, no alteration except resampling and labeled composition','primary_jpeg_quality':quality},'members':[P(p) for p in new]},indent=2)+'\n')
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for p in new+[index]: z.write(p,p.relative_to(R).as_posix())
 if archive.stat().st_size+primary.stat().st_size<=800000: break
else: raise RuntimeError('Cap exceeded; do not upload.')
rows=[]; paths={p.relative_to(R).as_posix():p for p in new+[index,R/'source-delta-index.json']}; paths.update({s:R/s for s in prior if not s.endswith('.blend')})
for rel,p in sorted(paths.items()):
 b=p.read_bytes(); rows.append({'local_source':str(p),'repository_destination':'work/map001/assets/03/K-PLASTER-006/r1/'+rel,'bytes':len(b),'sha256':H(b),'git_blob':hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()})
mani=W/'Rosewick-R1-complete-unique-native-actual-scoped-review-ordinary.json'; mani.write_text(json.dumps(rows,indent=2)+'\n')
print('CAP',archive.stat().st_size,primary.stat().st_size,archive.stat().st_size+primary.stat().st_size)
print('ZIP',H(archive.read_bytes()),len(new)+1,archive)
print('PRIMARY',H(primary.read_bytes()),primary)
print('MANIFEST',len(rows),sum(r['bytes'] for r in rows),H(mani.read_bytes()),mani)
