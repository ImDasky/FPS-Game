"""Lay out actual Blender renders without changing source scene, exposure or pixels."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];p=r/'previews'
names=['R1-01-host-default.png','R1-02-source-exposure.png','R1-03-overexposed-negative.png'];imgs=[Image.open(p/n).convert('RGB')for n in names]
patches={'dark':(323,278,367,332),'mid':(393,278,436,332),'white':(463,278,506,332),'cream':(529,278,571,332),'steel':(616,281,631,330),'leftblock':(142,389,205,490),'rightblock':(687,388,751,491),'ceiling_highlight':(630,12,771,75)}
responses=[];weights=np.array([.2126,.7152,.0722])
for im in imgs:
 a=np.array(im)
 responses.append({'fraction_pixels_all_channels_gte250':float(((a>=250).all(axis=2)).mean()),'fraction_pixels_all_channels_gte254':float(((a>=254).all(axis=2)).mean()),'fixed_patch_display_luma':{k:float((a[y:y2,x:x2]@weights).mean())for k,(x,y,x2,y2)in patches.items()}})
assert responses[0]['fixed_patch_display_luma']['dark']<responses[1]['fixed_patch_display_luma']['dark']<responses[2]['fixed_patch_display_luma']['dark']
assert responses[2]['fraction_pixels_all_channels_gte254']>responses[1]['fraction_pixels_all_channels_gte254']>responses[0]['fraction_pixels_all_channels_gte254']
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';title=ImageFont.truetype(font,25);mid=ImageFont.truetype(font,18);small=ImageFont.truetype(font,16)
sheet=Image.new('RGB',(720,1584),(27,30,33));d=ImageDraw.Draw(sheet);d.text((12,12),'O-EXPOSURE-001  |  Fixed interior profile',font=title,fill=(240,240,235));d.text((12,46),'One actual Blender render, three exposure displays',font=mid,fill=(209,218,225));d.text((12,69),'AgX proxy, NOT Godot Filmic pixels / map validation',font=small,fill=(209,218,225));labels=['HOST EXPOSURE 1.00  ·  base','SOURCE EXPOSURE 1.25  ·  +0.322 EV','NEGATIVE EXPOSURE 2.40  ·  excessive']
for i,im in enumerate(imgs):
 y=102+i*486;d.text((12,y),labels[i],font=mid,fill=(236,237,232));thumb=im.resize((696,464),Image.Resampling.LANCZOS);sheet.paste(thumb,(12,y+22))
sheet.save(p/'R1-exposure-comparison-review.jpg',quality=92,subsampling=0)
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();row=lambda f:{'path':f.relative_to(r).as_posix(),'bytes':f.stat().st_size,'sha256':h(f)}
(r/'evidence/companion-preview-index.json').write_text(json.dumps({'asset_id':'O-EXPOSURE-001','raw':list(map(row,[p/n for n in names])),'review_sheet':row(p/'R1-exposure-comparison-review.jpg'),'native_input_pins':[row(r/'production/ENV_URB_InteriorExposure_001.tres'),row(r/'evidence/existing-game-environment-pin.json'),row(r/'evidence/fixture-geometry.json'),row(r/'evidence/native-result.json'),row(r/'evidence/relocation.json')],'method':'One actual Cycles CPU 112 spp image, no denoise, same linear rendering; Blender AgX save_render uses log2 of actual source preset and specific controls. Not Godot Filmic; locally authored original neutral diagnostic scene. Display-coded weighted RGB not linear radiometry. Only review sheet resized, no modification to source images.','fixed_sample_patches':patches,'responses':responses,'limitations':'Source exposure raises dark/middle response while increasing some highlight saturation in this proxy; actual game visibility and native graphic quality/testing unresolved. No target graphics claim.'},indent=2)+'\n')
for x in responses:print(x)
