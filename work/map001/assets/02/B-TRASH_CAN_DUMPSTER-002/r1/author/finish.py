"""Fenwick: verified reuse, authored tint/role response and reversible native packaging.
Usage: python finish.py /path/to/existing/FPS-Game /path/to/Fenwick/production
Destination is a Godot host, not the Git root. Never replace a divergent texture."""
from pathlib import Path
from PIL import Image
import numpy as np,sys,hashlib,json,shutil
R=Path(__file__).resolve().parents[1];checkout=Path(sys.argv[1]);P=Path(sys.argv[2]);A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-002'
M=A/'materials';F=A/'textures';M.mkdir(parents=True,exist_ok=True);F.mkdir(parents=True,exist_ok=True)
shared='Map001/Shared/RegisteredFinishes';deps=[];finishes={}
def donor(src,alias=None):
 p=checkout/src;b=p.read_bytes();info={'repo_path':src,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'install_in_host':alias}
 old=R/'proof/donor-identities.json'
 if old.exists():
  q={v['repo_path']:v for v in json.loads(old.read_text())['files']}[src]
  assert (info['bytes'],info['sha256'])==(q['bytes'],q['sha256']),(src,'wrong donor')
 deps.append(info)
 if alias:
  t=P/alias;t.parent.mkdir(parents=True,exist_ok=True)
  if t.exists() and t.read_bytes()!=b:raise ValueError('Divergent existing '+str(t))
  if not t.exists():shutil.copyfile(p,t)
 return p
def mat(role,meta,tex,col=(1,1,1,1),rough=1.,gl=1.,metal=0.):
 q=['[gd_resource type="StandardMaterial3D" load_steps=%d format=3]'%(1+len(tex))]
 for k,p in tex.items():q+=['[ext_resource type="Texture2D" path="res://'+p+'" id="'+k+'"]']
 q+=['[resource]','resource_name = "'+meta+'"','albedo_color = Color('+','.join(map(str,col))+')','roughness = '+str(rough),'metallic = '+str(metal),'texture_filter = 5']
 for k,v in {'BaseColor':'albedo_texture','Roughness':'roughness_texture','NormalGL':'normal_texture','AO':'ao_texture','Metallic':'metallic_texture'}.items():
  if k in tex:
   if k=='AO':q+=['ao_enabled = true','ao_light_affect = 0.0']
   if k=='NormalGL':q+=['normal_enabled = true','normal_scale = '+str(gl)]
   q.append(v+' = ExtResource("'+k+'")')
 (M/('MAT_Fenwick_'+role+'.tres')).write_text('\n'.join(q)+'\n')
 finishes[role]={'texture_paths':tex,'base_multiplier_linear':col,'roughness_multiplier':rough,'normal_scale':gl,'metallic':metal,'description':meta}
for role,sl,rev,fn,channels,res,density in [
 ('stone','K-CONCRETE-001','revision','TEX_URB_Concrete_Cast_001_',('BaseColor','NormalGL','Roughness','AO'),'Real Concrete040 donor: cast mineral shell, 14 cast flutes and smooth front badge land',.67),
 ('zinc','K-METAL-001','revision-r2','TEX_URB_Zinc_Weathered_001_',('BaseColor','NormalGL','Roughness','Metallic','AO'),'Project zinc: rolled edges and underside; actual spun cap geometry',.69)]:
 tex={}
 for k in channels:
  f=fn+k+'.png';src='work/map001/assets/03/'+sl+'/'+rev+'/production/textures/'+f;tex[k]=shared+'/'+sl+'/'+f;donor(src,tex[k])
 mat(role,res,tex,(1,1,1,1),1.,density,1. if role=='zinc' else 0.)
for role,donorpath,prefix,row,col,rx,strength,description in [
 ('enamel','B-BENCH-003/r1-native/production/Map001/Props/B-BENCH-003','Silvo_CastAndZinc_',0,(.91,1.03,1.15),(.77,17),.55,'Restrained deep petrol powder coat; punched and rolled steel sleeve'),
 ('liner','C-TABLE-004/r2-recovery-native/production/Map001/Props/C-TABLE-004','Tressa_FinishRoles_',3,(1.18,1.23,1.29),(.74,34),.34,'Pressed dark vessel finish; coating rather than bare chrome'),
 ('rubber','C-TABLE-004/r2-recovery-native/production/Map001/Props/C-TABLE-004','Tressa_FinishRoles_',3,(.87,.88,.88),(.84,31),.68,'Sheltered charcoal foot insert, matte at grazing angles')]:
 tex={}
 for ch in ['BaseColor','Roughness','NormalGL']:
  src='work/map001/assets/02/'+donorpath+'/textures/'+prefix+ch+'.png'
  d=donor(src);im=Image.open(d);im=im.crop((0,512*row,512,512*(row+1)));data=np.asarray(im).copy()
  if ch=='BaseColor':data=np.clip(data.astype(float)*np.array(col),0,255).astype('uint8')
  elif ch=='Roughness':data=np.clip(data.astype(float)*rx[0]+rx[1],0,255).astype('uint8')
  onm='Fenwick_'+role+'_'+ch+'.png';Image.fromarray(data).save(F/onm,compress_level=8);tex[ch]=str((F/onm).relative_to(P))
 mat(role,description,tex,(1,1,1,1),1.,strength,0.)
mat('mark','Cut enamel wayfinding emblem; integrated true relief; no alpha texture',{},(.70,.695,.58,1),.29,0.,0.)
(R/'proof/donor-identities.json').write_text(json.dumps({'basis':'Registered original project coats and external enrolled CC0 scans; images are not newly scanned. stone: ambientCG Concrete040. Zinc: existing K-METAL-001 licensed response; native source license records retained at manifest Git path. No commercial shooter source material or bought assets. Only a civic prop is counted.','files':list({v['repo_path']:v for v in deps}.values())},indent=2)+'\n')
(R/'proof/finish-roles.json').write_text(json.dumps(finishes,indent=2)+'\n')
