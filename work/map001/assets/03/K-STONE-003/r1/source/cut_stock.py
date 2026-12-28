"""Register the two unique, physically sized source fragments for Oriel's split-course pier band, preserving all supplier channels and 16-bit height."""
from pathlib import Path
import hashlib,json
from PIL import Image
root=Path(__file__).resolve().parents[1];P=root/'provider';doc=json.loads((root/'evidence/provenance.json').read_text());D=P/'registered';D.mkdir(exist_ok=True)
info=json.loads((P/'metadata.json').read_text());assert info['dimensions']==[1500,1500];full=4096
# Physical face within 800x240 periodic socket. 6mm center joint and 3mm half-joint at ends leave exactly 788mm of separate stone.
spec=[dict(id='Long',x_mm=144,y_mm=758,w_mm=508,h_mm=234),dict(id='Short',x_mm=1080,y_mm=1002,w_mm=280,h_mm=234)]
roles={'Diffuse':'Albedo','AO':'AO','Rough':'Rough','nor_gl':'NormalGL','Displacement':'Height16'}
e=[]
for s in spec:
 X0,Y0,X1,Y1=[round(t/1500*full)for t in [s['x_mm'],s['y_mm'],s['x_mm']+s['w_mm'],s['y_mm']+s['h_mm']]]
 entry={'id':s['id'],'metric':s,'source_rect_px':[X0,Y0,X1,Y1],'pixels':[X1-X0,Y1-Y0],'lossless_channels':{}}
 for row in doc['files']:
  f=P/row['file_name'];bb=f.read_bytes();assert hashlib.sha256(bb).hexdigest()==row['sha256']
  im=Image.open(f);crop=im.crop((X0,Y0,X1,Y1));path=D/(s['id']+'_'+roles[row['map']]+'.png');crop.save(path,compress_level=5)
  if row['map']=='Displacement':assert crop.mode=='I;16'
  raw=path.read_bytes();entry['lossless_channels'][roles[row['map']]]={'path':str(path.relative_to(root)),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'stored_mode':crop.mode}
 e.append(entry)
receipt={'asset':'K-STONE-003 Oriel Reach | original split-face civic facade band','scope':'Distinct from the existing dressed plinth, polished tile and horizontal paving. A 0.800 x 0.240 m Y-up architectural face containing two unequal solid stones; sheltered margins are drafted from stock, not mortar painted across the split faces. No interpretation of particular geological composition or calibrated quarry displacement.','source':'Rob Tuytel / Poly Haven: Rock 06; free CC0. Original published square 1500x1500 mm, 4096 source for all registered inputs. Neither stone reuses any source pixels from the other.','origin':'Both actual distinct blocks independently cropped from a source slab so one tile is not stretched or mirrored twice. Heights retain real 16-bit values. Surface relief and the restrained drafted margin will be authored in metric units.','inputs':e}
(root/'evidence/registered-stock.json').write_text(json.dumps(receipt,indent=2)+'\n');print([(r['id'],r['pixels'])for r in e])
