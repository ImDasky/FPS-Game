"""Compare R3 to a separate untouched R2 folder. Output only bounded asset-relative fingerprints."""
import sys,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
base=Path(__file__).resolve().parent.parent;old=Path(sys.argv[1]);asset=Path('project/Map001/Props/C-PLATE_CUP_BOTTLE-001')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
w,h=1024,512;y,x=np.mgrid[:h,:w];u=(x+.5)/w;ve=1-(y+.5)/h;yf=(ve-.05)/.9*86.05
mark=(abs((u-.02)/.58-.75)<.03)&(yf>39)&(yf<52);foot=u>.90; allowed=mark|foot
maps={};mesh={};fixed={};okay=[]
for role in ['BaseColor','NormalGL','Roughness']:
 f=asset/'textures'/('RookMug_'+role+'.png')
 a=np.array(Image.open(old/f).convert('RGB')).astype(int);b=np.array(Image.open(base/f).convert('RGB')).astype(int);d=abs(a-b).max(axis=2)
 maps[role]={'old':sha(old/f),'new':sha(base/f),'pixels_changed_mark':int(np.count_nonzero(d[mark])),'pixels_changed_in_foot_atlas':int(np.count_nonzero(d[foot])),'pixels_changed_outside_both':int(np.count_nonzero(d[~allowed])),'source_mark_red_or_data_levels_old_new':[len(np.unique(arr[:,:,0][mark])) for arr in [a,b]],'maximum_absolute_difference_in_foot':int(d[foot].max())}
 okay.append(d[~allowed].max()==0)
for f in sorted((base/asset).rglob('*')):
 if not f.is_file() or f.name.endswith('.png'):continue
 rel=f.relative_to(base);assert (old/rel).is_file();same=sha(f)==sha(old/rel);okay.append(same)
 if rel.suffix=='.obj':mesh[rel.name]={'sha256':sha(f),'byte_identical':same}
 else:fixed[str(rel.relative_to(asset))]={'sha256':sha(f),'byte_identical':same}
assert all(okay) and maps['BaseColor']['source_mark_red_or_data_levels_old_new'][1]>=70 and maps['NormalGL']['pixels_changed_mark']==0
out={'asset':'C-PLATE_CUP_BOTTLE-001','R3_against_R2':True,'references':{'R2_validating_commit':'fe99ffeae18820a11b23a43ff7d4f708c0fc42da','R2_source_dispatch_sha256':'733612400f57fa176c28f26cff3d9e1a56f96d26bc8a571a620a9672f33945e6'},'resolution':[w,h],'coordinates':'Source pixel centres; footprint defined as atlas region u > 0.90 for the original planar raw-clay foot. Mark centred at original 75% arc and 39–52 mm height. Includes padding, not a count of visible fragments.','maps':maps,'unchanged_meshes':mesh,'unchanged_native_resources_and_import_configs':fixed,'conclusion':'All RGB/roughness/normal source texels outside only these two rectangles remained bit-identical. Every other actual deliverable runtime resource and both production geometries including UV/normals were unchanged.','pass':True}
(base/'proof/revision-scope.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(out['maps'],indent=2))
