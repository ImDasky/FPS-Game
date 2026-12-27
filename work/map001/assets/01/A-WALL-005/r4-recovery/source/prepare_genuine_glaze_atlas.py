"""Derive NEW aligned R4 donor fields. Every cell comes from the matching actual tile in the original
named CC0 Worn Tile Floor 8K albedo/roughness and 4K normal/AO; physical R4 height measured from 2K source.
No prior R3b atlas is imitated or claimed exact. All sixteen core faces and their masks remain separately located,
ensuring that replacement tint via a new, editable wall-glaze shader does not invent photographed green pigment."""
from pathlib import Path
import json,sys,hashlib,math
from PIL import Image
import numpy as np
root,out,report=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
data=json.loads((root/'underlying-photographic-source.json').read_text());rows={r['channel']:r for r in data['primary_maps']};assert len(rows)==5
# Full tile rows actually run in 4 x 4 grid in the official registered field. Observe soft dirt near returned
# horizontal seams, and pull 8–11% inside each original tile so old floor grout cannot be baked into wall tiles.
windows=[]
for j in range(4):
 for i in range(4):
  exleft=0.091+(i+2*j)%4*.004;exright=.086+(2*i+j)%4*.005;extop=.086+(3*i+j)%3*.008;exbottom=.097+(i+3*j)%4*.004
  windows.append([(i+exleft)/4,(j+extop)/4,(i+1-exright)/4,(j+1-exbottom)/4])
fields={};result={}
N=2048;cell=N//4
for key in ('Diffuse','Rough','nor_gl','AO','Displacement'):
 row=rows[key];p=root/row['source_file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'];im=Image.open(p)
 if key=='Displacement':im=im.convert('I')
 elif key in ('Diffuse','nor_gl'):im=im.convert('RGB')
 else:im=im.convert('L')
 atlas=Image.new(im.mode,(N,N));hh=[]
 for idx,w in enumerate(windows):
  src=[int(round(v*im.width)) for v in w];thumb=im.crop(src).resize((cell,cell),Image.Resampling.LANCZOS);atlas.paste(thumb,((idx%4)*cell,(idx//4)*cell));hh.append(hashlib.sha256(thumb.tobytes()).hexdigest())
 assert len(set(hh))==16;fields[key]=np.asarray(atlas);result[key]={'true_source_file':p.name,'source_sha256':row['sha256'],'actual_individual_512sq_crop_pixel_SHA256':hh,'unique_actual_cells':len(set(hh)),'actual_full_source_dimensions':list(im.size)}
# Native PBR shares a registered atlas. Source is dark mineral ceramic; glaze colour comes later as an authored optical choice.
Image.fromarray(fields['Diffuse']).save(out/'TEX_URB_Sablewick_FiredBody_005.jpg',quality=94,subsampling=0,optimize=True)
n=fields['nor_gl'].astype('f')/127.5-1.;n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),.001)
Image.fromarray(np.uint8(np.clip(n*.5+.5,0,1)*255+.5)).save(out/'TEX_URB_Sablewick_ReliefNormalGL_005.png',compress_level=6)
mask=np.stack([fields['AO'],fields['Rough'],np.zeros_like(fields['AO'])],axis=2);Image.fromarray(mask).save(out/'TEX_URB_Sablewick_OpticalRoles_005.png',compress_level=6)
u16=np.clip(fields['Displacement'],0,65535).astype('uint16');Image.fromarray(u16).save(out/'TEX_URB_Sablewick_RegisteredHeight16_005.png',compress_level=6)
y=fields['Diffuse'].astype('f')/255.;yl=np.where(y<.04045,y/12.92,((y+.055)/1.055)**2.4)@[.2126,.7152,.0722]
outrows=[] 
for p in sorted(out.glob('TEX_URB_Sablewick_*')):
 bb=p.read_bytes();outrows.append({'file':p.name,'sha256':hashlib.sha256(bb).hexdigest(),'bytes':len(bb),'dimensions':list(Image.open(p).size)})
report.write_text(json.dumps({'asset':'A-WALL-005 new R4 registered scan fields, not exact old derived atlas','source_asset':'https://polyhaven.com/a/worn_tile_floor','license':'CC0, Dimitrios Savva','actual_source_tile_crop_boxes_normalized':windows,'independent_source_fields':result,'native_runtime_outputs':outrows,'scan_linear_luminance_percentiles':np.percentile(yl,[1,10,50,90,99]).tolist(),'scan_raw_roughness_percentiles_0to1':(np.percentile(fields['Rough'],[1,50,99])/255.).tolist(),'registered_16bit_height_P1_50_99':np.percentile(u16,[1,50,99]).tolist(),'scope':'The true donor photographs are dark worn floor ceramic; the later green glaze/ivory slip are artist-authored response over their registered variation, not documentation of a real green-glazed wall. Original donor/derived-field bytes are distinct.'},indent=2)+'\n');print([(e['file'],e['bytes']) for e in outrows])
