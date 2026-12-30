"""Actual original masonry source renders; one bounded private optical anchor, no repeated original stock."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,zipfile,sys
R=Path(__file__).resolve().parents[1];W=R/'optical-handoff';W.mkdir(exist_ok=True);pfx='work/map001/assets/02/B-PLANTER-004/r1/'
def digest(b):return hashlib.sha256(b).hexdigest()
def row(p,k):
 b=p.read_bytes();return {'canonical_path':pfx+k,'local_path':str(p.resolve()),'bytes':len(b),'sha256':digest(b),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
source=R/'Map001-Rookery-Court-Original-Unique-Masonry-Source-R1.zip';rb=R/'readback'/source.name;assert source.read_bytes()==rb.read_bytes()
with zipfile.ZipFile(rb)as z:
 assert z.testzip() is None;rs=json.loads(z.read('archive-member-sha256.json'));assert len(rs)==53
 for q in rs:
  b=z.read(q['archive_path']);assert b==Path(q['local_path']).read_bytes() and digest(b)==q['sha256']
views=['grade-player-eye','grade-beauty','grade-interior','grade-grazing','grade-grazing-clay','beauty','neutral-reverse','edge-detail','topology','scale']
items={p.stem:p for p in (R/'previews').glob('*.png')};assert set(items)==set(views)
for n in views:
 log=(R/('grade-render.log'if n.startswith('grade-')else'inspection-render.log')).read_text()
 assert ('ROOKERY_ACTUAL_GRADE 'if n.startswith('grade-')else'ROOKERY_ACTUAL_SOURCE ')+n in log
 with Image.open(items[n])as im:im.verify()
assert Image.open(items['grade-grazing']).size==Image.open(items['grade-grazing-clay']).size==(720,600)
obs=json.loads(Path(sys.argv[1]).read_text());assert obs['whole_status'] in ('REVIEW_PENDING','REVISION_REQUIRED')
font=lambda z,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',z)
s=Image.new('RGB',(1340,1510),(22,31,30));d=ImageDraw.Draw(s)
d.text((24,14),'ROOKERY COURT  /  B-PLANTER-004 R1',font=font(30,True),fill=(238,238,225))
d.text((24,58),'Individually modeled masonry · empty seasonal basin · actual Godot 148/148 twice + cold restore',font=font(19),fill=(192,205,201))
panels=[('grade-player-eye','01  Actual original sidewalk · player-height approach'),('grade-interior','02  Actual empty interior / lining floor'),('grade-grazing','03  Low-angle source geometry and PBR'),('grade-grazing-clay','04  Same camera/lights · all textures and normals disabled'),('beauty','05  Actual neutral beauty'),('topology','06  Actual topology')]
for i,(n,cap) in enumerate(panels):
 x=23+i%2*657;y=98+i//2*455;im=Image.open(items[n]).convert('RGB');im.thumbnail((631,414),Image.Resampling.LANCZOS);s.paste(im,(x+(631-im.width)//2,y+(414-im.height)//2));d.text((x,y+416),cap,font=font(17),fill=(228,231,222))
d.text((24,1474),'Actual Cycles CPU source renders, not native GPU capture. No integrated/AAA claim. '+obs['whole_status'],font=font(16),fill=(180,194,186))
primary=W/'Map001-Rookery-Court-Actual-Masonry-and-Matched-Clay-Review.jpg';s.save(primary,quality=86,optimize=True,subsampling=0);assert primary.stat().st_size<=350_000
g=json.loads((R/'proof/geometry.json').read_text());a=json.loads((R/'proof/actual-exported-assembly.json').read_text());native=json.loads((R/'proof/native-validation.json').read_text());first=json.loads((R/'proof/native-first-147-of-148-failed.json').read_text());lod=json.loads((R/'proof/actual-near-far-silhouette.json').read_text());cold=R/'cold-source-recovery';assert (cold/'production/rookery-validation.json').read_bytes()==(R/'proof/native-validation.json').read_bytes() and (cold/'proof/reopened-editable-source.json').read_bytes()==(R/'proof/reopened-editable-source.json').read_bytes()
rows=[row(items[n],'previews/'+items[n].name)for n in views]
report={'asset_id':'B-PLANTER-004','revision':'r1','whole_status':obs['whole_status'],'observations':obs,'scope':'Original unplanted ornamental stone ring with individually modeled real wedges, coping, hollow cavity, lined bottom and recessed mortar. Existing exact registered donor texture/height refs (no new scan), original actual D-SIDEWALK-003 used only as unmodified diagnostic placement. Actual Cycles CPU source rendering; no GPU or measured target hardware performance.','technical':{'native_engine':native['engine']['string'],'initial_gate_total':first['total'],'initial_gate_passed':first['passed'],'initial_failure':[q for q in first['gates']if not q['pass']],'source_shape_correction':'Only the closed mortar tessellation angular seam shifted .017rad; same continuous shell; original failure preserved','current_gate_total':native['total'],'current_gate_passed':native['passed'],'cold_rebuilt_exact_native_and_editable':True,'closed_parts_by_tier':{k:len(v)for k,v in g.items()},'triangles_by_tier':{k:sum(q['triangles']for q in v)for k,v in g.items()},'real_mortar_contacts_per_tier':{k:len(v['actual_mortar_contacts'])for k,v in a.items()},'nonoverlapping_neighbor_checks_per_tier':{k:len(v['actual_neighboring_stone_separation'])for k,v in a.items()},'actual_height_source_vs_disabled_control':a['Near']['actual_registered_source_displacement_vs_disabled_control'],'actual_interior_finished_floor_m':a['Near']['real_empty_floor_m'],'silhouette_view_count':len(lod['rows']),'silhouette_min_iou':lod['min_iou'],'silhouette_max_outer_px':lod['max_outer_px']},'actual_preview_provenance':{'render_method':'Blender Cycles CPU actual editable source and registered original grade triangles with exact stock PBR. 96 samples, no denoise; low elevation directional source. Matched clay overrides all mesh materials, no texture/normal images.','matched_camera_blender_coordinates_m':[2.12,1.60,.73],'matched_target_m':[1.10,2.64,.32],'matched_focal_length_mm':48,'actual_preview_index':[{**{k:v for k,v in q.items()if k not in ('local_path','git_blob')},'pixel_size':list(Image.open(items[n]).size)}for n,q in zip(views,rows)]}}
r=W/'actual-visual-review.json';r.write_text(json.dumps(report,indent=2)+'\n');rows +=[row(primary,'previews/'+primary.name),row(r,'proof/actual-visual-review.json'),row(R/'grade-render.log','proof/render-grade.log'),row(R/'inspection-render.log','proof/render-inspection.log'),row(R/'cold-native.log','proof/cold-native.log'),row(R/'cold-reopen.log','proof/cold-reopen.log'),row(Path(__file__),'author/optical_evidence.py')]
m=W/'optical-ordinary.json';m.write_text(json.dumps({'asset_id':'B-PLANTER-004','revision':'r1','ordinary_files':rows,'whole_status':obs['whole_status']},indent=2)+'\n')
# One actual clay PNG preserved privately for lossless physical-depth evidence. All other raw actual PNGs ordinary root publication.
z=W/'Map001-Rookery-Court-R1-Actual-Clay-Optical-Anchor.zip';compact=[row(items['grade-grazing-clay'],'previews/grade-grazing-clay.png'),row(r,'proof/actual-visual-review.json'),row(Path(__file__),'author/optical_evidence.py')]
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as f:
 for q in compact:f.write(q['local_path'],q['canonical_path'][len(pfx):])
 f.writestr('members-sha256.json',json.dumps([{k:v for k,v in q.items()if k!='local_path'}for q in compact],indent=2)+'\n')
with zipfile.ZipFile(z)as f:assert f.testzip()is None
assert z.stat().st_size+source.stat().st_size<=1_200_000
for p in [primary,z]:print(p.name,p.stat().st_size,digest(p.read_bytes()))
print('ordinary',len(rows),sum(q['bytes']for q in rows),digest(m.read_bytes()))
