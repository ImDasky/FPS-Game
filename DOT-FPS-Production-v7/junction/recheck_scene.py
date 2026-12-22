"""Audit measurements from a fresh Blender process against the fixed GATE-03 study."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from junction.audit import actual,read,D,digest,require
if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('Usage: python junction/recheck_scene.py scene.blend measurements.json')
    scene,run=map(Path,sys.argv[1:])
    r=read(run)
    require(r['source']==digest(scene),'Wrong source file')
    print(actual(read(D/'model.json'),r))
    supplied=read(D/'readback.json')
    print('Matches distributed source digest:',r['source']==supplied['source'])
    print('Same readback including digest:',r==supplied)
