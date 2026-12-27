"""Re-check the recovered native actual arrays, material pixels and geometry in two clean local Godot processes; no receiver substitute or GPU claim."""
import sys,subprocess,tempfile,os,json,shutil
from pathlib import Path
P=Path(__file__).resolve().parents[1];here=P/'recovery';root='work/map001/assets/04/F-DAMAGED_CARDBOARD-003/r1/production'
source=(P/'author/verify.gd').read_text().split(' var host=load(')[0]
source=source.replace('func run():','''func triangles(mesh:ArrayMesh)->PackedVector3Array:
 var a=mesh.surface_get_arrays(0);var vs=a[Mesh.ARRAY_VERTEX];var idx=a[Mesh.ARRAY_INDEX];var order=PackedVector3Array()
 if idx==null or idx.size()==0:return vs
 order.resize(idx.size());for j in idx.size():order[j]=vs[idx[j]]
 return order
func run():''').replace('fs[kind]=me.get_faces()','fs[kind]=triangles(me)').replace('load("res://controls/"+tier+"_Face.obj").get_faces()','triangles(load("res://controls/"+tier+"_Face.obj"))').replace('load("res://healed/"+tier+"_Face.obj").get_faces()','triangles(load("res://healed/"+tier+"_Face.obj"))')
source+=(' var host=load('+ (P/'author/verify.gd').read_text().split(' var host=load(',1)[1].split(' var report=',1)[0])
source+=' var report={"engine":Engine.get_version_info().string,"scope":"Two detached headless imports of original production meshes/maps, native renderer arrays + independent negative controls. Includes 8 native sidewalk visual geometry and physics seats and raised negative in the exact D-SIDEWALK-003 R2. Excludes target map placement, target GPU pixels, or final art grade.","count":checks.size(),"checks":checks,"failed":failed,"data":results};print("RESTORE ",JSON.stringify(report));quit(0 if failed.is_empty() else 2)\n'
(here/'verify-restored-receiver.gd').write_text(source)
for k in ('receiver-a','receiver-b'):
 with tempfile.TemporaryDirectory(prefix='Mallow-rehydrated-')as d:
  t=Path(d);host=P.parent/'threshold-real';shutil.copytree(host/'threshold',t/'host',ignore=shutil.ignore_patterns('*.b64part'));shutil.copytree(host/'donors',t,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.b64part'));home=t/'test-home';home.mkdir();dst=t/root;shutil.copytree(P/'production',dst,ignore=shutil.ignore_patterns('*.b64part'));shutil.copytree(here/'unfolded',t/'controls');shutil.copytree(here/'healed',t/'healed');shutil.copyfile(P/'proof/actual-source-sections.json',t/'sections.json');(t/'verify.gd').write_text(source);(t/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Mallow recovery fixture"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1');[q.mkdir(exist_ok=True) for q in (home/'config',home/'data',home/'cache')]
  for suffix,args in [('import',['--editor','--import','--quit']),('checks',['--script','res://verify.gd'])]:
   o=subprocess.run(['godot','--headless','--path',str(t),*args],env=env,capture_output=True,text=True,timeout=190);(here/(k+'-'+suffix+'.log')).write_text(o.stdout+'\n'+o.stderr)
   if o.returncode or 'ERROR:' in o.stderr:print('error',k,suffix,o.stderr[-1500:]);print(o.stdout[-720:]);raise SystemExit(1)
  line=next(z for z in o.stdout.splitlines() if z.startswith('RESTORE '));rec=json.loads(line[8:]);(here/(k+'.json')).write_text(json.dumps(rec,indent=2)+'\n');print(k,rec['count'],rec['failed'])
