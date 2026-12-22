"""Exercise reservations on disposable local repositories without contacting GitHub."""
import subprocess,sys,tempfile
from pathlib import Path
script=Path(__file__).with_name('claims.py').resolve()
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    def run(c,*args,reject=None):
        result=subprocess.run(args,cwd=c,capture_output=True,text=True)
        if reject:assert result.returncode and reject in result.stderr,result
        else:assert result.returncode==0,result
        return result.stdout
    run(root,'git','init','--bare','-b','main','store')
    def worker(agent):
        c=root/agent
        run(root,'git','clone','store',agent)
        run(c,'git','config','user.name','Fixture')
        run(c,'git','config','user.email','fixture@example.invalid')
        if agent=='a':
            run(c,'git','commit','--allow-empty','-m','start')
            run(c,'git','push','origin','main')
        run(c,'git','switch','-c','agent/'+agent+'/trial')
        return lambda *a,**kw:run(c,sys.executable,str(script),*a,**kw)
    a,b=worker('a'),worker('b')
    a('claim','art/brick')
    b('claim','Art',reject='overlaps')
    b('claim','art/BRICK/master.blend',reject='overlaps')
    b('claim','art/brickwork')
    (root/'a/art/brick').mkdir(parents=True)
    (root/'a/art/brick/test').write_text('ok')
    a('check')
    (root/'a/other').write_text('bad')
    a('check',reject='Outside reservation')
    b('release');a('release')
    assert b('list').strip()=='{}'
    print('Two independent clones passed reservation, overlap, scope and release checks.')
