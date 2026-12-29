"""Two distinct spatially registered linings sampled from original CC0 ambientCG Wood092, not invented photography. Native textures on the other roles are original existing verified project PBR sets. The visible seven-ply edge varies photographed grain direction/finish with the real manufactured layers; it is not intended to be an X-ray of an actual chair."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,sys
r=Path(__file__).resolve().parents[1];p=r/'production';a=p/'Map001/Props/C-CHAIR-005';t=a/'textures';m=a/'materials';t.mkdir(exist_ok=True);m.mkdir(exist_ok=True)
src=Path(sys.argv[1]);reg=Path(sys.argv[2]);donors=json.loads(reg.read_text())['sources'];used=[]
def get(n):
 x=next(h for h in donors if h['filename']==n);b=(src/n).read_bytes();assert hashlib.sha256(b).hexdigest()==x['sha256'];used.append(x);return src/n
def res(pix,size):return Image.fromarray(pix).resize(size,Image.Resampling.LANCZOS)
size=1536;strip=int(size*.254);h=size-strip;roles={};sets={}
for ch,filech in [('BaseColor','Color'),('NormalGL','NormalGL'),('Roughness','Roughness')]:
 im=Image.open(get('Wood092_'+filech+'.png')).convert('RGB');W,H=im.size;data=[]
 for box in [(0.018,.025,.52,.961),(.48,.035,.977,.970)]:
  imc=im.crop(tuple(round(v*a)for v,a in zip(box,[W,H,W,H]))).resize((size//2,h),Image.Resampling.LANCZOS);ar=np.array(imc)/255.
  if ch=='BaseColor':
   L=ar@np.array([.2126,.7152,.0722]);ar=np.clip((.64*ar+.36*L[:,:,None])*np.array([.99,1.025,1.055])+.077,0,1)
  elif ch=='Roughness': ar=.355+.225*ar
  else:
   vec=2*ar-1;vec[:,:,:2]*=.30;vec/=np.linalg.norm(vec,axis=-1,keepdims=True);ar=vec*.5+.5
  data.append(np.uint8(np.rint(ar*255)))
 face=np.concatenate(data,axis=1);edge=np.empty((strip,size,3),np.uint8);rk=np.linspace(0,1,strip)
 # In renderer UV .034..224 = physical levels -1..+1. Seven veneer layers with changing cut direction.
 for i in range(7):
  pl=Image.open(src/'Wood092_Color.png').convert('RGB') if ch=='BaseColor' else im
  if i%2:pl=pl.transpose(Image.Transpose.ROTATE_90)
  ww,hh=pl.size;raw=np.asarray(pl.crop((int(ww*.025),int(hh*(.11+i*.075)),int(ww*.97),int(hh*(.14+i*.075)))).resize((size,26),Image.Resampling.LANCZOS))/255.
  if ch=='BaseColor':
   L=raw@np.array([.2126,.7152,.0722]);raw=np.clip((.42*raw+.58*L[:,:,None])*(1.025 if i%2 else .89)+(.093 if i%2 else .076),0,1)
  elif ch=='Roughness':raw=.47+.15*raw
  else:
   v=raw*2-1;v[:,:,:2]*=.22;v/=np.linalg.norm(v,axis=-1,keepdims=True);raw=v*.5+.5
  for row in range(strip):
   uv=(strip-row-.5)/size;phase=max(0.,min(6.999,(uv-.034)/.190*7));j=int(phase);frac=phase-j
   if i!=j:continue
   band=raw[min(25,int(frac*26))]
   if ch=='BaseColor' and min(frac,1-frac)<.11:band=band*(.81+.19*(min(frac,1-frac)/.11))
   edge[row]=np.uint8(np.rint(np.clip(band,0,1)*255))
 rgb=np.vstack([face,edge]);name='Valwen_PressedVeneer_'+ch+'.png';Image.fromarray(rgb).save(t/name,compress_level=7);sets[ch]=str((t/name).relative_to(p))
def share(label,fs,canon):
 ret={}
 for ch in ['BaseColor','NormalGL','Roughness']:
  fn=fs+'_'+ch+'.png';f=get(fn);dest=p/'Map001/Shared/RegisteredFinishes'/canon/fn;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(f.read_bytes());ret[ch]=str(dest.relative_to(p))
 return ret
steel=share('frame','Atley_frame','AtleyCastIron');rub=share('rubber','Fenwick_rubber','FenwickRubber')
for k,imgs,strength,met,cl in [('ply',sets,.61,.0,[1,1,1]),('frame',steel,.34,.035,[.74,.90,.86]),('rubber',rub,.26,.0,[.83,.83,.83]),('iron',steel,.12,.64,[1.35,1.35,1.35])]:
 txt=['[gd_resource type="StandardMaterial3D" load_steps=4 format=3]']+['[ext_resource type="Texture2D" path="res://'+v+'" id="'+ch+'"]'for ch,v in imgs.items()]+['[resource]','resource_name = "Valwen | '+k+'"','texture_filter = 5','albedo_texture = ExtResource("BaseColor")','albedo_color = Color('+','.join(str(x)for x in cl)+',1)','roughness_texture = ExtResource("Roughness")','normal_enabled = true','normal_texture = ExtResource("NormalGL")','normal_scale = '+str(strength),'metallic = '+str(met),'metallic_specular = 0.38'];(m/('MAT_Valwen_'+k+'.tres')).write_text('\n'.join(txt)+'\n');roles[k]={'maps':imgs,'normal_scale':strength,'metallic':met,'linear_tint':cl}
(r/'proof/finish-roles.json').write_text(json.dumps(roles,indent=2)+'\n');(r/'proof/registered-project-stock.json').write_text(json.dumps({'scope':'Original real project material inputs, CC0 ambientCG Wood092 for both independently cropped broad sheets. No commercial game assets.','sources':list({s['filename']:s for s in used}.values())},indent=2)+'\n')
