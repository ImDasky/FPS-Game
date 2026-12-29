"""Bounded same-task Mellor R2b artistic correction.
Retains R1 native proxy/source receiver and R2 hand-authored shape positions. Coverage only:
no actual destructive mechanism or physical material/particle process."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1];a=r.parent/'r2'
reg=json.loads((a/'source/registration.json').read_text());reg['revision']='R2b';reg['visual_strength']=3.0
reg['scope']='Same-ID purely decorative R2b art correction. The previous R2 study reduced flat opacity but carved artificial circular voids. Bound pocket attenuation to preserve continuous haze; retain connected decorative accents. No real-world physical model, destructive cause, ignition/fire, actual particles, light, damage, collision or gameplay.'
reg['pocket_coverage_rule']='Positive artistic coverage times a bounded smooth attenuation from hand-shaped coverage pockets; never subtract to an empty circular hole. Accent tint slightly lighter, soft opacity rolloff retained.'
reg['previous_art_study']='R2 initial optical comparison and exact native source retained; R2b preserves every registered artistic field position/radius and original receiver.'
(r/'source/registration.json').write_text(json.dumps(reg,indent=2)+'\n')
s=(a/'production/mellor_decorative_cloud_r2.gdshader').read_text().replace('uniform float visual_strength=2.75;','uniform float visual_strength=3.0;')
s=s.replace('positive+=a;tint+=a*clamp(P1[i].y/.50,0.,1.);','positive+=a;tint+=a*clamp(P1[i].y/.50+(i>=9?.24:0.),0.,1.);')
s=s.replace('float mass=max(0.,positive-pocket);','''// Artistic coverage refinement only: bounded pocket response retains continuous translucent color.
 float pocket_response=1.-exp(-4.5*pocket);
 float mass=positive*(1.-.68*pocket_response);''')
assert 'float mass=positive*(1.-.68*pocket_response);'in s
(r/'production/mellor_decorative_cloud_r2b.gdshader').write_text(s)
g=(a/'production/MellorR2.gd').read_text().replace('var visual_strength:float=2.75','var visual_strength:float=3.0')
(r/'production/MellorR2b.gd').write_text(g)
t=(a/'production/PF_URB_MellorDecorativeSidewalkCloud_001_R2.tscn').read_text().replace('MellorR2.gd','MellorR2b.gd').replace('mellor_decorative_cloud_r2.gdshader','mellor_decorative_cloud_r2b.gdshader').replace('MellorDecorativeSidewalkCloud001R2','MellorDecorativeSidewalkCloud001R2b')
(r/'production/PF_URB_MellorDecorativeSidewalkCloud_001_R2b.tscn').write_text(t)
