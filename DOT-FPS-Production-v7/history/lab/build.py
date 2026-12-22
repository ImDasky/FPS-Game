"""Build numerical unlit signals from the depot wall. Use 03.1 forms and 03.2 channel rules."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur,map_coordinates,minimum_filter
P=Path(__file__).resolve().parent;R=P.parents[1]
sys.path.insert(0,str(R))
from history.transport import route,pages,stitch
from history.lab.stock import skin,layout
from response.signals import lin,srgb,slope,sat,channels
from quality import require,digest
def smooth(v):
    t=sat(v);return t*t*(3-2*t)
def c(*rgb):return lin(np.asarray(rgb,dtype='f')/255)
def mix(a,b,f):return a+(b-a)*f[...,None]
def save(folder,key,a):
    skin.png(folder/(key+'.png'),np.rint(sat(a)*255).astype('u1'))
def load(folder):
    def tex(name):
        with Image.open(folder/(name+'.png')) as image:
            a=np.asarray(image)[::-1]
            return (a[1::2,1::2].astype('f')/(65535 if name=='micro' else 255))
    with (folder/'mesh.f32').open('rb') as f:
        shape=np.fromfile(f,'<u4',2);geo=np.fromfile(f,'<f4').reshape(tuple(shape))
    return dict(form=geo,rgb=lin(tex('fired-clay')),clay=tex('clay-mask'),rough=tex('roughness'),fine=(tex('micro')-.5)*3)
def up(v):
    return map_coordinates(v,[Z/2,X/2],order=1)
def down(v):return blur(v,.72)[::2,::2]
def noise(name,x,z=None):
    z=z or x
    random=skin.rnd((site['seed'],name))
    n=random.standard_normal((int(H/z)+8,int(W/x)+8),dtype='f')
    return map_coordinates(n,[Z/z+3,X/x+3],order=1)*1.43
def stamp(x,z):
    # Hand-cut industrial numerals formed from straight edges and radiused corners.
    def roundrect(cx,cz,w,h,r):
        a=abs(x-cx)-w/2+r;b=abs(z-cz)-h/2+r
        return smooth(r-np.hypot(np.maximum(a,0),np.maximum(b,0))-np.minimum(np.maximum(a,b),0)+.5)
    zero=roundrect(570,920,209,345,76)-roundrect(570,920,77,226,33)
    zero*=smooth(abs(x-570)-5)
    seven=np.maximum(roundrect(833,1062,209,61,2),smooth((z-747))*smooth(1048-z)*smooth(34-abs(x-784-(z-747)*.4)))
    return sat(zero+seven)
def run(stock,out):
    global site,X,Z,H,W
    out.mkdir(parents=True,exist_ok=False)
    site=skin.read(P/'site.json');wall=layout(site)
    assert skin.read(stock/'domain.json')==wall
    E={e['kind']:e for e in site['events']}
    require([e['kind'] for e in sorted(site['events'],key=lambda e:e['tick'])]==['install','paint','leak','contact','repair','spall','pulse','dry'],'This fixture requires the eight listed episodes')
    H,W=site['height'],site['width'];Z,X=np.indices((H,W),dtype='f')+.5
    m=load(stock);fresh=load(stock/'renew')
    seed=m['form'].copy()
    clay=m['clay'];std=skin.read(R/'response/lab/stock.json')['brick']
    expo=np.zeros_like(X);patch=np.zeros_like(X)
    for row in wall['brick_faces']:
        a,b,u,v=row['rect_mm'];cut=np.s_[b-5:v+5,max(a-5,0):u+5]
        expo[cut]=row['tint']
        if row['id'] in E['repair']['cells']:patch[cut]=1
    require(np.all(expo>0) and patch.sum()==100000,'Repair or lot coverage')
    patch=smooth((blur(patch,2.25)-.01)/.98)
    original=m['rgb']*(1+(expo-1)*clay)[...,None]
    grain=noise('dust',1.18);tooth=noise('loss',6,5);broad=noise('dirt',64,88)
    # Pre-repair field, using the installed relief
    def runoff(geo,event,clay,dx=0,dose=None):
        return route(geo,.97-.32*clay,event['x']+dx,event['wind'],event['dose'] if dose is None else dose)
    def nodes(v):return np.pad(down(v),((0,1),(0,1)),mode='edge')
    old,_,_,mass1=runoff(seed,E['leak'],nodes(clay))
    # An intact shell and replacement have separate 03.1 depth, grain, joint and paint response.
    for key,v in m.items():
        if key=='form':
            reg=np.s_[330:521,630:921];k=nodes(patch)[reg]
        else:
            reg=np.s_[660:1040,1260:1840];k=patch[reg]
        if key=='rgb':v[:]=original
        update=fresh[key]
        if key=='rgb':
            update=update*np.array([1.28,1.51,1.35],dtype='f')
            update=mix(update,c(197,183,155),.26*(1-fresh['clay']))
        v[reg]=mix(v[reg],update,k) if v.ndim==3 else v[reg]+k*(update-v[reg])
    panel=site['panel']
    sign=(X>panel[0])&(X<panel[2])&(Z>panel[1])&(Z<panel[3])
    chip=smooth((.78+.14*grain+.22*tooth+.31*broad+.19*clay+.14*up(m['form'])-.12)*1.34)
    paint=np.maximum(sign,smooth((site['paint_to']-Z+2.3*tooth)*.61))*(.1+.9*chip)*(.83+.07*clay)
    painted=mix(m['rgb'],c(32,79,78),paint)
    painted=mix(painted,c(239,217,160),stamp(X,Z)*sat(.82+.09*grain+.13*tooth)*(.65+.35*chip))
    rr=m['rough']+(.547-m['rough'])*paint
    wear=E['contact'];dx=X-wear['x'];dz=Z-wear['z']
    drag=smooth((1-(dx/560)**2-((dz-.023*dx)/48)**2)+noise('scratches',55,1.8)*.61)*smooth(2-(dx/620)**2-(dz/58)**2)
    painted=mix(painted,m['rgb'],drag*.83);rr=sat(rr-.145*drag)
    # Spall cuts the real physical field. The apron receives fragments keyed to this event.
    loss=E['spall'];dx=X-loss['x'];dz=Z-loss['z']
    dist=np.hypot(dx,dz*1.17)
    cut=smooth((loss['radius']-dist+6*tooth+2*grain+5*broad)/14)*smooth((65-dist)/14)
    cutmm=cut*np.maximum(0,16-.22*dist+2*tooth+.61*grain)
    m['form']-=nodes(cutmm)
    painted=mix(painted,c(211,137,90)*sat(.87+.25*grain+.24*tooth)[...,None],cut)
    rr=rr*(1-cut)+.875*cut
    # Rain pulse follows new relief. Counterfactuals leave all unrelated domains alone.
    args=(m['form'],E['pulse'],nodes(m['clay']))
    recent,absorbed,foot,mass2=runoff(*args)
    absent,_,_,_=runoff(*args,dose=0)
    shift,_,_,_=runoff(*args,dx=470)
    dry0=up(old)
    # The repair resets inherited surface deposits only inside its own work envelope.
    striations=noise("threads",4,53)+.44*noise("breaks",1.6,19)
    spread=blur(dry0,(3,9));local=sat(dry0*2.05+.13*grain+.095*tooth)
    mask=sat(spread*6.5)*(.8+.18*broad+.16*striations)
    residue=sat((.44*mask+.27*local)*smooth(spread*95)*sat(.82+.32*striations+.21*grain))*(1-patch)
    salt=smooth((1-abs(spread-.022)/.021)*1.6)*smooth((grain*.66+tooth*.52+.16*broad+.31))*sat(.32+.22*broad+.2*striations)*(1-patch)
    splash=smooth(1.1-(Z+22*tooth+45*broad)/195)
    ledge=smooth(-np.gradient(up(m['form']),axis=0)*2)
    dusty=sat((.045+.27*ledge)*smooth((broad*.53+tooth*.4+grain*.47+.17))+.58*splash)
    still=mix(painted,c(96,86,62),dusty)
    aged=mix(still,c(65,43,28),residue)
    aged=mix(aged,c(226,216,178),salt)
    r0=rr+(.87-rr)*dusty
    r1=sat(r0+.09*residue+.1*salt)
    flow=up(recent)
    capillary=blur(up(absorbed)*1250,(4,12))
    damp=sat((capillary*2.75+flow*.67)*(.76+.19*tooth+.15*broad+.1*grain+.28*striations)*(1-.51*paint))
    coat=sat(flow*2.42)*smooth(.84+.32*grain+.25*tooth)*(.68-.28*m['clay']+.32*paint)
    wet=aged*(1-std['wet_reduction']*damp[...,None]*np.array([.98,1.04,1.12],dtype='f'))
    normal=slope(.81*m['fine']+.063*grain+.156*cut*tooth,1)
    blank=np.zeros_like(flow)
    for key,base,r,film in [('bypass',still,r0,blank),('dry',aged,r1,blank),('rain',wet,r1,coat)]:
        base=sat(base)
        channels(dict(base=base,roughness=r,normal=normal,metallic=blank,film=film))
        save(out,key,srgb(base));save(out,key+'-pack',np.stack([film,r,blank],2))
    save(out,'normal',.5+.5*normal)
    save(out,'coat',.5+.5*slope(blur(m['fine']*.26+flow*.11,.82),1))
    # One shared lattice at all four seams. Shader inputs stay in a continuous atlas.
    xx,zz=site['cut_x']//2,site['cut_z']//2
    parts=pages(m['form'],xx,zz);stitch(parts,m['form'])
    for i,v in enumerate(parts):np.save(out/f'part{i}.npy',v)
    np.savez_compressed(out/'proof.npz',initial=seed,form=m['form'],before=old,after=recent,off=absent,shift=shift,repair=nodes(patch),interior=np.pad(minimum_filter(patch,7)[::2,::2]==1,((0,1),(0,1))),memory=nodes(residue),active=nodes(damp),film=nodes(coat),cut=nodes(cutmm),wear=nodes(drag),outlet=foot,clay=nodes(m['clay']))
    rng=skin.rnd((site['id'],loss['id']))
    volume=float(cutmm.sum(dtype='d'))
    flakes=[]
    for i in range(24):
        radius=float(rng.uniform(2,9))
        flakes.append(dict(id='loss.'+str(i),owner=loss['id'],x=loss['x']+float(rng.normal(0,112)),y=float(rng.uniform(32,236)),radius=radius))
    require(sum(v['radius']**3*4.19 for v in flakes)<volume,'Fragment proxy exceeds removed volume')
    report=dict(domain=site['id'],positions=len(wall['brick_faces']),renewed=E['repair']['cells'],pulse=mass2,old=mass1,removed_mm3=volume,fragments=flakes,
        shared_active_x=int((recent[:,xx]>.01).sum()),shared_active_z=int((recent[zz,:]>.01).sum()),
        peak_after_repair=float(residue[patch>.99999].max()),peak_before_repair=float(dry0[patch>.99999].max()),
        outside_change=int(np.count_nonzero((abs(seed-m['form'])>0)&(nodes(patch)==0)&(nodes(cutmm)==0))),
        digests={n.name:digest(n) for n in sorted(out.iterdir())})
    skin.save(out/'report.json',report)
    print({k:v for k,v in report.items() if k not in ('fragments','digests')})
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
