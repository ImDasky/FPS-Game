from pathlib import Path
from PIL import Image
import numpy as np,sys,json,hashlib
m=Path(__file__).resolve().parents[2];d=m/'corrected-plastic-review';old=m/'work/map001/assets/03/K-PLASTIC-004/r3';e=d/'evidence';h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
native=m/'run/home/data/godot/app_userdata/K004 original graphite rib optics';recv=m/'run/receiver-home/data/godot/app_userdata/K004 original graphite rib optics'
r4=json.loads((native/'native.json').read_text());rr=json.loads((recv/'receive.json').read_text())
print(r4.keys(),rr.keys())
def load(p):return json.loads(p.read_text())
def blob(p):return {'bytes':p.stat().st_size,'sha256':h(p)}
a=load(d/'previews/render-ledger.json');b=load(d/'receiver-previews/receiver-photo-ledger.json')
files={}
for pref,di in [('previews',a),('receiver-previews',b)]:
 for k,row in di.items():
  f=d/pref/(k+'.png');assert h(f)==row['sha'];files[str(f.relative_to(d))]=blob(f)
assert len(a)==10 and len(b)==2
for z in ['source/render.py','source/render_receiver.py','source/verified_corner_normals.py','source/validate_corrected_delivery.py','previews/corner-readback.json','previews/render-ledger.json','receiver-previews/hosted-corner-readback.json','receiver-previews/receiver-photo-ledger.json','evidence/optics-four-source.json','evidence/frozen-six-actual.jpg','evidence/corrected-optics-four-actual.jpg']:files[z]=blob(d/z)
def inp(pref,ledger):return {str((j.relative_to(m))):blob(j) for j in ledger if j.exists()}
native_comparisons={}
for fresh,oldname in [(native/'native.json','native-cold-compact.json'),(recv/'native.json','native-relocated-compact.json'),(recv/'receive.json','receiver-compact.json')]:
 o=old/'evidence'/oldname
 eq=load(fresh)==load(o)
 if not eq:
  # Historical compact may be a wrapper whose body contains the actual source report.
  prior=load(o);field=[k for k,v in prior.items() if v==load(fresh)];print(fresh.name,'cmp',field)
 native_comparisons[oldname]={'source':blob(fresh),'historical':blob(o),'json_equal':eq,'permitted_equal_field':field if not eq else None}
def diff(fi,fj,region):
 i=np.asarray(Image.open(fi)).astype('f');j=np.asarray(Image.open(fj)).astype('f');x0,y0,x1,y1=region;i=i[y0:y1,x0:x1,:3];j=j[y0:y1,x0:x1,:3];delta=(i-j)
 return {'roi_xyxy':region,'count_pixels':i.shape[0]*i.shape[1],'actual_mean_rgb8':np.mean(i,axis=(0,1)).tolist(),'control_mean_rgb8':np.mean(j,axis=(0,1)).tolist(),'median_abs_dif_rgb8':float(np.median(np.abs(delta))),'p95_abs_dif_rgb8':float(np.percentile(np.abs(delta),95)),'fraction_channels_abs_gt_2':float(np.mean(np.abs(delta)>2))}
def find(n):return next((d/'previews').glob(n+'-*.png'))
for a1,a2 in [('05','06'),('09','10')]:
 aa,bb=[a[k] for k in sorted(a) if k.startswith((a1+'-',a2+'-'))]
 for k in ['camera_position','seed','max_spp','fields','native_source_sha']:assert aa[k]==bb[k],(a1,k)
ds=[diff(find('05'),find('06'),(160,90,570,360)),diff(find('09'),find('10'),(265,138,630,322))]
nr=load(d/'previews/corner-readback.json')+load(d/'receiver-previews/hosted-corner-readback.json');assert all(z['corners_exceeding_limit']==0 for z in nr)
out={'id':'K-PLASTIC-004 R3 / corrected source-camera normal transfer','status':'VALIDATING, independent visual rereview separate; old 90 withdrawn and not inherited.','origin':'Unmodified native material/art source restored from Git, 6a1be85 and shared proof helper 8b62d94; display transfer correction only.','scope':'Actual 10 swatch and 2 installed Blender CPU source frames; detached Godot 4.8 import/ArrayMesh/material/threshold fit only, no Godot graphical frame, game placement or target-GPU/performance certification.','why':'Previous visual transfer produced ~4.69° p95 / 6.29° max. Smooth flags now assigned before split normals and checked against original per-corner normals after transfer.','native_comparisons':native_comparisons,'all_source_corner_results':nr,'matched_roughness_and_metal_control_measurements':ds,'actual_readbacks':inp('',[native/k for k in ['near-native.json','far-native.json','sphere-native.json','flat-native.json']]+[recv/k for k in ['receiver-near.json','receiver-far.json','strip65cm.json']]),'artifact_pins':files}
p=e/'corrected-run.json';p.write_text(json.dumps(out,indent=2)+'\n');print(h(p),p.stat().st_size,ds)
