"""Civic post light PBR. Reuse registered existing project powdercoat optics, rolled zinc and friction rubber. Original glass/opal channels are role-authored mould/cloud finish (not represented as photogrammetry). Source look output is an actual 3D render, not an invention or extracted game content."""
from pathlib import Path
from PIL import Image
import numpy as np,hashlib,json,sys
R=Path(__file__).resolve().parents[1];S=Path(sys.argv[1]);P=R/'production';ad='Map001/Props/B-STREETLIGHT-001';M=P/ad/'materials';F=P/ad/'textures';M.mkdir(exist_ok=True,parents=True);F.mkdir(exist_ok=True,parents=True);roles={};files=[];deps=json.loads((S/'proof/finish-roles.json').read_text());register={}
for cand in [S/'proof/runtime-files.json',S/'proof/receiver-identities.json']:
 if cand.is_file():o=json.loads(cand.read_text());print(cand, list(o)[:2]);
oldreg=json.loads((R/'proof/donor-reference.json').read_text())['files'] if (R/'proof/donor-reference.json').exists()else None

def reuse(role,keys,folder='CivicStreetFinishes'):
 out={}
 for ch in keys:
  k=deps[role]['texture_paths'][ch];src=S/'production'/k;b=src.read_bytes();h=hashlib.sha256(b).hexdigest();name=src.name;z='Map001/Shared/RegisteredFinishes/'+folder+'/'+name;target=P/z;target.parent.mkdir(exist_ok=True,parents=True);target.write_bytes(b);row={'source_fenwick_native_path':k,'sha256':h,'bytes':len(b),'host_path':z};register[k]=row
  if oldreg:assert {x['source_fenwick_native_path']:x for x in oldreg}[k]['sha256']==h
  out[ch]=z
 return out
def grey(a):return np.clip(a,0,255).astype('uint8')
def write(ch,p,im):im=Image.fromarray(grey(im));path=F/(p+'_'+ch+'.png');im.save(path,compress_level=8);return str(path.relative_to(P))
def mat(name,desc,tx,base,metal,normal,f0,alpha=1,trans=0,rough=1):
 lines=[f'[gd_resource type="StandardMaterial3D" load_steps={len(tx)+1} format=3]']+[f'[ext_resource type="Texture2D" path="res://{t}" id="{k}"]'for k,t in tx.items()]+['[resource]',f'resource_name = "{desc}"',f'albedo_color = Color({base[0]}, {base[1]}, {base[2]}, {alpha})','albedo_texture = ExtResource("BaseColor")',f'metallic = {metal}',f'metallic_specular = {f0}',f'roughness = {rough}','normal_enabled = true','normal_texture = ExtResource("NormalGL")',f'normal_scale = {normal}','roughness_texture = ExtResource("Roughness")','roughness_texture_channel = 0','texture_filter = 5']
 if alpha<1:lines+=['transparency = 4','alpha_scissor_threshold = 0.17','alpha_antialiasing_mode = 0','cull_mode = 2']
 if 'Metallic'in tx:lines+=['metallic_texture = ExtResource("Metallic")','metallic_texture_channel = 0']
 if 'AO'in tx:lines+=['ao_enabled = true','ao_texture = ExtResource("AO")','ao_texture_channel = 0']
 (M/f'MAT_Thornmere_{name}.tres').write_text('\n'.join(lines)+'\n');roles[name]={'description':desc,'maps':tx,'linear_tint':base,'metallic':metal,'normal_strength':normal,'specular_level':f0,'studio_transmission':trans,'engine_opacity':alpha,'roughness_coefficient':rough}
three=['BaseColor','Roughness','NormalGL'];en=reuse('enamel',three);rub=reuse('rubber',three);zn=reuse('zinc',three+['Metallic','AO']);mat('enamel','Municipal blue-black exterior baked finish',en,[.80,.94,1.018],0,.45,.36);mat('zinc','Sheltered turned satin zinc retainer and scarf',zn,[.81,.89,.94],1,.35,.48);mat('black','Moulded dark rubber glazing register',rub,[.74,.79,.84],0,.35,.27)
# The same powdercoat stock drives the gently aged porcelain-enamel underside; no random dust, inaccurate blanket corrosion or metallic base colour painted on an insulator.
enrgb=np.array(Image.open(P/en['BaseColor']).convert('RGB'),float);enrough=np.array(Image.open(P/en['Roughness']).convert('L'),float);r0=enrgb.mean(axis=2)-enrgb.mean();tx=dict(en);tx['BaseColor']=write('BaseColor','Thornmere_OffwhitePressedReflector',np.array([211,215,205])+r0[...,None]*.35);tx['Roughness']=write('Roughness','Thornmere_OffwhitePressedReflector',94+(enrough-enrough.mean())*.5);mat('reflector','Warm off-white pressed hood interior',tx,[1,1,1],0,.24,.41)
# Axial faint roll and a restrained optical grind field based on the existing actual coating profile; the major 44 prisms are physical 3D geometry, not drawn in these textures.
w=512;y,x=np.mgrid[0:w,0:w]/w;base=enrgb.mean(axis=2);pa=base-base.mean();u=np.cos(2*np.pi*y*18.0);v=np.cos(2*np.pi*x*3.);h=.45*np.cos(2*np.pi*y*18.)+.16*np.cos(2*np.pi*x*27.);gy,gx=np.gradient(h);norm=np.stack([-gx,-gy,np.ones_like(gx)],axis=-1);norm/=np.linalg.norm(norm,axis=-1,keepdims=True)
for nm,tint,rough,amp,trans,opacity,ns in [('optic',[220,233,235],52,3.1,.72,.485,.41),('opal',[211,218,210],117,5.4,.11,1.,.26)]:
 sub='Thornmere_'+nm;mp={};mp['BaseColor']=write('BaseColor',sub,np.array(tint)+pa[...,None]*(.07 if nm=='optic'else .17));mp['Roughness']=write('Roughness',sub,rough+amp*u+v+pa*.11);mp['NormalGL']=write('NormalGL',sub,(norm*.5+.5)*255);mat(nm,'Smoke-clear moulded outer prism jacket'if nm=='optic'else'Opal interior daylight liner',mp,[1,1,1],0,ns,.48,opacity,trans)
(R/'proof/finish-roles.json').write_text(json.dumps(roles,indent=2)+'\n');(R/'proof/donor-reference.json').write_text(json.dumps({'scope':'Reuses verified project original K-METAL-001, Silvo derived powdercoat and Tressa derived rubber via Fenwick existing canonical runtime register. Newly authored optical finish channels do not claim measured or photographed glass. All proposed only for a civilian non-functional decorative game lamp.', 'files':list(register.values())},indent=2)+'\n');print(len(roles),'finish roles',len(register),'pinned stock maps')
