#!/usr/bin/env python3
"""Examine patched rasters and full-resolution original, real two fixed-camera reference exposures. No generated picture, crop or difference map counts as the evidence itself."""
import sys,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
D,R1,T=map(Path,sys.argv[1:4]);out=Path(sys.argv[4]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old,mid,fin=D/'preview/comparisons/R1-held-grazing.png',D/'preview/comparisons/R2-isolated-roughness.png',D/'preview/final/02-grazing-original.png'
oldflat=D/'preview/comparisons/R1-identical-smooth-control.png';finalflat=D/'preview/final/03-identical-smooth-wrong.png'
def npim(p):return np.asarray(Image.open(p).convert('RGB'),dtype=float)
def delta(a,b):
 f=np.abs(npim(a)-npim(b));return {'mean_rgb8_per_channel':float(f.mean()),'p99_rgb8':float(np.percentile(f,99)),'max_rgb8':float(f.max()),'shares_above_2':float((f>2).mean())}
a=Image.open(R1/'TEX_URB_MouldLay_003_BaseColor.png').convert('RGB');m=Image.open(D/'production/TEX_URB_MouldLay_003_BaseColor.png').convert('RGB');tiny=np.array(m.resize(a.size,Image.Resampling.BILINEAR),int);large=np.array(a,int);diff=np.abs(large-tiny);assert diff.max()<=1 and diff.mean()<.01
oldfields=json.loads((D/'evidence/source-R1-reconstructible.json').read_text());midfields=json.loads((T/'probe.json').read_text());finalfields=json.loads((D/'evidence/source-final.json').read_text())
tag=lambda a,b:[k for k in a['fields'] if a['fields'][k]['sha256']!=b['fields'][k]['sha256']]
first,second=tag(oldfields,midfields),tag(midfields,finalfields);assert first==['TEX_URB_MouldLay_003_Roughness.png'] and second==['TEX_URB_MouldLay_003_BaseColor.png']
oldmem=json.loads((D/'evidence/texture-storage.json').read_text())['sum_native_readback_bytes_with_mips'];newmem=json.loads((D/'evidence/final-canonical-memory.json').read_text())['sum_native_readback_bytes_with_mips']
r={'id':'K-PLASTIC-003','stage_order':'R1 overstrong directional-roughness transfer → R2 roughness-only → final R2 optimized quiet pigment. Original height/normal full size unchanged throughout.','R1_to_R2_isolated_changed_fields':first,'R2_to_final_only_changed_fields':second,'original_height_and_normal_sha256':{k:v['sha256'] for k,v in finalfields['fields'].items() if any(x in k for x in ('Height16','NormalGL'))},'nonphysical_storage_reduction':{'full_pigment_dimensions':a.size,'actual_runtime_pigment_dimensions':m.size,'max_reconstructed_rgb8_error':int(diff.max()),'mean_rgb8_error':float(diff.mean()),'pixel_all_rgb_exact_fraction':float(np.all(tiny==large,axis=-1).mean()),'three_native_images_R1_bytes_with_mips':oldmem,'three_native_images_final_bytes_with_mips':newmem,'bytes_saved':oldmem-newmem,'pct_saved':100*(oldmem-newmem)/oldmem,'target_vram_claim':False},'matched_real_optics':{'R1_vs_same_pigment_smooth':delta(old,oldflat),'R2_rough_response_vs_original_same_pigment_smooth':delta(mid,oldflat),'final_vs_R2_full_size_pigment_same_roughness':delta(fin,mid),'final_vs_final_same_pigment_smooth':delta(fin,finalflat)},'real_source_frames':{str(p.name)+'@'+p.parent.name:H(p) for p in [old,mid,fin,oldflat,finalflat]},'no_photogrammetry_no_in_game_pixels':True}
out.write_text(json.dumps(r,indent=2)+'\n');print(r['matched_real_optics']);print(r['nonphysical_storage_reduction'])
