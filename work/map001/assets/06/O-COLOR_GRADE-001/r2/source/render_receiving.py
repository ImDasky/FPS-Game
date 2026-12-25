"""Diagnostic only. Apply actual native GradientTexture1D data at the tagged Compatibility shader's SDR point to saved original project renders. Not a game framebuffer."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];maps=r.parents[1];out=r/'previews';out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
lutp=r/'evidence/primary-native-lut.json';lut=np.array(json.loads(lutp.read_text())['texels_rgb'])
assert np.array_equal(lut,np.array(json.loads((r/'evidence/relocated-native-lut.json').read_text())['texels_rgb'])) and lut.shape==(512,3)
native=json.loads((r/'evidence/primary-native.json').read_text());assert native['result']=='NATIVE_LUT_AND_COPY_PASS' and native['native_source_image_SHA256']=='3a43aa11b5fd28c8e0d003598d1e733b40c7a570a4c70466fe1743d2861a42ab'
# GL normalized coordinate with clamp-to-edge and linear filtering: endpoints bound to first and last texel centers.
def grade(rgb):
 norm=np.asarray(rgb,dtype=float)/255;coords=np.clip(norm*len(lut)-.5,0,len(lut)-1);lo=np.floor(coords).astype(int);hi=np.minimum(lo+1,len(lut)-1);frac=coords-lo
 ids=np.indices(lo.shape)[-1];return np.uint8(np.rint(np.clip(lut[lo,ids]*(1-frac)+lut[hi,ids]*frac,0,1)*255))
def met(a,b):
 d=b.astype('int16')-a.astype('int16');v=d.max(axis=-1)-d.min(axis=-1);lum=a@np.array([.2126,.7152,.0722]);res={}
 for name,mask in [('shadow<64',lum<64),('midtone64-178',(lum>=64)&(lum<=178)),('highlight>178',lum>178)]:
  if mask.sum():res[name]={'pixels':int(mask.sum()),'mean_R_G_B_delta_codes':np.round(d[mask].mean(axis=0),3).tolist(),'largest_abs_delta':int(abs(d[mask]).max())}
 return {'pixels':int(np.prod(a.shape[:2])),'changed_pixels':int(np.any(d!=0,axis=2).sum()),'max_abs_rgb_delta':int(abs(d).max()),'median_abs_rgb_delta':float(np.median(abs(d))),'max_added_chroma_spread_rgb_code':int(v.max()),'newly_pinned_dark_or_white_channels':int(((a!=0)&(b==0)).sum()+((a!=255)&(b==255)).sum()),'input_and_output_dark_endpoint_channels':[int((a==0).sum()),int((b==0).sum())],'input_and_output_white_endpoint_channels':[int((a==255).sum()),int((b==255).sum())],'bands':res}
ff='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';big=ImageFont.truetype(ff,22);small=ImageFont.truetype(ff,16);t=Image.new('RGB',(1196,912),(19,21,22));d=ImageDraw.Draw(t)
d.text((16,7),'O-COLOR_GRADE-001   |   Restrained SDR courtyard grade',font=big,fill='white');d.text((16,43),'Original source plate',font=small,fill='#dce0e1');d.text((603,43),'Same plate with exact 512-texel Godot LUT',font=small,fill='#dce0e1')
cases=[('lower-courtyard',r.parent/'O-FOG-002/previews/01-actual-original-court-off.png','f2cae6a6e2e890332d42ea544e944dbf260736c4464c9ac1871c2fc59e10295e','Recovered courtyard / fog disabled'),('awning',maps/'recovery/agent02/awning/proof/plates/mounted.png','c1c848d46f9fce3d2c640b1cbb0378d73486b160eba9e0fa09319907e459606a','Tallo awning / mounted on the recovered façade')]
measure=[]
for j,(key,p,pin,label) in enumerate(cases):
 assert sha(p)==pin,(p,sha(p));im=Image.open(p).convert('RGB');a=np.asarray(im);b=grade(a);p2=out/(key+'-graded-actual-lut.png');i2=Image.fromarray(b);i2.save(p2,optimize=True)
 v=met(a,b);assert v['newly_pinned_dark_or_white_channels']==0 and v['max_abs_rgb_delta']<=8
 y=72+j*393;d.text((16,y),label,font=small,fill='#b9c9cb')
 for i,img in enumerate([im,i2]):
  img=img.copy();img.thumbnail((572,340),Image.Resampling.LANCZOS);t.paste(img,(16+i*588+(572-img.width)//2,y+25+(340-img.height)//2))
 measure.append({'reference_asset':key,'original_file':str(p.relative_to(maps)),'original_SHA256':pin,'input_size':im.size,'graded_image':p2.name,'graded_image_SHA256':sha(p2),'measured_SDR_codes':v})
d.text((16,867),'Actual Blender CPU source plates; identical pixels before the LUT. This is not a native GPU or game capture.',font=small,fill='#c7cecf')
s=out/'SDR-grade-courtyard-and-facade.jpg';t.save(s,quality=83,optimize=True)
# Full neutral scale diagnostic in native scalar code domain with actual texel/midtone wedges, no false-color or amplified transforms in each asset preview.
ramp=np.tile(np.arange(256,dtype='uint8')[None,:,None],(1,1,3));g=grade(ramp);delta=(g.astype('int16')-ramp.astype('int16'))[0]
stats={'asset':'O-COLOR_GRADE-001','scope':'CPU normalized linear clamp sampler of actual Godot generated GradientTexture1D on real Blender source SDR frames. Not native GPU/compositor/Filmic comparison, not grading different renders or a source HDR image.','native_source_RGBAF_image_SHA256':native['native_source_image_SHA256'],'native_lut_numeric_file_SHA256':sha(lutp),'shader_reference':'https://github.com/godotengine/godot/blob/4.8-stable/drivers/gles3/shaders/effects/post.glsl#L68-L82','stage_reference':'https://github.com/godotengine/godot/blob/4.8-stable/drivers/gles3/shaders/effects/post.glsl#L146-L177','cases':measure,'neutral_sweep_values_at_8bit_encoded_positions':{str(k):g[0,k].tolist()for k in [0,5,12,18,30,45,65,100,127,165,195,220,240,250,255]},'neutral_sweep_most_abs_change':int(abs(delta).max()),'endpoint_clip_new_channels':int((((ramp>0)&(g==0))|((ramp<255)&(g==255))).sum()),'contact_sheet':{'name':s.name,'bytes':s.stat().st_size,'sha256':sha(s)}}
(r/'evidence/actual-sdr-receiving.json').write_text(json.dumps(stats,indent=2)+'\n')
print(json.dumps([a['measured_SDR_codes'] for a in measure]));print(sha(s))
