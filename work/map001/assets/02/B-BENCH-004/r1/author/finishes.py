"""Existing verified original project stock supplies oak long-grain, end grain, Concrete040, and molded rubber and steel. The oil tint/end roughness treatment is produced for this object; it is not a photographic-survey claim. Reuse identical common runtime files."""
from pathlib import Path
import json,hashlib,numpy as np,sys,shutil
from PIL import Image
from scipy.ndimage import gaussian_filter
r=Path(__file__).resolve().parents[1];p=r/'production';a=p/'Map001/Props/B-BENCH-004';g=a/'materials';g.mkdir(parents=True,exist_ok=True);t=a/'textures';t.mkdir(parents=True,exist_ok=True);src=json.loads((r/'proof/registered-donors.json').read_text())['sources'];stock=Path(sys.argv[1]) if len(sys.argv)>1 else None
def get(n):
 v=next(x for x in src if x['filename']==n);q=stock/v['repository_path'] if stock else r/'stock'/n;b=q.read_bytes();assert hashlib.sha256(b).hexdigest()==v['sha256'];return q
def own(im,n):
 q=t/n;im.save(q,compress_level=8);return str(q.relative_to(p))
def shared(n,canon):
 b=get(n).read_bytes();a=p/canon/n;a.parent.mkdir(parents=True,exist_ok=True);a.write_bytes(b);return str(a.relative_to(p))
def arr(q):return np.asarray(Image.open(get(q)).convert('RGB'),dtype=np.float32)/255.
def edittone(name,q):
 im=arr(q);lum=im@np.array([.2126,.7152,.0722],np.float32);# mild local oil finish, not superimposed soot
 out=np.clip((.84*im+.16*lum[...,None])*np.array([.86,.82,.77],np.float32),0,1);return own(Image.fromarray(np.uint8(np.rint(out*255))),name)
W='Map001/Shared/RegisteredFinishes/SellaOak';SC='Map001/Shared/RegisteredFinishes/K-CONCRETE-001';STR='Map001/Shared/RegisteredFinishes/AtleyCastIron';RR='Map001/Shared/RegisteredFinishes/FenwickRubber'
roles={};timber={'BaseColor':edittone('Nerlow_OiledLongFace.png','Wood092_Color.png'),'NormalGL':shared('Wood092_NormalGL.png',W),'Roughness':shared('Wood092_Roughness.png',W)}
grain='Sella_original_endcut.png';end={'BaseColor':edittone('Nerlow_ExposedEnd.png',grain)};L=arr(grain)@np.array([.2126,.7152,.0722]);hi=L-gaussian_filter(L,2.,mode='wrap');rough=np.clip(.71-.20*hi,.62,.83);end['Roughness']=own(Image.fromarray(np.uint8(np.rint(rough*255))),'Nerlow_ExposedEnd_Roughness.png');dfdx=.70*(np.roll(L,-1,axis=1)-np.roll(L,1,axis=1));dfdy=-.70*(np.roll(L,-1,axis=0)-np.roll(L,1,axis=0));n=np.stack([-dfdx,-dfdy,np.ones_like(dfdx)],axis=-1);n/=np.linalg.norm(n,axis=-1)[...,None];end['NormalGL']=own(Image.fromarray(np.uint8(np.rint((n*.5+.5)*255))),'Nerlow_ExposedEnd_NormalGL.png')
conc={k:shared('TEX_URB_Concrete_Cast_001_'+k+'.png',SC)for k in ['BaseColor','NormalGL','Roughness','AO']}
steel={k:shared('Atley_frame_'+k+'.png',STR)for k in ['BaseColor','NormalGL','Roughness']};rubber={k:shared('Fenwick_rubber_'+k+'.png',RR)for k in ['BaseColor','NormalGL','Roughness']}
for name,desc,imgs,normal,mt,spec in [('timber','Oiled county hardwood / registered Wood092 retained',timber,.64,0.,.375),('endcut','Original exposed endcut / short fiber and higher porosity',end,.32,0.,.31),('stone','Precast tan arch / registered concrete with source-height formed faces',conc,.72,0.,.37),('rail','Dark powder coated rolled steel runner with protected inside face',steel,.34,.035,.45),('rubber','Compression bearing between runner and each separate oak board',rubber,.37,0.,.28)]:
 items=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(imgs))+' format=3]']
 for k,v in imgs.items():items+=['[ext_resource type="Texture2D" path="res://'+v+'" id="'+k+'"]']
 items+=['[resource]','resource_name = "'+desc+'"','texture_filter = 5','albedo_texture = ExtResource("BaseColor")','roughness_texture = ExtResource("Roughness")','normal_enabled = true','normal_texture = ExtResource("NormalGL")','normal_scale = '+str(normal),'metallic = '+str(mt),'metallic_specular = '+str(spec)]
 if 'AO'in imgs:items+=['ao_enabled = true','ao_texture = ExtResource("AO")','ao_light_affect = 0.0']
 (g/('MAT_Nerlow_'+name+'.tres')).write_text('\n'.join(items)+'\n');roles[name]={'description':desc,'maps':imgs,'normal_strength':normal,'specular_level':spec,'metallic':mt}
(r/'proof/finishes.json').write_text(json.dumps(roles,indent=2)+'\n')
