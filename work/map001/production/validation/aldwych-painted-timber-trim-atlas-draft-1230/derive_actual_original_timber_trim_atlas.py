# Exact original source photo strip atlas from actual R3 registered board rectangles.
from pathlib import Path
import numpy as np,json,hashlib,math
from PIL import Image
p=Path(__file__).resolve().parent
r=p.parents[4];a=r/'work/map001/assets/03';meta=json.loads((r/'work/map001/assets/01/A-WINDOW_GLASS_SHUTTER-001/r3-registered-painted-timber/native/geometry.json').read_text())
src=a/'shared-source/polyhaven/distressed_painted_planks/runtime-2k'
dst=a/'K-ARCHITECTURAL_TRIM_SHEET-002/draft01/native'
keys=['leaf_0_rail0','leaf_1_rail1','leaf0_louvre0','leaf1_louvre6']
maps={k:np.array(Image.open(src/filename)) for k,filename in [('Color','distressed_painted_planks_basecolor_sRGB_2k.png'),('NormalGL','distressed_painted_planks_normalGL_2k.png'),('Rough','distressed_painted_planks_roughness_2k.png'),('AO','distressed_painted_planks_AO_2k.png'),('HeightSource16','distressed_painted_planks_height_source16_2k.png')]}
atlas={k:np.zeros((512,512,3),np.uint8)for k in ['Color','NormalGL','ORM']}
atlas['HeightSource16']=np.zeros((512,512),np.uint16)
checks=[];rows=[]
def gate(k,v,obs=None):checks.append({'check':k,'passed':bool(v),'fact':obs})
for i,key in enumerate(keys):
 c=meta['crops'][key];orig=c['rect_top_origin_px']
 x0,y0=math.floor(orig[0]),math.floor(orig[1]);x1,y1=math.ceil(orig[2]),math.ceil(orig[3]);W=x1-x0;H=y1-y0
 b0=i*128;b1=b0+128;u0=b0+16;v0=32
 assert W<=96 and H<=448
 seams=meta['actual_detected_donor_board_seam_columns']
 seam_margin=min(min(abs(x0-q),abs(x1-q))for q in seams)
 gate(key+' exact previous source-registered crop integral enclosing and physical board seam margin >=18px',seam_margin>=18,[orig,[x0,y0,x1,y1],seam_margin])
 sub={k:v[y0:y1,x0:x1]for k,v in maps.items()}
 sub['ORM']=np.dstack([sub['AO'],sub['Rough'],np.zeros((H,W),np.uint8)])
 xs=np.clip(np.arange(b0,b1)-u0,0,W-1);ys=np.clip(np.arange(512)-v0,0,H-1)
 for k in atlas:
  atlas[k][:,b0:b1]=sub[k][ys[:,None],xs[None,:]]
  gate(key+' '+k+' actual unscaled original source crop code exact',np.array_equal(atlas[k][v0:v0+H,u0:u0+W],sub[k]))
 margins=[]
 for l in range(5):
  B=2**l;lo=math.floor(u0/B-.5);hi=math.floor((u0+W)/B-.5)+1
  margins.append([l,lo*B-b0,b1-(hi+1)*B])
 gate(key+' actual nonanisotropic bilinear guard levels0..4 bounded inside strip',all(a>=0 and b>=0 for _,a,b in margins),margins)
 rows.append({'source_member':key,'source_board_index':c['board'],'source_registered_fractional_crop_xyxy':orig,'source_integral_crop_xyxy':[x0,y0,x1,y1],'source_crop_resolution_px':[W,H],'physical_crop_extent_m':[W*1.6/2048,H*1.6/2048],'original_source_board_seam_margin_px':seam_margin,'atlas_band_x':[b0,b1],'atlas_content_xyxy':[u0,v0,u0+W,v0+H],'atlas_billinear_guard_base_px_margin_levels0to4':margins,'actual_source_warm_grain_proxy_fraction':c['source_warm_grain_proxy_fraction']})
gate('all four actual distinct original photo boards and source crops',len({x['source_board_index']for x in rows})==4)
for k,v in atlas.items():Image.fromarray(v).save(dst/f'TEX_URB_PaintedTimberTrimAtlas_{k}_002.png',optimize=True)
result={'scope':'Actual existing original photo runtime source maps cropped at exact integer pixel boundaries enclosing prior authored source-board regions. Nonrepeating physical grain-aligned short joinery strip atlas; no full tile or source-height physical displacement. Source height16 preserved as source only. Nonanisotropic explicit shader derivative LOD guard source, native actual GPU unverified.','source_original_role_2k_dimensions':[2048,2048],'atlas_dimensions':[512,512],'source_metric_period_m':1.6,'regions':rows,'checks':checks,'passed':sum(c['passed']for c in checks),'total':len(checks),'actual_unique_texture_bytes':sum(f.stat().st_size for f in dst.glob('*.png'))}
(p/'actual-source-timber-atlas-pixel-band-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print('ACTUAL SOURCE TIMBER TRIM',result['passed'],'/',result['total'],result['actual_unique_texture_bytes'])
raise SystemExit(0 if result['passed']==result['total']else 1)
