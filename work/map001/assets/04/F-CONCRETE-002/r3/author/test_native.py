from pathlib import Path
import shutil,tempfile,sys,json,os,subprocess
D=Path(__file__).resolve().parents[1];P=D/'production';E=D/'proof';scene='F-CONCRETE-002.tscn';logs={}
with tempfile.TemporaryDirectory(prefix='map001-civic-step-') as folder:
 T=Path(folder);proj=T/'host';dest=proj/'original_kit/private_clutter';dest.mkdir(parents=True);qa=proj/'qa';qa.mkdir()
 for sub in ('materials','meshes','textures','collision'):shutil.copytree(P/sub,dest/sub)
 shutil.copy(P/scene,dest/scene);shutil.copy(E/'NoCoarseRelief.obj',qa/'NoCoarseRelief.obj');(qa/'NoCoarseRelief.obj.import').write_text(next((P/'meshes').glob('*_Near.obj.import')).read_text().replace('SM_URB_CivicPrecastNosing_002_Near.obj','NoCoarseRelief.obj').replace('res://meshes/','res://qa/').replace(next((P/'meshes').glob('*_Near.obj.import')).read_text().split('uid="')[1].split('"')[0],'uid://c6fp6kw2p5svm'));(proj/'project.godot').write_text((P/'project.godot').read_text().replace('res://'+scene,'res://original_kit/private_clutter/'+scene))
 env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CONFIG_HOME=str(T/'cfg'),XDG_CACHE_HOME=str(T/'cache'),XDG_DATA_HOME=str(T/'data'))
 for tag,c in [('cold-import',['godot','--headless','--editor','--path',str(proj),'--import']),('startup',['godot','--headless','--path',str(proj),'--quit-after','4']),('native',['godot','--headless','--path',str(proj),'--script',str(D/'author/verify_fragment.gd'),'--','res://original_kit/private_clutter',str(E/'native-readback.json')])]:
  res=subprocess.run(c,env=env,capture_output=True,text=True,timeout=100);txt=(res.stdout+res.stderr).replace(str(T),'$TEMP').replace(str(D),'$ASSET');(E/(tag+'.log')).write_text(txt);logs[tag]={'returncode':res.returncode,'errors':[line for line in txt.splitlines() if 'ERROR:' in line]};print(tag,logs[tag])
(E/'native-run.json').write_text(json.dumps(logs,indent=2)+'\n')
if any(r['returncode'] or r['errors'] for r in logs.values()):sys.exit(1)
