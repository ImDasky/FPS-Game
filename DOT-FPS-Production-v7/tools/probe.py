"""Compare output deltas with a baseline across an authored grid of recipes."""
from forge import *
import itertools
def keymap(s):
    return {p['cell']:p for p in s['anchors']}
def baseline(c):
    s=solve(c)
    return dict(geometry=uid(s['brick_faces']),anchors=uid(s['anchors']),proxy=uid(s['slabs_xz']),selected=len(s['anchors']))
def run():
    c=read()
    grid=[]
    for wear,seed,amp,res in itertools.product([0,.2,.55,1],[0,11,731,10001],[0.,2.,6.],[160,320,640]):
        x=dict(c,wear=wear,seed=seed,cut_depth_mm=amp,pixels_per_m=res)
        s=solve(x);info=baseline(x)
        check_structure(s)
        grid.append(dict(wear=wear,seed=seed,depth=amp,resolution=res,**info))
    for seed in sorted({a['seed'] for a in grid}):
        for wear in sorted({a['wear'] for a in grid}):
            req(len({a['anchors'] for a in grid if a['wear']==wear and a['seed']==seed})==1,'unstable scatter')
    req(len({a['proxy'] for a in grid})==1,'proxy drift')
    defaults=solve(c);old=keymap(defaults)
    runs={}
    for name,edits in [('default',{}),('low',dict(pixels_per_m=160)),('high',dict(pixels_per_m=640)),('shallow',dict(cut_depth_mm=1)),('clean',dict(wear=0,runoff=0,cut_depth_mm=0)),
                  ('dry',dict(runoff=0)),('rough',dict(wear=.65)),('next_seed',dict(seed=732)),('extension',dict(size_mm=[5400,3400])),
                  ('one_override',dict(suppress=c['suppress']+[next(k for k,v in old.items() if not v['pinned'])]))]:
        variant=dict(c,**edits)
        s=solve(variant);m=field_data(variant,s);check(s,m)
        new=keymap(s)
        prevface={a['id']:a['rect_mm'] for a in defaults['brick_faces']}
        curface={a['id']:a['rect_mm'] for a in s['brick_faces']}
        resized=sorted(k for k in old if curface.get(k)!=prevface.get(k))
        moved=sorted(k for k in old if k in new and old[k]!=new[k])
        if name=='extension':req(resized==moved,'extension moved unrelated anchors')
        lab={k:hashlib.sha256(primitive.encode(a)).hexdigest() for k,a in m.items()}
        runs[name]=dict(changes=edits,resized_anchor_hosts=resized,moved_or_changed_count=len(moved),bricks=len(s['brick_faces']),**baseline(variant),
            unchanged_anchors=sum(v==new.get(k) for k,v in old.items()),
            cut_pixels=int(np.count_nonzero(m['cut'])),valid_clearance=True,
            channels_changed=[k for k,v in lab.items() if name!='default' and v!=control[k]])
        if name=='default':control=lab
        del m
    return dict(scope='144 coordinate decisions, no raster bake during this grid. Ten separate numerical runs with full channel generation. This report does not benchmark game performance.',grid=grid,runs=runs)
if __name__=='__main__':print(json.dumps(run(),indent=2))
