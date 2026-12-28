"""Compare actual R1/R2 player-level render pixels; measure physically fixed steel and filled-shoulder strips in both images at equal pose/lighting/exposure."""
from pathlib import Path
import argparse,sys,hashlib,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def main():
 p=argparse.ArgumentParser()
 for x in ['r1','r2','r1code','report','sheet']:p.add_argument('--'+x,type=Path,required=True)
 a=p.parse_args();sys.path.insert(0,str(a.r1code));from measure_clay import pixel,gray
 def camera(directory):
  for name in directory.glob('camera-register-*.json'):
   d=json.loads(name.read_bytes())
   if 'eye'in d:return d['eye']
  raise FileNotFoundError(directory)
 f=camera(a.r1);c=camera(a.r2);keys=['camera_location','camera_target','height_m','lens_mm','resolution','samples_cap','denoise','normal_maps','geometry_modified_for_negative_control','sun_elevation_degrees']
 assert all(c[k]==f[k]for k in keys),(c,f)
 imgs=[Image.open(d/info['image']).convert('RGB')for d,info in [(a.r1,f),(a.r2,c)]];ims=[gray(x)for x in imgs];wh=imgs[0].size
 def projected(quad):return [tuple(x)for x in pixel(quad,c['camera_location'],c['camera_target'],c['lens_mm'],wh)]
 def strip(poly,tag):
  im=Image.new('L',wh);ImageDraw.Draw(im).polygon(projected(poly),fill=255);m=np.asarray(im)>0
  return m
 def ring(band):
  total=np.zeros((wh[1],wh[0]),bool)
  for cx,t,w,d in [(4.79,2.05,.62,.90),(6.02,1.65,.48,.50)]:
   for side in [-1,1]:
    for axis in ['x','forward']:
     if axis=='x':
      poly=[[cx+side*(w/2+u),t+v*d*.31,.0002]for u,v in [(band[0],-1),(band[1],-1),(band[1],1),(band[0],1)]]
     else:poly=[[cx+v*w*.31,t+side*(d/2+u),.0002]for u,v in [(band[0],-1),(band[1],-1),(band[1],1),(band[0],1)]]
     total|=strip(poly,axis)
  return total
 def stat(m):
  x,y=ims[0][m],ims[1][m];return {'registered_pixels':len(x),'R1_encoded_luminance_median_255':float(np.median(x)),'R2_encoded_luminance_median_255':float(np.median(y)),'median_abs_difference_255':float(np.median(np.abs(x-y))),'median_signed_delta_255':float(np.median(y-x))}
 tread=strip([[4.58,1.71,.0007],[4.99,1.71,.0007],[4.99,2.35,.0007],[4.58,2.35,.0007]],'control')
 result={'basis':'same 1.58m camera source CPU images, actual original and revised native meshes, no GPU assertion','camera_match':{k:c[k]for k in keys},'original_and_revised_sha256':[q['sha256']for q in [f,c]],'R1_zinc_now_scanned_asphalt_32_41mm':stat(ring((.032,.041))),'still_metal_9_15mm':stat(ring((.009,.015))),'unchanged_OEM_tread_center_lighting_control':stat(tread)}
 assert result['still_metal_9_15mm']['registered_pixels']>100 and result['R1_zinc_now_scanned_asphalt_32_41mm']['registered_pixels']>100
 a.report.write_text(json.dumps(result,indent=2)+'\n')
 size=(760,round(760*wh[1]/wh[0]));pad=15;head=46;cap=34;canvas=Image.new('RGB',(size[0]+2*pad,head+2*(size[1]+cap)+pad),(25,30,34));dr=ImageDraw.Draw(canvas)
 try:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19);bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
 except:font=bold=ImageFont.load_default()
 dr.text((pad,10),'Hollis utility lane | same 1.58 m camera',font=bold,fill=(245,244,240))
 for i,(im,label)in enumerate(zip(imgs,['R1 / wide zinc shoulder','R2 / narrower cast receiver + aggregate tie-in'])):
  y=head+i*(size[1]+cap);dr.text((pad,y),label,font=font,fill=(237,215,167));canvas.paste(im.resize(size,Image.Resampling.LANCZOS),(pad,y+cap-3))
 canvas.save(a.sheet,quality=94,subsampling=0);print(json.dumps(result,indent=2))
if __name__=='__main__':main()
