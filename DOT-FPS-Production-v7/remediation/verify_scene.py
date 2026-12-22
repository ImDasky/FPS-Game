"""Check a supplied Blender project against the v7 snapshot without changing the project."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,json,subprocess
from bridge import check,sha,read,snapshot,report
from paths import compare
P=Path(__file__).resolve().parent
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene',type=Path)
    parser.add_argument('--baseline',action='store_true')
    parser.add_argument('--blender',default='blender')
    args=parser.parse_args()
    names={'candidate':'window','reopen':'reference','candidate-paths':'window-paths'} if args.baseline else {n:n for n in ['candidate','reopen','candidate-paths','windows']}
    ref=snapshot(names['candidate'])['scene']
    check(sha(args.scene)==ref,'File differs from the selected saved build')
    with TemporaryDirectory() as d:
        cmd=[args.blender,'-b',str(args.scene.resolve()),'-t','6','--python-exit-code','1','-P',str(P/'measured.py'),'--',d]
        subprocess.run(cmd,check=True)
        for local,stored in names.items():
            check(read(Path(d)/(local+'.json'))==snapshot(stored),'Measurement changed in '+stored)
            print('Verified',stored,flush=True)
    check(report()==snapshot('report'),'Part summary changed')
    check(compare()==snapshot('routes'),'Straight lanes changed')
    print('Matched',args.scene.name,ref)
if __name__=='__main__':main()
