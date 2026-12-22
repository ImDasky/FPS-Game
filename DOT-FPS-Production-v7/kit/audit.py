"""Re-run measured and analytic controls for the fixed kit. No engine or production receipt."""
import sys,math,hashlib
from pathlib import Path
from itertools import permutations,product
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent))
from kit.layout import *
D=P/'lab/data'
def close(a,b,e=.01):
    if isinstance(a,(list,tuple)):return len(a)==len(b) and all(close(x,y,e) for x,y in zip(a,b))
    return type(a) in (float,int) and type(b) in (float,int) and abs(a-b)<=e
def clearance(p,u):
    if not p.get('mark'):return
    mid=(p['span']-p['hole'][0])//4-50
    # Conservative union over the original and alternate print masks. Includes the arrow.
    xmin=mid-341;xmax=mid+400
    check(u+90<xmin or u-90>xmax,'Attachment over gate number')
def aperture(p,r):
    x=p['start'][0];l,_,h,t=p['clear'];l+=x;h+=x;d=p['depth']
    seq=iter(r['rays']);seen=free=0
    for u,z,m in product([l-7,l-1,l+1,l+7,l+45,(l+h)//2,h-45,h-7,h-1,h+1,h+7],[9,179,787,1490,2090,t-2,t+2,t+50],[-46,0,46]):
        v=[u,-60,z];w=[u+m,d+60,z]
        visible=z<t and all(l<u+(y+60)*m/(d+120)<h for y in (0,d))
        for a,b in [(v,w),(w,v)]:
            item=next(seq,None);check(item and item[:2]==[a,b],'Ray grid changed')
            hit=item[2];check((hit is None)==visible,'Changed visible boundary')
            if hit:
                check(hit[0].startswith(p['id']+'.'),'Unexpected first object')
                s=(hit[1][1]-a[1])/(b[1]-a[1])
                check(0<=s<=1 and close(hit[1],[i+(j-i)*s for i,j in zip(a,b)]),'Off-ray hit')
            seen+=1;free+=int(visible)
    check(next(seq,None) is None,'Extra probes')
    screws=r['screws'];n=math.ceil((h-l-80)/240)
    check(len(screws)==n+1,'Missing fastener')
    for j,f in enumerate(screws):
        check(f and f[0]==p['id']+'.Screw.'+str(j) and close(f[1],[l+40+j*(h-l-80)/n,45,-.5]),'Screw seating')
    return dict(rays=seen,clear=free,blocked=seen-free,screws=len(screws))
def verify(r,s,limit=.002,expected_packed=33):
    validate(r);check(s['layout']==r['layout'] and s['layout_key']==key(r),'Wrong build')
    check(s['packed']==expected_packed and len(s['source'])==64,'Map or source loss')
    rows=r['rows'];joins=s['seams'];check(len(joins)==len(rows)-1,'Missing join')
    for p,q,f in zip(rows,rows[1:],joins):
        check(f['pair']==[p['id'],q['id']] and f['pairs']==851 and close(f['height_mm'],3400) and 0<=f['peak_mm']<=limit,'Detached seam')
    result={}
    for p in rows:
        k=p['id'];m=s['panels'][k];x,y=p['start'];a,b=p['axis'];d=p['depth']
        check(m['sha']==p['local_hash'] and close(m['root'],[[a,-b,0,x/1000],[b,a,0,y/1000],[0,0,1,0],[0,0,0,1]],.000002),'Bad transform')
        check([q['shape'] for q in m['pieces']]==[[(t-v)//4+1,(h-u)//4+1] for u,v,h,t in p['regions']],'Missing panel')
        xp,yp,zp=map(lambda a:sum(a)/2,zip(*m['pipe']))
        check(close([xp,yp,zp],world(p,p['outlet'],-83,1760)),'Pipe off anchor')
        clearance(p,(xp-x)*a+(yp-y)*b)
        if p['kind']!='gate':continue
        l,_,h,t=p['clear'];l+=x;h+=x
        v=s['gates'][k]
        for name,box in [('L.core',[[l-90,0,0],[l,d,t]]),('R.core',[[h,0,0],[h+90,d,t]]),('H.core',[[l-90,0,t],[h+90,d,t+90]]),
                          ('threshold',[[l,0,-18],[h,d,0]]),('Collision.infill.0',[[l-100,0,0],[l,d,t]]),
                          ('Collision.infill.1',[[h,0,0],[h+100,d,t]]),('Collision.infill.2',[[l-100,0,t],[h+100,d,t+100]])]:
            check(close(v[name],box),'Moved proxy or lining '+k+' '+name)
        check(close(v['sill'][0],[l,-120,-18]) and close(v['sill'][1][:2],[h,0]) and -.1<v['sill'][1][2]<=.001,'Sill profile')
        result[k]=aperture(p,s['portals'][k])
    return dict(gates=result,pairs=sum(v['pairs'] for v in joins),peak_mm=max(v['peak_mm'] for v in joins),faces=s['faces'],sha256=s['source'])
def stress():
    runs=[]
    for seq,w,d in product(permutations(['desk','freight','service']),[1000,1200,1400,1600],[220,260,320]):
        lib=recipe();lib['trial']=dict(run=['west',*seq,'east'],edit={'service':dict(depth=d,hole=[w,2200,0])})
        r=compile_run('trial',lib);parts=r['rows']
        for p in parts:
            t=p['cut'];removed=(t[2]-t[0])*(t[3]-t[1]) if t else 0
            check(sum((u-x)*(v-z) for x,z,u,v in p['regions'])+removed==3400*p['span'],'Unbalanced opening')
            clearance(p,p['outlet'])
        runs.append([*seq,w,d])
    return dict(layouts=len(runs),tested=key(runs))
def stock(r,bank):
    check(set(bank)==set(panel_map(r)),'Incomplete panel set')
    for name in ('identity','wet','packed_height_hash'):
        check(len({v[name] for v in bank.values()})==len(bank),'Copied panel '+name)
    for k,m in bank.items():
        check(m['host']==k and m['identity']==key(m['addresses']) and m['samples']==len(m['addresses']),'Stale panel')
        p=panel_map(r)[k]
        check(m['wet']==key([p['outlet'],p['wash']]),'Stale wet source')
        check(m['relief_mm'][0]<-4 and m['relief_mm'][1]>3,'Flat relief')
    wrapped=0
    for j in [0,3]:
        a=bank[r['rows'][j]['id']]['addresses'];b=bank[r['rows'][j+1]['id']]['addresses']
        for row in range(1,34,2):
            check([t for t in a if t[0]==row][-1][2:]==[t for t in b if t[0]==row][0][2:],'Broken corner unit')
            wrapped+=1
    return dict(wrapped=wrapped,panels=len(bank))
def run():
    a,b=[read(D/(k+'.json')) for k in 'AB'];bank={k:read(D/(k+'.json')) for k in panel_map(a)}
    result=dict(transfer=transfer(a,b),stress=stress())
    for r in (a,b):
        n=r['layout'];result[n]=dict(**verify(r,read(D/(n+'-check.json'))),**stock(r,bank))
    return result
if __name__=='__main__':print(json.dumps(run(),indent=2))
