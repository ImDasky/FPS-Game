"""Validate actual render outputs and package compact derivative preview + ordinary path manifest.
Usage: python optical_evidence.py path/to/observations.json"""
from pathlib import Path
import hashlib,json,zipfile,sys,datetime
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1];W=R/'optical-handoff';W.mkdir(exist_ok=True)
pfx='work/map001/assets/02/B-STREET_SIGN-005/r1/'
def digest(b):return hashlib.sha256(b).hexdigest()
def row(p,k):
 b=p.read_bytes();return {'canonical_path':pfx+k,'local_path':str(p.resolve()),'bytes':len(b),'sha256':digest(b),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
source=R.parent/'Map001-Havencross-Original-Unique-Source-Delta-R1.zip';rb=R/'readback'/source.name
assert rb.read_bytes()==source.read_bytes()
with zipfile.ZipFile(rb)as f:
 assert f.testzip()is None;idx=json.loads(f.read('archive-member-sha256.json'));assert len(idx)==63
 for v in idx:
  b=f.read(v['archive_path']);assert digest(b)==v['sha256'] and len(b)==v['bytes']
observations=json.loads(Path(sys.argv[1]).read_text());assert observations.get('whole_status') in ('REVISION_REQUIRED','REVIEW_PENDING')
items={p.stem:p for p in sorted((R/'previews').glob('*.png'))}
expected=['wall-player-eye','wall-face-A','wall-face-B','wall-grazing','wall-grazing-clay','beauty','neutral-reverse','edge-detail','clay','topology','scale']
assert set(items)==set(expected),set(expected)-set(items)
for n in expected:
 log=(R/('wall-render.log'if n.startswith('wall-')else'inspection-render.log')).read_text()
 assert ('HAVENCROSS_ACTUAL_WALL 'if n.startswith('wall-')else'HAVENCROSS_ACTUAL_SOURCE ')+n in log
 with Image.open(items[n])as im:im.verify()
assert Image.open(items['wall-grazing']).size==Image.open(items['wall-grazing-clay']).size==(720,560)
font=lambda z,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',z)
sheet=Image.new('RGB',(1370,1510),(21,29,30));d=ImageDraw.Draw(sheet)
d.text((24,14),'HAVENCROSS   /   B-STREET_SIGN-005 R1',font=font(30,True),fill=(239,237,225))
d.text((24,57),'Actual original two-sided district blade · 517 mm projection · Godot 4.8 native 91/91 twice',font=font(19),fill=(191,206,201))
panels=[('wall-face-A','01  Mounted face A'),('wall-face-B','02  Opposite mounted face B'),('wall-player-eye','03  Actual approach · 1.65 m eye height'),('beauty','04  Neutral source studio'),('wall-grazing','05  Matched side angle'),('wall-grazing-clay','06  Same camera/lights · textureless clay')]
for i,(n,lbl) in enumerate(panels):
 x=23+i%2*672;y=98+i//2*455;im=Image.open(items[n]).convert('RGB');im.thumbnail((645,414),Image.Resampling.LANCZOS)
 sheet.paste(im,(x+(645-im.width)//2,y+(414-im.height)//2));d.text((x,y+416),lbl,font=font(17),fill=(223,231,222))
d.text((24,1476),'Actual Cycles CPU source renders; no native GPU capture or measured game performance.',font=font(18),fill=(177,191,185))
primary=W/'Map001-Havencross-Actual-Dual-Face-and-Physical-Relief-Review.jpg';sheet.save(primary,quality=88,optimize=True,subsampling=0)
assert primary.stat().st_size<=550_000
g=json.loads((R/'proof/geometry.json').read_text());fit=json.loads((R/'proof/true-exported-assembly-fits.json').read_text());native=json.loads((R/'proof/native-validation.json').read_text());seats=json.loads((R/'proof/actual-wall-visual-seat.json').read_text());lod=json.loads((R/'proof/actual-near-far-silhouette.json').read_text())
rows=[row(items[n],'previews/'+items[n].name)for n in expected]
review={'asset_id':'B-STREET_SIGN-005','revision':'r1','status':observations['whole_status'],'scope':'Actual original decorative, inert small projected marker, not installed map or traffic control. Original source independently preserved. Original exact source wall selected geometry rendered only for fit, not modifying it. No independent AAA grading or GPU performance measurement.','observations':observations,'actual_evidence':{'renderer':'Blender/Cycles CPU, actual editable source and existing exact registered wall geometry/material bodies; 96 samples maximum, no denoise; actual matched camera/lights in clay, no texture or normal images.','matched_pair':['wall-grazing','wall-grazing-clay'],'camera_blender_m':[.0,0.,0.], 'matched_camera_exact_m':[2.85,-1.49,2.75], 'matched_target_m':[2.,-.55,2.70],'matched_lens_mm':53,'player_eye_height_m':1.65,'preview_index':[{**{k:v for k,v in rr.items()if k not in ('local_path','git_blob')},'dimensions':list(Image.open(items[n]).size)}for n,rr in zip(expected,rows)]},'technical':{'native_engine':native['engine']['string'],'passes':native['passed'],'native_total':native['total'],'native_failures':native['failed'],'closed_components_per_tier':10,'triangles':{k:sum(i['triangles']for i in v)for k,v in g.items()},'actual_contact_tests':{k:len(v['contacts'])for k,v in fit.items()},'true_face_projection_mm':min(v['actual_relief_m']for r in fit.values()for v in r['double_face_actual_relief'])*1000,'actual_wall_pad_max_plane_difference_mm':seats['maximum_absolute_plane_difference_m']*1000,'detached_control_real_gap_mm':seats['deliberately_shifted_40mm_min_actual_visual_gap_m']*1000,'lod_views':len(lod['rows']),'lod_min_iou':lod['min_iou'],'lod_max_outer_px':lod['max_outer_px'],'native_GPU':'UNAVAILABLE','performance':'UNMEASURED'}}
del review['actual_evidence']['camera_blender_m']
report=W/'actual-visual-review.json';report.write_text(json.dumps(review,indent=2)+'\n')
rows.extend([row(primary,'previews/'+primary.name),row(report,'proof/actual-visual-review.json'),row(R/'wall-render.log','proof/render-wall.log'),row(R/'inspection-render.log','proof/render-studio.log'),row(Path(__file__),'author/optical_evidence.py')])
m=W/'optical-ordinary.json';m.write_text(json.dumps({'asset_id':'B-STREET_SIGN-005','revision':'r1','ordinary_files':rows,'whole_status':observations['whole_status']},indent=2)+'\n')
# Reserve original source archive storage; compact additional proof only if within total two-MB nonpreview cap.
compact=[row(items[n],'previews/'+items[n].name)for n in ('wall-grazing','wall-grazing-clay')]+[row(report,'proof/actual-visual-review.json'),row(Path(__file__),'author/optical_evidence.py')]
z=W/'Map001-Havencross-Actual-Matched-Optical-Proof-R1.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as f:
 for rr in compact:f.write(rr['local_path'],rr['canonical_path'][len(pfx):])
 f.writestr('members-sha256.json',json.dumps([{k:v for k,v in r.items()if k!='local_path'}for r in compact],indent=2)+'\n')
with zipfile.ZipFile(z)as f:assert f.testzip()is None
assert z.stat().st_size+source.stat().st_size<=2_000_000
for p in [primary,z]:print(p.name,p.stat().st_size,digest(p.read_bytes()))
print('ordinary',len(rows),sum(q['bytes']for q in rows),digest(m.read_bytes()))
