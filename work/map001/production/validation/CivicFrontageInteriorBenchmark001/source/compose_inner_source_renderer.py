"""Reuse the actual previous corrected native-axis camera renderer unchanged for
StandardMaterial3D and exact original archived Wicklow shader correspondence for
only the three real older shader role families. No material replacements."""
from pathlib import Path
import hashlib,sys
q,old=map(Path,sys.argv[1:3]);p=old/'tests/photograph_actual_frontage.py';assert hashlib.sha256(p.read_bytes()).hexdigest()=='bf9cbeac1ebc40c770ec4e73ba42652441e09b8dcba47c717d491aa7860c97c7'
s=p.read_text()
s=s.replace('import math,sys,hashlib,json,bpy,numpy as np','import math,sys,hashlib,json,bpy,numpy as np,zipfile,ast',1)
s=s.replace("data,host,q=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);out=q/'previews/corrected-native-axis';out.mkdir(exist_ok=True)","data,host,q,archive=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);out=q/'previews';out.mkdir(exist_ok=True)",1)
s=s.replace("q/'source/actual-frontage-source-lock.json'","q/'source/actual-inner-context-source-lock.json'",1).replace("['entries']","['all_source_pins']",1)
s=s.replace("assert validation['status']=='PASS',validation['failures']","assert validation['status']=='HOLD' and validation['checks_passed']==1111 and validation['failures']==['actual original 6mm fixed sidelights front/back','actual transformed original six capsule crossing 2.31 true'],validation",1)
# Same prior actual source standard shader. The original archived room renderer
# already supports the actual old shader_role native UV encoding/wood endcut/cloth.
needle='mats={k:nodes(k,v)for k,v in j[\'materials\'].items()};geometry={}'
insert="""# Exact old original furnished room's material shader correspondence from
# the already retained source archive, for native ShaderMaterial roles only.
assert sha(archive)=='d9f7737f96d960ece1b47d128daaa7af7eed543a25ba2dff90d83a45bdaded6b'
with zipfile.ZipFile(archive)as z:
 oldshader=z.read('Editable-sources/work/map001/assets/01/A-WALL-008/r1.4-assembled/source/photograph_godot_receiver.py')
assert hashlib.sha256(oldshader).hexdigest()=='1e1dff5fef801525bb6399e7545f3ffd9e770902dfea56bf8a530be788458829'
tree=ast.parse(oldshader);mode='beauty';images={};palette={}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ['tex','conv','scalar','component','att','mat']],type_ignores=[]),'exact archived source shader correspondence','exec'))
for m in j['materials'].values():
 if m['kind']=='shader':
  assert m.get('shader','').startswith('res://')
  for path in [m['shader']]+[v for v in m['uniforms'].values()if isinstance(v,str)and v.startswith('res://')]:
   k=path[6:];assert k in lock and sha(host/k)==lock[k]['sha256']
mats={k:nodes(k,v)for k,v in j['materials'].items()if v['kind']=='standard'}
assert sum(v['kind']=='shader'for v in j['materials'].values())==5
geometry={}"""
assert needle in s;s=s.replace(needle,insert,1)
needle=""" if len(t):
  uv=t.copy();uv[:,1]=1-uv[:,1];m.uv_layers.new(name='Actual decoded native UV').data.foreach_set('uv',uv[loops].astype('float32').ravel())"""
replace=""" native=j['materials'][mh];shader=native.get('uniforms',{});parts=['authored'];slots=np.zeros(len(idx),np.int32)
 if len(t):
  uv=t.copy();uv[:,1]=1-uv[:,1]
  # Same exact original source material role thresholds from prior Wicklow
  # source renderer; no texture changes or synthetic fallback.
  if 'face_color'in shader:
   parts+=['end'];end=np.abs(t[:,1])>90;uv[end,0]-=64.;uv[end,1]-=99.;slots[end[idx].all(axis=1)]=1
  elif 'weave_color'in shader:
   parts+=['binding','sole'];vm=np.abs(t[idx,1]).mean(axis=1);slots[vm>25.]=1;slots[vm>74.]=2
  m.uv_layers.new(name='Actual decoded native UV').data.foreach_set('uv',uv[loops].astype('float32').ravel())"""
assert needle in s;s=s.replace(needle,replace,1)
s=s.replace("m.materials.append(mats[mh]);geometry[key]=m;return m","""if native['kind']=='standard':m.materials.append(mats[mh])
 else:
  for part in parts:m.materials.append(mat(mh,part))
  m.polygons.foreach_set('material_index',slots)
 geometry[key]=m;return m""",1)
# Prior renderer's UV check used .get direct standard key; shader inputs actual UVs are mandatory.
s=s.replace("not j['materials'][mh]['albedo_map']","not j['materials'][mh].get('albedo_map') and j['materials'][mh]['kind']=='standard'",1)
s=s.replace("context_added':context","inner_room_added':context",1)
s=s.replace("'-actual-composed'if context else'-street-only'","'-actual-inner-room'if context else'-original-frontage-only'",1)
s=s.replace("'actual_unchanged_street_surface_instances':old,'actual_context_surface_instances':new","'actual_unchanged_original_frontage_surfaces':old,'actual_added_original_inner_room_surfaces':new",1)
s=s.replace('FRONTAGE_REAL_SOURCE','FRONTAGE_INNER_REAL_SOURCE',1)
s=s.replace('Matched street-only control hides only original context asset instances.','Same exact original composed frontage baseline; matched control hides only original inner room placements. Full native gate HOLD: bin occludes three sidelights and existing Marshfold causes eight outward capsule wall contacts; these failures retained. No source body or collision alteration. Shader role CPU correspondence exact prior archived source driver on only five actual native ShaderMaterial roles, not GPU parity.',1)
(q/'tests/photograph_actual_inner_context.py').write_text(s)
