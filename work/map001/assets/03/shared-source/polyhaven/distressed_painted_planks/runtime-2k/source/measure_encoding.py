import bpy,numpy as np,io,json,time,sys,hashlib
from PIL import Image
from pathlib import Path
root=Path(__file__).resolve().parent
src=root.parent/'aldwych-photography-intake-1230/work/map001/assets/03/shared-source/polyhaven/distressed_painted_planks'
proof=json.loads((src/'intake.json').read_text())
expected={r['filename']:r['actual_sha256'] for r in proof['roles']}
def read(role):
 p=src/f'distressed_painted_planks_{role}_2k.exr'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==expected[p.name]
 im=bpy.data.images.load(str(p),check_existing=False)
 assert tuple(im.size)==(2048,2048) and im.is_float
 im.colorspace_settings.name='Linear Rec.709' if role=='diff' else 'Non-Color'
 a=np.empty((2048*2048*4,),np.float32);im.pixels.foreach_get(a)
 bpy.data.images.remove(im)
 a=np.flip(a.reshape(2048,2048,4),axis=0).copy() # source orientation top-origin for PNG/WebP
 assert np.isfinite(a).all()
 return a
def values(role,a):
 if role=='diff':
  assert np.all((a[...,:3]>=0)&(a[...,:3]<=1)) and np.all(a[...,3]==1)
  x=a[...,:3].astype(np.float64)
  return np.where(x<=.0031308,12.92*x,1.055*np.power(x,1/2.4)-.055)
 if role=='nor_gl':
  n=a[...,:3].astype(np.float64)*2-1;l=np.linalg.norm(n,axis=-1,keepdims=True);assert np.min(l)>0
  return (n/l+1)/2
 assert np.array_equal(a[...,0],a[...,1]) and np.array_equal(a[...,0],a[...,2])
 return np.clip(a[...,0].astype(np.float64),0,1)
res={}
for role in ['diff','nor_gl','rough','ao','disp']:
 a=read(role);v=values(role,a);q=np.rint(v*255).astype(np.uint8)
 formats={}
 for fmt,kwargs in [('PNG',{'compress_level':9,'optimize':False}),('WEBP',{'lossless':True,'method':6,'exact':True})]:
  if q.ndim==2 and fmt=='WEBP':
   continue # exact scalar channel format retained for native role
  st=time.monotonic();b=io.BytesIO()
  Image.fromarray(q).save(b,format=fmt,**kwargs)
  out=b.getvalue(); decoded=np.asarray(Image.open(io.BytesIO(out)))
  assert np.array_equal(q,decoded)
  formats[fmt+'8']={'bytes':len(out),'encode_s':time.monotonic()-st,'equal':True}
 if v.ndim==2:
  b=io.BytesIO();q16=np.rint(v*65535).astype(np.uint16);Image.fromarray(q16).save(b,format='PNG',compress_level=9)
  out=b.getvalue();decoded=np.asarray(Image.open(io.BytesIO(out)))
  assert np.array_equal(q16,decoded)
  formats['PNG16']={'bytes':len(out),'equal':True}
 res[role]=formats; print(role,formats,flush=True)
(root/'encoding-size-measurements.json').write_text(json.dumps({'scope':'In-memory encoding sizing only; no alternate derivative image bodies saved. Lossless codec exact q8/q16 bytes compared; quantization report and native import are separate.','roles':res},indent=2)+'\n')
