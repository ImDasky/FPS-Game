"""Conservative straight lanes inside nominal openings, in millimetres.

A box includes some empty space. A free strip is sufficient for this static
bound test. Failure does not exclude a curved path or clearance in the game.
"""
from pathlib import Path
import json
from math import isfinite
P=Path(__file__).resolve().parent
R=P/'records'
def load(path):
    return json.loads(path.read_text(encoding='utf8'))
def check(predicate, msg):
    if not predicate:
        raise ValueError(msg)
def free_strips(x,boxes):
    gaps=[(*x,'Left jamb','Right jamb')]
    for name,a,b,*_ in boxes:
        updated=[]
        for lo,hi,left,right in gaps:
            if a>=hi or b<=lo:
                updated.append((lo,hi,left,right))
            else:
                if lo<a:
                    updated.append((lo,a,left,name))
                if b<hi:
                    updated.append((b,hi,name,right))
        gaps=updated
    return [dict(x=[l,r],width=round(r-l,3),center=round((l+r)/2,4),edges=[p,q])
            for l,r,p,q in sorted(gaps,key=lambda g:g[0]-g[1])]
def analyze(scan,inventory,layout):
    check(scan['scene']==inventory['scene'],'Path data from another scene')
    check(scan['units']=='mm' and scan['y']==[-1500,5500] and scan['z']==[20,1800],'Scan interval changed')
    gates={p['id']:p for p in layout['rows'] if p['kind']=='gate'}
    check(scan['bays'].keys()==gates.keys(),'Incomplete bay scan')
    result={}
    for name,gate in gates.items():
        bay=scan['bays'][name]
        l,_,r,h=gate['clear']
        x=[l+gate['start'][0],r+gate['start'][0]]
        check(bay['x']==x and bay['height']==h,'Wrong aperture')
        boxes=bay['boxes']
        check(boxes and len({t[0] for t in boxes})==len(boxes),'Missing or repeated bounds')
        for part,x0,x1,y0,y1,z0,z1 in boxes:
            check(inventory['records'][part]['role']=='direct','Unexpected helper')
            check(all(isfinite(i) for i in [x0,x1,y0,y1,z0,z1]),'Bad bounds')
            check(x0<=x1 and y0<=y1 and z0<=z1 and x1>=x[0]-1 and x0<=x[1]+1 and
                  y0<=scan['y'][1] and y1>=scan['y'][0] and z0<=scan['z'][1] and z1>=scan['z'][0],
                  'Invalid or out-of-scope bounds')
        gaps=free_strips(x,boxes)
        check(gaps,'No straight lane left in '+name)
        best=gaps[0]
        # Two independent negative controls. A full fence eliminates all paths.
        # A thin central post splits the previously widest strip.
        check(not free_strips(x,boxes+[['fence',*x]]),'Fence was ignored')
        post=best['center']
        split=free_strips(x,boxes+[['post',post-15,post+15]])
        check(not split or split[0]['width']<best['width'],'Central post was ignored')
        result[name]=dict(box_count=len(boxes),opening=x[1]-x[0],lanes=gaps,
                          bisected_width=split[0]['width'] if split else 0)
    return dict(scene=scan['scene'],y=scan['y'],z=scan['z'],bays=result)
def compare():
    layout=load(P/'kit/lab/data/A.json')
    return {version:analyze(load(R/(version+'-paths.json')),load(R/(version+'.json')),layout)
            for version in ('window','candidate')}
if __name__=='__main__':
    import argparse
    arg=argparse.ArgumentParser()
    arg.add_argument('--export',action='store_true')
    result=compare()
    doc=R/'routes.json'
    if arg.parse_args().export:
        doc.write_text(json.dumps(result,indent=2)+'\n')
    else:
        check(load(doc)==result,'Clearance changed. Inspect scan and version before rebinding.')
    for version,data in result.items():
        for name,bay in data['bays'].items():
            print(version,name,bay['lanes'][0])
