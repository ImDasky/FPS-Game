"""Part-level hold points for the first freight site. Human decisions are never synthesized."""
import argparse,hashlib,json,csv
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
R=P/'records'
def read(p):return json.loads(Path(p).read_text('utf8'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(b,msg):
    if not b:raise ValueError(msg)
def slug(f):return 'qa_'+f.replace(' ','_')
def fp(v):return [v[k] for k in ('shape','placement','finish')]
def snapshot(n):return read(R/(n+'.json'))
def rules():return read(P/'criteria.json')
protect={'masonry','switch','meter','window','office trim','upper glass','concrete','reflection'}
peers={'service.'+side+'.'+sub:prefix+str(i) for i,side in enumerate('LR') for sub,prefix in [('core','jamb'),('lip','lip'),('boot','foot')]}
def compare(old,new):
    for n in sorted(set(old)|set(new)):
        a=old.get(n);b=new.get(n);r=b or a
        if a and b:check(a['family']==b['family'],'Class changed. Reconcile '+n)
        status='added' if not a else 'removed' if not b else 'same' if fp(a)==fp(b) else 'revised'
        yield n,r['family'],status,r
def audit(a,b,u,v,w,g):
    old=a['records'];new=b['records']
    check(a['scene']==u['source'] and b['scene']==v['source']==w['scene']==g['scene'] and a['scene']!=b['scene'],'Stale readback')
    check(a['controls']==b['controls'] and b['controls'][::2]==[12,34],'Skin or collision drift')
    for k in ['layout','layout_key','seams','panels','gates','portals']:check(u[k]==v[k],'Fit drift in '+k)
    check(len(w['tests'])==352 and len({(t['x_mm'],t['z_mm'],t['group']) for t in w['tests']})==352 and all(t['ok'] is True for t in w['tests']),'Window sample mismatch')
    for hit in w['tests']:
        prefix=hit['expected']
        lo,hi=hit['limits_mm']
        check(hit['hit'].startswith(tuple(prefix) if isinstance(prefix,list) else prefix) and lo<=hit['y_mm']<=hi,'Contradictory window sample')
    check(g['flat_control_faces']==0 and g['paving_hashes']==190 and g['openings']==5 and len(g['faces_per_level_mm'])==6 and g['water_faces']==sum(g['faces_per_level_mm'].values())>0,'Bad paving readback')
    check(len(b['images'])==v['packed']==56 and all(len(h)==64 for h in b['images'].values()) and a['images'].items()<=b['images'].items(),'Packed input loss')
    check(set(t['family'] for t in new.values())==set(rules()),'Unassigned or missing family')
    for n,s in peers.items():
        r=new[n];p=n.replace('service.','freight.')
        check(r['sheet']==s and r['uv']>0 and r['kinds']==['mapped'] and r['finish']!=old[n]['finish'],'Unresolved receiver '+n)
        check(new[p]['finish']==old[p]['finish'] and fp(new[p])==fp(old[p]),'Changed peer '+p)
    counts={f:Counter() for f in rules()}
    for n,f,status,r in compare(old,new):
        if f in protect:check(status=='same','Protected part differs '+n)
        counts[f][status]+=1
    return dict(scene=b['scene'],baseline=a['scene'],packed=v['packed'],counts=counts,totals=dict(sum(counts.values(),Counter())),candidate=len(new),previous=len(old),status='HOLD')
def report():
    if __package__:from . import paths
    else:import paths
    check(paths.compare()==snapshot('routes'),'Recheck path projection')
    return audit(*(snapshot(n) for n in ['window','candidate','reference','reopen','windows','ground']))
def export():
    d=report();(R/'report.json').write_text(json.dumps(d,indent=2))
    a,b=(snapshot(n)['records'] for n in ['window','candidate'])
    with (P/'Parts.csv').open('w',newline='',encoding='utf-8') as fh:
        w=csv.writer(fh);w.writerow(['part','family','delta','materials','mapping','UV sets','role','task','decision'])
        for n,f,s,r in compare(a,b):w.writerow([n,f,s,' | '.join(r['materials']),r['sheet'],r['uv'],r['role'],'yard.'+slug(f),'HOLD'])
    return d
def cards():
    out={}
    for f,(intake,sec,finish,trial) in rules().items():
        for i,(lane,title,what,proof) in enumerate([
         ('E','Inventory and references',intake,'Part IDs, source rights, scale, face directions and unknowns.'),
         ('A','Freeze contact geometry','Record limits, units, interfaces and an untouched comparison.','Reopened measurements and a removable defect.'),
         ('B','Make stock','Isolate one primary section and its smallest mating detail before assembly. '+sec,'Dimensioned section, neutral relief, reusable source and seeds.'),
         ('C','Install','Fit stock at the receiving surfaces. Repeat on every sibling, both ends and reverse faces.','Clay crops, seating, silhouette and clearance.'),
         ('D','Register wear',finish,'Aligned masks, unlit response, raking light and a clean control.'),
         ('F','Challenge and reconcile',trial,'Six views per evidence group, dispositions, independent decision.')],1):
            cid='03.5/'+slug(f)+'/%02d'%i
            out[cid]=dict(id=cid,actor=lane,title=f+' / '+title,procedure=what,evidence=proof)
    return out
def extend(rows,add):
    d=snapshot('report')
    for f,c in rules().items():
        k='yard.'+slug(f)
        add(k,'03.5 • Inspect '+f,'F',['yard.k_fit','yard.k_view'],
            'Reconcile every part with the reopened A scene. Record the six specialist checks, supply group evidence and resolve all removals.',
            'ledger',c[-1],human=True,cards=['03.5/'+slug(f)+'/%02d'%i for i in range(1,7)])
        rows[k]['discipline']='Assembly'
        rows[k]['part_review']=dict(group=f,counts=d['counts'][f],scene=d['scene'],draft='python -B -m remediation.bridge --draft "'+f+'"',preserved=f in protect)
        rows['yard.k_review']['requires'].append(k)
def template(f):
    check(f in rules(),'Unknown group')
    a,b=snapshot('window'),snapshot('candidate')
    d=dict(group=f,scene=b['scene'],baseline=a['scene'],author='',reviewer='',decision='HOLD',parts={},removed={},peers={n:'' for n in peers} if f=='lining' else {},groups={})
    for n,g,status,r in compare(a['records'],b['records']):
        if g!=f:continue
        if status=='removed':d['removed'][n]=dict(fingerprint=fp(r),replacement=[],reason='')
        else:d['parts'][n]=dict(fingerprint=fp(r),delta=status,action='',basis='',evidence_group='')
    return d
def filled(x):return isinstance(x,str) and bool(x.strip())
views={'before','candidate','neutral','raking','installed','counterexample'}
def review(x,t,folder,receipt):
    for k in ('group','scene','baseline'):check(x[k]==t[k],'Stale '+k)
    for k in ('author','reviewer'):check(filled(x[k]) and x[k]==receipt[k],'Reviewer identity mismatch')
    check(x['author'].strip().casefold()!=x['reviewer'].strip().casefold() and x['decision']=='ACCEPT','Missing independent decision')
    for k in ('parts','removed','peers'):check(x[k].keys()==t[k].keys(),'Omission or extra '+k)
    used=set()
    for n,v in x['parts'].items():
        expected=t['parts'][n]
        check(all(v[k]==expected[k] for k in ('delta','fingerprint')),'Stale part '+n)
        check(v['action']=={'same':'retain','added':'add','revised':'revise'}[v['delta']] and filled(v['basis']) and filled(v['evidence_group']),'Unsupported decision '+n)
        used.add(v['evidence_group'])
    check(used==x['groups'].keys(),'Missing or orphan evidence group')
    for n,v in x['removed'].items():
        target=v['replacement']
        check(v['fingerprint']==t['removed'][n]['fingerprint'] and filled(v['reason']) and isinstance(target,list) and (target==['retired'] or (target and set(target)<=x['parts'].keys())),'Unresolved removal '+n)
    for n,note in x['peers'].items():
        peer=n.replace('service.','freight.')
        check(filled(note) and peer in note and filled(note.replace(peer,'')),'Unresolved counterpart '+n)
    from PIL import Image
    seen=set()
    for key,group in x['groups'].items():
        check(group['family']==x['group'] and filled(group['review_note']) and views==group['files'].keys(),'Incomplete views '+key)
        for v in group['files'].values():
            check(filled(v['path']) and not Path(v['path']).is_absolute(),'Expected a relative capture path')
            p=(folder/v['path']).resolve()
            check(p.is_relative_to(folder.resolve()) and p.is_file() and p.stat().st_size>0,'Bad group path')
            check(sha(p)==v['sha256'],'Stale capture')
            try:
                with Image.open(p) as image:
                    image.load()
                    h=hashlib.sha256(str(image.size).encode()+image.convert('RGBA').tobytes()).hexdigest()
            except (OSError,Image.DecompressionBombError) as exc:
                raise ValueError('Unreadable evidence image') from exc
            check(h not in seen,'Repeated capture')
            seen.add(h)
def validate(row,receipt,files,paths,folder):
    info=row['part_review'];base=report()
    check(base==snapshot('report') and info['scene']==sha(paths['yard.k_merge']['scene'])==base['scene'],'Remeasure and rebind first site')
    check(read(paths['yard.k_fit']['readback'])==snapshot('reopen'),'Unmatched fit')
    review(read(files['ledger']),template(info['group']),folder,receipt)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--draft');p.add_argument('--export',action='store_true')
    a=p.parse_args()
    if a.draft:print(json.dumps(template(a.draft),indent=2))
    else:print(json.dumps(export() if a.export else report(),indent=2))
