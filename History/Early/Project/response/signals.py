"""Stock-space arithmetic. This is a measurable preview reduction, not an engine BRDF."""
import numpy as np
def check(ok,reason):
    if not ok:raise ValueError(reason)
def sat(x):return np.clip(x,0.,1.)
def lin(x):
    x=np.asarray(x,dtype='f')
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x):
    x=sat(x)
    return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
def unit(v):
    length=np.linalg.norm(v,axis=-1,keepdims=True)
    check((length>1e-7).all(),'Zero normal')
    return v/length
def slope(height,pitch):
    # Increasing row is increasing +V. The PNG writer reverses rows once.
    dz,dx=np.gradient(height,pitch)
    return unit(np.stack([-dx,-dz,np.ones_like(dx)],axis=-1))
def reorient(a,b):
    # Barré-Brisebois and Hill, Blending in Detail. Both maps are signed in the same tangent frame.
    t=a.copy();t[...,2]+=1
    check((t[...,2]>1e-6).all(),'RNM singular base')
    u=b*np.array([-1,-1,1],dtype='f')
    return unit(t*((t*u).sum(axis=-1,keepdims=True)/t[...,2:])-u)
def mean2(a):
    # Even grid fixture. A production packer must define its own border treatment.
    h,w=a.shape[:2]
    check(h%2==0 and w%2==0,'Expected even test domain')
    return a.reshape(h//2,2,w//2,2,*a.shape[2:]).mean(axis=(1,3))
def mip(a,k=.45):
    """Recompute from the first level using raw normal means. The variance gain is a tunable proxy."""
    n=mean2(a['moment'] if 'moment' in a else a['normal'])
    rough2=mean2(a['rough2'] if 'rough2' in a else a['roughness']**2)
    loss=sat(1-np.linalg.norm(n,axis=2))
    return dict(base=mean2(a['base']),roughness=np.sqrt(sat(rough2+k*loss)),normal=unit(n),
                metallic=mean2(a['metallic']),film=mean2(a['film']),moment=n,rough2=rough2)
def channels(a):
    h,w=a['roughness'].shape
    check(min(h,w)>=2,'Empty texture')
    for name in ('base','roughness','metallic','normal','film'):
        v=a[name];shape=(h,w,3) if name in ('base','normal') else (h,w)
        check(v.dtype.kind=='f' and v.shape==shape and np.isfinite(v).all(),'Invalid channel '+name)
        if name=='normal':
            check(np.max(abs(np.linalg.norm(v,axis=2)-1))<.005 and (v[...,2]>0).all(),'Invalid or flipped tangent normal')
        else:check(v.min()>=0 and v.max()<=1,'Range '+name)
def membership(weights,conductors,metallic,tol=1e-5):
    check(weights.ndim==3 and weights.shape[:2]==metallic.shape and weights.shape[-1]==len(conductors),'Bad ownership array')
    check(np.isfinite(weights).all() and weights.min()>=0 and weights.max()<=1,'Bad coverage')
    check(np.max(abs(weights.sum(axis=2)-1))<=tol,'Ownership hole or overlap')
    check(np.max(abs(weights@np.asarray(conductors,dtype='f')-metallic))<=tol,'Metal outside conductor coverage')
