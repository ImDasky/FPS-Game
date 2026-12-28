"""Read actual original linear-ray data's exposure variants and matched uniform-sky control; never synthesize missing frames."""
from pathlib import Path
import json,sys,hashlib,shutil
from PIL import Image,ImageDraw
import numpy as np
r=Path(__file__).resolve().parents[1];src=Path(sys.argv[1]).resolve();dest=r/'previews';dest.mkdir(exist_ok=True)
luma=np.array([.2126,.7152,.0722]);roll=[]
for receipt in sorted(src.glob('*-receipt.json')):
 z=json.loads(receipt.read_text());view=z['view'];mode=z['mode'];raw=src/z['raw_linear_data'];assert raw.is_file() and hashlib.sha256(raw.read_bytes()).hexdigest()==z['raw_linear_sha256']
 shutil.copyfile(raw,dest/raw.name);shutil.copyfile(receipt,r/'evidence'/receipt.name)
 data=[]
 for p in z['same_original_pathtraced_samples_at_four_exposures']:
  f=src/p['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==p['sha256'];I=Image.open(f).convert('RGB');shutil.copyfile(f,dest/f.name);A=np.array(I,dtype=float)
  rec={'image':f.name,'actual_sha256':p['sha256'],'gain':p['relative_photographic_exposure'],'EV':p['ev'],'median_display_luma':float(np.median(A@luma)),'all_channel_luma_percentiles':np.percentile(A@luma,[1,10,50,90,99]).tolist(),'clipped_pixels_any_channel':int(np.any(A>=254,axis=2).sum()),'dark_lt_15':int(((A@luma)<15).sum()),'registered_receiver_probe_medians':{}}
  for key,q in z.get('ray_probes',{}).items():
   x,y=q['pixel_xy'];a0=A[max(0,y-4):y+5,max(0,x-4):x+5];rec['registered_receiver_probe_medians'][key]={'actual_source_object':q['original_object'],'pixel_xy':[x,y],'RGB8':np.median(a0,axis=(0,1)).tolist(),'luma_median_9x9':float(np.median(a0@luma))}
  data.append(rec)
 roll.append({'view':view,'mode':mode,'linear_source_sha256':z['raw_linear_sha256'],'ray_probes_identical_to_unchanged_receiver':z['ray_probes'],'encoded_gain_data':data})
 if mode=='overcast':
  frames=[Image.open(dest/p['file']).convert('RGB')for p in z['same_original_pathtraced_samples_at_four_exposures']]
  w,h=frames[0].size;canvas=Image.new('RGB',(w*2+26,h*2+86),'#171d21');d=ImageDraw.Draw(canvas);d.text((8,8),f'Overcourt  /  {view}  /  identical actual ray buffer, one fixed original camera',fill='white')
  for i,im in enumerate(frames):
   x=8+(i%2)*(w+8);y=38+(i//2)*(h+28);canvas.paste(im,(x,y));d.text((x,y-15),f'{i+1}.0x   {data[i]["EV"]:+.2f} EV' + ('   -- native R2 candidate' if i==2 else '   -- control'),fill='#bececf')
  d.text((8,h*2+68),'Cycles CPU / same geometry, light, UVs and radiance; photographic transfer only. Not Godot GPU.',fill='#c6caca')
  canvas.save(dest/(view+'-matched-exposure-grid.jpg'),quality=92)
# Actual full angular model versus equal horizontal uniform sky at the same 3x transfer.
tables={(a['view'],a['mode']):a for a in roll}
for name in sorted({a['view']for a in roll}):
 if (name,'overcast') not in tables or (name,'isotropic') not in tables:continue
 ae=tables[name,'overcast'];be=tables[name,'isotropic'];assert ae['ray_probes_identical_to_unchanged_receiver'].keys()==be['ray_probes_identical_to_unchanged_receiver'].keys()
 aa,bb=ae['encoded_gain_data'][2],be['encoded_gain_data'][2]
 im1=Image.open(dest/aa['image']);im2=Image.open(dest/bb['image']);w,h=im1.size;canvas=Image.new('RGB',(2*w+24,h+62),'#171e20');d=ImageDraw.Draw(canvas)
 canvas.paste(im1,(8,25));canvas.paste(im2,(w+16,25));d.text((8,8),'R2 CIE overcast / same horizontal irradiance',fill='white');d.text((w+16,8),'Uniform equal-horizontal diffuse control',fill='white');d.text((8,h+32),'Original geometry, source textures, exposure 3x, camera, renderer all match. Only angular illumination varies.',fill='#c6caca');canvas.save(dest/(name+'-matched-sky-angular-comparison.jpg'),quality=92)
(r/'evidence/actual-registered-photometry.json').write_text(json.dumps({'source':'Actual Cycles raw radiances mapped by renderer AgX; display sample medians, not photometric field lux or native GPU. Pixel points same physical source objects.','frames':roll},indent=2)+'\n')
print([(a['view'],a['mode'],[round(p['median_display_luma'],1)for p in a['encoded_gain_data']])for a in roll])
