"""Register an interior receiver coupon in the two actual same-camera CPU frames. Measured pixels are image evidence, not native geometry or future performance."""
from pathlib import Path
import json,argparse,hashlib,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def pixel(points,loc,target,mm,wh):
 p=np.asarray(points);pos=np.asarray(loc);D=np.array(target)-pos;D=D/np.linalg.norm(D);R=np.cross(D,[0,0,1]);R/=np.linalg.norm(R);U=np.cross(R,D);v=p-pos;f=wh[0]*mm/36.;d=v@D;return np.c_[wh[0]/2+f*(v@R)/d,wh[1]/2-f*(v@U)/d]
def gray(im):
 x=np.asarray(im.convert('RGB'),float);return x@np.array([.2126,.7152,.0722])
def main():
 p=argparse.ArgumentParser();p.add_argument('--dir',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();cam=json.load(open(next(a.dir.glob('camera-register-eye*'))));h0=cam['clay'];h1=cam['control'];assert h0['camera_location']==h1['camera_location']and h0['camera_target']==h1['camera_target']and h0['lens_mm']==h1['lens_mm']and not h0['normal_maps']and not h1['normal_maps']and h1['geometry_modified_for_negative_control']
 real=Image.open(a.dir/h0['image']).convert('RGB');flat=Image.open(a.dir/h1['image']).convert('RGB');assert real.size==flat.size
 poly=[[4.58,1.71,.0007],[4.99,1.71,.0007],[4.99,2.35,.0007],[4.58,2.35,.0007]];nxy=pixel(poly,h0['camera_location'],h0['camera_target'],h0['lens_mm'],real.size);mask=Image.new('L',real.size);ImageDraw.Draw(mask).polygon(list(map(tuple,nxy)),fill=255);mask=np.asarray(mask)>0
 x,y=gray(real)[mask],gray(flat)[mask];v=np.abs(x-y);result={'scope':'original native-mesh Cycles clay vs actual geometry-flattened control; color-managed 8-bit luma, not a GPU shader comparison','registered_world_quad_metres':poly,'actual_projected_pixel_corners':nxy.tolist(),'matched_camera_height_m':h0['height_m'],'checked_pixels':len(x),'clay_luma_std_255':float(x.std()),'flat_luma_std_255':float(y.std()),'median_absolute_delta_255':float(np.median(v)),'percent_over_3_luma':float((v>3).mean()*100),'source_sha256':[h0['sha256'],h1['sha256']]}
 assert result['checked_pixels']>5000 and result['clay_luma_std_255']>result['flat_luma_std_255'];a.report.write_text(json.dumps(result,indent=2)+'\n');print(result['checked_pixels'],result['clay_luma_std_255'],result['flat_luma_std_255'],result['percent_over_3_luma'])
if __name__=='__main__':main()
