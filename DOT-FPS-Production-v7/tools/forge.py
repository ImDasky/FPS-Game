"""Offline prototype for a single opening, in authoring millimeters. Never writes a release."""
from pathlib import Path
import sys, json, math, hashlib, argparse, numpy as np
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME.parent/'primitives'))
import make as primitive
from plan import evaluate
RECIPE=HOME/'presets/depot.json'
FAMILIES=['01','02','03','04','05','07','08']
def read(p=RECIPE):return json.loads(Path(p).read_text(encoding='utf-8'))
def store(p,v):p.write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
def uid(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def bounded(z,lo,hi):
    return type(z) in (float,int) and math.isfinite(z) and lo<=z<=hi
def noise(seed,key,stream):
    # Each decision depends on a persistent key, never on how many elements came first.
    return int(uid([seed,key,stream])[:13],16)/16**13
def policy(c):
    req(set(c)=={'schema','bay','size_mm','clear_mm','quiet_mm','seed','wear','cut_depth_mm','drains_mm','runoff','suppress','pin_mm','keep_clear_mm','pixels_per_m'},'missing or unexpected recipe keys')
    req(type(c['schema']) is int and c['schema']==1 and isinstance(c['bay'],str) and c['bay'].strip(),'unsupported schema or missing bay')
    w,h=c['size_mm'];l,r,t=c['clear_mm']
    req(all(type(n) is int for n in [w,h,l,r,t]) and w%200==l%200==r%200==0 and h%100==t%100==0,'size and opening must follow whole pitches')
    req(3200<=w<=7200 and 2900<=h<=4400 and 1000<=l and r<=w-1000 and r-l>=1200 and 2000<=t<=h-600,'unsupported span or opening')
    req(type(c['seed']) is int and 0<=c['seed']<=2**31-1,'seed')
    for field,a,b in [('quiet_mm',0,300),('wear',0,1),('cut_depth_mm',0,6),('runoff',0,1)]:
        req(bounded(c[field],a,b),field+' out of range')
    req(type(c['pixels_per_m']) is int and c['pixels_per_m'] in (160,320,480,640),'unknown bake tier')
    req(isinstance(c['pin_mm'],dict) and isinstance(c['suppress'],list) and len(set(c['suppress']))==len(c['suppress']),'bad override type or duplicate ID')
    req(not set(c['pin_mm']).intersection(c['suppress']),'conflicting override')
    req(isinstance(c['drains_mm'],list) and len(c['drains_mm'])<=16 and all(bounded(d,0,w) for d in c['drains_mm']),'drain outside footprint')
    for a,b,x,z in c['keep_clear_mm']:
        req(all(bounded(n,0,w) for n in (a,x)) and all(bounded(n,0,h) for n in (b,z)) and a<x and b<z,'invalid protected rectangle')
def zones(c):
    l,r,t=c['clear_mm'];q=c['quiet_mm']
    return [[l-q,0,r+q,t+q]]+c['keep_clear_mm']
def overlaps(box,z):
    x,y,a,b=box;l,k,r,t=z
    return x<r and a>l and y<t and b>k
def solve(c):
    policy(c); w,h=c['size_mm'];l,r,t=c['clear_mm'];seed=c['seed']
    boxes=[[0,0,l,h],[r,0,w,h],[l,t,r,h]]
    rows=[];cuts=[];seen=set();blocked=zones(c)
    for i in range(h//100):
        z=i*100
        for j in range(-1,w//200):
            start=j*200+100*(i%2)
            a,b=max(0,start),min(w,start+200)
            if z<t:
                if a<l:b=min(b,l)
                elif b>r:a=max(a,r)
                else:continue
            if b<=a:continue
            key=f'r{i:03d}c{j:03d}';seen.add(key)
            face=[a+5,z+5,b-5,z+95]
            obj={'id':key,'rect_mm':face,'tone':int(noise(seed,key,'tone')*9),'setback_mm':round(noise(seed,key,'setback')*2.0,3)}
            rows.append(obj)
            pin=key in c['pin_mm']
            lock=c['pin_mm'].get(key)
            if pin:
                req(isinstance(lock,dict) and set(lock)=={'x','flip','size'} and type(lock['flip']) is bool and bounded(lock['size'],.64,1),'pin needs an exact placement, orientation and size')
            x=lock['x'] if pin else round((a+b)/2+(b-a-70)*(noise(seed,key,'point')-.5),2)
            req(bounded(x,a+30,b-30),'invalid anchor '+key)
            y=z+95
            # 48 × 24 stamp contact, 21 mm inward support. Conservatively test the whole envelope.
            forbidden=any(overlaps([x-24,y-21,x+24,y],rect) for rect in blocked)
            req(not (pin and forbidden),'pin violates protected area '+key)
            if forbidden:reason='protected'
            elif key in c['suppress']:reason='suppressed'
            elif pin:reason='pinned'
            elif noise(seed,key,'accept')<c['wear']:reason='selected'
            else:reason='below threshold'
            obj['decision']=reason
            if reason in ('selected','pinned'):
                cuts.append({'cell':key,'x':x,'z':y,'flip':lock['flip'] if pin else noise(seed,key,'flip')<.5,'size':lock['size'] if pin else round(.64+.36*noise(seed,key,'size'),4),'pinned':pin})
    req((set(c['pin_mm'])|set(c['suppress']))<=seen,'orphan override after layout edit')
    assert len(seen)==len(rows)
    # A collision proxy specification only, local XY footprint with heights. Engine remains authoritative.
    return dict(units='mm',bay=c['bay'],size_mm=[w,h],clear_mm=[l,r,t],slabs_xz=boxes,proxy_y_mm=[0,220],
                brick_faces=rows,anchors=cuts,protected=blocked)
def field_data(c,s):
    w,h=s['size_mm'];l,r,t=s['clear_mm'];ppm=c['pixels_per_m']
    nx,nz=w*ppm//1000,h*ppm//1000
    xs=(np.arange(nx)+.5)*(w/nx);zs=h-(np.arange(nz)+.5)*(h/nz)
    x,z=xs[None,:],zs[:,None]
    solid=~((x>=l)&(x<r)&(z<t))
    face=np.zeros_like(solid);tone=np.zeros_like(solid,dtype=np.float32)
    cut=np.zeros_like(tone)
    for row in s['brick_faces']:
        a,b,u,v=row['rect_mm']
        xmin,xmax=np.searchsorted(xs,[a,u])
        low,high=np.searchsorted(-zs,[-v,-b])
        face[low:high,xmin:xmax]=True
        tone[low:high,xmin:xmax]=(row['tone']+1)/9.
    clear=np.zeros_like(face)
    for a,b,u,v in s['protected']:clear|=(x>=a)&(x<u)&(z>=b)&(z<v)
    for spot in s['anchors']:
        x0,z0=spot['x'],spot['z']
        ix=np.where(abs(xs-x0)<=24)[0];iz=np.where((z0-zs>=0)&(z0-zs<=21))[0]
        local_x=(xs[ix]-x0)[None,:]*(-1 if spot['flip'] else 1)
        local_v=z0-zs[iz,None]
        p=spot['size']
        a=primitive.chip(local_x/p,local_v/p,primitive.load()['chip'])*p
        region=np.ix_(iz,ix)
        cut[region]=np.maximum(cut[region],a*(c['cut_depth_mm']/6))
    cut*=face & ~clear
    strength=np.zeros_like(tone)
    d=h-z
    for i,drain in enumerate(c['drains_mm']):
        # One primary path plus smaller adjacent strands per local source.
        for lane in range(4):
            k=str(drain)+'/'+str(lane)
            offset=0 if not lane else 190*(noise(c['seed'],k,'offset')-.5)
            reach=(.28+.65*noise(c['seed'],k,'reach'))*h
            width=55 if not lane else 6+23*noise(c['seed'],k,'width')
            drift=11*np.sin(d/177+lane)+4*np.sin(d/52+lane)
            value=np.exp(-((x-drain-offset-drift)/width)**2)*primitive.easing((reach-d)/410)
            np.maximum(strength,value,out=strength)
    # Fixed domain, so extending the right edge will not change the old coordinate field.
    if c['runoff'] and c['drains_mm']:
        for n in range(0,nz,96):
            strength[n:n+96]*=(.38+.62*primitive.field(*np.broadcast_arrays(x/2900,z[n:n+96]/1700),c['seed']+3))
    strength*=solid & ~clear
    exposure=primitive.easing(cut*6/.6)
    return dict(solid=solid,face=face,quiet=clear&solid,cut=cut,exposure=exposure,stain=strength*c['runoff'],tint=tone)
def check_structure(s):
    a,b,t=s['clear_mm'];w,h=s['size_mm']
    hole=[a,0,b,t]
    req(s['slabs_xz']==[[0,0,a,h],[b,0,w,h],[a,t,b,h]],'invalid proxy slabs')
    rects={row['id']:row['rect_mm'] for row in s['brick_faces']}
    req(len(rects)==len(s['brick_faces']),'duplicate module id')
    for x,z,u,v in rects.values():req(0<=x<u<=w and 0<=z<v<=h and not overlaps([x,z,u,v],hole),'face crosses doorway')
    req(len(s['anchors'])==len({q['cell'] for q in s['anchors']}),'duplicate anchors')
    for p in s['anchors']:
        l,k,r,g=rects[p['cell']]
        req(l+24<=p['x']<=r-24 and p['z']==g,'anchor host mismatch')
        req(not any(overlaps([p['x']-24,g-21,p['x']+24,g],b) for b in s['protected']),'anchor intrudes on protected region')
def check(s,m):
    check_structure(s)
    for k,v in m.items():
        req(np.isfinite(v).all() and v.min()>=0 and v.max()<=1,'bad channel '+k)
        req(not np.any(v[~m['solid']]),'opening leak '+k)
    req(not np.any(m['cut'][~m['face']]),'cut in mortar')
    req(not np.any(m['exposure'][m['cut']==0]),'orphan exposure')
    for k in ('cut','exposure','stain'):req(not np.any(m[k][m['quiet']]),'quiet zone leak')
def build(c,out):
    req(not out.exists(),'output exists, select a new directory')
    s=solve(c);m=field_data(c,s);check(s,m)
    # Fractional texel coverage, independent of the center ownership masks.
    from area_sampling import area_bake
    m['cut'],m['exposure']=area_bake(c,s)
    for k in ('cut','exposure'):
        req(np.isfinite(m[k]).all() and m[k].min()>=0 and m[k].max()<=1,'area range')
        req(not np.any(m[k][~m['solid']]),'opening leak')
    req(not np.any(m['exposure'][m['cut']==0]),'orphan composite')
    out.mkdir(parents=True)
    for k,v in m.items():(out/(k+'.png')).write_bytes(primitive.encode(v))
    store(out/'recipe.json',c);store(out/'geometry.json',s)
    meta=dict(classification='Original synthetic fixture. Design review only. No deployment.',schema=2,quadrature=[10,10],recipe_id=uid(c),
              dependencies={x:digest(HOME/x) for x in ('forge.py','area_sampling.py','../primitives/make.py','../primitives/recipe.json')},
              count=len(s['brick_faces']),anchors=len(s['anchors']),opening_id=uid([s['slabs_xz'],s['proxy_y_mm']]),
              pixel_size=list(m['solid'].shape[::-1]),profile='Linear grayscale 16 bit. Top row highest Z. U increases with X. cut * 6 = area-averaged depth in mm. Exposure averaged separately. Centers are not coverage.',
              checksums={f.name:digest(f) for f in sorted(out.iterdir())})
    store(out/'manifest.json',meta)
    return meta
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--recipe',type=Path,default=RECIPE)
    a=p.parse_args()
    try:print(json.dumps(build(read(a.recipe),a.output),indent=2))
    except (ValueError,OSError,TypeError,KeyError) as e:sys.exit(str(e))
