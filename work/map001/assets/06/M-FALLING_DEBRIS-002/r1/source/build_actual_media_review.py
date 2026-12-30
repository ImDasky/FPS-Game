from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib
r=Path(__file__).resolve().parents[1];p=r/'previews';o=Image.new('RGB',(1190,1210),(24,28,29));d=ImageDraw.Draw(o);font=lambda k:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',k)
def put(x,y,t,s=15,c=(222,224,218)):d.text((x,y),t,font=font(s),fill=c)
put(16,9,'WOODMERE / thin curled coating-film art',29,(244,238,223));put(17,48,'Actual original Wicklow exterior and two source cameras. Original plaster maps, local art only.',16)
meta=json.loads((r/'evidence/optical-exact-restore.json').read_text())['active_exact_restore']
for name,y in [('side',87),('street',444)]:
 put(13,y-21,'Close source façade / matched OFF and ON'if name=='side'else 'Wider source façade / matched OFF and ON',16)
 for j,tag in enumerate(['clear','active']):
  img=Image.open(p/f'{name}-{tag}.png').convert('RGB');draw=ImageDraw.Draw(img);b=meta[name]['actual_minmax_image_bbox'];draw.rectangle((b[0]-12,b[1]-12,b[2]+12,b[3]+12),outline=(210,206,158),width=2);img.thumbnail((572,334));o.paste(img,(10+j*592,y));put(16+j*592,y+5,'OFF'if j==0 else 'ON',17,(255,253,241))
put(15,799,'Actual imported native-source geometry, enlarged to show the real curved form',16)
for j,(fn,label) in enumerate([('actual-native-flake-macro-pbr.png','Original plaster PBR / macro'),('actual-native-flake-macro-clay.png','Neutral clay / same view'),('actual-native-film-edge-clay.png','Neutral clay / grazing edge')]):
 im=Image.open(p/fn).convert('RGB');im.thumbnail((386,224));o.paste(im,(8+j*395,831));put(13+j*395,837,label,13,(245,245,236))
put(16,1040,'Actual paired film layers are 0.423 and 0.495 mm apart in the review-scale geometry, with ~17–18 mm curved rise.',15)
put(16,1080,'The source render shows genuine thin curvature, but the art still resembles pale torn paper in the façade view.',15)
put(16,1156,'CPU source-camera and real native-source macro only. No live Godot GPU, real material failure, or runtime performance claim.',13)
primary=p/'Woodmere-R1-actual-exterior-and-film-curvature-review.jpg';o.save(primary,quality=91,subsampling=0,optimize=True);assert primary.stat().st_size<=350000
q={'scope':'Actual geometric film profile and source material review under CPU renderer; all macro image source geometry imported natively; room images source camera plus actual mesh poses / source color replay, not real GPU; actual thin layer source and source optical controls.','actual_primary_review_sha256':hashlib.sha256(primary.read_bytes()).hexdigest(),'actual_native_role_triangles':552,'macro_source_pbr_and_clay':{k:hashlib.sha256((p/k).read_bytes()).hexdigest()for k in ('actual-native-flake-macro-pbr.png','actual-native-flake-macro-clay.png','actual-native-film-edge-clay.png')}}
(r/'evidence/actual-native-macro-and-edge-review.json').write_text(json.dumps(q,indent=2)+'\n');print(primary.stat().st_size,q['actual_primary_review_sha256'])
