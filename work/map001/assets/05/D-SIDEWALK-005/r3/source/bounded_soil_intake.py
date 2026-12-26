"""One original real photograph cut in its native, unrotated basis. Chosen by measured joint multi-channel repeat analysis plus visual review of five alternatives."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib
r=Path(__file__).resolve().parents[1];s=r.parent/'sidewalk005';o=r/'source/maps';oi=s/'source/inputs';prev=json.loads((s/'evidence/soil-source.json').read_text());survey=r.parent/'sidewalk005-r2/evidence/whole-source-native-crop-audit.json';zz=json.load(survey.open());crop=[992,384,898,1528]
assert [992,384,0] in zz['proposed'][0]['best_diverse_options_px_risk'];x,y,w,h=crop;box=(x,y,x+w,y+h)
def take(k):
 src=prev['raw'][k];p=oi/src['filename'];assert hashlib.sha256(p.read_bytes()).hexdigest()==src['sha256'];return Image.open(p).crop(box)
def save(k,im):im.save(o/k,compress_level=7)
for kind,fn in [('Diffuse','soil_color'),('nor_gl','soil_normal_gl')]:
 p=take(kind).convert('RGB');save(fn+'.png',p);assert np.array_equal(np.array(p),np.array(Image.open(o/(fn+'.png'))))
p=take('arm').convert('RGB');v=np.array(p);blue=[int(v[:,:,2].min()),int(v[:,:,2].max())];v[:,:,2]=0;save('soil_orm.png',Image.fromarray(v));assert np.array_equal(np.array(Image.open(o/'soil_orm.png'))[:,:,:2],np.array(p)[:,:,:2])
hh=take('Displacement');assert hh.mode=='L';save('soil_height8.png',hh);assert np.array_equal(np.array(hh),np.array(Image.open(o/'soil_height8.png')))
new=prev.copy();new.update({'source_rect_top_left_px':box,'revision':'R3','note':'Single 570x970mm contiguous original soil, no clone stamp, filtering, tiling, rotation or retinting; role-by-role decoded pixels tested against original input. This particular region passes bounded repeated-source tests, not a declaration the entire chart is unique.','orientation':'Same as unmodified original OpenGL tangent basis.','source_extent_original_px':crop,'survey_sha256':hashlib.sha256(survey.read_bytes()).hexdigest(),'global_screen_target':{'placements':sum(v['candidates'] for v in zz['proposed']),'tested_shift_family':'82; 11 produced strong local matches somewhere in original full scan','r1_estimated_duplicate_window_origins':zz['proposed'][0]['original_R1_or_R2_origin_approx'][-1],'r2_estimated_duplicate_window_origins':zz['proposed'][1]['original_R1_or_R2_origin_approx'][-1],'this_selected':0},'provider_unused_blue_range':blue,'source_height_range':list(hh.getextrema()),'derived':{p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(o.glob('*.png'))}});(r/'evidence/soil-source.json').write_text(json.dumps(new,indent=2)+'\n');print(box,hh.getextrema(),new['global_screen_target']);sm=take('Diffuse').convert('RGB');sm.thumbnail((250,425));sm.save(r/'evidence/registered-soil-preview.jpg',quality=91)
