"""Cooperative path reservations shared via origin. Never checks out or edits a working tree."""
import argparse, datetime, json, subprocess, sys, re, unicodedata
REF='refs/heads/agent-reservations'
def git(*args,data=None):
    return subprocess.check_output(['git',*args],input=data,text=True).strip()
def norm(path):
    path=unicodedata.normalize('NFC',path.rstrip('/')).casefold()
    if any(p in ('','.','..','.git') for p in path.split('/')) or '\\' in path or any(c in path for c in '*?[]'):
        sys.exit('Use literal repo-relative paths, one per argument.')
    return path
def touches(a,b):
    return (a+'/').startswith(b+'/') or (b+'/').startswith(a+'/')
def snapshot():
    ref=git('ls-remote','--heads','origin',REF)
    if not ref:return '',{}
    sha=ref.split()[0]
    git('fetch','--quiet','--no-tags','--no-write-fetch-head','origin',REF)
    return sha,json.loads(git('show',sha+':claims.json'))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['list','claim','release','check'])
    p.add_argument('paths',nargs='*')
    p.add_argument('--base',default='origin/main')
    a=p.parse_args()
    head,claims=snapshot()
    if a.action=='list':
        print(json.dumps(claims,indent=2));return
    branch=git('branch','--show-current')
    if not re.fullmatch(r'agent/[a-z0-9._-]+/[a-z0-9._-]+',branch):
        sys.exit('Use a unique agent/<owner>/<task> branch.')
    if a.action=='claim':
        paths=sorted(set(map(norm,a.paths)))
        if not paths or branch in claims:sys.exit('Supply paths for a new claim. Existing claims cannot be overwritten.')
        for peer,item in claims.items():
            for x in paths:
                for y in item['paths']:
                    if touches(x,y):sys.exit(f'{x} overlaps {peer} ({y})')
        claims[branch]=dict(paths=paths,base=git('rev-parse','HEAD'),
            started=datetime.datetime.now(datetime.timezone.utc).isoformat())
    elif branch not in claims:sys.exit('No claim for '+branch)
    elif a.action=='check':
        changed=set()
        for args in [('diff','--no-renames','--name-only','-z',git('merge-base',a.base,'HEAD')),
                     ('ls-files','--others','--exclude-standard','-z')]:
            result=subprocess.check_output(['git',*args]).decode().split('\0')
            changed.update(x for x in result if x)
        outside=[x for x in changed if not any((norm(x)+'/').startswith(y+'/') for y in claims[branch]['paths'])]
        if outside:sys.exit('Outside reservation: '+str(sorted(outside)))
        print(len(changed),'paths within reservation');return
    else:del claims[branch]
    blob=git('hash-object','-w','--stdin',data=json.dumps(claims,sort_keys=True,indent=2)+'\n')
    tree=git('mktree',data='100644 blob '+blob+'\tclaims.json\n')
    rev=git('commit-tree',tree,*(['-p',head] if head else []),'-m',a.action+' '+branch)
    # A concurrent update makes this a non-fast-forward. Never force or retry blindly.
    git('push','origin',rev+':'+REF)
    print(a.action,branch,rev)
if __name__=='__main__':main()
