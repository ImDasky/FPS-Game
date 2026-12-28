"""Full native replay: validates the official R1/R3 dependencies, then installs R4 only."""
from pathlib import Path
import argparse,os,shutil,subprocess
r=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser()
for k in ['foundation','r1','r3','out']:p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();h=a.out.resolve();e=r/'evidence';e.mkdir(exist_ok=True)
subprocess.run(['python3',str(a.r3/'tests/cold_front_host.py'),'--foundation',str(a.foundation),'--r1',str(a.r1),'--r3',str(a.r3),'--out',str(h)],check=True)
shutil.copytree(r/'production',h/'kit/r4/production');shutil.copy2(r/'tests/verify_bedded_return.gd',h/'verify_bedded_return.gd')
env=dict(os.environ,HOME=str(h/'.home'),XDG_CONFIG_HOME=str(h/'.home/config'),XDG_DATA_HOME=str(h/'.home/data'),XDG_CACHE_HOME=str(h/'.home/cache'),GODOT_SILENCE_ROOT_WARNING='1')
for nm,ls in [('cold-r4-import',['--editor','--import']),('real-native-return',['--script','res://verify_bedded_return.gd','--',str((e/'native-return.json').resolve())])]:
 with(e/(nm+'.log')).open('wb')as f:subprocess.run(['godot','--headless','--path',str(h),*ls],stdout=f,stderr=subprocess.STDOUT,env=env,check=True,timeout=180)
