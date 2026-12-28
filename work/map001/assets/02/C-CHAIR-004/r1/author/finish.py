"""Atley retained project finishes: actual K-FABRIC-001 woven photographic stock, color-calibrated for a wine-colored contract seat, and project registered K-METAL-001 / Silvo / Tressa. Verify the donor path preimages; never assign scan provenance to authored finish modifications or create another inventory material."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,sys
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/C-CHAIR-004';T=A/'textures';M=A/'materials';T.mkdir(exist_ok=True,parents=True);M.mkdir(exist_ok=True,parents=True)
repo=Path(sys.argv[1]);deps={};cfg={};old=R/'proof/registered-donors.json';registered={q['repo_path']:q for q in json.loads(old.read_text())} if old.exists()else {}
def get(repo_path):
 p=repo/repo_path;b=p.read_bytes();record={'repo_path':repo_path,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 if registered:assert registered[repo_path]==record,repo_path
 deps[repo_path]=record;return Image.open(p).copy()
linen='work/map001/assets/03/K-FABRIC-001/production/textures/TEX_URB_RoughLinen_001_'
silvo='work/map001/assets/02/B-BENCH-003/r1-native/production/Map001/Props/B-BENCH-003/textures/Silvo_CastAndZinc_'
pol='work/map001/assets/02/C-TABLE-004/r2-recovery-native/production/Map001/Props/C-TABLE-004/textures/Tressa_FinishRoles_'
zinc='work/map001/assets/03/K-METAL-001/revision-r2/production/textures/TEX_URB_Zinc_Weathered_001_'
def lumin(a):return a[:,:,0]*.2126+a[:,:,1]*.7152+a[:,:,2]*.0722
def pack(role,source,ir,dim,dyebase,normal,metal,ra,rb,description):
 imgs={}
 for ch in ('BaseColor','NormalGL','Roughness')+(( 'Metallic',)if source==zinc else ())+(( 'AO',)if source in (zinc,linen)else ()):
  image=get(source+ch+'.png');im=image.crop((0,512*ir,512,512*(ir+1))) if ir is not None else image;im=im.resize((dim,dim),Image.Resampling.LANCZOS);a=np.asarray(im,dtype=float)
  if ch=='BaseColor' and dyebase is not None:
   l=lumin(a);median=np.median(l);k=np.clip((l/median),.64,1.34);a=np.array(dyebase)[None,None,:]*k[:,:,None]
  if ch=='Roughness':a=np.clip(ra*a+rb,0,255)
  a=np.uint8(np.rint(np.clip(a,0,255)));nm=f'Atley_{role}_{ch}.png';Image.fromarray(a).save(T/nm,compress_level=8);imgs[ch]='Map001/Props/C-CHAIR-004/textures/'+nm
 cfg[role]={'images':imgs,'normal_strength':normal,'metallic':metal,'description':description}
 q=['[gd_resource type="StandardMaterial3D" load_steps='+str(1+len(imgs))+' format=3]']
 for ch,pp in imgs.items():q+=['[ext_resource type="Texture2D" path="res://'+pp+'" id="'+ch+'"]']
 q+=['[resource]','resource_name = "'+description+'"','texture_filter = 5','albedo_texture = ExtResource("BaseColor")','normal_enabled = true','normal_scale = '+str(normal),'normal_texture = ExtResource("NormalGL")','roughness = 1.0','roughness_texture = ExtResource("Roughness")','metallic = '+str(metal)]
 if 'Metallic' in imgs:q+=['metallic_texture = ExtResource("Metallic")']
 if 'AO' in imgs:q+=['ao_enabled = true','ao_light_affect = 0.0','ao_texture = ExtResource("AO")']
 (M/('MAT_Atley_'+role+'.tres')).write_text('\n'.join(q)+'\n')
pack('cloth',linen,None,1024,(110,63,63),.63,0.,.82,20,'Dyed claret seat upholstery; retained registered RoughLinen fiber weave')
pack('welt',linen,None,512,(86,45,44),.56,0.,.77,26,'Compressed piped edge cord and matching thread')
pack('frame',silvo,0,512,(63,68,68),.42,.035,.72,16,'Graphite powder-coated cast aluminum frame')
pack('poly',pol,3,512,(51,55,55),.29,0.,.72,18,'Dark warm thermoplastic outer shells and arm pads')
pack('rubber',pol,3,256,(41,41,39),.58,0.,.86,23,'Darker matte molded quiet glides')
pack('bright',zinc,None,512,None,.46,1.,.56,43,'Satin unpainted zinc collar at pedestal rotation seat')
(R/'proof/registered-donors.json').write_text(json.dumps(list(deps.values()),indent=2)+'\n');(R/'proof/finish-roles.json').write_text(json.dumps(cfg,indent=2)+'\n')
