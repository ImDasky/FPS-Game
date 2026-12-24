#!/usr/bin/env python3
"""Verify seven native-derived render records, quantify physical direction witnessed in the real flats, and make a contact sheet from genuine unamplified frames only."""
from pathlib import Path
import hashlib,json,sys
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial.transform import Rotation
D=Path(sys.argv[1]);P=D/'preview'/'final';out=D/'evidence'/'final-visual-review.json'
H=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();ledger=json.loads((P/'render-ledger.json').read_text());keys=sorted(ledger);assert len(keys)==7
for n,r in ledger.items():assert H(P/(n+'.png'))==r['sha256']
for key in ('render_samples_max','seed','actual_ortho_width_m','camera_world','camera_quaternion','world_strength','lights','pbr_sha256','engine_data_sha256'):
 for k in keys[2:4]:assert ledger[keys[1]][key]==ledger[k][key],(k,key)
def arr(i):return np.asarray(Image.open(P/(keys[i-1]+'.png')).convert('RGB'),float)
base=arr(3)
def sense(i):
 # Same central-lower portion of the unbroken local face. In image coordinates y goes down. Excludes the sharp mouth.
 res=(arr(i)-base).mean(axis=-1);crop=res[280:395,85:582]
 x=gaussian_filter(crop,sigma=2.,order=(0,1));y=gaussian_filter(crop,sigma=2.,order=(1,0));T=np.array([[(x*x).mean(),(x*y).mean()],[(x*y).mean(),(y*y).mean()]]);eig,v=np.linalg.eigh(T);along=v[:,0]
 return {'roi_xyxy':[85,280,582,395],'mean_abs_rgb8_luminance':float(np.abs(crop).mean()),'streak_bearing_screen_deg_mod180':float(np.degrees(np.arctan2(along[1],along[0]))%180),'gradient_eigen_ratio':float(eig[1]/max(eig[0],1e-12))}
q=np.array(ledger[keys[1]]['camera_quaternion']);mx=Rotation.from_quat(q[[1,2,3,0]]).as_matrix();right,up=mx[:,0],mx[:,1]
pred={n:float(np.degrees(np.arctan2(-np.dot(axis,up),np.dot(axis,right)))%180) for n,axis in [('u_world_right',[1,0,0]),('v_world_back',[0,1,0])]}
actual=sense(2);across=sense(4)
def d(a,b):return float(abs((a-b+90)%180-90))
r={'id':'K-PLASTIC-003','stage':'Original adopted matte-satin mould transfer, optimized pigment, final cold native mesh/material-derived actual Cycles CPU frames','frame_pins':{n:v['sha256'] for n,v in sorted(ledger.items())},'sameness':'02/03/04 same orthographic 26mm view, cameras, lights, source pigment, pixel dimensions and render sampling; 03 removes documented microscopic roughness and normal fields; 04 consumes orthogonal original-native UV chart with original native positions AND normals frozen.','ROI_directionality':'Physical tangent axes are perpendicular IN SURFACE SPACE, not necessarily perpendicular in a grazing projection. Measured structure-tensor orientation on same image region of optical residual vs flat control; never assume image carries a perfect 90-degree angle.','predicted_chart_axis_bearings_on_horizontal_surface_deg':pred,'original_active_minus_smooth':actual,'cross_axis_minus_smooth':across,'absolute_axis_bearing_error':{'original':d(pred['u_world_right'],actual['streak_bearing_screen_deg_mod180']),'cross':d(pred['v_world_back'],across['streak_bearing_screen_deg_mod180'])},'scope_limit':'Metric technical and optical evidence is not a blind aesthetic rubric, native framebuffer, VRAM or game target performance.'};out.write_text(json.dumps(r,indent=2)+'\n')
c=Image.new('RGB',(1080,902),'#1c2424');dr=ImageDraw.Draw(c)
def font(size,bold=False):
 try:return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size)
 except OSError:return ImageFont.load_default()
def label(x,y,t,size,color='#f0f0e5',bold=False):dr.text((x,y),t,font=font(size,bold),fill=color)
def tile(i,box,line,sub):
 x,y,w,h=box;im=Image.open(P/(keys[i-1]+'.png')).convert('RGB');im.thumbnail((w,h),Image.Resampling.LANCZOS);dr.rectangle([x,y,x+w,y+h],fill='#2a3231');c.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2));label(x,y+h+9,line,19,bold=True);label(x,y+h+37,sub,15,'#bac7bd')
label(24,15,'MAP 001  /  SURFACE LIBRARY',16,'#c3d4a9',True);label(24,40,'Service ivory · molded hard polymer',34,bold=True);label(24,90,'One original material on a 71 mm test cover. The tool lay lives in the surface, not a painted scratch.',17,'#d1d7cc')
tile(1,(24,131,505,255),'01 / Complete molded cover','Shaped recess, rolled edge and continuous return.')
tile(2,(550,131,505,255),'02 / At a grazing angle','Actual finish, 26 mm across the camera plane.')
tile(3,(24,486,505,255),'03 / Deliberate smooth control','Same pigment, geometry, light and camera as 02.')
tile(4,(550,486,505,255),'04 / Turn the material axis 90°','Same fixed object and camera; only the field rotates.')
dr.line((24,831,1055,831),fill='#40514c');label(24,850,'Actual Godot geometry and imported textures, rendered in Blender Cycles. Not an in-game screenshot.',16,'#d0d9ce')
c.save(D/'preview/K003-actual-review.webp',quality=90,method=6);print(r['absolute_axis_bearing_error'],H(D/'preview/K003-actual-review.webp'))
