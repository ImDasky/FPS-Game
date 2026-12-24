from pathlib import Path
from PIL import Image,ImageFont,ImageDraw,ImageStat
import json,hashlib,numpy as np
r=Path(__file__).resolve().parents[1];preview=r/'previews';names=['R1-01-depth-haze-off.png','R1-02-depth-haze-preset.png','R1-03-exaggerated-depth-negative.png'];imgs=[Image.open(preview/n).convert('RGB') for n in names];patches=[[(247,220,279,265),(288,220,319,265)],[(391,217,422,258),(434,217,463,258)],[(536,200,566,243),(578,200,607,243)],[(675,191,707,235),(722,191,751,235)]]
factor=np.array([.2126,.7152,.0722]);results=[]
for i,pair in enumerate(patches):
 tones=[]
 for im in imgs:
  v=[float(np.array(im.crop(p)).mean(axis=(0,1))@factor) for p in pair]; tones.append({'dark_display_luma':v[0],'light_display_luma':v[1],'contrast_difference':v[1]-v[0]})
 results.append({'nominal_native_plate_depth_m':[8,28,65,110][i],'fixed_interior_patch_xyxy':pair,'off_preset_exaggerated':tones})
assert abs(results[0]['off_preset_exaggerated'][0]['contrast_difference']-results[0]['off_preset_exaggerated'][1]['contrast_difference'])<1.0
assert results[-1]['off_preset_exaggerated'][2]['contrast_difference']<results[-1]['off_preset_exaggerated'][1]['contrast_difference']<results[-1]['off_preset_exaggerated'][0]['contrast_difference']
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';big=ImageFont.truetype(font,34);mid=ImageFont.truetype(font,19);small=ImageFont.truetype(font,17)
sheet=Image.new('RGB',(1032,1904),(25,29,33));d=ImageDraw.Draw(sheet);d.text((16,14),'O-FOG-001  |  Exterior depth haze',font=big,fill=(239,240,236));d.text((16,58),'Blender-only simplified source parameter proxy • no Godot-rendered pixels',font=mid,fill=(208,218,225));labels=['CLEAR — 0.00 fog','SOURCE — 0.24 maximum blend','NEGATIVE — 0.85 exaggerated blend']
for i,im in enumerate(imgs):
 y=104+i*596;d.text((16,y),labels[i],font=mid,fill=(235,235,232));sheet.paste(im,(16,y+27));
 # Arrow-free neutral diagnostic distance labels outside the actual image area.
 for x,depth in zip([260,400,550,695],[8,28,65,110]):d.text((x+16,y+578),str(depth)+' m',font=small,fill=(240,241,237))
sheet.save(preview/'R1-depth-proxy-review.jpg',quality=91,subsampling=0)
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();row=lambda p:{'path':p.relative_to(r).as_posix(),'sha256':h(p),'bytes':p.stat().st_size}
(r/'evidence/companion-preview-index.json').write_text(json.dumps({'asset_id':'O-FOG-001','source_revision':'R1 final matched native fixture','renderer':'Blender 4.3 Cycles CPU; camera-ray-only simplified pow-clamped source depth blend; actual source fixture location/size and TRES settings. No Godot pixels, physical atmospheric simulation, map readability or exact native color/brightness equivalence.','raw_renders':[row(preview/n) for n in names],'review_sheet':row(preview/'R1-depth-proxy-review.jpg'),'native_inputs':[row(r/'production/ENV_URB_HazeExterior_001.tres'),row(r/'evidence/fixture-poses.json'),row(r/'evidence/native-result.json'),row(r/'evidence/relocation.json')],'pixel_response':results,'notes':'Display-coded Rec.709 weighted RGB is measured from fixed interior pixels, not linear radiometry. Diagnostic scale deliberately normalized to reveal depth response. Near and middle plates are not map assets.'},indent=2)+'\n');print(json.dumps(results,indent=2))
