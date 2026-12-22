"""Offline review companion. Counts matched content, never infers visual approval."""
from pathlib import Path
import csv,io,json,hashlib,sys,collections
P=Path(__file__).resolve().parent;R=P/'records'
def read(n):return json.loads((R/(n+'.json')).read_text('utf8'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(b,m):
    if not b:raise ValueError(m)
def delta(r,b):
    if not b:return 'new name'
    body=r['shape']!=b['shape'];surface=r['finish']!=b['finish'];move=r['placement']!=b['placement']
    return ' + '.join(k for k,yes in [('shape',body),('finish',surface),('position',move)] if yes) or 'same'
def validate(a,b,c,basegeo,geo,tests,src):
    check(src==geo['source']==tests['scene']==c['scene'],'Candidate mismatch')
    check(a['scene']=='5ae07fcf3436e6aaef0196fa3d794ca9573e1f706417e18f0ad5d664c49d26d4' and b['scene']==basegeo['source']=='f8c0ce8262cea065be787f76224210a5c97375bf7d14768ade335e6ef574bd6d','Source mismatch')
    check(a['controls']==b['controls']==c['controls'],'Brick or proxy changed')
    for k in ('layout_key','panels','gates','seams','portals'):check(basegeo[k]==geo[k],'Readback mismatch '+k)
    for name,r in b['records'].items():
        if r['family'] in ('meter','switch','masonry','concrete'):
            check(name in c['records'] and delta(c['records'][name],r)=='same','Control changed '+name)
    for name,r in c['records'].items():
        check(r['family']!='unrouted' and r['materials'],'Unassigned '+name)
        for m in r['materials']:
            for img in c['materials'][m]['images']:check(c['images'].get(img),'Missing linked packed file '+img)
        if r['sheet'] or r['profile']:
            check(r['uv']>=1 and 'mapped' in r['kinds'],'Profile missing its material or UVs '+name)
    t=tests['tests']
    expected={'pane':32,'putty':64,'rail':40,'base lap':8,'outboard seat':8,'outboard face':16,'upright':9,'jamb':2,'fastener':8,'drain slot':6,'drain lip':6,'cast face':5,'roof glass':108,'roof post':40}
    check(collections.Counter(v['group'] for v in t)==expected,'Sampling coverage')
    check(len({(v['group'],v['x_mm'],v['z_mm']) for v in t})==len(t),'Duplicate sample')
    for v in t:
        expect=v['expected'];lo,hi=v['limits_mm']
        check(v['ok'] and v['hit'].startswith(tuple(expect) if isinstance(expect,list) else expect) and lo<=v['y_mm']<=hi,'Front surface failed '+str(v))
def ledger(a,b,c):
    rows=[]
    for n,r in c['records'].items():
        old=a['records'].get(n);detail=b['records'].get(n)
        x=delta(r,old);y=delta(r,detail)
        rows.append(dict(part=n,family=r['family'],collection=r['collection'],vs_original=x,vs_detail=y,materials=' | '.join(r['materials']),method=' | '.join(r['kinds']),profile=r['profile'] or r['sheet'],visibility=r['role'],review='HOLD'))
    return rows
def document(a,b,c,t,rows):
    cards={}
    for f in sorted(set(o['family'] for o in rows)):
        ru=[r for r in rows if r['family']==f]
        count=lambda key,match:sum(x[key]==match for x in ru)
        cards[f]=dict(current=len(ru),same_original=count('vs_original','same'),same_detail=count('vs_detail','same'),maps=count('method','mapped'),noise=count('method','noise'),uniform=count('method','flat'),release='HOLD')
    pairs=[]
    for k in ('L.core','R.core','L.lip','R.lip','L.boot','R.boot'):
        source,peer=[c['records'][n+'.'+k] for n in ('freight','service')]
        if source['kinds']!=peer['kinds']:pairs.append(dict(role=k,freight=source['materials'],service=peer['materials']))
    return dict(source=c['scene'],controls=c['controls'],current=len(rows),verified_probes=len(t['tests']),matched_original=sum(r['vs_original']=='same' for r in rows),matched_detail=sum(r['vs_detail']=='same' for r in rows),retired_names=sorted(set(b['records'])-set(c['records'])),families=cards,peer_differences=pairs,release='HOLD')
def run(write=False):
    a,b,c,basegeo,geo,t=[read(n) for n in ('base','detail','current','detail-geometry','current-geometry','probes')]
    validate(a,b,c,basegeo,geo,t,sha(P/'Freight-Window-A.blend'))
    rows=ledger(a,b,c)
    d=document(a,b,c,t,rows)
    buff=io.StringIO();out=csv.DictWriter(buff,list(rows[0]),lineterminator='\n');out.writeheader();out.writerows(rows)
    for p,s in [(P/'Parts.csv',buff.getvalue()),(R/'audit.json',json.dumps(d,indent=2,ensure_ascii=False)+'\n')]:
        if write:p.write_text(s,'utf8')
        else:check(p.read_text('utf8')==s,'Stale manifest '+p.name)
    print('Current',len(rows),'same as original',d['matched_original'],'same as prior',d['matched_detail'],'probe count',len(t['tests']),'families',len(d['families']),'Release HOLD')
if __name__=='__main__':run(sys.argv[1:]==['--write'])
