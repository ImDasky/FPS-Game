from pathlib import Path
import os,sys,shutil,subprocess,json,tempfile
P=Path(__file__).resolve().parents[1]; receiver=Path(sys.argv[1]).resolve(); variant=(sys.argv[2] if len(sys.argv)>2 else 'cold1')
with tempfile.TemporaryDirectory(prefix='bracken04_'+variant+'_') as td:
 td=Path(td);home=td/'home';os.makedirs(home);env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home/'xdg'),XDG_CONFIG_HOME=str(home/'config'),XDG_CACHE_HOME=str(home/'cache'));[q.mkdir(parents=True,exist_ok=True) for q in (home/'xdg',home/'config',home/'cache')]
 (td/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Bracken isolated receiving proof"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 old=td/'work/map001/assets/04/F-BRICK-003/r2/production';archive=Path(os.environ.get('BRACKEN_ORIGINAL',str(P.parent/('r2' if (P.parent/'r2/production').is_dir() else 'Bracken')/'production')));shutil.copytree(archive,old,ignore=shutil.ignore_patterns('*.b64part'))
 canon=td/'work/map001/assets/04/F-BRICK-003/postreset-bed-v1/production';(canon/'meshes').mkdir(parents=True)
 for tier in ('Near','Far'):shutil.copy2(P/'production'/'meshes'/(tier+'_Body.obj'),canon/'meshes'/(tier+'_Body.obj'))
 shutil.copy2(P/'production/F-BRICK-003.tscn',canon/'F-BRICK-003.tscn');shutil.copy2(P/'proof/physical-bed-receipt.json',td/'physical-bed-receipt.json');shutil.copytree(receiver/'threshold',td/'host');shutil.copytree(receiver/'donors',td,dirs_exist_ok=True)
 shutil.copyfile(P/'author'/'verify.gd',td/'verify.gd');shutil.copyfile(P/'proof'/'design-witnesses.json',td/'witnesses.json')
 # Use normal Godot toolchain with detached cache, no writing into another author's original.
 a=subprocess.run(['godot','--headless','--path',str(td),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240)
 if a.returncode or 'ERROR:' in a.stderr:print(a.stderr[-2500:]);raise SystemExit(1)
 if '--freeze-settings' in sys.argv:
  for side in sorted(canon.glob('maps/*.png.import')):
   rr=side.read_text();rr=rr.replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0')
   rr=__import__('re').sub(r'(?m)^compress/mode=[0-9]+','compress/mode=0',rr)
   rr=__import__('re').sub(r'(?m)^compress/normal_map=[0-9]+','compress/normal_map=2',rr)
   side.write_text(rr);shutil.copyfile(side,P/'production'/'maps'/side.name)
  # Reimport the explicitly pinned settings from fresh manager data, not previously decoded cached mipmaps.
  for tex in canon.glob('maps/*.png'):os.utime(tex,None)
  z=subprocess.run(['godot','--headless','--path',str(td),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240)
  if z.returncode or 'ERROR:' in z.stderr:print(z.stderr[-2500:]);raise SystemExit(1)
 run=subprocess.run(['godot','--headless','--path',str(td),'--script','res://verify.gd'],env=env,capture_output=True,text=True,timeout=120)
 print(run.stderr[-1500:]);line=next((r for r in run.stdout.splitlines() if r.startswith('BRACKEN_NATIVE_RESULT ')),None)
 if not line:print(run.stdout[-1200:]);raise SystemExit(2)
 data=json.loads(line.split(' ',1)[1]);(P/'proof'/f'actual-native-{variant}.json').write_text(json.dumps(data,indent=2)+'\n')
 print(data['count'],data['failed'],data['data']);raise SystemExit(run.returncode)
