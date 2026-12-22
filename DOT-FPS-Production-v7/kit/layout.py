"""An integer wall grammar for the freight pilot. Local +U follows the walk, +V points in."""
from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent
def check(test,message):
    if not test:raise ValueError(message)
def read(p):return json.loads(Path(p).read_text('utf8'))
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False)+'\n','utf8')
def key(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def recipe():return read(P/'library.json')
def part(t,seat=100,H=3400):
    w=t['span'];d=t['depth']
    check(type(w)==type(d)==int and w%200==0 and w>=1200 and d in (220,260,320),'Stock grid')
    check(0<t['outlet']<w and 0<=t['wash']<=1,'Wet field')
    if t['kind']=='return':
        check('hole' not in t,'Return opening')
        return dict(clear=None,cut=None,regions=[[0,0,w,H]])
    ow,oh,z=t['hole'];door=t['kind']=='gate'
    check(all(type(n)==int and n%100==0 for n in (ow,oh,z)) and ow%200==0 and ow>0 and oh>0 and z>=0,'Aperture grid')
    check((door and z==0) or (t['kind']=='window' and z>=600),'Wrong datum')
    x=(w-ow)//2;l=x-seat;r=w-l;b=0 if door else z-seat;h=z+oh+seat
    check(l>=400 and H-h>=300,'Fragment or missing head')
    regions=[[0,0,l,H],[l,h,r,H],[r,0,w,H]]
    if b:regions.append([l,0,r,b])
    return dict(clear=[x,z,w-x,z+oh],cut=[l,b,r,h],regions=regions)
def world(p,u,v=0,z=0):
    x,y=p['start'];a,b=p['axis']
    return [x+a*u-b*v,y+b*u+a*v,z]
def compile_run(name,lib=None):
    lib=recipe() if lib is None else lib;cfg=lib[name];seq=cfg['run']
    check(lib['units']=='mm' and [lib[k] for k in ('grid','course','height','seat')]==[200,100,3400,100],'Metric revision')
    check(len(seq)==5 and set(seq)==set(lib['stock']) and seq[0]=='west' and seq[-1]=='east','Invalid grammar or slot')
    check(set(cfg['edit'])<=set(seq),'Unknown change')
    table={i:{**lib['stock'][i],**cfg['edit'].get(i,{})} for i in seq}
    x=0;y=table['west']['span'];rows=[]
    for i,k in enumerate(seq):
        t=table[k];w=t['span'];a,b=[(0,-1),(1,0),(1,0),(1,0),(0,1)][i]
        check((t['kind']=='return')==(i in (0,4)),'Return slot')
        p=dict(id=k,**t,**part(t),start=[x,y],axis=[a,b])
        p['outward']=[b,-a];p['end']=world(p,w)[:2]
        if k=='freight':
            m=read(P.parent/lib['baseline']);l,r,h=m['clear']
            check(p['clear']==[l,0,r,h] and p['depth']==m['extent'][1] and w==m['extent'][0],'Gate reference moved')
        p['local_hash']=key([t,p['regions'],p['clear']]);rows.append(p);x,y=p['end']
    check(x==12000 and y==3000,'Fixed envelope changed')
    return dict(layout=name,revision=key(lib),span=x,rows=rows)
def validate(r):
    check(r==compile_run(r['layout']),'Layout differs from signed template')
    for left,right in zip(r['rows'],r['rows'][1:]):
        check(left['end']==right['start'],'Open joint')
        check(left['span']%200==0,'Bond phase')
    return True
def panel_map(r):return {p['id']:p for p in r['rows']}
def transfer(a,b):
    validate(a);validate(b);m,n=map(panel_map,(a,b))
    delta=sorted(k for k in m if n[k]['local_hash']!=m[k]['local_hash'])
    check(a['layout']=='A' and b['layout']=='B' and delta==['service'],'Uncontrolled part edit')
    return dict(changed=delta,stable=sorted(set(m)-set(delta)),moved=sorted(k for k in m if m[k]['start']!=n[k]['start']))
if __name__=='__main__':
    for name in 'AB':save(P/'lab/data'/(name+'.json'),compile_run(name))
