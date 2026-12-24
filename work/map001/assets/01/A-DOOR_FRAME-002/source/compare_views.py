"""Only matched scene/camera captures, original RGB measurements. These values show a difference, not an aesthetic score."""
from pathlib import Path
from PIL import Image
import numpy as np,json,sys
p=Path(sys.argv[1]);v=p/'preview'
def load(t):
 f=next(v.glob(t+'-*.png'));return np.asarray(Image.open(f).convert('RGB')).astype(np.int16)
def stat(a,b,box):
 x0,y0,x1,y1=box;d=np.abs(load(a)[y0:y1,x0:x1]-load(b)[y0:y1,x0:x1]);return {'roi_ltrb':box,'mean_abs_8bit_channels':round(float(d.mean()),4),'percent_abs_over_2':round(float((d>2).mean()*100),3),'percent_abs_over_8':round(float((d>8).mean()*100),3)}
out={'description':'Matched 720×520 CPU Cycles, same camera, seed and light unless named otherwise. No altered or exaggerated evidence. Low-roughness powder finish is meant to be quiet; RGB deltas are not a gameplay image or quality score.','folded_physical_miter_vs_flat_both_clay':stat('04','05',[220,155,393,395]),'real_powder_vs_same_pigment_flat_film_strip':stat('11','12',[266,40,329,470]),'adjacent_broad_coat_real_vs_flat':stat('11','12',[363,40,481,470]),'same_background_real_vs_flat':stat('11','12',[536,40,680,470]),'same_image_left_context':stat('11','12',[30,40,240,470]),'rear_seat_vs_wrong_body_shift_out_5mm':stat('08','09b',[164,15,570,475]),'rear_seat_vs_wrong_body_shift_in_5mm':stat('08','09a',[164,15,570,475]),'note':'Matching quiet broad face and gently altered glancing specular differentiate this material; do not call color-only variation published photogrammetry or grain in a shadow proof.'}
(p/'receipt/visual-comparison.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
