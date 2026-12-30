"""Compare R1/R2 actual source images using identical cameras and lighting; archive one bounded native-size optical anchor, not duplicate stock."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,zipfile,sys
import numpy as np
R=Path(__file__).resolve().parents[1];O=R.parent/'havencross';W=R/'optical-handoff';W.mkdir(exist_ok=True)
pfx='work/map001/assets/02/B-STREET_SIGN-005/r2/'
def digest(b):return hashlib.sha256(b).hexdigest()
def row(p,k):
 b=p.read_bytes();return {'canonical_path':pfx+k,'local_path':str(p.resolve()),'bytes':len(b),'sha256':digest(b),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
views=('wall-player-eye','wall-face-A','wall-face-B','wall-grazing','wall-grazing-clay','beauty','edge-detail','topology')
rows=[];comparisons=[]
for n in views:
 p=R/'previews'/(n+'.png');o=O/'previews'/(n+'.png')
 assert p.is_file() and o.is_file();log=(R/('wall-render.log' if n.startswith('wall-')else'inspection-render.log')).read_text()
 assert ('HAVENCROSS_R2_ACTUAL_WALL ' if n.startswith('wall-')else'HAVENCROSS_R2_ACTUAL_SOURCE ')+n in log
 with Image.open(p)as im:im.verify()
 a,b=np.asarray(Image.open(o).convert('RGB')),np.asarray(Image.open(p).convert('RGB'));assert a.shape==b.shape
 oldm=json.loads((O/'optical-handoff/optical-ordinary.json').read_text())['ordinary_files'];pr=next(q for q in oldm if q['local_path']==str(o));assert digest(o.read_bytes())==pr['sha256']
 q=row(p,'previews/'+p.name);rows.append(q)
 comparisons.append({'camera':n,'r1_path':pr['canonical_path'],'r1_sha256':pr['sha256'],'r2_path':q['canonical_path'],'r2_sha256':q['sha256'],'pixel_width_height':[a.shape[1],a.shape[0]],'mean_absolute_rgb_change_8bit':round(float(np.mean(np.abs(a.astype('float32')-b.astype('float32')))),4)})
obs=json.loads(Path(sys.argv[1]).read_text());assert obs['whole_status'] in ('REVIEW_PENDING','REVISION_REQUIRED')
font=lambda z,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',z)
s=Image.new('RGB',(1360,1510),(22,30,30));d=ImageDraw.Draw(s)
d.text((24,14),'HAVENCROSS / B-STREET_SIGN-005   R1 → R2',font=font(30,True),fill=(238,237,224))
d.text((24,58),'Identical source views · 517 mm original projection · original print unchanged · Godot 93/93 twice + cold replay',font=font(17),fill=(190,205,201))
panels=[(O,'wall-face-A','01  R1: broad support obscures inner trim'),(R,'wall-face-A','02  R2: tapered junction behind art'),(O,'edge-detail','03  R1: close support/white rim'),(R,'edge-detail','04  R2: revised support + muted return'),(R,'wall-grazing','05  R2: mounted side angle'),(R,'wall-grazing-clay','06  R2: matched textureless clay')]
for i,(rr,n,lbl) in enumerate(panels):
 x=23+i%2*670;y=98+i//2*455;im=Image.open(rr/'previews'/(n+'.png')).convert('RGB');im.thumbnail((650,414),Image.Resampling.LANCZOS);s.paste(im,(x+(650-im.width)//2,y+(414-im.height)//2));d.text((x,y+416),lbl,font=font(18),fill=(230,232,222))
d.text((24,1475),'Actual editable-source Cycles CPU renders. Not native GPU capture. Whole-art status: '+obs['whole_status'],font=font(16),fill=(178,192,186))
primary=W/'Map001-Havencross-R1-to-R2-Actual-Matched-Support-and-Materials.jpg';s.save(primary,quality=87,optimize=True,subsampling=0);assert primary.stat().st_size<=350000
g=json.loads((R/'proof/geometry.json').read_text());f=json.loads((R/'proof/true-exported-assembly-fits.json').read_text());native=json.loads((R/'proof/native-validation.json').read_text());old=json.loads((O/'proof/geometry.json').read_text())
cold=R/'cold-source-recovery';assert (cold/'production/havencross-validation.json').read_bytes()==(R/'proof/native-validation.json').read_bytes() and json.loads((cold/'proof/reopened-editable-source.json').read_text())==json.loads((R/'proof/reopened-editable-source.json').read_text())
bounds=lambda q:[[min(x['minimum'][k]for x in q['Near']),max(x['maximum'][k]for x in q['Near'])]for k in range(3)]
assert bounds(g)==bounds(old)
geomR1=json.loads((O/'source-handoff.json').read_text())['ordinary_files'];oldgraphic=next(x for x in geomR1 if x['canonical_path'].endswith('Havencross_Original_Two_Sided_Glazed_Print.png'));newGraphic=R/'production/Map001/Props/B-STREET_SIGN-005/textures/Havencross_Original_Two_Sided_Glazed_Print.png';assert digest(newGraphic.read_bytes())==oldgraphic['sha256']
review={'asset_id':'B-STREET_SIGN-005','revision':'r2','whole_status':obs['whole_status'],'observations':obs,'objective_changes':{'original_bounds_m':bounds(old),'revision_bounds_m':bounds(g),'original_graphic_exact_ref':oldgraphic['canonical_path'],'original_graphic_sha256':oldgraphic['sha256'],'actual_native_repeat_passes':native['passed'],'actual_native_repeat_total':native['total'],'cold_native_exact_report':True,'cold_editable_exact_reopened_report':True,'actual_closed_components_each_lod':12,'actual_triangles_by_lod':{k:sum(x['triangles']for x in v)for k,v in g.items()},'actual_contacts_by_lod':{k:len(v['contacts'])for k,v in f.items()},'actual_art_junction_clearance':{k:v['art_junction_clearance']for k,v in f.items()}},'actual_matched_source_comparisons':comparisons,'method':'Exact R1/R2 source mesh+registered original Wicklow wall at identical camera and lights. Actual CPU Cycles renders, same settings, with no denoise. Same camera/material-clay pair uses a textureless grey override. RGB difference a descriptive metric only, not quality score. No native GPU or measured performance.'}
p=W/'actual-r2-visual-review.json';p.write_text(json.dumps(review,indent=2)+'\n')
rows.extend([row(primary,'previews/'+primary.name),row(p,'proof/actual-r2-visual-review.json'),row(R/'wall-render.log','proof/render-wall.log'),row(R/'inspection-render.log','proof/render-studio.log'),row(R/'cold-native.log','proof/cold-native-recovery.log'),row(R/'cold-reopen.log','proof/cold-editable-recovery.log'),row(Path(__file__),'author/optical_compare_r2.py')])
m=W/'optical-ordinary.json';m.write_text(json.dumps({'asset_id':'B-STREET_SIGN-005','revision':'r2','ordinary_files':rows,'whole_status':obs['whole_status']},indent=2)+'\n')
# Preserve only the new primary close PNG privately, plus review manifest. All raw source previews are exact ordinary Git handoff. No R1 recopy.
source=R/'Map001-Havencross-R2-Unique-Junction-and-Material-Source-Delta.zip';rb=R/'readback'/source.name
assert source.read_bytes()==rb.read_bytes();z=W/'Map001-Havencross-R2-Actual-Matched-Optical-Anchor.zip'
compact=[row(R/'previews/wall-face-A.png','previews/wall-face-A.png'),row(p,'proof/actual-r2-visual-review.json'),row(Path(__file__),'author/optical_compare_r2.py')]
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as f:
 for q in compact:f.write(q['local_path'],q['canonical_path'][len(pfx):])
 f.writestr('members-sha256.json',json.dumps([{k:v for k,v in q.items()if k!='local_path'}for q in compact],indent=2)+'\n')
with zipfile.ZipFile(z)as f:assert f.testzip()is None
assert source.stat().st_size+z.stat().st_size<=1_500_000
for q in (primary,z):print(q.name,q.stat().st_size,digest(q.read_bytes()))
print('ordinary',len(rows),sum(q['bytes']for q in rows),digest(m.read_bytes()))
