"""Verify both separately supplied packed scenes and remeasure them in fresh Blender processes."""
import tempfile,subprocess,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent))
from kit.audit import D,check,read,verify,compile_run
def check_files(folder,exe='blender'):
    with tempfile.TemporaryDirectory() as td:
        for n in 'AB':
            src=Path(folder).resolve()/('Freight-'+n+'.blend');out=Path(td)/(n+'.json')
            prior=read(D/(n+'-check.json'))
            with src.open('rb') as f:check(hashlib.file_digest(f,'sha256').hexdigest()==prior['source'],'Source differs from distribution '+n)
            subprocess.run([exe,'-b',str(src),'-t','4','--python-exit-code','1','-P',str(P/'lab/reopen.py'),'--',str(out)],check=True)
            fresh=read(out);result=verify(compile_run(n),fresh)
            check(fresh['source']==prior['source'],'Source mismatch')
            print('Verified',n,result['pairs'],'paired points. Identical complete report:',fresh==prior)
if __name__=='__main__':
    if len(sys.argv) not in [2,3]:raise SystemExit('Usage: python kit/check_scenes.py DIRECTORY [BLENDER_EXECUTABLE]')
    check_files(*sys.argv[1:])
