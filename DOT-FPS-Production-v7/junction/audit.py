"""Tests on millimetre geometry, evaluated Blender output, and an isolated tolerance exercise."""
from pathlib import Path
from itertools import product,combinations
import numpy as np,json,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from junction.model import base,recipe,read,build,drain
from quality import require,num,digest
D=P/'lab/data'
def intervals(c):
    """A cut is independently controlled. It cannot grow automatically with a proposed frame."""
    names=['cut','liner','gap','offset','minimum','maximum']
    require(all(num(c[k]) for k in names) and c['minimum']>0 and c['maximum']>c['minimum'],'Invalid envelope')
    require(c['gap']==c['cut']-c['liner'] and c['offset']==0,'Non-nominal fit')
    tol=c['allowance']
    require(set(tol)==set(['cut','liner','offset']) and all(num(x) and x>=0 for x in tol.values()),'Tolerance inputs')
    trials=[]
    for s,f,t in product((-1,1),repeat=3):
        space=c['cut']+s*tol['cut']-c['liner']-f*tol['liner']
        for side in [-1,1]:
            gap=space+side*t*tol['offset']
            require(c['minimum']<=gap<=c['maximum'],'Seal gap outside signed bounds')
            trials.append(gap)
    return {'trials':len(trials),'min':min(trials),'max':max(trials)}
def ports(m):
    ids=[v['id'] for v in m['sockets']]
    require(ids==['L','R'] and all(type(v['open']) is bool for v in m['sockets']),'Missing outlets')
    require(sum(v['open'] for v in m['sockets'])==1,'Nominal path needs one outlet')
    p=drain(m);require(len(p)==1 and p[0]['receiver']=='sill' and p[0]['drop']>0,'Wrong first receiving surface')
    return p[0]
def extents(m):
    ref=base();l,r,h=ref['clear_mm']
    require(m['clear']==ref['clear_mm'] and m['extent']==[4800,220,3400],'Moved design envelope')
    require(m['rough']==[1300,3500,2500],'Unreviewed cut')
    master=build()
    require(m['colliders']==master['colliders'],'Gameplay proxies changed')
    by={v['id']:v for v in m['parts']}
    require(len(by)==len(m['parts']),'Duplicate part')
    for k in ('L','R','turn'):require('base.'+k in by,'Missing plinth')
    for v in by.values():
        a,b=v['lo'],v['hi']
        require(len(a)==len(b)==3 and all(num(x) and num(y) and x<y for x,y in zip(a,b)),'Invalid box')
        require(b[0]<=l or a[0]>=r or a[2]>=h or b[2]<=0,'Visible intrusion '+v['id'])
    for a,b in combinations(by.values(),2):
        penetration=np.minimum(a['hi'],b['hi'])-np.maximum(a['lo'],b['lo'])
        require(min(penetration)<=0,'Undeclared interference '+a['id']+' '+b['id'])
    for k,axis,side in [('L',0,-1),('R',0,1),('H',2,1)]:
        core=by[k+'.core'];joint=by[k+'.joint'];edge=by[k+'.arrise' if k!='H' else 'H.edge']
        inside,outside=('lo','hi') if side==1 else ('hi','lo')
        require(core[inside][axis]=={'L':l,'R':r,'H':h}[k],'Opening changed')
        require(joint[inside][axis]==core[outside][axis] and joint[outside][axis]==edge[inside][axis],'Open interface '+k)
        require(joint['hi'][axis]-joint['lo'][axis]==10,'Joint gauge')
    for k in ('L','R'):
        plinth=by['base.'+k]
        require(plinth['lo'][2]==-18 and plinth['hi'][2]==by[k+'.core']['lo'][2]==0,'Unseated foot')
    require(len(m['studs'])==8 and len(set(p['id'] for p in m['studs']))==8,'Fastener count')
    for p in m['studs']:
        hst=by[p['host']];x,y,z=p['xyz']
        require(p['axis']==[0,-1,0] and y==hst['lo'][1],'Floating fastener')
        require(p['radius']==12 and all(hst['lo'][i]+p['radius']<=p['xyz'][i]<=hst['hi'][i]-p['radius'] for i in (0,2)),'Unseated washer')
    require(m['ramp']==master['ramp'],'Slope or projection changed')
    ports(m)
    require(m==master,'Unapproved model change')
    return len(by)
def expected():
    l,r,h=base()['clear_mm']
    for x in (l-7,l-1,l+1,l+7,l+45,(l+r)//2,r-45,r-7,r-1,r+1,r+7):
        for z in (9,179,787,1490,2090,h-2,h+2,h+50):
            for dx in (-46,0,46):
                a=[x,-60,z];b=[x+dx,280,z]
                yield a,b
                yield b,a
def clear(a,b,aperture=None):
    l,r,h=base()['clear_mm'] if aperture is None else aperture
    # Convex portal. A linear segment inside both boundary rectangles remains inside between them.
    for y in (0,220):
        u=(y-a[1])/(b[1]-a[1])
        x=a[0]+u*(b[0]-a[0]);z=a[2]+u*(b[2]-a[2])
        if not (l<x<r and 0<z<h):return False
    return True
def verify_probes(rows):
    target=base()['clear_mm'];planned=list(expected());require(len(planned)==len(rows),'Skipped sample')
    passed=0
    for p,(a,b) in zip(rows,planned):
        require(a==p['a'] and b==p['b'],'Wrong ray or ordering')
        hit=p['first'];visible=clear(a,b,target)
        require((hit is None)==visible,'Silhouette mismatch')
        if not visible:
            require(isinstance(hit[0],str) and hit[0].strip() and len(hit[1])==3 and all(num(x) for x in hit[1]),'Invalid hit')
            point=np.array(hit[1]);u=(point[1]-a[1])/(b[1]-a[1])
            require(0<=u<=1 and np.linalg.norm(np.array(a)+u*(np.array(b)-a)-point)<.01,'Off-ray result')
        passed+=int(visible)
    return dict(tested=len(rows),clear=passed,blocked=len(rows)-passed)
def actual(m,r):
    require(r['construction']==digest(D/'model.json') and r['packed_images']==30,'Unbound mesh or texture loss')
    require(len(r['edge_errors_mm'])==3 and all(num(q) and 0<=q<.001 for q in r['edge_errors_mm']),'Split seam')
    b=r['bounds']
    for p in m['parts']+m['colliders']:
        err=np.abs(np.array(b[p['id']])-[p['lo'],p['hi']])
        require(err.shape==(2,3) and err.max()<.01,'Bounds differ '+p['id']+' '+str(err.max()))
    for p in m['studs']:
        bounds=b[p['id']+'.washer'];center=(np.array(bounds[0])+bounds[1])*.5
        require(np.max(abs(center-(np.array(p['xyz'])+[0,-1.25,0])))<.01 and abs(bounds[1][1]-p['xyz'][1])<.01,'Stud seating')
    require(len(r['screws'])==9 and all(p and p[0]=='Flush screw '+str(i) and abs(p[1][2]+.5)<.01 for i,p in enumerate(r['screws'])),'Seat missing or proud screw')
    require(set(r['base'])=={'1210','1360','3440','3510'} and all(v and v[0]==('base.L' if int(k)<2000 else 'base.R') for k,v in r['base'].items()),'Light leak under jamb')
    require(set(map(int,r['sill']))=={-230,-129,-115,-84,-36,-12,10,110,203},'Incomplete profile')
    for y,h in r['sill'].items():
        y=int(y);z=-18 if y<-120 else y/10 if y<0 else 0
        require(h and abs(h[1][2]-z)<.01,'Sill level')
    for k in ['L','R']:
        h=r['ports'][k];require(h[0]==('Contact bead' if k=='L' else 'sill') and abs(h[1][2]+8.4)<.35,'Outlet misses sill')
    return verify_probes(r['probes'])
def controls():
    m=read(D/'model.json');r=read(D/'readback.json')
    count=extents(m);rr=actual(m,r)
    v=read(D/'drain.json');require(v=={n:drain(build(dict(recipe(),**c))) for n,c in {'normal':{},'swap':{'side':'R'},'sealed':{'side':'off'},'short':{'nose':60},'long':{'nose':220}}.items()},'Drift in drain study')
    require(v['short'][0]['receiver']=='apron' and v['long'][0]['foot'][1]==-220 and not v['sealed'],'Missed routing change')
    tiles=[read(D/(n+'.json')) for n in ('west','head','east','turn')]
    require(not any(t['decorative_leaks'] for t in tiles),'Quiet zone changed')
    ids={i for t in tiles for i in t['ids']};pins={i['cell'] for t in tiles for i in t['pins'] if i['pinned']}
    require(pins=={'r015c004'},'Lost mandatory chip')
    q=[np.load(D/(n+'.npy')) for n in ('west','head','east','turn')]
    for a,b in [(q[0][625:,-1],q[1][:,0]),(q[1][:,-1],q[2][625:,0]),(q[2][:,-1],q[3][:,0])]:
        require(np.array_equal(a,b),'Unmatched depth samples')
    return dict(scope='Local numerical and reopened Blender geometry checks only',parts=count,washers=len(m['studs']),unique_stock_ids=len(ids),prior_pin=sorted(pins),peak_seam_mm=max(r['edge_errors_mm']),edge_pairs=sum([226,226,851]),rays=rr,
        nominal_drop=ports(m),cases=v,allowance=intervals(read(D/'interval.json')),packed_maps=r['packed_images'],scene_polygons=r['faces'],project_sha256=r['source'])
if __name__=='__main__':print(json.dumps(controls(),indent=2))
