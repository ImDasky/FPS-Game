"""Two completely independent Godot 4.8 imports of the revised Godot mesh + shared R4 material.
argv = R1_ROOT R3_ROOT R4_ROOT ORIGINAL_SIDEWALK_FIXTURE_ROOT.
"""
from pathlib import Path
import sys,shutil,tempfile,subprocess,os,json,hashlib
here=Path(__file__).resolve().parents[1];r1,r3,r4,receiver=map(lambda p:Path(p).resolve(),sys.argv[1:5]);canon=Path('work/map001/assets/04/F-WOOD-003')
checksums=json.loads((here/'proof/physical-runout-stations.json').read_text())
for tier in ('Near','Far'):assert checksums[tier]['source_sha256']==hashlib.sha256((here/'production/meshes'/f'SM_Avenwood_{tier}.obj').read_bytes()).hexdigest()
for phase in ('discover','cold_a','cold_b'):
 with tempfile.TemporaryDirectory(prefix='Avenwood-R5-1-'+phase+'-') as td:
  tmp=Path(td);d=tmp/'project'if phase!='cold_b'else tmp/'different/nested/root';d.mkdir(parents=True);h=tmp/'home';h.mkdir();env=dict(os.environ,HOME=str(h),XDG_CACHE_HOME=str(h/'cache'),XDG_CONFIG_HOME=str(h/'config'),XDG_DATA_HOME=str(h/'data'))
  (d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Avenwood R5.1 near-field shoulder test"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  shutil.copytree(r1/'production',d/canon/'r1/production');shutil.copytree(r3/'production',d/canon/'r3/production',ignore=shutil.ignore_patterns('maps','MAT_Avenwood.tres'));shutil.copytree(r4/'production',d/canon/'r4/production');shutil.copytree(here/'production',d/canon/'r5-1/production')
  shutil.copytree(receiver/'threshold',d/'host',ignore=shutil.ignore_patterns('*.b64part'));shutil.copytree(receiver/'donors',d,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.b64part'))
  shutil.copyfile(here/'proof/form-metrics.json',d/'form-metrics.json');shutil.copyfile(r3/'proof/sections.json',d/'sections.json');shutil.copyfile(here/'proof/physical-runout-stations.json',d/'stations.json');shutil.copyfile(here/'author/verify.gd',d/'verify.gd')
  cmd=['godot','--headless','--path',str(d)]
  def run(c):
   r=subprocess.run(cmd+c,env=env,capture_output=True,text=True,timeout=180)
   if r.returncode or 'ERROR:' in r.stderr:raise RuntimeError(r.stdout+'\n'+r.stderr)
   return r.stdout
  run(['--editor','--import','--quit'])
  if phase=='discover':
   for f in (d/canon/'r5-1/production/meshes').glob('*.obj.import'):
    (here/'production/meshes'/f.name).write_text(f.read_text().replace('generate_tangents=false','generate_tangents=true'))
   continue
  output=run(['--script','res://verify.gd']);r=json.loads(next(line.split(' ',1)[1]for line in output.splitlines()if line.startswith('AVENWOOD_RESULT ')));assert r['count']>=37 and not r['failed']
  (here/'proof'/f'{phase}-native.json').write_text(json.dumps(r,indent=2)+'\n');print(phase,r['count'],r['failed'])
