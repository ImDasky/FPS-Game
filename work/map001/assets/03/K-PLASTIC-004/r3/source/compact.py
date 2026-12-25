#!/usr/bin/env python3
"""Explicit anisotropic Y compaction of a genuine periodic, longitudinally extruded material. Keep full-resolution construction, contact and source height available from author.py. No loss of U profile resolution."""
from pathlib import Path
import json,sys,numpy as np,hashlib
from PIL import Image
src,dst,rep=map(Path,sys.argv[1:4]);dst.mkdir(exist_ok=True,parents=True);rows={};H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for k in ('BaseColor','Surface','NormalGL_Micro','NormalGL_Far'):
 ii=next(src.glob('*_'+k+'.png'));A=np.array(Image.open(ii));h,w=A.shape[:2];hh={'BaseColor':h,'Surface':192,'NormalGL_Micro':96,'NormalGL_Far':96}[k];im=Image.fromarray(A).resize((w,hh),Image.Resampling.BOX) if hh!=h else Image.fromarray(A)
 path=dst/ii.name;im.save(path,optimize=True)
 # Every full-res texel center compared to cyclic bilinear reconstruction with exact destination UV. No clipped wrap seam.
 a=np.array(im,dtype=np.float32);v=(np.arange(h)+.5)*hh/h-.5;y=np.floor(v).astype(int);f=v-y;B=(1-f[:,None,None])*a[y%hh]+f[:,None,None]*a[(y+1)%hh]
 row={'source_sha':H(ii),'output_sha':H(path),'before_dimensions':[w,h],'after_dimensions':[w,hh],'bytes':path.stat().st_size}
 if k.startswith('Normal'):
  def slope(q):
   t=q.astype(float)/127.5-1;t[...,:2]*=.4 if k.endswith('Micro') else 1.;return t/np.linalg.norm(t,axis=-1)[...,None]
  c=slope(A);b=slope(B);g=np.rad2deg(np.arccos(np.clip((b*c).sum(-1),-1,1)));row['true_decode_angular_error_deg_median_p95_p99_max']=np.percentile(g,[50,95,99,100]).tolist()
 elif k=='Surface':
  err=abs(B-A);row['scalar_max_abs_rgb_code']=np.max(err,axis=(0,1)).tolist();row['scalar_G_p50_p95_p99_max']=np.percentile(err[...,1],[50,95,99,100]).tolist()
 else:row['source_bytes_preserved']=H(ii)==H(path)
 rows[k]=row
assert rows['BaseColor']['source_bytes_preserved'] and rows['NormalGL_Micro']['true_decode_angular_error_deg_median_p95_p99_max'][-1]<.25 and rows['NormalGL_Far']['true_decode_angular_error_deg_median_p95_p99_max'][-1]<.60 and rows['Surface']['scalar_G_p50_p95_p99_max'][-1]<1.26
rep.write_text(json.dumps({'id':'K-PLASTIC-004','change':'Only nearly translational Y on the raised-profile axis; X and full editable raw source remain full-resolution; no material retinting; lab data, no target GPU.', 'rows':rows},indent=2)+'\n')
