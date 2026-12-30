"""Assemble bounded original Orchard evidence from full-size renders and exact recorded native proof; no asset modifications.
Usage: python build_evidence.py path/to/orchard path/to/recovery-output-directory"""
from pathlib import Path
from hashlib import sha1,sha256
from datetime import datetime,timezone
from PIL import Image,ImageDraw,ImageFont
import sys,zipfile,json,os,io
R,W=map(lambda v:Path(v).resolve(),sys.argv[1:3])
pfx='work/map001/assets/02/B-STREET_SIGN-004/r1/'
def digest(b):return sha256(b).hexdigest()
def row(p,k):
 b=p.read_bytes();return {'canonical_path':pfx+k,'local_path':str(p),'bytes':len(b),'sha256':digest(b),'git_blob':sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def newjson(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
sour=json.loads((R/'source-handoff.json').read_text())
src=R.parent/'Map001-Orchard-Mews-Original-Unique-Source-Delta-R1.zip';rb=R.parent/'orchard-readback'/src.name
assert src.read_bytes()==rb.read_bytes() and os.getxattr(rb,'user.library-file-id')==b'libfile_6f59447af3d88191a77d22bd4518faf0'
with zipfile.ZipFile(rb) as f:
 assert f.testzip() is None; index=json.loads(f.read('archive-member-sha256.json'));assert len(index)==69
 for q in index:
  b=f.read(q['archive_path']);assert b==Path(q['local_path']).read_bytes() and len(b)==q['bytes'] and digest(b)==q['sha256']
old_native=json.loads((R/'proof/native-validation.json').read_text());native=json.loads((W/'native-replay.json').read_text());assert old_native==native and native['passed']==native['total']==111 and native['failed']==0
geom=json.loads((R/'proof/geometry.json').read_text());fit=json.loads((R/'proof/true-exported-assembly-fits.json').read_text());seats=json.loads((R/'proof/actual-wall-visual-seat.json').read_text());sil=json.loads((R/'proof/actual-near-far-silhouette.json').read_text())
tally={k:sum(x['triangles']for x in v)for k,v in geom.items()};assert tally=={'Near':5448,'Far':2368}
items={p.stem:p for p in sorted((R/'previews').glob('*.png'))}
assert len(items)==10 and set(items)==set(['beauty','rear-alternate','direct-legibility','edge-detail','clay','topology','scale','wall-player-eye','wall-legibility-close','wall-oblique-seating'])
original_studio=(R/'inspection-render.log').read_text(); original_wall=(R/'wall-render.log').read_text()
for n in items: assert ('ORCHARD_ACTUAL_SOURCE '+n in original_studio if not n.startswith('wall-') else 'ORCHARD_ACTUAL_WALL '+n in original_wall)
items['wall-oblique-matched-clay']=W/'wall-oblique-matched-clay.png';assert 'ORCHARD_MATCHED_CONTEXT_CLAY' in (W/'matched-clay.log').read_text()
dims={}
for n,p in items.items():
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:dims[n]=list(im.size)
assert dims['wall-oblique-matched-clay']==dims['wall-oblique-seating']==[690,570]
rows=[row(p,'previews/'+p.name) for p in items.values()]
shots=[{'view':n,'pixel_size':dims[n],'file':q['canonical_path'],'bytes':q['bytes'],'sha256':q['sha256']}for n,q in zip(items,rows)]
F='/usr/share/fonts/truetype/dejavu'; font=lambda name,sz:ImageFont.truetype(str(Path(F)/name),sz)
def put(draw,x,y,txt,size=19,bold=False,color=(225,228,217)):draw.text((x,y),txt,font=font('DejaVuSans-Bold.ttf'if bold else'DejaVuSans.ttf',size),fill=color)
s=Image.new('RGB',(1310,1195),(24,32,32));d=ImageDraw.Draw(s)
put(d,24,12,'Orchard Mews',33,True);put(d,26,56,'B-STREET_SIGN-004 R1  /  Neighbourhood notice board  /  Godot 4.8 prefab',20)
views=[('wall-legibility-close','01  Printed notices on Wicklow wall'),('wall-player-eye','02  Player-height approach  /  eye at 1.65 m'),('wall-oblique-seating','03  Oblique  /  physical hood and card inserts'),('wall-oblique-matched-clay','04  Identical camera + light  /  no textures or normals')]
for i,(n,cap) in enumerate(views):
 x=20+(i%2)*645;y=98+(i//2)*527;im=Image.open(items[n]).convert('RGB');im.thumbnail((626,476),Image.Resampling.LANCZOS)
 s.paste(im,(x+(626-im.width)//2,y+(476-im.height)//2));put(d,x,y+480,cap,17)
put(d,26,1157,'Actual Blender/Cycles CPU renders of the editable asset. Separate Godot headless replay: 111/111. Not a game GPU capture.',16)
primary=W/'Map001-Orchard-Mews-Mounted-Noticeboard-and-Matched-Clay.jpg';s.save(primary,quality=89,optimize=True,subsampling=0);assert primary.stat().st_size<=600000
rows.append(row(primary,'previews/'+primary.name))
report={'asset_id':'B-STREET_SIGN-004','name':'Orchard Mews','revision':'r1','type':'original static Godot environment prop','recorded_at':datetime.now(timezone.utc).isoformat(),'scope':'One 560 mm mounted notice board with separately modeled laminated cards, hood, gasket and pads on existing original Wicklow wall; no change to layout, controls or project systems. Original source/render recovered; extra matched clay and headless replay produced in this audit.','review_state':'REVISION_REQUIRED (whole art); component-level inspection only, no independent AAA score or integration','source_custody':{'source_archive':src.name,'library_id':'libfile_6f59447af3d88191a77d22bd4518faf0','bytes':src.stat().st_size,'sha256':digest(src.read_bytes()),'crc_members':70,'indexed_members_reverified':69,'source_ordinary_files':67,'source_ordinary_bytes':2843006,'editable_master_sha256':sour['editable_lfs_held']['sha256'],'full_source_bundle_reuploaded':False},'optical':{'method':'Actual original mesh/selected original Wicklow architecture and registered PBR. Blender/Cycles CPU. Original ten full-size PNGs matched both successful source render logs. New full-original-size oblique clay matches exactly the oblique PBR camera (position, target, focal length, dimensions), physical geometry, and lights; all mesh slots switched to the same isotropic grey material with image/normal maps absent. No images synthesized or retouched. Godot was run headlessly; no native GPU screenshot or workload measurement claimed.','matched_pair':['wall-oblique-seating','wall-oblique-matched-clay'],'oblique_camera_blender_m':[3.04,-.83,2.73],'oblique_target_blender_m':[2,-.27,2.70],'lens_mm':53,'player_height_camera_m':1.65,'newly_generated_views':['wall-oblique-matched-clay'],'preserved_source_views':10,'geometry_scoped':'Paired PBR/clay shows the independent hood overhang, recessed face, two inset-outline card plates, and four physical clips. The rear mounts are visible separately in the existing rear view. Header and two card headings read from 1.65 m in the actual selected wall context. Fine notice copy is readable on close inspection, not claimed across the approach.','whole_hold':'In the actual close and oblique views, the rounded casing has a soft, almost rubber-like highlight similar to the seal, the laminated cards have little distinct grazing sheen, and the fine copy loses contrast at the oblique approach. Preserve the silhouette, lettering and seats; revise direction-dependent finish separation on the case versus gasket and card coat before any whole-asset claim.','registered_wall_source':'proof/registered-wall-visual-stock.json','geometry_contact_source':'proof/actual-wall-visual-seat.json'},'native':{'engine':native['engine']['string'],'replayed':111,'failures':0,'matches_original_report':True,'changed_in_test_harness':'Only output JSON path redirected; all original tests and scene inputs unchanged. No editor/project source overwritten.','closed_components_per_lod':20,'triangles':tally,'typed_material_roles':5,'source_card_relief_mm':[round(1000*min(a['raised_by_m']for a in fit[k]['actual_card_relief_rays']),5) for k in ('Near','Far')],'actual_wall_pad_samples':len(seats['samples']),'maximum_absolute_visual_seat_delta_mm':1000*seats['maximum_absolute_plane_difference_m'],'deliberate_40mm_visual_control_clearance_mm':1000*seats['deliberately_shifted_40mm_min_actual_visual_gap_m'],'lod_eye_height_masks':len(sil['rows']),'min_silhouette_iou':sil['min_iou'],'max_outer_delta_px':sil['max_outer_px'],'device_frame_time':'UNMEASURED'},'raw_previews':shots}
j=W/'orchard-actual-visual-review.json';newjson(j,report)
for p,k in [(j,'proof/actual-visual-review.json'),(W/'render_matched_context_clay.py','author/render_matched_context_clay.py'),(Path(__file__).resolve(),'author/build_optical_evidence.py'),(W/'replay_to_new_report.gd','proof/replay_to_new_report.gd'),(W/'native-replay.log','proof/verification-native-replay.log'),(W/'matched-clay.log','proof/verification-matched-clay.log')]:rows.append(row(p,k))
existing={a['canonical_path']:a['sha256']for a in sour['ordinary_files']}
assert not set(existing).intersection(x['canonical_path']for x in rows)
handoff=W/'orchard-optical-ordinary.json';newjson(handoff,{'asset_id':'B-STREET_SIGN-004','revision':'r1','ordinary_files':rows,'whole_status':'REVISION_REQUIRED','native_report_identity':'Same byte-equivalent JSON structure as archived proof/native-validation.json.','scope':'Exact ordinary PNGs and supporting evidence, not an LFS upload or new asset count.'})
compact=[r for r in rows if r['canonical_path'].split('/')[-1] in {'wall-oblique-seating.png','wall-oblique-matched-clay.png','wall-player-eye.png','actual-visual-review.json','render_matched_context_clay.py','build_optical_evidence.py','replay_to_new_report.gd','verification-native-replay.log','verification-matched-clay.log'}]
archive=W/'Map001-Orchard-Mews-Actual-Wall-Matched-Clay-and-Readback-R1.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as f:
 for rr in compact:f.write(rr['local_path'],rr['canonical_path'][len(pfx):])
 f.writestr('members-sha256.json',json.dumps([{k:v for k,v in r.items()if k!='local_path'}for r in compact],indent=2)+'\n')
with zipfile.ZipFile(archive)as f:assert f.testzip() is None
assert archive.stat().st_size<=2_000_000
print('ordinary',len(rows),sum(q['bytes']for q in rows),digest(handoff.read_bytes()))
for p in [primary,archive]:print(p.name,p.stat().st_size,digest(p.read_bytes()))
