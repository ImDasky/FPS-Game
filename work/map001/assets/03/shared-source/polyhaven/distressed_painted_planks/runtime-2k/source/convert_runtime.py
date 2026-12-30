"""One deterministic shared 2K derivative; original official DWAA source untouched."""
import bpy, numpy as np, io, json, hashlib, time, sys
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert len(args)==2, 'usage -- exact_original_source_dir new_output_dir'
src=Path(args[0]).resolve()
out=Path(args[1]).resolve()
assert not out.exists() or not any(out.iterdir()),'Do not overwrite existing derivative'
out.mkdir(parents=True,exist_ok=True)
proof=json.loads((src/'intake.json').read_text())
expected={r['filename']:r['actual_sha256'] for r in proof['roles']}
N=2048; T=0.5/255+1e-8
source_records=[]; produced=[]
def metric(e):
 a=np.asarray(e,dtype=np.float64)
 return {'max':float(np.max(a)),'mean':float(np.mean(a)),'p95':float(np.percentile(a,95)),'p99':float(np.percentile(a,99))}
def read(role):
 p=src/f'distressed_painted_planks_{role}_2k.exr'
 b=p.read_bytes(); sha=hashlib.sha256(b).hexdigest()
 assert sha==expected[p.name],f'raw original SHA mismatch {role}'
 im=bpy.data.images.load(str(p),check_existing=False)
 assert tuple(im.size)==(N,N) and im.is_float
 initial=im.colorspace_settings.name
 im.colorspace_settings.name='Linear Rec.709' if role=='diff' else 'Non-Color'
 a=np.empty((N*N*4,),np.float32);im.pixels.foreach_get(a)
 effective=im.colorspace_settings.name
 bpy.data.images.remove(im)
 a=np.flip(a.reshape(N,N,4),axis=0).copy() # source decoder bottom origin -> output top origin
 assert np.isfinite(a).all()
 return a,{'source_filename':p.name,'source_sha256':sha,'source_bytes':len(b),'initial_decoded_color_space':initial,'explicit_decoded_role_color_space':effective,'top_origin':True,'source_min_RGBA':np.min(a,axis=(0,1)).tolist(),'source_max_RGBA':np.max(a,axis=(0,1)).tolist()}
def enc(v,bits):
 return np.rint(v*((1<<bits)-1)).astype(np.uint8 if bits==8 else np.uint16)
def write(role,name,q,info):
 p=out/name
 assert q.shape[:2]==(N,N)
 buff=io.BytesIO();Image.fromarray(q).save(buff,format='PNG',compress_level=9,optimize=False)
 b=buff.getvalue();d=np.asarray(Image.open(io.BytesIO(b)))
 assert np.array_equal(d,q),role
 assert not p.exists()
 p.write_bytes(b); assert p.read_bytes()==b
 info.update({'role':role,'runtime_filename':name,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'width_height_px':[N,N],'png_bit_depth':q.dtype.itemsize*8,'data_channels':1 if q.ndim==2 else q.shape[-1],'actual_png_reopen_codes_exact':True,'expected_native_base_codes_sha256':hashlib.sha256(q.tobytes(order='C')).hexdigest(),'expected_code_shape':list(q.shape),'lossless_file_codec':True,'actual_source_values_changed_by':info['transform']})
 produced.append(info);print(role,name,len(b),info.get('representation_error'),flush=True)
for role in ['diff','nor_gl','rough','ao','disp']:
 started=time.monotonic()
 a,info=read(role)
 if role=='diff':
  x=a[...,:3].astype(np.float64);assert np.all((x>=0)&(x<=1)) and np.all(a[...,3]==1)
  s=np.where(x<=.0031308,12.92*x,1.055*np.power(x,1/2.4)-.055)
  q=enc(s,8);s2=q.astype(np.float64)/255
  x2=np.where(s2<=.04045,s2/12.92,np.power((s2+.055)/1.055,2.4))
  e=metric(np.abs(s2-s)); e_linear=metric(np.abs(x2-x))
  assert e['max']<=T and e_linear['max']<=.0036
  info.update({'transform':'Linear Rec.709 source to IEC sRGB OETF (no exposure/tonemap, no resize, round-nearest 8bit), opaque A=1 removed only. Source raw DWAA original preserved.','representation_error':{'sRGB_encoded':e,'linear_after_inverse_EOTF':e_linear},'frozen_limits':{'sRGB_max':T,'linear_max':.0036},'runtime_role':'sRGB color sampler only'})
  write(role,'distressed_painted_planks_basecolor_sRGB_2k.png',q,info)
 elif role=='nor_gl':
  rg=a[...,:2].astype(np.float64);assert np.all((rg>=0)&(rg<=1))
  xy=rg*2-1; r2=np.sum(xy*xy,axis=-1); assert r2.max()<=1
  ref=np.concatenate((xy,np.sqrt(1-r2)[...,None]),axis=-1)
  qrg=enc(rg,8); rg2=qrg.astype(np.float64)/255;xy2=rg2*2-1;r22=np.sum(xy2*xy2,axis=-1);assert r22.max()<=1
  v2=np.concatenate((xy2,np.sqrt(1-r22)[...,None]),axis=-1)
  qz=enc((v2[...,2]+1)/2,8)
  q=np.dstack((qrg,qz))
  # compare positive hemisphere native reconstruction of original RG vs quantized native RG.
  dot=np.clip(np.sum(ref*v2,axis=-1),-1,1)
  angle_d=np.rad2deg(np.arccos(dot))
  e=metric(np.abs(rg2-rg));eang=metric(angle_d)
  assert e['max']<=T and eang['max']<=1.1
  # independent known-bad control: naïve XYZ normalize before preserving native original XY.
  raw=a[...,:3].astype(np.float64)*2-1;raw_len=np.linalg.norm(raw,axis=-1)
  naive=raw/raw_len[...,None];nxy=naive[...,:2];nr2=np.sum(nxy*nxy,axis=-1)
  nref=np.concatenate((nxy,np.sqrt(np.clip(1-nr2,0,None))[...,None]),axis=-1)
  bad_ang=metric(np.rad2deg(np.arccos(np.clip(np.sum(ref*nref,axis=-1),-1,1))))
  assert bad_ang['max']>10 and bad_ang['p95']>1.1
  source_b_delta=metric(np.abs((ref[...,2]+1)/2-a[...,2]))
  info.update({'transform':'Preserve valid original RG data, no Y flip, normalize decoded tangent vector by positive hemisphere Z reconstruction from retained XY (not by blindly renormalizing defective RGB); independently rebuild B from rounded RG for DCC. Nearest 8bit, no resize, no gamma on data.','representation_error':{'encoded_RG':e,'native_RG_reconstructed_degrees':eang,'raw_source_B_vs_correct_positive_hemisphere_B':source_b_delta},'source_raw_B_over_one_count':int(np.count_nonzero(a[...,2]>1)),'source_xy_max_radius':float(np.sqrt(r2.max())),'native_quantized_xy_max_radius':float(np.sqrt(r22.max())),'known_bad_naive_XYZ_norm_native_angle_degrees':bad_ang,'frozen_limits':{'encoded_RG_max':T,'native_angle_max_deg':1.10},'runtime_role':'OpenGL Y+ tangent normal map, linear data; shader RG hemisphere reconstruction; no normal-y inversion'})
  write(role,'distressed_painted_planks_normalGL_2k.png',q,info)
 else:
  assert np.array_equal(a[...,0],a[...,1]) and np.array_equal(a[...,0],a[...,2])
  raw=a[...,0].astype(np.float64)
  v=np.clip(raw,0,1);clamp=np.abs(raw-v)
  b=16 if role=='disp' else 8
  q=enc(v,b); e=metric(np.abs(q.astype(np.float64)/((1<<b)-1)-v))
  lim=.5/((1<<b)-1)+1e-8
  assert e['max']<=lim
  counts={'below_zero':int(np.count_nonzero(raw<0)),'above_one':int(np.count_nonzero(raw>1))}
  info.update({'transform':f'Non-Color scalar, physically necessary clamp [0,1] only, no gamma/no min-max stretch, round-nearest {b}bit.','clamp_pixel_counts':counts,'max_clamp_delta':float(np.max(clamp)),'representation_error':{'bounded_scalar':e},'frozen_limits':{'quantization_max':lim},'runtime_role':'source-side 16bit optical height reference ONLY, do not bind or infer physical displacement' if role=='disp' else 'linear dielectric roughness' if role=='rough' else 'linear ambient occlusion'})
  name={'rough':'distressed_painted_planks_roughness_2k.png','ao':'distressed_painted_planks_AO_2k.png','disp':'distressed_painted_planks_height_source16_2k.png'}[role]
  write(role,name,q,info)
 produced[-1]['role_end_to_end_seconds']=time.monotonic()-started
total=sum(x['bytes'] for x in produced)
assert total<12_000_000, f'derivative texture bodies exceed cap {total}'
(out/'conversion.json').write_text(json.dumps({'scope':'Shared native-compatible runtime-role derivative (4 textures + source-only height). Exact existing provider DWAA original bytes locked; 2K no resize, no new donor, no master geometry or preview. File codec lossless, actual quantization and normal reconstruction documented; not claim uncompressed original or complete quality gate.','tools':{'blender':bpy.app.version_string,'numpy':np.__version__,'pillow':Image.__version__ if hasattr(Image,'__version__') else __import__('PIL').__version__},'source_original_native_import_failure':'Godot 4.8 TinyEXR unsupported DWAA; verified actual 0/5.','frozen_preconditions':'All source roles 2048 square and same exact input hashes; full per-pixel finite; original RG disk validity; native quantization max 1.1 degrees independently measured and agreed before output. Wrong XYZ normalization must fail.','roles':produced,'texture_body_bytes':total,'source_runtime_material_status':'Native import and exact root publication pending. No material assigned to Aldwych.'},indent=2)+'\n')
print('TOTAL',total,flush=True)
