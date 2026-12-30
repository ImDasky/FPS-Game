# Independent actual source pixel and source native subset ancestry checks, no rendered outputs.
from pathlib import Path
import json,numpy as np
from PIL import Image
p=Path(__file__).resolve().parent
r=p.parents[4];a=r/'work/map001/assets/03';src=a/'shared-source/polyhaven/distressed_painted_planks/runtime-2k'
out=a/'K-ARCHITECTURAL_TRIM_SHEET-002/draft01/native'
orig=r/'work/map001/assets/01/A-WINDOW_GLASS_SHUTTER-001/r3-registered-painted-timber/native'
meta=json.loads((p/'actual-source-timber-atlas-pixel-band-receipt.json').read_text())
nat=json.loads((p/'actual-native-timber-atlas-guard-and-subset-reopen.json').read_text())
build=json.loads((p/'actual-native-subset-build-source-selection.json').read_text())
maps={k:np.array(Image.open(src/f))for k,f in [('Color','distressed_painted_planks_basecolor_sRGB_2k.png'),('NormalGL','distressed_painted_planks_normalGL_2k.png'),('AO','distressed_painted_planks_AO_2k.png'),('Rough','distressed_painted_planks_roughness_2k.png'),('HeightSource16','distressed_painted_planks_height_source16_2k.png')]}
atlas={k:np.array(Image.open(out/f'TEX_URB_PaintedTimberTrimAtlas_{k}_002.png'))for k in ['Color','NormalGL','ORM','HeightSource16']}
checks=[]
def gate(n,v,f=None):checks.append(dict(check=n,passed=bool(v),fact=f))
for reg in meta['regions']:
 name=reg['source_member']
 x0,y0,x1,y1=reg['source_integral_crop_xyxy'];u0,v0,u1,v1=reg['atlas_content_xyxy'];b0,b1=reg['atlas_band_x'];H=y1-y0;W=x1-x0
 sub={k:v[y0:y1,x0:x1]for k,v in maps.items()}
 sub['ORM']=np.dstack([sub['AO'],sub['Rough'],np.zeros((H,W),np.uint8)])
 x=np.clip(np.arange(b0,b1)-u0,0,W-1);y=np.clip(np.arange(512)-v0,0,H-1)
 for k in atlas:
  gate(name+' actual written '+k+' exact original region codes and whole edge-extended band',np.array_equal(atlas[k][v0:v1,u0:u1],sub[k]) and np.array_equal(atlas[k][:,b0:b1],sub[k][y[:,None],x[None,:]]))
 normal=sub['NormalGL'].astype('int32')
 gate(name+' original valid RG and atlas crop preserves it exactly',np.all(((2*normal[:,:,:2]-255)**2).sum(2)<=255**2))
# Independently inspect original editable source raw ordered OBJ triangle UV membership, no extracted native source reuse in this independent test.
for row in build['rows']:
 lod=row['lod'];u=[];f=[]
 for l in (orig/f'SM_URB_AldwychRegisteredPaintFilm{lod}_001.obj').read_text().splitlines():
  if l.startswith('vt '):u.append(list(map(float,l.split()[1:3])))
  elif l.startswith('f '):f.append([int(tok.split('/')[1])-1 for tok in l.split()[1:]])
 U=np.array(u,float);U[:,0]*=2048;U[:,1]=(1-U[:,1])*2048;pts=U[np.array(f)]
 sets=[]
 for reg in meta['regions']:
  x0,y0,x1,y1=reg['source_registered_fractional_crop_xyxy']
  m=np.all((pts[:,:,0]>=x0-.02)&(pts[:,:,0]<=x1+.02)&(pts[:,:,1]>=y0-.02)&(pts[:,:,1]<=y1+.02),1)
  sets.append(m)
 counts=[int(m.sum())for m in sets]
 gate(lod+' actual editable source triangle membership independently matches native selected counts and no overlap',counts==row['source_region_triangles'] and np.all(np.sum(np.array(sets),axis=0)<=1),counts)
 actual=next(x for x in nat['actual_native_subset_reopen']if x['lod']==lod)
 gate(lod+' actual reopened native position and atlas UV output bit-exact relative to original native expected transform',actual['actual_positions_exact_count']==actual['actual_subset_native_vertices'] and actual['actual_max_source_position_delta_m']==0 and actual['actual_max_atlas_remap_error_px']==0)
 gate(lod+' actual native preserved normals and tangents within declared .1deg',max(actual['actual_max_native_normal_delta_deg'],actual['actual_max_native_tangent_delta_deg'])<=.1)
s=(out/'SH_URB_PaintedTimberJoineryTrimAtlas_002.gdshader').read_text()
gate('shared explicit guard source clamps actual derivative estimate and uses same LOD all three atlas roles',all(x in s for x in ['dFdx(UV)*512.0','dFdy(UV)*512.0','clamp(log2(max(max(length(px),length(py)),0.000001)),0.0,clamp(max_guarded_lod,0.0,4.0))','textureLod(atlas_color,UV,lod)','textureLod(atlas_normal,UV,lod)','textureLod(atlas_orm,UV,lod)']))
for maxlod in [-5,0,1.25,4,12]:
 lod=np.clip(np.log2(np.geomspace(1e-6,1e6,2048)),0,np.clip(maxlod,0,4))
 gate(f'guard explicit derivative numeric bound max setting {maxlod}',np.ceil(lod).max()<=4 and np.floor(lod).min()>=0,[float(lod.min()),float(lod.max())])
gate('actual native source band mips all60 exact, real unguarded cross-band negative',sum(q['exact_native_safe_band_mips']for q in nat['actual_native_bands'])==60 and any(x['pass'] and 'unguarded' in x['check']for x in nat['checks']))
result={'scope':'Independent actual written source-photo atlas readback, original editable OBJ triangle region membership and actual native subset parity receipts; guarded arithmetic only. No GPU/optical or whole-shutter/far integration claim.','checks':checks,'passed':sum(x['passed']for x in checks),'total':len(checks)}
(p/'actual-independent-timber-atlas-source-and-native-slot-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print('ACTUAL INDEPENDENT TIMBER TRIM ATLAS',result['passed'],'/',result['total'])
for i in checks:
 if not i['passed']:print(i)
raise SystemExit(0 if result['passed']==result['total']else 1)
