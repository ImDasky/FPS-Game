"""Build a labelled comparison from the actual registered Blender outputs. Projection of native
solid-vs-void stations identifies where to look. No retouching, synthetic pixels or heatmap overlay on the evidence."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,numpy as np
P=Path(__file__).resolve().parents[1]/'proof';q=json.loads((P/'physical-runout-stations.json').read_text())['Near']['sets']
old=P/'controls';new=P/'calibrated'
assert all((r/(n+'.png')).is_file() for r in (old,new)for n in ('neutral-terminal','gray-terminal'))
old_pbr=Image.open(old/'neutral-terminal.png').convert('RGB');new_pbr=Image.open(new/'neutral-terminal.png').convert('RGB')
old_gray=Image.open(old/'gray-terminal.png').convert('RGB');new_gray=Image.open(new/'gray-terminal.png').convert('RGB')
assert all(im.size==(720,468) for im in (old_pbr,new_pbr,old_gray,new_gray))
# Godot native XYZ maps to Blender world X,-Z,Y on OBJ import. Cameras contain no shift, tilt or cropping.
eye=np.array([.245,-.09,.095]);target=np.array([.079,.01,.024]);fw=target-eye;fw/=np.linalg.norm(fw);right=np.cross(fw,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,fw)
where={}
for nm,rows in q.items():
 pix=[]
 for row in rows:
  x,z=row['xz'];y=np.mean(row['new_y']or row['old_y']);pos=np.array([x,-z,y])-eye
  pix.append([360+1200*np.dot(pos,right)/np.dot(pos,fw),234-1200*np.dot(pos,up)/np.dot(pos,fw)])
 where[nm]=np.mean(pix,0).round(2).tolist()
dif={}
for label,one,two in [('PBR',old_pbr,new_pbr),('clay',old_gray,new_gray)]:
 a=np.asarray(one,dtype=np.int32);b=np.asarray(two,dtype=np.int32);d=np.abs(a-b).max(2)
 x,y=where['upper_ribbon'];x,y=int(x),int(y);u=d[y-15:y+16,x-22:x+23]
 x,y=where['lower_ribbon'];x,y=int(x),int(y);l=d[y-15:y+16,x-22:x+23]
 dif[label]={'upper_ribbon_neighborhood_pixels_changed_gt10':int((u>10).sum()),'lower_ribbon_neighborhood_pixels_changed_gt10':int((l>10).sum()),'box_pixels_each':int(u.size),'unchanged_background_mean_abs_rgb_diff':float(np.abs(a[:68,540:680]-b[:68,540:680]).mean())}
(P/'paired-imaging.json').write_text(json.dumps({'source':'Two matched applications of exact dual-purpose neutral CPU Cycles inspector camera; flat-gray pair has all texture/normal/roughness textures disabled. Not a Godot GPU screenshot.','same_res':[720,468],'camera_m':eye.tolist(),'target_m':target.tolist(),'lens_mm':60,'projected_station_centres_px':where,'comparisons':dif},indent=2)+'\n')
# Harmonized wide comparison. Detail cuts preserve identical source rectangles in all frames.
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(size,b=False):return ImageFont.truetype(bold if b else font,size)
sw=1000;sw2=466;canvas=Image.new('RGB',(sw,999),(25,27,27));dd=ImageDraw.Draw(canvas)
dd.text((22,13),'F-WOOD-003  /  AVENWOOD',font=F(26,True),fill='#eee8dd')
dd.text((22,50),'Two raised wood fibers, cut directly into the same closed mesh',font=F(19),fill='#c5c7bf')
for col,(im,g,cap) in enumerate([(old_pbr,old_gray,'R4   /   previous terminal'),(new_pbr,new_gray,'R5   /   two bonded runouts')]):
 x=22+488*col;dd.text((x,92),cap,font=F(19,True),fill='#eedcbc');canvas.paste(im.resize((sw2,303),Image.Resampling.LANCZOS),(x,124))
 # The crop includes both measured shoulders and their grounding context.
 for y,pic in [(482,im),(686,g)]:
  cut=pic.crop((261,212,572,334)).resize((sw2,183),Image.Resampling.LANCZOS);canvas.paste(cut,(x,y))
dd.text((22,448),'Matched 1.5× detail: upper tongue at right, shorter lower lip at left',font=F(17),fill='#d4d6cd')
dd.text((22,663),'Same camera and cut, flat-gray material (no texture or normal maps)',font=F(16),fill='#d4d6cd')
dd.line((22,891,977,891),fill='#676660');dd.text((22,903),'The upper tip reaches 5.8 mm past its original edge; the lower tip reaches 2.4 mm.',font=F(17),fill='#e6e5d9')
dd.text((22,934),'Actual meshes rendered in Blender Cycles CPU. Godot independently checks the solid and empty regions.',font=F(15),fill='#bcbdba')
dd.text((22,963),'Inspection close-up, not proof of target-device performance or whole-asset approval.',font=F(15),fill='#bcbdba')
canvas.save(P/'Avenwood-R5-solid-fiber-comparison.jpg',quality=94,subsampling=0,optimize=True);print(json.dumps(dif))
