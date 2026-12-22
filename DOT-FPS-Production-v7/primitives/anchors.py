"""Narrow branch 03 integration test: place top-edge stamps in authoring space.
The unit layout and geometry match make.layout. No measured content is used.
"""
import numpy as np, json,sys
from make import field,layout,chip,load,write_json,encode
from pathlib import Path
def place(cfg,count=24):
    ids=np.arange(128); row,col=ids//8,ids%8
    rng=np.random.default_rng(cfg['seed']+100)
    x=(200*(col+.5+.5*(row%2))+rng.uniform(-50,50,128))%1600
    y=row*100+5
    u=x/1600;v=(y+2)/1600
    owner,margin=layout(u,v)
    if not np.all((owner==ids)&(margin>0)&(margin<=12)):raise ValueError('Invalid host')
    weight=field(u,v,cfg['seed'])
    order=np.argsort(-(weight+.3*rng.random(len(x))),kind='stable')[:count]
    return [dict(cell=int(i),x_mm=float(x[i]),y_mm=float(y[i]),orientation='tangent +X, inward +Y',priority=float(weight[i])) for i in order]
def stamp(cfg,points,n):
    # Direct evaluation in millimeters, with wrapped X on split cells.
    pos=(np.arange(n)+.5)*1600/n
    a=np.zeros((n,n),np.float32)
    for anchor in points:
        dx=(pos-anchor['x_mm']+800)%1600-800
        dy=pos-anchor['y_mm']
        ix=np.where(abs(dx)<24)[0];iy=np.where((dy>=0)&(dy<=21))[0]
        x,y=np.meshgrid(dx[ix],dy[iy])
        owner,edge=layout(pos[ix][None,:]/1600,pos[iy][:,None]/1600)
        d=chip(x,y,cfg['chip'])
        region=np.ix_(iy,ix)
        a[region]=np.maximum(a[region],np.where((owner==anchor['cell'])&(edge>0),d,0))
    return a
if __name__=='__main__':
    c=load()
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
    pts=place(c);write_json(out/'anchors.json',pts)
    for n in [512,2048]:
        a=stamp(c,pts,n);(out/('placed-depth-'+str(n)+'.png')).write_bytes(encode(a))
        print(n,len(pts),int(np.sum(a>0)))
