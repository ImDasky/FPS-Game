from pathlib import Path
import argparse,shutil
def main():
 p=argparse.ArgumentParser()
 for k in ['foundation','src','host']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();h=a.host;h.mkdir(exist_ok=True,parents=True);assert not(h/'.godot').exists()
 def cp(s,d):d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(s,d)
 for f in a.foundation.rglob('*'):
  if f.is_file()and not any(t.startswith('.')for t in f.relative_to(a.foundation).parts)and f.suffix not in ['.uid','.import']:cp(f,h/f.relative_to(a.foundation))
 for f in (a.src/'production').glob('*'):
  if f.suffix in ['.glb','.gd','.tscn']:cp(f,h/'calver'/f.name)
 for f in (a.src/'tests').glob('*.gd'):cp(f,h/f.name)
 print('staged',h)
if __name__=='__main__':main()
