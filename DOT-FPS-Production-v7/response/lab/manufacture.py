"""Original response fixtures. Projection in physical mm. Writes shader inputs, no baked lighting."""
import numpy as np
from scipy.ndimage import gaussian_filter as blur,map_coordinates
import sys,json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
sys.path.insert(0,str(ROOT))
from response.signals import *
sys.path.insert(0,str(ROOT/'brick'))
from skin import png
R=4
def j(p):return json.loads(p.read_text())
stock=j(P/'stock.json')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def color(code):return lin(np.asarray(code,dtype='f')/255.)
def mix(a,b,mask):return a+(b-a)*mask[...,None]
def s(x):x=sat(x);return x*x*(3-2*x)
def bell(x,d):return np.exp(-(x/d)**2)
def noise(k,x,z=None):
    z=z or x
    seed=int(hashlib.sha256((name+'/'+str(stock['seed'])+'/'+k).encode()).hexdigest()[:14],16)
    rng=np.random.default_rng(seed)
    g=rng.standard_normal((int(H/z)+9,int(W/x)+9),dtype='f')
    return map_coordinates(g,[Z/z+3,X/x+3],order=3)*1.13
def grid(f):
    global W,H,X,Z,name,geo,face,step,shape,prof
    name=f;prof=stock[name];step=1/R
    if f=='brick':
        with (ROOT/'examples/master.f32').open('rb') as fp:
            h,w=np.fromfile(fp,'<u4',2);geo=np.fromfile(fp,'<f4').reshape(h,w)[250:511,520:921].copy()
    else:geo=np.load(ROOT/'studies/swatches/metal/form.npy')
    H,W=geo.shape[0]-1,geo.shape[1]-1
    shape=(H*R,W*R)
    Z,X=(np.indices(shape,dtype='f')+.5)*step
    face=map_coordinates(geo,[Z,X],order=3)
def centered(a):return ((a[:-1,:-1]+a[:-1,1:])+(a[1:,:-1]+a[1:,1:]))*.25
def flows(absorptive):
    # One source manifold for two separate events. Paths descend from a leak and are displaced by relief.
    gutter=blur(face,4*R)
    lateral=np.gradient(gutter,step,axis=1)
    y=(H-Z)/H
    wander=1.64*noise('wander',24,46)+1.8*lateral+5*y
    runoff=np.zeros_like(X)
    for center,width,lenf in [(.22,18,.94),(.28,8,.73),(.55,31,1.27),(.667,9,.54),(.795,11,.86)]:
        d=X-center*W+wander
        runoff+=bell(d,width)*s((lenf-y+.03*noise('reach'+str(width),7,19))/.18)
    fibers=noise('threads',2.2,46)+.45*noise('branch',1.1,13)
    water=s((runoff+.125*fibers+.107*noise('break',6,10)-.24)*1.98)
    beads=s((noise('beads',.77,.95)+.28*noise('droplets',1.95,1.72)-1.66)*2.4)
    shelter=s((X-13)/18)*s((W-8-X)/15)
    water*=shelter
    uptake=sat(blur(water,4.5*R)*1.12+.08*water)*absorptive*shelter
    film=sat(.9*water+.65*beads*shelter*(.42+.58*water))*(1-.32*absorptive)
    ripple=blur(face,R*1.5)-face
    fdetail=.055*beads+.014*water+.005*noise('ripple',.67,1.1)+.26*ripple
    return water,uptake,film,fdetail
def brick():
    tab={row['id']:row['tone'] for row in j(ROOT/'tools/example/geometry.json')['brick_faces']}
    data=np.load(P/'grain.npz')
    relief=centered(data['micro'].astype('f')*(3/65535)-1.5)
    clay=centered(data['clay'].astype('f')/255)
    tones=np.zeros((H,W,3),dtype='f');host=np.zeros((H,W),dtype='i')
    for i,u in enumerate(j(ROOT/'examples/model.json')['rows']):
        a,b,c,d=u['rect_mm'];box=(slice(max(0,b-1455),max(0,d-1445)),slice(max(0,a-725),max(0,c-715)))
        tones[box]=color(prof['face_srgb'][tab[u['id']]])*(.92+.12*u['batch']);host[box]=i+1
    assert host.min()>0
    tones=tones.repeat(R,0).repeat(R,1)
    gr=noise('firing',48,24)
    grit=noise('sand',.49)
    chip=s((-relief-.087)*6.7)
    glaze=s((gr+.39*noise('vitrify',8,5)+.21*grit-.55)*.92)
    mineral=s((noise('quartz',.65)+.38*grit-1.97)*2.7)
    clinker=s((-noise('quartz',.65)+.33*grit-1.96)*2.9)
    mottling=noise('powder',2.4,1.77)
    firing=.98+.08*noise('slow',70,34)+.08*mottling+.105*grit+.048*noise('press',8,.7)
    body=tones*sat(firing*.76)[...,None]*1.17
    body=mix(body,color([92,41,29]),.39*glaze)
    body=mix(body,color([221,151,97]),.28*chip)
    body=mix(body,color([222,201,169]),.54*mineral)
    body=mix(body,color([50,36,29]),.76*clinker)
    mortar=color(prof['mortar_srgb'])*np.clip(.94+.1*gr+.17*grit+.14*mottling+.21*noise('lime',.39),.24,1.85)[...,None]
    base=mix(mortar,body,clay)
    rough=sat(prof['paste_r']+.057*grit+clay*(prof['face_r']-prof['paste_r']-.17*glaze+.07*chip+.027*mottling))
    uptake=sat(.94-.25*clay-.36*glaze*clay+.15*chip)
    flow,damp,film,fn=flows(uptake)
    ledge=s((-np.gradient(blur(face,1.6*R),step,axis=0)-.02)*2.6)
    bare=1-sat(flow*.84)
    deposit=s((noise('flour',14,8)+.6*noise('powder',2.4,1.77)+.54*grit-.8)*1.3)
    fringe=blur(flow,R*5)
    salts=bell(fringe-.33,.116)*s((noise('history',20,13)+.7*grit+.5*mottling-.38)*.76)
    dust=sat((.16+.58*ledge)*deposit*bare+.34*salts)
    grit2=noise('chalk',.63)
    normal=reorient(slope(blur(relief,1.1)*.60,step),slope(.021*grit+.019*mineral-.015*clinker,step))
    aged=mix(base,color([209,193,158]),dust)
    ar=sat(rough+(.89-rough)*dust)
    service_n=reorient(normal,slope(.024*dust*grit2,step))
    owners=np.stack([clay*(1-dust),(1-clay)*(1-dust),dust],2)
    dampcolor=aged*(1-prof['wet_reduction']*damp[...,None]*np.array([.94,1.08,1.15],dtype='f'))
    zero=np.zeros_like(ar)
    return [(base,rough,zero,normal,zero),(aged,ar,zero,service_n,zero),(dampcolor,ar,zero,service_n,zero),(dampcolor,ar,zero,service_n,film)],owners,[0,0,0],['clay','lime','deposit'],dict(sorbency=uptake,absorbed=damp,flow=flow,film=film,deposit=dust,clay=clay),fn
def metal():
    fold=abs(X-74)
    radius=np.minimum(np.hypot(X-45,Z-38),np.hypot(X-45,Z-190))
    dent=np.hypot((X-274)*.82,Z-107)
    grain=noise('fine',.44)
    chip=noise('chip',4.8)+.6*noise('grain',1.3)+.35*grain
    fade=noise('color',51,31)
    stipple=noise('peel',1.24)
    paint=color(prof['paint_srgb'])*(.91+.045*fade+.036*stipple+.022*grain)[...,None]
    pr=sat(prof['paint_r']+.03*fade+.026*stipple+.035*grain)
    shell=.01*stipple+.004*grain
    n=slope(shell,step)
    abrasion=np.zeros_like(X)
    for x,z,span,width in [(214,55,38,.66),(218.4,58,23,.36),(212,53,15,.29),(150,171,20,.31),(276,102,11,.35)]:
        abrasion+=bell(X-x-(Z-z)*.42+.22*noise('path',8,9),width)*bell(Z-z,span)
    stress=1.44*bell(fold-5,3.27)+1.89*bell(radius-11,3.1)+1.17*bell(dent-23,5)+1.03*bell(Z-12,9)
    contact=s((stress+.43*chip-1.11+1.86*abrasion)*2.96)*s((stress+abrasion-.15)*4)
    bare=s((stress+.43*chip-1.38+1.85*abrasion)*3.4)*contact
    rust=s((stress+.37*chip+.23*noise('pit',.74)-1.57)*2.6)*bare
    fast=s((9.75-radius)*3)
    fast*=1-contact
    steel=bare-rust+fast
    primer=contact-bare
    top=sat(1-contact-fast)
    trail=sat((bell(X-42+noise('wind',5,16),3.6)+.36*bell(X-48,1.6))*s((180-Z)/7)*s((Z-76)/85)*(.53+.14*stipple+.13*grain))
    dust=sat(.1*s((noise('dirt',14,9)+.6*grain-1.1)*1.2)+.2*bell(fold-6,2)*s((stipple+.3)*1.1))
    deposit=sat(dust+trail)
    owner=np.stack([top,primer,steel,rust],2)*(1-deposit[...,None])
    owner=np.concatenate([owner,deposit[...,None]],axis=2)
    oxide=color(prof['oxide_srgb'])*np.clip(.86+.29*grain+.12*chip,.3,1.5)[...,None]
    chrome=np.asarray(prof['metal_linear'],dtype='f')*(.93+.06*noise('brushing',7,.45))[...,None]
    stains=mix(color([150,66,25]),color([162,147,125]),sat(dust/(deposit+.0001)))
    base=paint*owner[:,:,0:1]+color(prof['primer_srgb'])*owner[:,:,1:2]+chrome*owner[:,:,2:3]+oxide*owner[:,:,3:4]+stains*owner[:,:,4:5]
    rough=sat(pr*owner[...,0]+.62*owner[...,1]+prof['steel_r']*owner[...,2]+.82*owner[...,3]+.73*deposit)
    relief=-.073*contact-.079*bare+.037*rust*grain-.05*abrasion+.017*fast*noise('rim',3,.34)
    sn=reorient(n,slope(relief,step))
    absorb=sat(.6*rust+.35*primer+.69*deposit)
    flow,damp,film,fn=flows(absorb)
    dampcolor=base*(1-.49*damp[...,None])
    zero=np.zeros_like(rough)
    return [(paint,pr,zero,n,zero),(base,rough,owner[...,2],sn,zero),(dampcolor,rough,owner[...,2],sn,zero),(dampcolor,rough,owner[...,2],sn,film)],owner,[0,0,1,0,0],['paint','primer','steel','oxide','deposit'],dict(sorbency=absorb,absorbed=damp,flow=flow,film=film,deposit=deposit,chip=contact),fn
def emit(out,f,witness=False):
    grid(f);folder=out/f;folder.mkdir(parents=True)
    stages,weights,conductors,names,causes,fn=(brick if f=='brick' else metal)()
    np.save(folder/'form.npy',geo)
    save=lambda k,v:png(folder/(k+'.png'),np.rint(255*sat(v)).astype('u1'))
    save('coatNormal',slope(blur(fn,.85),step)*.5+.5)
    save('events',np.stack([causes[x] for x in ('deposit','absorbed','film')],2))
    save('regions',weights[:,:,:3])
    if f=='metal':save('oxide',weights[...,3])
    for i,(base,r,m,n,coat) in enumerate(stages):
        state=dict(base=base,roughness=r,metallic=m,normal=n,film=coat)
        channels(state)
        if i>=1:membership(weights,conductors,m)
        if i in (0,1,2):save('color'+str(i),srgb(base))
        if i<2:save('normal'+str(i),n*.5+.5)
        if i in (0,1,3):save('pack'+str(i),np.stack([coat,r,m],2))
    from response import bridge
    # Compare the actual encoded files to the continuous source, before discarding the latter.
    evidence=dict(state,weights=weights,labels=np.array(names),absorbed=causes['absorbed'],
        allowed=(causes['sorbency']>0)&(X>13)&(X<W-8),film_allowed=(X>13)&(X<W-8))
    rules=dict(owners=dict(zip(names,conductors)),rgb_max=.0045,data_max=.002,normal_deg=.42)
    bridge.validate_signal(evidence,rules)
    paths=dict(base_png=folder/'color2.png',normal_png=folder/'normal1.png',pack_png=folder/'pack3.png')
    observed=bridge.compare(state,bridge.unpack(paths),rules)
    if witness:np.savez_compressed(folder/'signal.npz',**evidence)
    assert np.array_equal(stages[2][0],stages[3][0]) and np.array_equal(stages[1][1],stages[3][1])
    assert np.all(causes['absorbed'][causes['sorbency']==0]==0)
    d=dict(owners=names,coverage=dict(zip(names,weights.mean(axis=(0,1),dtype='d').tolist())),
           stats={k:dict(mean=float(v.mean()),peak=float(v.max())) for k,v in causes.items() if k in ('flow','absorbed','film','sorbency','deposit')},
           wet_change_linear=float((stages[1][0]-stages[2][0]).mean()),shape=list(shape),pitch_mm=step)
    d['decoded_max_error']=observed
    d['digests']={p.name:digest(p) for p in sorted(folder.iterdir())}
    (folder/'report.json').write_text(json.dumps(d,indent=2)+'\n')
    print(f,d['coverage'],d['stats'],d['wet_change_linear'],flush=True)
if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(parents=True)
    for f in ['brick','metal']:emit(dest,f,'--witness' in sys.argv)
