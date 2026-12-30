"""Read producer's single existing derivative, compare against original in memory only."""
import bpy, numpy as np, hashlib,json,sys
from PIL import Image
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
source,derived,mapfile,out=map(Path,args)
gate=json.loads(mapfile.read_text()); records=[]; N=2048
names={'diff':'basecolor_sRGB','nor_gl':'normalGL','rough':'roughness','ao':'AO','disp':'height_source16'}
orig={r['role']:r for r in gate['originals_verified'] if 'role' in r}
original_by_file={Path(r['repository_path']).name:r for r in gate['originals_verified']}
for role,derivename in names.items():
 p=source/f'distressed_painted_planks_{role}_2k.exr'
 dp=derived/f'distressed_painted_planks_{derivename}_2k.png'
 b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()==original_by_file[p.name]['sha256']
 im=bpy.data.images.load(str(p),check_existing=False)
 assert tuple(im.size)==(N,N) and im.is_float
 im.colorspace_settings.name='Linear Rec.709' if role=='diff' else 'Non-Color'
 a=np.empty(N*N*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
 a=a.reshape(N,N,4)[::-1].astype(np.float64)
 assert np.isfinite(a).all()
 with Image.open(dp) as im2:
  image_meta={'mode':im2.mode,'size':list(im2.size)}
  q=np.asarray(im2)
 assert q.shape[:2]==(N,N)
 bit=16 if role=='disp' else 8
 den=(1<<bit)-1
 def expected(x): return np.rint(x*den).astype(np.uint16 if bit==16 else np.uint8)
 def sha(x): return hashlib.sha256(x.tobytes(order='C')).hexdigest()
 rec={'role':role,'original_file':p.name,'original_sha256':original_by_file[p.name]['sha256'],'derivative_file':dp.name,'derivative_sha256':hashlib.sha256(dp.read_bytes()).hexdigest(),'derivative_bytes':dp.stat().st_size,'file_decoded':image_meta,'decoded_format':str(q.dtype),'full_file_codes_sha256':sha(q)}
 if role=='diff':
  x=a[:,:,:3]; s=np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
  exp=expected(s); v=q/den
  inv=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
  rec.update({'exact_all_codes':bool(np.array_equal(q,exp)),'encoded_error_max':float(np.max(abs(v-s))),'inverse_linear_error_max':float(np.max(abs(inv-x)))})
  rec['pass']=rec['exact_all_codes'] and rec['encoded_error_max']<=.5/255 and rec['inverse_linear_error_max']<=.00357
 elif role=='nor_gl':
  xy=2*a[:,:,:2]-1; r2=np.sum(xy*xy,axis=-1)
  orig_v=np.concatenate([xy,np.sqrt(np.maximum(0,1-r2))[...,None]],axis=-1)
  qrg=q[:,:,:2]; rg_float=qrg.astype(np.float64)/den; xyq=2*rg_float-1; r2q=np.sum(xyq**2,axis=-1)
  qv=np.concatenate([xyq,np.sqrt(np.maximum(0,1-r2q))[...,None]],axis=-1)
  exp=expected(a[:,:,:2]); expb=expected((1+qv[:,:,2])/2)
  angles=np.degrees(np.arccos(np.clip(np.sum(orig_v*qv,axis=-1),-1,1)))
  orig_b=expected((1+orig_v[:,:,2])/2)
  rec.update({'exact_RG_nearest_codes':bool(np.array_equal(qrg,exp)),'DCC_B_exact_reconstruction_from_file_RG':bool(np.array_equal(q[:,:,2],expb)),
  'DCC_B_diff_vs_reconstruct_before_quantizing_RG_max_integer_codes':int(np.max(abs(q[:,:,2].astype(np.int16)-orig_b.astype(np.int16)))),
  'max_native_RG_error':float(np.max(abs(qrg/den-a[:,:,:2]))),'native_RG_angle_max_deg':float(np.max(angles)),'native_RG_angle_p95_deg':float(np.percentile(angles,95)),'quantized_XY_radius_above_1_count':int(np.count_nonzero(r2q>1)),
  'native_RG_codes_sha256':sha(qrg),'source_RGB_normalization_not_used':True})
  rec['pass']=rec['exact_RG_nearest_codes'] and rec['DCC_B_exact_reconstruction_from_file_RG'] and rec['max_native_RG_error']<=.5/255 and rec['native_RG_angle_max_deg']<=1.10 and rec['quantized_XY_radius_above_1_count']==0
 else:
  x=a[:,:,0]; y=np.clip(x,0,1); exp=expected(y)
  rec.update({'exact_all_codes':bool(np.array_equal(q,exp)),'clamp_below_zero':int(np.count_nonzero(x<0)),'clamp_above_one':int(np.count_nonzero(x>1)),'actual_max_clamp':float(np.max(abs(x-y))),
  'nearest_bounded_scalar_error':float(np.max(abs(q/den-y))),'true_source_bits_retained_in_file':bit})
  rec['pass']=bool(rec['exact_all_codes'] and rec['nearest_bounded_scalar_error']<=.5/den and (role!='disp' or q.dtype==np.uint16))
 records.append(rec); print(role,rec['pass'],flush=True)
report={'scope':'Independent actual existing file decode and exact nearest-code comparison against original provider decoded EXR, no recreated output texture or visual/GPU approval','predeclared_gate_sha256':hashlib.sha256(mapfile.read_bytes()).hexdigest(),'source_dcc':bpy.app.version_string,'roles':records,'pass_count':sum(r['pass'] for r in records),'total':len(records)}
out.write_text(json.dumps(report,indent=2)+'\n')
print(report['pass_count'],report['total'])
