from pathlib import Path
import subprocess,shutil,sys,json
import argparse
ap=argparse.ArgumentParser();ap.add_argument('--r1',required=True,type=Path);ap.add_argument('--r2',required=True,type=Path);ap.add_argument('--foundation',required=True,type=Path);ap.add_argument('--out',required=True,type=Path);a=ap.parse_args()
def run(args):
 p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);return p.returncode,p.stdout
def test(host,tag,script,log):
 c,o=run(['godot','--headless','--path',str(host),'--script','res://'+script,'--',tag]);(a.r2/'evidence'/log).write_text(o);assert c==0 and 'ERROR:'not in o,(c,o[-1200:]);return json.loads(next(line for line in reversed(o.splitlines())if line.startswith('{')))
all={}
for i,tag in enumerate(['R2','R2','R1']):
 h=a.out/(['cold-a','deeper/cold-b','r1-negative'][i]);h.mkdir(parents=True,exist_ok=False)
 c,o=run([sys.executable,str(a.r1/'source/stage_host.py'),'--foundation',str(a.foundation),'--src',str(a.r1),'--host',str(h)]);assert c==0,o
 if tag=='R2':
  for f in (a.r2/'production').glob('CalverYard*.glb'):shutil.copyfile(f,h/'calver'/f.name)
 shutil.copyfile(a.r2/'tests/measure_real_radial_joints.gd',h/'measure_real_radial_joints.gd')
 c,o=run(['godot','--headless','--editor','--path',str(h),'--import']);(a.r2/'evidence'/('import-'+str(i)+'.log')).write_text(o);assert c==0 and 'ERROR:' not in o,(c,o[-900:])
 actual=test(h,tag,'measure_real_radial_joints.gd','actual-radial-'+str(i)+'.log');assert not actual['failures']
 rec={'actual_geometry':actual}
 if tag=='R2':
  for k,n in [('native','verify_calver.gd'),('seams','check_calver_surface_contacts.gd'),('resources','survey_calver.gd')]:
   rr=test(h,tag,n,k+'-'+str(i)+'.log');assert not rr['failures'];rec[k]=rr
 all[str(i)]=rec
assert all['0']==all['1'];result={'id':'D-INTERSECTION-001 R2','double_R2_native_match':True,'R1_held_original_control':all['2']['actual_geometry'],'R2_real_geometry':all['0']['actual_geometry'],'R2_route_and_grade':all['0']['native'],'R2_seam_guard':all['0']['seams']['tiers'],'measured_native_resource_count':{t:{k:v for k,v in row.items()if k!='original_image_dimensions'}for t,row in all['0']['resources']['actual_native_tiers'].items()}};out=a.r2/'evidence/independent-cold-geometry-and-route-comparison.json';out.write_text(json.dumps(result,indent=2)+'\n');print('double-R2 and cold-R1 passed',out.stat().st_size)
