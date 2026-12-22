"""Bake original RGB reflectance plus linear roughness, metallic and relief on unrolled profiles."""
from pathlib import Path
from stock import *
import numpy as np, json
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image
P=Path(__file__).resolve().parent/'maps';P.mkdir(exist_ok=True)
def unit(t):return np.clip(t,0,1)
def mix(a,b,t):return a+(np.array(b,'f')-a)*unit(t)[...,None]
def pixels(p,seed,w,h):
    rng=np.random.default_rng(seed)
    L=p['length'];B=p['dist'][-1];kind=p['kind'];ex=p['wear']
    V,U=np.indices((h,w),dtype='f')
    U=(U+.5)*L/w;V=(V+.5)*B/h
    def noise(dx,dy=None):
        dy=dy or dx
        grid=rng.standard_normal((int(B/dy)+4,int(L/dx)+4),dtype='f')
        return 1.46*map_coordinates(grid,[V/dy+1,U/dx+1],order=1)
    fleck=noise(1.3);mid=noise(4);wide=noise(16);large=noise(83)
    dot=rng.standard_normal((h,w),dtype='f');slip=noise(45,1.25)
    end=np.minimum(U,L-U)
    edge=np.minimum.reduce([abs(V-t) for t in p['dist']]+[end])
    vertical=kind=='jamb'
    if kind=='film':
        # Front only. Edge condensation, drip marks, old wipe and short cleaning scratches.
        V=V%350
        r=np.minimum(end,np.minimum(V,350-V))
        drip=noise(2.4,87)*.035+noise(8,126)*.052
        rim=np.exp(-r/14)*(.63+.19*mid+.14*wide)
        dust=unit(.15+.05*large+.019*fleck+.04*wide+drip+rim+.24*np.exp(-V/43)+.027*dot)
        color=np.stack([dust,unit(.5+.17*large+.05*wide+.016*fleck),unit(.5+.07*wide+.026*dot)],2)*255
        return color,color,0
    if kind=='stone':
        grit=unit((mid*.3+.42*fleck+.25*dot-.44)*2.1)
        holes=unit((-fleck*.6-.37*mid-.18*wide-.98)*3)
        fracture=unit(1.53*np.exp(-edge/6)+.2*mid+.2*wide+.1*large+.17*fleck-.78)
        # runoff follows the face under the two stile seats
        stain=unit(.1+.13*wide+.09*mid+.12*noise(5,170)+.59*np.exp(-(np.minimum(abs(U-168),abs(U-L+167))/37)**2))
        rgb=np.array([153,144,128],'f')*(1+.071*large+.052*wide+.088*mid+.096*dot-.14*grit-.36*holes-.19*fracture)[...,None]
        rgb=mix(rgb,[57,45,36],.73*stain)
        return rgb,np.stack([unit(.72+.1*mid+.08*dot),dot*0,unit(.66+.065*dot+.05*mid-.29*grit-.45*holes-.48*fracture)],2)*255,0
    if kind=='putty':
        f=noise(1,8);cr=unit((f+.55*mid-1.86)*3)
        return np.array([90,102,91])*(1+.1*wide+.1*dot-.32*cr)[...,None],np.stack([unit(.72+.05*dot),dot*0,unit(.62-.41*cr+.07*wide+.06*dot)],2)*255,0
    c={'iron':[67,77,77],'zinc':[101,112,112],'navy':[45,74,83],'beam':[55,88,87],'jamb':[57,92,92]}[kind]
    c=np.array(c,dtype='f')+rng.uniform(-4,4)
    rot=noise(77,2.9) if vertical else noise(3.3,89)
    ring=0;run=0
    for a,b in p['bolts']:
        dx,dz=(V-b,U-a) if vertical else (U-a,V-b)
        rad=np.hypot(dx,dz)
        ring=np.maximum(ring,np.exp(-((rad-8)/5.4)**2))
        run=np.maximum(run,np.exp(-((dx+1.4*mid+.63*fleck+.4*wide)/(2.5+.5*large.clip(-1,1)))**2)*unit(-dz/7)*unit(1+dz/rng.uniform(33,133)))
    lip=np.exp(-edge/2.5)
    pool=(np.exp(-U/88) if vertical else np.exp(-np.minimum(V,abs(V-7))/21))
    # Isolated perimeter fragments and directional scrapes, patches of intact paint in between
    rustseed=(wide*.16+mid*.21+large*.12+fleck*.175+dot*.095+slip*.061)
    weather=unit(.42+.24*noise(127,32)+.13*wide+.10*noise(30,5))
    w=ex*(.58*lip*(.49+weather)+.63*ring+.24*pool+.49*np.exp(-end/17))+.035*rot+rustseed*.91
    w+=.09*weather+unit(large-.86)*.12
    if kind=='zinc':w=w*.85
    prime=unit((w-.69)*6);chip=unit((w-.89)*6);metal=unit((w-1.04)*8)
    oxide=unit(.56+.26*wide+.24*mid+.12*fleck+.47*pool-.31*lip)
    fade=.12*large+.058*wide+.038*mid+.044*slip+.042*rot+.048*dot
    base=c*(1+fade)[...,None]
    base=mix(base,[137,143,123],prime)
    base=mix(base,[92,55,36],chip)
    base=mix(base,[166,153,122],metal)
    base=mix(base,np.array([106,56,30],'f')*(.92+.3*fleck+.23*mid+.18*wide)[...,None],oxide*chip)
    base=mix(base,[90,48,24],run*unit(.95+.22*rot+.2*fleck))
    base=mix(base,[32,34,29],unit(.13*mid+.07*wide+.11*dot+.13*pool+.22*ring-.03+.1*weather))
    rough=unit(.47+.042*fleck+.06*mid+.045*wide+.042*dot+.22*oxide*chip+.16*run-.2*metal)
    metallic=unit(metal*(1-oxide)+(.64 if kind=='zinc' else .03))
    bump=unit(.65+.044*dot+.032*mid+.024*fleck+.023*slip-.17*prime-.23*chip+.08*oxide*chip)
    return base,np.stack([rough,metallic,bump],2)*255,round(float((chip>.5).mean()),5)
def generate():
    W=7340;pad=6;index={};shelves=[];H=0
    for i,p in sorted(enumerate(parts),key=lambda t:-t[1]['rate']*t[1]['dist'][-1]):
        r=p['rate']*.85;w=math.ceil(p['length']*r);h=math.ceil(p['dist'][-1]*r)
        row=next((a for a in shelves if a[0]+w+2*pad<=W),None)
        if row is None:
            row=[0,H];H+=h+2*pad;shelves.append(row)
        x,y=row
        assert w+2*pad<=W
        index[p['key']]=dict(x=x+pad,y=y+pad,w=w,h=h,seed=4173+i)
        row[0]+=w+2*pad
    assert H<8192
    print(W,H,flush=True)
    images=[np.zeros((H,W,3),'uint8') for _ in range(2)]
    for k,t in index.items():
        x,y,w,h=[t[n] for n in ('x','y','w','h')]
        rgb,surf,pct=pixels(catalog[k],t['seed'],w,h)
        t['chip_fraction']=pct
        for img,a in zip(images,[rgb,surf]):
            img[y-pad:y+h+pad,x-pad:x+w+pad]=np.pad(np.clip(a,0,255).astype('uint8'),((pad,pad),(pad,pad),(0,0)),mode='edge')
    for img,k in zip(images,['finish','response']):Image.fromarray(img).save(P/(k+'.png'),compress_level=2)
    (P/'atlas.json').write_text(json.dumps(dict(W=W,H=H,index=index),indent=2))
if __name__=='__main__':generate()
