"""Measure raw paired native PNGs and metadata, not denoised thumbnails or annotations."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
P=argparse.ArgumentParser();P.add_argument('--r1',type=Path,required=True);P.add_argument('--r2',type=Path,required=True);P.add_argument('--out',type=Path,required=True)
a=P.parse_args();assert not a.out.exists()
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def read(d,k):
 f=d/('site-right-'+k+'.png');j=json.loads((d/('site-right-'+k+'.json')).read_text());assert sha(f)==j['png_sha256'];im=np.asarray(Image.open(f).convert('RGB')).astype(np.int16);return j,im
stock,x=read(a.r1,'stock');r1,y=read(a.r1,'trial');unchanged,x2=read(a.r2,'stock');r2,z=read(a.r2,'trial')
assert all(i['settings']==stock['settings'] for i in [r1,unchanged,r2]) and x.shape==(600,960,3)
assert stock['png_sha256']==unchanged['png_sha256'] and np.array_equal(x,x2)
roi=np.zeros(x.shape[:2],dtype=bool);roi[248:348,458:495]=True
controls=np.zeros_like(roi);controls[39:367,200:392]=True
def stat(v):
 return dict(total_pixels=int(v.size),above_3=int((v>3).sum()),above_12=int((v>12).sum()),mean_max_channel_delta=round(float(np.mean(v)),5),max_delta=int(v.max()))
def compare(m,n):
 D=np.abs(m-n).max(2);return dict(full=stat(D),roi=stat(D[roi]),outside_roi=stat(D[~roi]),box_region=stat(D[controls]))
def displ(a,b):
 d=[float(np.linalg.norm(np.array(p['hit'])-q['hit'])*1000) for p,q in zip(a['ray_samples'],b['ray_samples'])]
 return dict(tested=len(d),over_0_05_mm=sum(k>.05 for k in d),max_mm=round(max(d),4))
rows={k:dict(source_scene=j['source_blend_sha256'],native_png=j['png_sha256'],resolution=j['settings']['resolution']) for k,j in [('stock',stock),('r1',r1),('r2',r2)]}
r=dict(captures=rows,settings=stock['settings'],stock_reused=unchanged.get('reused_unchanged_native_control'),region_bounds_half_open=dict(target=[458,248,495,348],control_box=[200,39,392,367]),channel_metric='Per pixel maximum absolute difference across encoded RGB8 channels; thresholds strict greater-than. ROI deliberately generous (37 by 100 px).',
  stock_to_r1=compare(x,y),stock_to_r2=compare(x,z),r1_to_r2=compare(y,z),right_camera_sample_first_hit=dict(stock_vs_r1=displ(stock,r1),stock_vs_r2=displ(stock,r2)),
  interpretation='A local geometry change did not yield pixel identity across the otherwise unchanged full receiver. Small off-target differences may be consistent with indirect lighting or sampling, but are not attributed without an additional seeded/light control. These metadata and sampled distances do not imply equal visual quality to the brick, gameplay or engine validation.')
a.out.write_text(json.dumps(r,indent=2));print(json.dumps(r['stock_to_r2'],indent=2))
