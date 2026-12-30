# Preserve actual first raw JPEG ARM false-metallic source failure and correct only new atlas runtime ORM
# using existing canonical Elmsward physically dielectric runtime material role. Original B is not a measured metal channel.
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
p=Path(__file__).resolve().parent;r=p.parents[4]
a=r/'work/map001/assets/03/K-ARCHITECTURAL_TRIM_SHEET-004'
old=a/'draft01/native';new=a/'draft02-dielectric-role/native'
source_meta=json.loads((p/'actual-atlas-source-pixel-and-geometry-receipt.json').read_text())
assert source_meta['passed']==36 and source_meta['total']==40
assert all(x['passed'] or 'metallic channel' in x['check'] for x in source_meta['checks'])
pin=json.loads((p/'exact-existing-dielectric-runtime-orm-pin.json').read_text());f=r/pin['path'];b=f.read_bytes()
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin['sha']
orm=np.asarray(Image.open(f));raw=np.asarray(Image.open(r/'work/map001/assets/03/K-STONE-004/r1/licensed/slab_tiles_arm_2k.jpg'))
assert np.array_equal(orm[:,:,:2],raw[:,:,:2]) and not orm[:,:,2].any()
wrong=np.asarray(Image.open(old/'TEX_URB_SlateThresholdTrimAtlas_ORM_004.png'))
correct=np.zeros_like(wrong)
checks=[];rows=[]
def gate(k,v,d=None):checks.append({'check':k,'pass':bool(v),'observed':d})
for row in source_meta['regions']:
 x,y,X,Y=row['original_stock_crop_xyxy'];x0,y0,x1,y1=row['content_xyxy'];a0,b0=row['band_y'];W,H=X-x,Y-y
 ref=orm[y:Y,x:X]
 ix=np.clip(np.arange(512)-x0,0,W-1);iy=np.clip(np.arange(a0,b0)-y0,0,H-1)
 correct[a0:b0]=ref[iy[:,None],ix[None,:]]
 neg=wrong[y0:y1,x0:x1,2]
 gate(row['region']+' exact existing dielectric ORM AO/Rough byte identity and active B=0 against genuine raw negative',np.array_equal(correct[a0:b0,:,:2],wrong[a0:b0,:,:2]) and not correct[a0:b0,:,2].any() and np.any(neg>0),[int(neg.max()),int((neg>0).sum()),int(neg.size)])
 rows.append({'region':row['region'],'raw_false_metal_pixels':int((neg>0).sum()),'raw_false_metal_max':int(neg.max()),'active_orm_b_max':int(correct[a0:b0,:,2].max())})
q=new/'TEX_URB_SlateThresholdTrimAtlas_ORM_Dielectric_004.png';Image.fromarray(correct).save(q,optimize=True)
gate('active dielectric texture changes only B; exact original failed raw atlas and all other source-first source geometry/maps retained',np.array_equal(wrong[:,:,:2],correct[:,:,:2]) and not correct[:,:,2].any())
report={'scope':'Existing canonical source native physically dielectric ORM corrects raw JPEG B contamination. No fabricated color or roughness change; source first raw candidate retained exact. Source geometry/height/normal/color unchanged; no optical claim.','original_raw_failing_orm_sha256':hashlib.sha256((old/'TEX_URB_SlateThresholdTrimAtlas_ORM_004.png').read_bytes()).hexdigest(),'active_orm_sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'raw_source_gate_failure_preserved':[36,40],'raw_source_full_B_nonzero_pixels':int((raw[:,:,2]>0).sum()),'raw_source_full_B_max':int(raw[:,:,2].max()),'original_canonical_runtime_source_pin':pin,'rows':rows,'checks':checks,'passed':sum(x['pass']for x in checks),'total':len(checks)}
(p/'actual-dielectric-orm-correction.json').write_text(json.dumps(report,indent=2)+'\n')
print('ACTUAL DIELECTRIC ROLE',report['passed'],report['total'],rows)
raise SystemExit(0 if report['passed']==report['total']else 1)
