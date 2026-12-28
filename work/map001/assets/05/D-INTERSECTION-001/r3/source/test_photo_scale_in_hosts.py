from pathlib import Path
import argparse,json,sys,subprocess,shutil
p=argparse.ArgumentParser()
for k in ['r1','r2','r3','foundation','out']:p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();results={}
def run(cmd,log):
 q=subprocess.run(cmd,capture_output=True,text=True);out=q.stdout+q.stderr;(a.r3/'evidence'/log).write_text(out);assert q.returncode==0 and 'ERROR:'not in out,(q.returncode,log,out[-1000:]);return out
def test(host,n,tag,log):
 out=run(['godot','--headless','--path',str(host),'--script','res://'+n,'--',tag],log);j=json.loads(next(l for l in reversed(out.splitlines())if l.startswith('{')));assert not j['failures'];return j
for i,t in enumerate(['R3','R3','R2']):
 h=a.out/['fresh','another/nested','control'][i];h.mkdir(exist_ok=False,parents=True);run([sys.executable,str(a.r1/'source/stage_host.py'),'--src',str(a.r1),'--foundation',str(a.foundation),'--host',str(h)],'stage-'+str(i)+'.log')
 for f in (a.r3 if t=='R3'else a.r2).joinpath('production').glob('CalverYard*.glb'):shutil.copyfile(f,h/'calver'/f.name)
 for f in [a.r3/'tests/verify_native_paving_metric.gd',a.r2/'tests/measure_real_radial_joints.gd']:shutil.copyfile(f,h/f.name)
 run(['godot','--headless','--editor','--path',str(h),'--import'],'import-'+str(i)+'.log');r={'metric':test(h,'verify_native_paving_metric.gd',t,'native-tiledensity-'+str(i)+'.log')}
 if t=='R3':r.update(routes=test(h,'verify_calver.gd',t,'routes-'+str(i)+'.log'),unchanged_physical_r2_kerfs=test(h,'measure_real_radial_joints.gd','R2','kerfs-'+str(i)+'.log'))
 results[str(i)]=r
assert results['0']==results['1'];(a.r3/'evidence/actual-two-host-R3-and-R2-metric-control.json').write_text(json.dumps({'R3_independent_cold_hosts_match':True,'R3':results['0'],'R2_control':results['2']},indent=2)+'\n');print('Passed two R3 and a R2 optical metric control')
