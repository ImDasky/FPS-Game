"""Debian operator interface. Use a dedicated unprivileged account, never the vault admin."""
from pathlib import Path
import argparse
import json
import os
import sys
import subprocess
import tempfile
import team

def dispatch(root, dot, jobs, remote=team.REMOTE):
    team.label(dot)
    if not 1 <= len(jobs) <= 6 or len(set(jobs)) != len(jobs):
        raise ValueError('Provide one to six distinct authorized job IDs')
    for job in jobs:
        team.label(job)
    base = root / team.label(dot)
    base.mkdir(exist_ok=True, mode=0o700)
    if base.is_symlink():
        raise ValueError('Invalid team workspace')
    for job in jobs:
        try:
            path = team.claim(base,job,dot,remote)
        except (FileExistsError, subprocess.CalledProcessError):
            yield dict(job=job, state='STOP_CHECK_CLAIM')
        else:
            yield dict(dot=dot, job=job, state='RESERVED', input=str(path))

def status(root):
    for folder in sorted(root.glob('*/*')):
        if not folder.is_dir():
            continue
        receipt = folder/'receipt.json'
        state='CHECK_CLAIM'
        if receipt.is_file():
            state='RECEIPT_ON_DISK'
        elif (folder/'input').is_dir():
            state='AWAITING_REVIEW' if any((folder/'input').iterdir()) else 'RESERVED'
        yield dict(dot=folder.parent.name,job=folder.name,state=state)

def test():
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        team.git(path,'init','-q','--bare','test.git')
        remote=(path/'test.git').as_uri()
        root=path/'jobs'
        root.mkdir()
        jobs=['test-'+str(i) for i in range(6)]
        try:
            list(dispatch(root,'alpha',jobs+['overflow'],remote))
        except ValueError:
            pass
        else:
            raise AssertionError('Oversized batch accepted')
        run=list(dispatch(root,'alpha',jobs,remote))
        assert len(run)==6 and all(j['state']=='RESERVED' for j in run)
        duplicate=list(dispatch(root,'beta',[jobs[0]],remote))
        assert duplicate[0]['state']=='STOP_CHECK_CLAIM'
        for job in run:
            (Path(job['input'])/'fixture.txt').write_text(job['job'])
            result=team.publish(root/'alpha',job['job'],remote)
            assert result['state']=='REVIEW_PENDING'
        assert sum(j['state']=='RECEIPT_ON_DISK' for j in status(root))==6
        print('PASS: six receipts, duplicate refused, oversized batch refused')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='action',required=True)
    sub.add_parser('selftest')
    sub.add_parser('status')
    book=sub.add_parser('dispatch')
    book.add_argument('dot')
    book.add_argument('jobs',nargs='+')
    submit=sub.add_parser('publish')
    submit.add_argument('dot')
    submit.add_argument('job')
    args=cli.parse_args()
    if args.action=='selftest':
        test()
        sys.exit(0)
    if sys.platform!='linux' or os.geteuid()==0:
        sys.exit('Run on the Debian server as an unprivileged coordinator.')
    root=Path('/mnt/game-storage/fps-staging')
    if not root.parent.is_mount() or not root.is_dir() or root.is_symlink() or root.stat().st_uid!=os.geteuid():
        sys.exit('Check the asset mount and staging account first.')
    if args.action=='publish':
        print(json.dumps(team.publish(root/team.label(args.dot),args.job)))
    else:
        rows=status(root) if args.action=='status' else dispatch(root,args.dot,args.jobs)
        for row in rows:
            print(json.dumps(row),flush=True)
