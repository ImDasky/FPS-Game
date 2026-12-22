"""Evidence preflight for DOT. This validates packet completeness. Art decisions stay external."""
from audit import *
import argparse
def template(family):
    current=read('current');old=read('detail');scope=[family]
    if family in ['window','office trim','upper glass']:scope=['window','office trim','upper glass']
    if family=='structure':scope.append('lining')
    def parts(snap):return {n:r for n,r in snap['records'].items() if r['family'] in scope}
    cur=parts(current);prior=parts(old)
    check(cur,'Unknown scope')
    def bit(r):return dict(family=r['family'],fingerprint=[r['shape'],r['finish'],r['placement']])
    return dict(scene=current['scene'],previous=old['scene'],scope=scope,author='',reviewer='',decision='HOLD',
        current={n:dict(**bit(r),change=delta(r,prior.get(n)),action='',basis='',evidence_group='') for n,r in cur.items()},
        removed={n:dict(**bit(r),replacement=[],reason='') for n,r in prior.items() if n not in cur},
        peer_differences={v['role']:'' for v in read('audit')['peer_differences']} if 'lining' in scope else {},
        evidence_groups={})
def check_bundle(receipt,expected,folder):
    for k in ['scene','previous','scope']:check(receipt[k]==expected[k],'Stale '+k)
    check(receipt['author'].strip() and receipt['reviewer'].strip() and receipt['author'].strip().casefold()!=receipt['reviewer'].strip().casefold(),'Independent reviewer needed')
    check(receipt['decision']=='READY_FOR_ART_REVIEW','Incomplete decision')
    for k in ('current','removed','peer_differences'):check(set(receipt[k])==set(expected[k]),'Incomplete '+k)
    groups=receipt['evidence_groups'];used=set()
    for name,r in receipt['current'].items():
        for key in ('family','fingerprint','change'):check(r[key]==expected['current'][name][key],'Changed record '+name)
        options=['retain'] if r['change']=='same' else ['inspect revision','retain']
        check(r['action'] in options and r['basis'].strip(),'Unexplained current part '+name)
        g=r['evidence_group'];check(g and g in groups,'No evidence for '+name)
        check(r['family']==groups[g]['family'],'Wrong family evidence '+name)
        used.add(g)
    check(used==set(groups),'Unbound evidence')
    for name,r in receipt['removed'].items():
        check(r['fingerprint']==expected['removed'][name]['fingerprint'] and r['family']==expected['removed'][name]['family'],'Changed record '+name)
        check(r['reason'].strip() and (r['replacement']==['retired'] or (r['replacement'] and set(r['replacement'])<=set(receipt['current']))),'Missing disposition '+name)
    for k,v in receipt['peer_differences'].items():check(v.strip(),'Unresolved peer '+k)
    allfiles=set()
    for name,group in groups.items():
        check(group['review_note'].strip(),'Review note required')
        files=group['files']
        check(set(files)=={'before','candidate','neutral','raking','installed','counterexample'},'Missing views '+name)
        for f,r in files.items():
            p=(folder/r['path']).resolve();check(p.is_relative_to(folder.resolve()) and p.is_file() and p.stat().st_size>0,'Bad evidence path')
            h=sha(p);check(h==r['sha256'] and h not in allfiles,'Duplicate or stale evidence')
            allfiles.add(h)
    return 'Packet complete. Requires human art decision and v6 review.'
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('family');g=ap.add_mutually_exclusive_group(required=True);g.add_argument('--create',type=Path);g.add_argument('--check',type=Path)
    p=ap.parse_args();run();expected=template(p.family)
    if p.create:
        with p.create.open('x',encoding='utf-8') as f:json.dump(expected,f,indent=2,ensure_ascii=False)
        print('Draft created. HOLD')
    else:print(check_bundle(json.loads(p.check.read_text('utf8')),expected,p.check.parent))
