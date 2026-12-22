"""Generate a physical masonry surface from retained host records. X and Z in mm."""
from pathlib import Path
import argparse, hashlib, json, math, struct,zlib,sys
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'primitives'))
from make import chip
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def save(p,q):p.write_text(json.dumps(q,indent=2)+'\n')
base=read(P.parent/'tools/example/geometry.json')
recipe=read(P.parent/'tools/example/recipe.json')
def seed(k):return int(hashlib.sha256(str(k).encode()).hexdigest()[:15],16)
def rnd(k):return np.random.default_rng(seed(k))
def st(q):
    t=np.clip(q,0,1)
    return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
def c3(x):return np.array(x,dtype='f')
def png(p,d):
    def part(code,b):
        return struct.pack('>I',len(b))+code+b+struct.pack('>I',zlib.crc32(code+b))
    def u(i):return struct.pack('>I',i)
    a=np.ascontiguousarray(d[::-1])
    h,w=a.shape[:2]
    hd=u(w)+u(h)+bytes([8*a.itemsize,0 if a.ndim==2 else 2,0,0,0])
    buf=np.zeros((h,1+a.nbytes//h),dtype='u1')
    buf[:,1:]=a.view('u1').reshape(h,-1)
    p.write_bytes(b'\x89PNG\r\n\x1a\n'+part(b'IHDR',hd)+part(b'IDAT',zlib.compress(buf.tobytes(),4))+part(b'IEND',b''))
class Fields:
    def __init__(self,x,z,k):self.x=x.flatten();self.z=z.flatten();self.k=k
    def __call__(self,stream,sx,sz=None,skew=0):
        # Rotated/warped cut traces use the physical display coordinates, at arbitrary sample pitch.
        r=rnd((self.k,stream))
        u=(self.x-self.x[0])/sx+r.random()+1
        v=(self.z-self.z[0])/(sz or sx)+r.random()+1
        a=r.standard_normal((int(v[-1])+3,int(u[-1])+3),dtype='f')
        if hasattr(self,'warpx') and sx>=.9:
            # Vary orientation and warp coordinates in millimetres before evaluating the field.
            theta=r.uniform(-.58,.58) if sz is None else r.uniform(-.055,.055)
            xi=(self.x-self.x[0])[None,:];zi=(self.z-self.z[0])[:,None]
            xn=(xi*math.cos(theta)+zi*math.sin(theta)+self.warpx*min(1,sx/7))/sx
            zn=(zi*math.cos(theta)-xi*math.sin(theta)+self.warpz*min(1,(sz or sx)/7))/(sz or sx)
            return map_coordinates(a,[zn+1,xn+1],order=3,mode='grid-wrap')*1.16
        i=u.astype('i');j=v.astype('i')
        f=st(u-i.astype('f'))
        g=st(v-j.astype('f'))[:,None]
        b=mix(a[:,i],a[:,i+1],f)
        return mix(b[j,:],b[j+1,:],g)*1.32
def write_geo(fname,geo):
    a=np.asarray(geo,dtype='<f4')
    fname.write_bytes(struct.pack('<II',*a.shape)+a.tobytes())
def sd(a,b,r):
    x=r-a;z=r-b
    return r-np.hypot(np.maximum(x,0),np.maximum(z,0))-np.minimum(np.maximum(x,z),0)
def gouges(x,z,rect,k,weather,scale):
    a,b,u,v=rect
    value=np.zeros((len(z),x.size),dtype='f')
    for i,(X,Z,length) in enumerate(((x-a,z-b,u-a),(x-a,v-z,u-a),(z-b,x-a,v-b),(z-b,u-x,v-b))):
        rng=rnd((k,'nicks',i))
        for _ in range(rng.poisson(length*weather*.037)):
            m=rng.uniform(-2,length+2)
            sx=rng.uniform(1,4)+rng.pareto(2.1)*2.8
            sx=min(23,sx)
            sy=rng.uniform(.25,.95)*sx
            amp=min(9.5,rng.uniform(.39,1.1)*sx)
            theta=rng.uniform(-.79,.79)
            ids=(np.where((Z if i<2 else (X-m)).ravel()<(sy*1.6 if i<2 else sx*2))[0],
                np.where(((X-m) if i<2 else Z).ravel()<(sx*2 if i<2 else sy*1.6))[0])
            ii,jj=ids
            if i<2:jj=jj[(X-m).ravel()[jj]>-sx*2]
            else:ii=ii[(X-m).ravel()[ii]>-sx*2]
            if not (len(ii) and len(jj)):continue
            p=((X-m)[:,jj] if i<2 else (X-m)[ii,:])/sx
            q=(Z[ii,:] if i<2 else Z[:,jj])/sy
            p=p+theta*q
            cut=np.minimum(1-abs(p)*.95-q*.38,1.03-q+.2*p)
            ind=np.ix_(ii,jj)
            value[ind]=np.maximum(value[ind],amp*np.clip(cut,0,1))
    return value*scale
def surface(out,params,domain=None):
    source=base if domain is None else domain
    density=params['samples_per_mm']; step=params['mesh_mm']
    assert density in (2,4) and step in (1,2) and params['cut_depth_mm']>=0 and params['cut_depth_mm']<=6
    x0,z0,w,h=params['patch_mm']
    if domain is None:assert [x0,z0,w,h]==[200,1200,1200,900]
    else:assert [x0,z0,w,h]==source["patch_mm"] and w%step==h%step==0
    wear_stop=1280 if domain is None else source["wear_stop_mm"]
    nx=w*density+1;nz=h*density+1
    X=(x0+np.arange(nx,dtype='f')/density)[None,:]
    Z=(z0+np.arange(nz,dtype='f')/density)[:,None]
    rgb=np.zeros((nz,nx,3),dtype='u1')
    rough=np.zeros((nz,nx),dtype='u1')
    depth=np.full((nz,nx),-26,dtype='f')
    grain=np.zeros_like(depth);mask=np.zeros_like(rough)
    retained={a['cell']:a for a in source['anchors']}
    stamp=read(P.parent/'primitives/recipe.json')['chip']
    def cutout(a,b,u,v):
        i0=max(0,(a-x0)*density);i1=min(nx,(u-x0)*density+1)
        j0=max(0,(b-z0)*density);j1=min(nz,(v-z0)*density+1)
        if i1<=i0 or j1<=j0:return None
        return np.s_[j0:j1,i0:i1]
    # Wait for all brick descriptions before merging, so overlap checks do not depend on worker order.
    def brick(cell):
        key=cell['id']
        a,b,u,v=cell['rect_mm'];mw=(a+u)/2;mh=(b+v)/2
        region=cutout(a-5,b-5,u+5,v+5)
        if region is None or u<=x0 or a>=x0+w or v<=z0 or b>=z0+h:return None
        j,i=region;x=X[:,i];z=Z[j,:]
        K=(source['bay'],key,params['stock_seed'])
        draw=lambda name:rnd((K,name))
        r=draw('lay');f=Fields(x,z,K)
        U=(x-mw)/((u-a)/2);V=(z-mh)/((v-b)/2)
        lean,roll,tilt,warp=r.uniform(-1,1,4)
        firing=draw('kiln')
        batch=firing.random();weather=.42+firing.random()**1.5*1.62
        ox,oz=r.uniform(-1.28,1.28,2)
        wx=f('mold-X',14,12)*1.54+f('body-X',3.7)*.77+f('grit-X',.84)*.28
        wz=f('mold-Z',14,12)*1.54+f('body-Z',3.7)*.77+f('grit-Z',.84)*.28
        f.warpx=wx;f.warpz=wz
        ax=ox+V*lean*.75+.75*f('jaw',37,21)+.39*f('side',6.3)+.19*f('side2',1.36)
        az=oz+U*lean*1.32+.68*f('bed',47,64)+.38*f('bed-edge',8)+.16*f('bed-grit',1.35)
        dx=np.minimum(x-a-ax,u-x+ax)+r.uniform(-.72,.7)
        dz=np.minimum(z-b-az,v-z+az)+r.uniform(-.66,.73)
        corner=1.5+weather*(1.65+2.2*firing.random())
        d=sd(dx,dz,corner)
        macro=f('macro',61,39)
        clay=f('knead',23,14)
        crumble=f('crumble',5.3)
        flour=f('fine',1.48)
        sand=f('sand',.58)
        speck=f('speck',.29)
        # Deformations left by handling and pressing. A few batches show stretched material folds.
        drag=f('drag',2.3,14.5)
        stretched=f('draw',.78,8.8)
        pulp=f('pulp',12.8,3.2)
        rolloff=st((d+.5)/12)
        fired=(firing.random()-.5)*3.4
        cup=fired*(.6*U**2+.68*V**2-.45)+warp*1.15*U*V
        settlement=1.3*math.sin(mh*.014)+.85*math.cos((mw+mh*.6)*.008)
        seat=settlement+2.55*(1-cell['setback_mm'])+r.uniform(-.72,.72)
        variation=params['form_strength']
        form=seat+tilt*1.75*U+roll*1.35*V+cup+macro*.79
        folds=st((abs(clay+.33*crumble+.13*flour)-.96)/1.34)
        dragamt=.03+(batch**2.6)*.11
        # A folded clay seam. Edges occasionally split during drying. Only some units show this.
        fracture=draw('shrinkage')
        crack=np.zeros_like(clay)
        if fracture.random()<.42 and u<wear_stop:
            center=fracture.uniform(-.74,.74);slope=fracture.uniform(-.46,.46)
            side=fracture.choice([-1,1])
            for split in range(1+int(fracture.random()<.44)):
                q=V*side
                stop=fracture.uniform(-.55,.64)
                dline=np.abs(x-mw-(u-a)*center*.5+(z-mh)*slope+wx*.87+flour*.18+crumble*.5+speck*.07+split*np.maximum(.74-q,0)*fracture.uniform(7,24))
                length=st((q-stop)/.8)
                crack=np.maximum(crack,length*st(1.3-dline/(.3+length*.72)))
        scar=st((.76*clay+.4*crumble+.21*flour+.14*sand-1.03)*3.1)
        skin=st((f('slip',27,14)+.26*clay+.22*crumble+.19*flour+.18*sand-.28)*1.7)
        rock=(.43*clay+.137*crumble+.085*pulp+dragamt*(drag+.38*stretched)-.49*folds-.55*scar)*(.62+.25*weather)*(1-.49*skin)
        # A fractured surface loses thin scales as well as localized edge volumes.
        flake=st((f('leach',16,8.5)+.36*crumble+.17*flour+.11*sand-1.26)*2.85)
        pits=st((flour*.66+sand*.49+.19*speck+.16*crumble-1.1)*2.43)
        pocks=st((crumble*.7+.23*sand+.14*flour-1.22)*2.6)
        face=variation*(form+rock-.47*flake*weather-.52*pocks-1.37*crack)
        lip=(2.3+.43*weather+.7*clay+.32*flour+.28*crumble).clip(1,5.8)
        # Curved outer arris, narrowing into a steep flank and a recessed mortar trough.
        edge=np.maximum(0,1-d/lip)
        worn=lip*.78*edge**2.25
        extra=gouges(x,z,[a,b,u,v],K,weather,params['wear_strength'])
        extra*=st((wear_stop-x)/26)
        extra*=np.clip(1+crumble*.20+flour*.16,.48,1.5)
        chipmask=np.zeros_like(extra)
        if key in retained:
            p=retained[key];q=p['size']
            # Follow the arris out to its rim, without introducing a hard cut inside the shifted top edge.
            along=x-p['x']
            reach=np.maximum(0,p['z']-z+.36*crumble+.18*flour)
            chipmask=chip((along+.53*flour+.44*crumble)*(-1 if p['flip'] else 1)/q,reach/q,stamp)*q
            chipmask*=np.clip(.99+.088*crumble+.064*flour,.77,1.02)
        lost=extra*(1-chipmask)+chipmask*params['cut_depth_mm']
        level=face-worn-lost
        # Limit each unit to its allotted cell to avoid contact with an unrelated brick.
        margin=np.minimum(np.minimum(x-(a-5),u+5-x),np.minimum(z-(b-5),v+5-z))
        level-=np.maximum(0,(1.6-margin))*12
        level=np.maximum(-25,level)
        # Pigment, vitrification and scuffed ceramic respond differently. All color arithmetic here is sRGB code values.
        terracotta=np.array([[128,65,46],[162,78,53],[174,84,59],[177,93,63],[179,96,66],[180,96,69],[186,105,74],[191,110,82],[203,129,85]],dtype='f')[cell['tone']]
        bleed=firing.uniform(-12,12)
        terracotta=terracotta*c3([.94,.95,.99])+c3([-1,4,6])
        terracotta+=c3([bleed*.46,bleed*.64,bleed*.33])
        glaze=st((f('fire',52,21)+.55*clay+.22*crumble-.65)*.75)
        tarnish=st((f('soot',33,19)+.33*pulp+.38*crumble+.23*flour+.18*sand-1.03)*1.46)
        efflo=st((f('salts',37,16)+.43*clay+.37*flour+.55*sand+.33*speck-1.66)*1.58)
        dust=st((f('dust',9.3)+.6*flour+.52*sand-1.53)*1.65)
        grains=st((speck+.5*sand-1.53)*2)
        fire=glaze*.23+tarnish*.25
        pigment=(clay*4+crumble*3.5+pulp*3.2+flour*2+sand*5+speck*7+macro*6+dragamt*(drag*6+stretched*7))
        color=terracotta+pigment[:,:,None]*.80
        color=mix(color,c3([63,43,38]),fire[:,:,None])
        exposed=st((lost+.48*flake+.20*flour-.35)*1.2)
        color+=((exposed*.86+flake*.5)[...,None]*c3([21,13,11]))
        color=mix(color,c3([225,204,173]),np.clip(.38*efflo+.12*dust+.38*grains,0,.83)[:,:,None])
        color-=np.clip(.59*pits+.48*pocks+crack,0,1)[...,None]*c3([80,59,48])
        color+=skin[...,None]*c3([6.5,6,5.2])
        # A sparse population of light grog and charcoal clasts cut through the outer fired skin.
        seeds=f('lime',.86)
        minerals=st((seeds+.33*speck+.29*sand-2.39)*3.7)
        cinder=st((-seeds+.33*flour+.15*speck-2.1)*3.7)
        color=mix(color,c3([220,201,166]),minerals[...,None]*.62)
        color=mix(color,c3([45,34,28]),cinder[...,None]*.66)
        response=np.clip(182+clay*7+crumble*8+sand*7+speck*6-24*glaze+19*exposed+10*dust,99,244)
        fine=(.084*flour+.072*sand+.039*speck+.014*stretched-.43*pits+.091*grains+.172*minerals-.18*cinder-.37*crack)*(.61+.24*weather)*(1-.42*skin)
        return region,level,color,response,fine,dict(id=key,rect_mm=[a,b,u,v],seat_mm=round(seat,3),batch=round(batch,3),prior_event=retained.get(key))
    chosen=[cell for cell in source['brick_faces'] if cutout(*cell['rect_mm'])]
    table=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for q in pool.map(brick,chosen):
            if q is None:continue
            reg,y,c,r,f,desc=q
            k=y>depth[reg]
            depth[reg][k]=y[k];rgb[reg][k]=np.clip(c[k],0,255).astype('u1')
            rough[reg][k]=r[k].astype('u1');grain[reg][k]=f[k]
            table.append(desc)
    print(len(table),'clay surfaces',flush=True)
    # Joint compound and trowel residue are evaluated across the wall, independently of the individual clay stock.
    def field(stream,sx,sz=None):
        return Fields(X,Z,('joint',params['joint_seed']))(stream,sx,sz)
    bevel=np.maximum(-18,depth)
    soft=gaussian_filter(np.clip(bevel,-12,-4),density*3)
    broad=field('lime',118,53)
    tool=field('trowel',27,9)
    rake=field('ridge',7.5,3.6)
    bedgrit=field('dust',1.4)
    grit=field('grit',.49)
    salt=field('slag',.27)
    void=st((.62*grit+.35*salt+.4*bedgrit-1.08)*2.1)
    hMort=-6.15+1.38*broad+1.11*tool+.53*rake+.27*bedgrit+.11*grit+.27*(soft+9)
    # A continuous trowel stroke can span several adjacent units. Leave a distinct, undercut lower edge.
    joint=field('squeeze',52,16)
    cover=st((joint+.22*tool+.29*rake+.14*bedgrit+.16*grit-.68)*1.35)
    near=gaussian_filter((depth<-5).astype('f'),density*3)
    hMort+=cover*st((near+grit*.036+bedgrit*.05-.04)*5.3)*3.73
    # Bedding touches the unit boundary. It cannot emerge through an intact face.
    vgap=np.abs((Z+50)%100-50)
    ugap=np.abs((X-100*((Z//100)%2)+100)%200-100)
    cushion=st((np.minimum(ugap,vgap)-8)/17)
    hMort-=cushion*6
    wash=field('wash',164,226)
    film=field('film',28,49)
    scl=gaussian_filter((depth<-7).astype('f'),density*4)
    for j in range(0,nz,256):
        v=slice(j,j+256)
        # Wet mortar follows the edge locally, with occasional crumbs climbing onto the face.
        delta=depth[v]-hMort[v]
        junction=st((delta+.9)/1.8)
        residue=st((2.65*scl[v]+.52*tool[v]+.49*rake[v]+.43*bedgrit[v]+.45*grit[v]+.32*salt[v]-2.14)*2.0)
        grain[v]=mix(.125*grit[v]+.064*salt[v]-.52*void[v],grain[v],junction)+.108*residue
        mortar=c3([168,158,139])+(broad[v]*12+tool[v]*9+rake[v]*5+bedgrit[v]*6+grit[v]*12+salt[v]*12-void[v]*47)[...,None]
        stain=st((wash[v]*.82+film[v]*.44+.21*rake[v]+.10*bedgrit[v]-.32)*.83)
        smear=st((.69*film[v]-.24*wash[v]+.45*grit[v]+.35*salt[v]-1.32)*1.9)
        C=mix(mortar,rgb[v].astype('f'),(junction*(1-.86*residue))[...,None])
        C+=wash[v][...,None]*c3([3.2,2.1,1.6])
        C=mix(C,c3([71,57,47]),(.32*stain)[...,None])
        C=mix(C,c3([212,198,171]),(.26*smear)[...,None])
        rgb[v]=np.clip(C,0,255).astype('u1')
        rough[v]=np.clip(mix(206+grit[v]*11,rough[v],junction)+8*residue,92,249)
        depth[v]=hMort[v]+.5*(delta+np.sqrt(delta*delta+.52))+.28*residue
        mask[v]=(255*junction).astype('u1')
    print('surface range',depth.min(),depth.max(),flush=True)
    stride=density*step
    s=gaussian_filter(depth,sigma=stride*.375)
    geo=s[::stride,::stride].copy()
    write_geo(out/'mesh.f32',geo)
    # Keep high frequency material and the geometric mesh separate for a clean clay diagnostic.
    detail=grain+np.clip(depth-s,-.33,.33)*.5
    assert np.isfinite(depth).all() and np.isfinite(detail).all()
    info=dict(sample_shape=list(depth.shape),mesh_shape=list(geo.shape),rows=table,params=params,extent_mm=[float(geo.min()),float(geo.max())],fine_clipped=int((np.abs(detail)>1.5).sum()))
    save(out/'model.json',info)
    print('writing channels',flush=True)
    def outputs(t):
        k,a=t;png(out/(k+'.png'),a)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(outputs,[('fired-clay',rgb),('roughness',rough),('clay-mask',mask),('micro',np.rint(65535*np.clip(.5+detail/3,0,1)).astype('>u2')),('elevation',np.rint(65535*np.clip(.5+(depth+grain)/40,0,1)).astype('>u2'))]))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path);p.add_argument('--preset',type=Path,default=P/'preset.json')
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    surface(args.output,read(args.preset))
