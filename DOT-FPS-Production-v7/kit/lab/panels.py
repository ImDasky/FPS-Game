"""Assemble per-cell clay stock, settle individual courses and apply host-local finish."""
from pathlib import Path
import sys,subprocess,hashlib
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
P=Path(__file__).resolve().parent;R=P.parents[1];sys.path.insert(0,str(R))
from kit.layout import compile_run,key,save,check
from brick import skin
from history.lab import build as h
from response.signals import srgb,slope,sat
def build(bank,dest,p):
    m=h.load(bank);W=p['span']//2;H=1700;k=p['id']
    a={n:np.zeros((H,W)+(v.shape[2:]),'f') for n,v in m.items()};cells=[]
    ids=[(j,i) for j in range(24) for i in range(12-j%2)]
    stream=skin.rnd(('035',p['seed']));Z,X=np.indices((H,W),dtype='f');Z=Z*2+1;X=X*2+1
    for j in range(34):
        last=None
        for i in range(-(j%2),W//100):
            x=i*100+50*(j%2);z=j*50;l=max(x,0);r=min(x+100,W)
            if r<=l:continue
            n=int(stream.integers(len(ids)))
            if n==last:n=(n+1)%len(ids)
            # The left and right halves of a wrapping brick use one source and placement.
            # Each end of a centre bay terminates beneath an expansion pier.
            shared=j%2 and (l==0 or r==W)
            side='west' if k=='west' or (l==0 and k!='east') else 'east'
            bond=skin.rnd(('035','wrap',side,j)) if shared else stream
            if shared:n=int(bond.integers(len(ids)))
            last=n;jj,ii=ids[n];u=ii*100+50*(jj%2)+l-x;v=jj*50
            s=np.s_[z:z+50,l:r]
            flip=0 if shared else bond.integers(2);gain=bond.uniform(.87,1.12)
            for name in a:
                raw=m[name] if name=='form' else m[name][1::2,1::2]
                slab=raw[v:v+50,u:u+r-l]
                a[name][s]=slab[:,::-1] if flip else slab
            a['rgb'][s]*=gain
            dU=(X[s]-2*x-100)/100;dV=(Z[s]-2*z-50)/50
            lift,tilt,roll=bond.uniform(-1.6,1.6,3)
            a['form'][s]+=(lift+tilt*dU+roll*dV)*a['clay'][s]
            cells.append((j,i,n,int(flip),round(lift,3),round(tilt,3),round(roll,3)))
    def noise(s,sz=None):
        sz=sz or s;buf=stream.standard_normal((int(H*2/sz)+5,int(W*2/s)+5),dtype='f')
        return map_coordinates(buf,[Z/sz+1,X/s+1],order=1)*1.46
    long=noise(390,270);dust=noise(24,10);chip=noise(4);grit=noise(2)
    body=a['rgb']*(.81+.044*long+.038*dust+.042*grit)[...,None]
    intact=sat(.91+.18*dust+.2*chip+.22*grit+.066*a['form'])
    band=h.smooth((860+4*dust-Z)/4)*intact
    body=h.mix(body,h.c(29,74,75),band*.94)
    # Industrial gate stencil uses analytic curves cut into the paint layer.
    if 'mark' in p:
        def rect(x,z,w,height,r):
            a=abs(X-x)-w/2+r;b=abs(Z-z)-height/2+r
            return h.smooth((r-np.hypot(np.maximum(a,0),np.maximum(b,0))-np.minimum(np.maximum(a,b),0)+2)*.33)
        x=p['cut'][0]*.5-142;t=1690
        zero=rect(x,t,233,390,77)-rect(x,t,88,246,31);zero*=h.smooth(abs(X-x)-6)
        x+=294
        if p['mark']=='03':
            n=(rect(x,t+86,228,216,47)-rect(x,t+86,85,79,18))*(1-rect(x-93,t+83,116,74,6))
            n+=(rect(x,t-82,228,224,47)-rect(x,t-82,85,79,18))*(1-rect(x-93,t-86,116,77,6))
        else:n=rect(x+42,t,68,387,2)+rect(x-12,t-49,255,62,2)+sat((37-abs(X-x+110-(Z-t+26)*.47))*.25)*sat((Z-t+35)/3)*sat((t+195-Z)/3)
        ar=rect(x-172,1350,432,41,3)+sat((37-abs(X-x-78+abs(Z-1350)))*.5)*sat(X-x+58)
        body=h.mix(body,h.c(243,225,184),sat(zero+n+ar)*intact*.97)
    # A narrow rail leak grows below a particular outlet. Splash follows grade.
    streak=noise(11,170);dX=X-p['outlet']+6*dust+9*long
    run=sat((.23*streak+.69)*np.exp(-(dX/84)**2))*sat((Z+360*long)/1800)
    splash=h.smooth((370+75*long+33*dust+16*chip-Z)/320)
    wet=sat(run*p['wash']+splash*.69);dirt=sat(.29*wet+.07*dust+.02*chip)
    body=h.mix(body,h.c(68,53,39),dirt)*np.clip(1-.64*wet-.085*noise(86,280),.25,1.25)[...,None]
    rough=sat(a['rough']-.19*wet-.12*band+.03*grit)
    normal=slope(a['fine']*1.41+.061*chip+.067*grit,2)
    h.save(dest,k+'-base',srgb(body));h.save(dest,k+'-normal',normal*.5+.5)
    h.save(dest,k+'-response',np.stack([rough,.61*wet,np.zeros_like(wet)],2))
    # 2 mm field to 4 mm lattice. Neutral mortar termination at the interfaces.
    form=a['form'];D=gaussian_filter(form,.61)
    d=np.pad(D[::2,::2],((0,1),(0,1)),mode='edge');z,x=np.indices(d.shape,dtype='f');x*=4;z*=4
    edge=np.minimum(x,2*W-x)
    d=-4+(d+4)*h.smooth(edge/13)
    np.save(dest/(k+'.npy'),d)
    meta=dict(host=k,samples=len(cells),identity=key(cells),wet=key([p['outlet'],p['wash']]),mean_wet=round(float(wet.mean()),5),
        packed_height_hash=hashlib.sha256(d.tobytes()).hexdigest(),relief_mm=[float(d.min()),float(d.max())],addresses=cells)
    save(dest/(k+'.json'),meta)
    print('Panel',k,len(cells),meta['relief_mm'],flush=True)
if __name__=='__main__':
    a,b=map(Path,sys.argv[1:3])
    if len(sys.argv)==3:
        for i in range(5):subprocess.run([sys.executable,'-B',str(Path(__file__)),str(a),str(b),str(i)],check=True)
    else:build(a,b,compile_run('A')['rows'][int(sys.argv[3])])
