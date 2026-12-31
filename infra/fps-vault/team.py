"""Client-side transfer helper for Dots and Macs for the private, dedicated FPS-Game-Assets repository."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import tempfile
import unicodedata

REMOTE = os.environ.get('FPS_ASSET_REMOTE','http://127.0.0.1:3310/fpsowner/FPS-Game-Assets.git')
if not re.fullmatch(r'(?:http://127[.]0[.]0[.]1:3310|https://[a-zA-Z0-9.-]+(?::[0-9]+)?)/fpsowner/FPS-Game-Assets[.]git', REMOTE):
    raise ValueError('Use an approved HTTPS asset origin or the local tunnel, without credentials')

def git(cwd, *args, skip=False):
    env = dict(os.environ, GIT_LFS_SKIP_SMUDGE='1' if skip else '0')
    return subprocess.run(['git', *args], cwd=cwd, env=env, check=True,
                          stdout=subprocess.PIPE, text=True).stdout.strip()

def label(value):
    if not re.fullmatch('[a-z0-9][a-z0-9_-]{0,90}', value):
        raise ValueError('Expected a lowercase assignment ID, letters, digits, _ or -')
    return value

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()

def inventory(root):
    result = {}
    names = set()
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Expected a payload folder')
    for folder, dirs, files in os.walk(root, onerror=lambda e: (_ for _ in ()).throw(e)):
        for name in dirs + files:
            path = Path(folder)/name
            relative = path.relative_to(root).as_posix()
            normalized = unicodedata.normalize('NFC', relative).casefold()
            if (name.startswith('.') or name.lower().endswith(('.pem','.key','.p12','.env','.pfx'))
                or any(ord(c)<32 or c in ':\\' for c in name)
                or path.is_symlink() or normalized in names):
                raise ValueError('Unsafe or ambiguous payload path: '+relative)
            names.add(normalized)
            if name in files:
                if not path.is_file() or path.stat().st_nlink != 1:
                    raise ValueError('Expected standalone regular file')
                result[relative] = digest(path)
    if not result:
        raise ValueError('No files to upload')
    return result

def claim(root, job, actor, remote=REMOTE):
    branch = 'jobs/'+label(job)
    label(actor)
    root = root/job
    root.mkdir(mode=0o700)
    repo = root/'control'
    git(root,'init','-q','-b',branch,'control')
    git(repo,'config','user.name',actor)
    git(repo,'config','user.email',actor+'@fps.invalid')
    git(repo,'lfs','install','--local')
    git(repo,'remote','add','origin',remote)
    (repo/'claim.json').write_text(json.dumps(dict(job=job, actor=actor, nonce=secrets.token_hex(16))))
    (repo/'.gitattributes').write_text('payload/** filter=lfs diff=lfs merge=lfs -text\n')
    git(repo,'add','claim.json','.gitattributes')
    git(repo,'commit','-qm','Reserve '+job)
    # Independent root commits cannot fast-forward an existing reservation.
    git(repo,'push','-q','origin','HEAD:refs/heads/'+branch)
    (root/'input').mkdir()
    return root/'input'

def verify(repo, job, commit):
    if git(repo,'rev-parse','HEAD') != commit:
        raise ValueError('Unexpected remote revision')
    git(repo,'lfs','install','--local')
    git(repo,'lfs','pull','--include=payload/**','--exclude=')
    git(repo,'lfs','fsck')
    actual = inventory(repo/'payload')
    if actual != json.loads((repo/'sha256.json').read_text()):
        raise ValueError('Remote payload failed digest verification')
    return dict(job=job, revision=commit, files=len(actual), state='REVIEW_PENDING')

def restore(root, job, commit, remote=REMOTE):
    if not re.fullmatch('[a-f0-9]{40}',commit):
        raise ValueError('Require a full Git revision')
    branch = 'jobs/'+label(job)
    git(root,'clone','-q','--no-checkout','--single-branch','--branch',branch,remote,job,skip=True)
    dest = root/job
    git(dest,'checkout','-q','--detach',commit,skip=True)
    return verify(dest,job,commit)

def publish(root, job, remote=REMOTE):
    loc = root/label(job)
    repo = loc/'control'
    branch = 'jobs/'+job
    if git(repo,'remote','get-url','--push','origin') != remote or git(repo,'branch','--show-current') != branch:
        raise ValueError('Unexpected remote or branch')
    head = git(repo,'rev-parse','HEAD')
    remote_head = git(repo,'ls-remote','origin','refs/heads/'+branch).split()[0]
    if not (repo/'sha256.json').exists():
        if head != remote_head or git(repo,'status','--porcelain'):
            raise ValueError('Inspect conflicting reservation')
        expected = inventory(loc/'input')
        shutil.copytree(loc/'input',repo/'payload',symlinks=True)
        if inventory(repo/'payload') != expected:
            raise ValueError('Input changed while copying')
        (repo/'sha256.json').write_text(json.dumps(expected,sort_keys=True))
        git(repo,'add','-f','--','sha256.json','payload')
        tracked = git(repo,'lfs','ls-files','-n').splitlines()
        if len(tracked) != len(expected):
            raise ValueError('Missing LFS pointer. Check for empty files.')
        git(repo,'commit','-qm','Submit '+job+' for review')
        head = git(repo,'rev-parse','HEAD')
    if not git(repo,'ls-tree','HEAD','sha256.json') or git(repo,'status','--porcelain'):
        raise ValueError('Incomplete local submission, inspect before retry')
    git(repo,'push','-q','origin','HEAD:refs/heads/'+branch)
    with tempfile.TemporaryDirectory() as check:
        receipt = restore(Path(check),job,head,remote)
    (loc/'receipt.json').write_text(json.dumps(receipt,indent=2))
    return receipt

def demo(root,remote):
    prefix='probe-'+secrets.token_hex(5)
    def worker(i):
        job=prefix+'-'+str(i)
        target=claim(root,job,'pilot-'+str(i),remote)
        (target/'sample.bin').write_bytes(os.urandom(65536))
        return publish(root,job,remote)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        return list(pool.map(worker,range(1,7)))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    cmd=parser.add_subparsers(dest='command',required=True)
    for name,params in {'claim':['job','actor'],'publish':['job'],'restore':['job','commit'],'probe':[],'selftest':[]}.items():
        sub=cmd.add_parser(name)
        for param in params:
            sub.add_argument(param)
    args=parser.parse_args()
    root=Path.cwd()
    if args.command=='selftest':
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            git(root,'init','-q','--bare','remote.git')
            remote=(root/'remote.git').as_uri()
            results=demo(root,remote)
            other=root/'duplicate'
            other.mkdir()
            try:
                claim(other,results[0]['job'],'contender',remote)
            except subprocess.CalledProcessError as err:
                if err.cmd[1]!='push' or (other/results[0]['job']/'input').exists():
                    raise
            else:
                raise RuntimeError('Duplicate accepted')
            print('PASS: six isolated LFS restores and duplicate blocked')
    elif args.command=='probe':
        print(json.dumps(demo(root,REMOTE),indent=2))
    elif args.command=='claim':
        print(claim(root,args.job,args.actor))
    elif args.command=='publish':
        print(json.dumps(publish(root,args.job),indent=2))
    else:
        print(json.dumps(restore(root,args.job,args.commit),indent=2))
