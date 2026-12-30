"""Independent direct numerical source crop and corrected RG checks, no image rendering."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,sys
base=Path('materials-recovered/detail-damage-fifth-wave-1230');v=base/'host/work/map001/production/validation/detail-damage-materials-fifth-wave-1230'
stock=Path('clutter-1229/published/work/map001/assets/04/F-BRICK-005/r2/author/stock')
orig=np.asarray(Image.open(stock/'grain_exposedEdge_n.png'));new=np.asarray(Image.open(base/'host/work/map001/assets/03/K-DETAIL_DAMAGE-001/draft01/native/textures/TEX_URB_SandstoneGrain_ValidRG_001.png'))
rg=orig[:,:,:2].astype(np.int64)*2-255;rg_new=new[:,:,:2].astype(np.int64)*2-255
bad=np.sum(rg**2,axis=-1)>65025;badnew=np.sum(rg_new**2,axis=-1)>65025;changed=np.any(orig!=new,axis=-1)
rr,gg=np.indices((256,256));disk=(2*rr-255)**2+(2*gg-255)**2<=65025
problems=[]
for y,x in np.argwhere(bad):
 r,g=map(int,orig[y,x,:2]);dist=(rr-r)**2+(gg-g)**2;best=np.min(dist[disk])
 nr,ng=map(int,new[y,x,:2])
 actual=(nr-r)**2+(ng-g)**2
 v2=((2*nr-255)/255)**2+((2*ng-255)/255)**2
 expected_b=int(np.rint((np.sqrt(max(0.,1-v2))+1)*127.5))
 if actual!=best or not disk[nr,ng] or new[y,x,2]!=expected_b:
  problems.append([int(y),int(x),int(actual),int(best),expected_b,int(new[y,x,2])])
rough=np.asarray(Image.open(stock/'grain_exposedEdge_r.png')).astype(np.uint16)
nearest=np.rint(rough.astype(float)/65535*255).astype(np.uint8);high=(rough>>8).astype(np.uint8)
rgb=lambda z:np.repeat(z[:,:,None],3,axis=2)
sha=lambda z:hashlib.sha256(z.tobytes()).hexdigest()
checks={'original invalid RG guard actual fail captured':int(bad.sum())==44,'corrected valid integer disk':int(badnew.sum())==0,'exactly invalid source sample set changed':np.array_equal(changed,bad),'all other RGB pixel codes preserved':np.array_equal(orig[~bad],new[~bad]),'independent discrete nearest guard and positive hemisphere B valid':not problems}
checks={k:bool(q) for k,q in checks.items()}
report={'scope':'Actual independent source normal crop numerical correction, original invalid failure preserved; source rough16→native 8 hypotheses; no optical proof','original_rg_invalid_count':int(bad.sum()),'corrected_rg_invalid_count':int(badnew.sum()),'changed_pixels':int(changed.sum()),'fraction_changed':float(changed.mean()),'max_RG_code_change':int(np.max(np.abs(orig[:,:,:2].astype(np.int16)-new[:,:,:2].astype(np.int16)))),'native_direct_expected_raw_RGB_sha256':sha(orig),'native_direct_expected_corrected_RGB_sha256':sha(new),'roughness_original_true_u16_range':[int(rough.min()),int(rough.max())],'roughness_nearest8_expected_RGB_sha256':sha(rgb(nearest)),'roughness_truncate8_expected_RGB_sha256':sha(rgb(high)),'roughness_nearest_vs_truncate_distinct_pixels':int(np.count_nonzero(nearest!=high)),'roughness_nearest8_max_error':float(np.max(abs(nearest/255-rough/65535))),'checks':checks,'pass_count':sum(checks.values()),'count':len(checks),'independent_errors':problems}
Path(sys.argv[1]).write_text(json.dumps(report,indent=2)+'\n');print(report)
