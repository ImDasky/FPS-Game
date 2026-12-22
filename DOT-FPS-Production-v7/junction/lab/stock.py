"""Generate unlit masonry for the four pieces. Work in separate processes to bound peak RAM."""
from pathlib import Path
import sys,json,subprocess
import numpy as np
from scipy.ndimage import gaussian_filter as blur
P=Path(__file__).resolve().parent
ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from history.lab import build as history
from brick import skin
from response.signals import lin,srgb,slope,sat
from history.transport import route
boxes={'west':[0,0,1300,3400],'head':[1300,2500,2200,900],'east':[3500,0,1300,3400],'turn':[4800,0,1400,3400]}
def solve(name,out):
    q=skin.read(ROOT/'tools/example/geometry.json')
    # Regenerate the old bond with its existing tones and pins. Extend the same bond past the corner.
    bank={b['id']:b for b in q['brick_faces']};rows=[]
    for j in range(34):
        for i in range(-1,31):
            a=i*200+100*(j%2);b=a+200
            if b<=0 or a>=6200:continue
            l,r=max(a,0),min(b,6200)
            if j<25:
                if l<1300:r=min(r,1300)
                elif r>3500:l=max(l,3500)
                else:continue
            if l>=r:continue
            key=f'r{j:03d}c{i:03d}';rng=skin.rnd(('gate03',key))
            m=bank.get(key,dict(tone=int(rng.integers(1,8)),setback_mm=float(rng.uniform(.1,1.98))))
            rows.append(dict(id=key,rect_mm=[l+5,j*100+5,r-5,j*100+95],tone=m['tone'],setback_mm=m['setback_mm']))
    x,z,w,h=boxes[name];q.update(patch_mm=boxes[name],brick_faces=rows,wear_stop_mm=6500)
    params=skin.read(ROOT/'brick/preset.json')
    params.update(samples_per_mm=2,mesh_mm=2,patch_mm=boxes[name])
    out.mkdir(parents=True,exist_ok=False)
    skin.surface(out,params,domain=q)
def finish(name,folder,dest):
    x,z,w,h=boxes[name];m=history.load(folder)
    Z,X=np.indices((h,w),dtype='f')+.5;Z+=z;X+=x
    def noise(key,dx,dz=None):
        dz=dz or dx
        rng=skin.rnd(('034',name,key));g=rng.standard_normal((int(h/dz)+5,int(w/dx)+5),dtype='f')
        return history.map_coordinates(g,[(Z-z)/dz+1,(X-x)/dx+1],order=1)*1.35
    def save(k,d):history.save(dest,name+'-'+k,d)
    smooth=history.smooth;mix=history.mix;c=history.c
    broad=noise('clouds',101,150);grit=noise('grit',1.22);fleck=noise('flake',5.7)
    d=m['form'];up=history.map_coordinates(d,[(Z-z)/2,(X-x)/2],order=1)
    zone=np.zeros_like(X,dtype=bool)
    for a,b,u,v in skin.read(ROOT/'tools/example/geometry.json')['protected']:zone|=(X>=a)&(X<u)&(Z>=b)&(Z<v)
    # Keep weather and decorative operations out of the reserved regions.
    eligible=~zone
    body=m['rgb']*np.clip(.81+.042*broad+.065*np.sin(Z*.008),.55,1)[...,None]
    intact=smooth(.9+.15*broad+.23*fleck+.18*grit+.089*up)
    band=smooth((847-Z+1.6*fleck)/3)*sat(intact*.95+.05)*eligible
    body=mix(body,c(30,76,76),band*.91)
    # Number and arrow belong to the west pier and sit well outside the protected band.
    if name=='west':
        def rect(cx,cz,W,H,r):
            a=abs(X-cx)-W/2+r;b=abs(Z-cz)-H/2+r
            return smooth((r-np.hypot(np.maximum(a,0),np.maximum(b,0))-np.minimum(np.maximum(a,b),0)+1)*.6)
        zero=rect(508,1685,233,385,80)-rect(508,1685,87,246,31)
        zero*=smooth(abs(X-508)-6)
        three=(rect(800,1770,226,214,53)-rect(800,1770,90,79,25))*(1-rect(704,1754,116,116,7))
        three+= (rect(800,1601,226,217,53)-rect(800,1601,90,86,24))*(1-rect(701,1616,106,116,5))
        three*=smooth(abs(X-806)-5)
        arrow=np.maximum(rect(606,1368,424,37,3),smooth(39-abs((X-847)+abs(Z-1368)))*smooth(X-733))
        printmask=sat(zero+three+arrow)*sat(.64*intact+.29+.18*grit+.12*fleck)*eligible
        body=mix(body,c(242,219,168),printmask)
    # Discrete landings with signed outward flow. The original approved quiet masks veto transport.
    coords=[240] if name=='west' else [4160] if name=='east' else [5230] if name=='turn' else []
    wet=np.zeros_like(X)
    blocked=np.pad(zone[::2,::2],((0,1),(0,1)),mode='edge')
    for src in coords:
        field,_,_,_=route(d,np.pad(.94-.29*m['clay'][::2,::2],((0,1),(0,1)),mode='edge'),src-x,.023,.78,blocked)
        wet+=history.map_coordinates(field,[(Z-z)/2,(X-x)/2],order=1)
    wet=sat(wet*2.7)*eligible
    spray=sat(1-(Z+57*broad+24*fleck)/305)*eligible
    dust=sat(.21*spray+.17*wet)*sat(1+.34*grit+.11*fleck)
    body=mix(body,c(65,55,37),dust)*((1-.48*wet-.33*spray)[...,None])
    rough=sat(m['rough']-.14*band-.105*wet+.012*grit)
    normal=slope(.89*m['fine']+.091*grit+.015*fleck,1)
    # Fine-map pitch 1mm. Recessed edges stay distinct at a 4mm offline geometry pitch.
    save('base',srgb(body));save('normal',normal*.5+.5);save('response',np.stack([rough,.54*wet,np.zeros_like(wet)],2))
    depth=blur(d,.46)[::2,::2].copy()
    # A small stable section at the cut supports a continuous seal.
    if name=='west':depth[:626,-3:]*=np.array([.65,.26,0])
    if name=='east':depth[:626,:3]*=np.array([0,.26,.65])
    if name=='head':depth[:3]*=np.array([0,.26,.65])[:,None]
    np.save(dest/(name+'.npy'),depth)
    src=skin.read(folder/'model.json')
    ids=[v['id'] for v in src['rows']]
    skin.save(dest/(name+'.json'),dict(box=boxes[name],ids=ids,pins=[r['prior_event'] for r in src['rows'] if r['prior_event']],decorative_leaks=int(np.count_nonzero((band+spray+wet)[zone]))))
def join(dest):
    # Give each meeting line one authoritative depth sample. No changes away from the edge.
    a,b,c,d=[np.load(dest/(k+'.npy')) for k in boxes]
    a[625:,-1]=b[:,0]=(a[625:,-1]+b[:,0])*.5
    b[:,-1]=c[625:,0]=(b[:,-1]+c[625:,0])*.5
    c[:,-1]=d[:,0]=(c[:,-1]+d[:,0])*.5
    for name,v in zip(boxes,[a,b,c,d]):np.save(dest/(name+'.npy'),v)
if __name__=='__main__':
    if len(sys.argv)==4:
        getattr(sys.modules[__name__],sys.argv[1])(sys.argv[2],Path(sys.argv[3]))
    elif len(sys.argv)==5:finish(sys.argv[2],Path(sys.argv[3]),Path(sys.argv[4]))
    else:
        dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
        for name in boxes:
            folder=dest.parent/('raw-'+name)
            if not (folder/'model.json').exists():subprocess.run([sys.executable,'-B',str(Path(__file__)),'solve',name,str(folder)],check=True)
            subprocess.run([sys.executable,'-B',str(Path(__file__)),'finish',name,str(folder),str(dest)],check=True)
        join(dest)
