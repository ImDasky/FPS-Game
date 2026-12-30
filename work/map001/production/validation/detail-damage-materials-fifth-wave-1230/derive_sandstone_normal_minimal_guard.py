"""One deterministic local source-derived PNG8 correction of invalid NormalGL RG only."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,sys
source,rule,out,receipt=map(Path,sys.argv[1:])
pre=json.loads(rule.read_text());assert hashlib.sha256(source.read_bytes()).hexdigest()==pre['original_sha256']
a=np.asarray(Image.open(source).convert('RGB'));raw=a[:,:,:2].astype(np.int32)*2-255;rr=np.sum(raw*raw,axis=-1);bad=rr>255*255;idx=np.argwhere(bad)
assert len(idx)==pre['original_rg_invalid_count']==44 and not out.exists()
codes=np.array([(r,g) for r in range(256) for g in range(256) if (2*r-255)**2+(2*g-255)**2<=255**2],dtype=np.int32)
b=a.copy();changed=[]
for y,x in idx:
 orig=a[y,x,:2].astype(np.int32)
 dist=np.sum((codes-orig)**2,axis=1); k=int(np.argmin(dist));p=codes[k];v=(2*p-255)/255
 z=np.sqrt(max(0.0,1-float(v@v)));bl=int(np.rint((z+1)*127.5))
 b[y,x]=[p[0],p[1],bl]
 changed.append({'yx':[int(y),int(x)],'old_rgb':a[y,x].tolist(),'new_rgb':b[y,x].tolist(),'minimum_rg_code_squared_distance':int(dist[k])})
assert np.array_equal(a[~bad],b[~bad])
out.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(b).save(out,format='PNG',compress_level=9)
read=np.asarray(Image.open(out).convert('RGB'));assert np.array_equal(read,b)
v=read[:,:,:2].astype(np.int32)*2-255;assert np.max(np.sum(v*v,axis=-1))<=255**2
assert np.array_equal(np.any(a!=read,axis=-1),bad)
report={'scope':'Actual deterministic source-derived corrected image asset, exact original preserved. No image evidence or graphics executed.',
'predeclared_rule_sha256':hashlib.sha256(rule.read_bytes()).hexdigest(),'source_sha256':pre['original_sha256'],'derived_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'derived_bytes':out.stat().st_size,'original_invalid_count':44,'derived_invalid_count':0,'all_other_rgb_pixels_exact':True,'actual_changed_pixel_count':int(np.count_nonzero(np.any(a!=read,axis=-1))),'source_image_size':[a.shape[1],a.shape[0]],'max_rg_code_change':int(np.max(abs(a[:,:,:2].astype(np.int32)-read[:,:,:2].astype(np.int32)))),'changed':changed}
receipt.write_text(json.dumps(report,indent=2)+'\n')
print('actual correction changed pixels',report['actual_changed_pixel_count'],'derived bytes',report['derived_bytes'],'max RG code diff',report['max_rg_code_change'])
