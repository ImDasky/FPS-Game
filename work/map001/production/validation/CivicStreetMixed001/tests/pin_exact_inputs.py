from pathlib import Path
import sys,json,hashlib
root=Path(sys.argv[1]).resolve();a=Path(sys.argv[2]).resolve();stock=root/'work/glenwick-cold-native/short';g=root/'source/D-GRATE-003/r1-glenwick';m=root/'source/D-CONCRETE_BARRIER-003/r1-marshfold';w=root/'source/D-ROAD-005/recovery-r1';w2=root/'source/D-ROAD-005/r2-primary-dish';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins={}
def add(src,dest,expected,ref):
 assert src.is_file()and sha(src)==expected,(src,expected)
 assert dest not in pins
 pins[dest]={'relative_source':src.relative_to(root).as_posix(),'sha256':expected,'bytes':src.stat().st_size,'existing_custody_ref':ref}
d=json.loads((g/'source/shared-dependency-register.json').read_text())
for n,q in d['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'].items():add(stock/n,n,q['sha256'],'libfile_a74b42a8ce9c819182c1f110b5b732a4 exact stock .glb')
for n,q in d['actual_exact_stock_native_resource_pins'].items():add(stock/n,n,q['sha256'],'Glenwick existing original exact native register')
for key in ['actual_existing_stock_PBR_photographic_texture_pins','actual_existing_shared_zinc_authored_map_pins']:
 for n,q in d[key].items():add(stock/'textures'/n,'textures/'+n,q['sha256'],'Existing exact licensed or authored source material register')
# Existing exact ordinary zinc resource pin (Git blob independent).
z=stock/'MAT_URB_Zinc_Weathered_001.tres';q=d['previous_exact_shared_zinc_dependency_register']['canonical_zinc_material'];b=z.read_bytes();assert len(b)==q['bytes'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['git_blob'];add(z,z.name,sha(z),'Existing exact ordinary zinc material Git blob '+q['git_blob'])
for base,folder,ref in [(w,'wickmarsh','libfile_902a9d726840819197093110e6fe4045 R1'),(w2,'wickmarsh-settled','Wickmarsh R2 exact held source custody')]:
 j=json.loads((base/'CUSTODY.json').read_text())['members']
 for p in sorted((base/'production').glob('*')):
  if p.suffix not in ['.tscn','.gd','.tres','.glb','.json']or p.name.startswith('PF_Map001_'):continue
  q=j[p.relative_to(base).as_posix()];assert p.stat().st_size==q['bytes'];add(p,folder+'/'+p.name,q['sha256'],ref)
gr=json.loads((g/'production/Glenwick-physical-register.json').read_text());gh=json.loads((root/'Glenwick-R1-final-actual-source-native-optical-handoff.json').read_text())
for p in sorted((g/'production').glob('*')):
 if p.suffix not in ['.tscn','.gd','.tres','.glb','.json']or p.name.startswith('PF_Map001_'):continue
 if p.suffix=='.glb':
  t='Near'if 'Near'in p.name else'Far';exp=gr['native_tiers'][t]['native_glb']['sha256']
 else:exp=next(q['sha256']for q in gh['files']if Path(q['local_source']).resolve()==p)
 add(p,'glenwick/'+p.name,exp,'libfile_c3d7b61105588191ba2de621454a027b / exact Glenwick receipt')
mr=json.loads((m/'evidence/source-first-members.json').read_text());q={x['path']:x['sha256']for x in mr['members']}
for p in sorted((m/'production').glob('*')):
 if p.suffix not in ['.tscn','.gd','.tres','.glb','.json']or p.name.startswith('PF_Map001_')or 'PhysicalReliefControl'in p.name:continue
 add(p,'marshfold/'+p.name,q[p.relative_to(m).as_posix()],'libfile_0bec91672098819192aa5dc2ac4980d5 exact Marshfold source')
out={'scope':'Existing exact source bodies only, no donor copies or source modifications. Staging links ephemeral and not archived. Original stock, two candidate units, existing controlled gutter and original controller.','source_count':len(pins),'all_original_sha_verified':True,'existing_input_pins':pins}
(a/'production/existing-source-pins.json').write_text(json.dumps(out,indent=2)+'\n');print('exact',len(pins),'existing inputs; hardlinks only in ephemeral cold hosts')
