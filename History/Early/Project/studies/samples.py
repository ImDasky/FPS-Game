"""Original 360 x 228 mm test pieces. Run from this directory. All lengths in mm."""
from pathlib import Path
import numpy as np,sys,zlib,struct
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'brick'))
from skin import png
R=3;w,h=360,228
X,Z=np.meshgrid(np.linspace(0,w,R*w+1,dtype='f'),np.linspace(0,h,R*h+1,dtype='f'))
def sat(t):return np.clip(t,0,1)
def smooth(t):return sat(t)**2*(3-2*sat(t))
def noise(l,v=None):
    v=v or l
    a=rng.standard_normal((int(h/v)+9,int(w/l)+9),dtype='f')
    return map_coordinates(a,[Z/v+4,X/l+3],order=3)*1.15
def rgb(t):return np.array(t,'f')
def blend(a,b,m):return a+(b-a)*m[...,None]
def bell(x,r):return np.exp(-(x/r)**2)
def grain(n):return rng.standard_normal(X.shape,dtype='f')*n
def ramp(mid,v):return rgb(mid)+v[:,:,None]
def reduce(t):return gaussian_filter(t,1)[::3,::3]
def save(name,H,C,B,Rough,M=0):
    D=P/'swatches'/name
    D.mkdir(exist_ok=True,parents=True)
    R0=Rough+np.zeros_like(H);M0=M+np.zeros_like(H)
    assert all(np.isfinite(a).all() for a in [H,C,B,R0,M0])
    np.save(D/'form.npy',reduce(H).astype('f'))
    png(D/'color.png',np.clip(C,0,255).astype('u1'))
    png(D/'response.png',np.stack([np.zeros_like(H),sat(R0)*255,sat(M0)*255],axis=2).astype('u1'))
    png(D/'fine.png',np.rint(sat(.5+B/2)*65535).astype('>u2'))
    print(name,np.percentile(H,[5,95]),flush=True)
def cast():
    board=(Z+10)//80
    j=np.abs((Z+50)%80-40+.26*noise(5))
    offset=np.array([0,.95,-.16],dtype='f')[board.astype(int)]
    ridges=np.sin(Z*2.8+.47*noise(36,7)+3*board+.04*X)
    knot=np.hypot((X-227)*.44,Z-104)
    impression=.047*ridges+.089*np.sin(knot*1.7)*bell(knot,20)+.095*noise(60,1.2)
    air=smooth((noise(1.35)+.37*noise(.52)+.48*noise(17)-1.76)*2.2)
    coarse=smooth((noise(3.5)+.17*noise(.45)-1.99)*2.4)
    seam=bell(j,1.17)
    u=np.minimum(np.hypot(X-55,Z-42),np.hypot(X-305,Z-189))+.11*noise(.96)
    tie=smooth((12.5-u)/1.7)
    H=offset+impression+.23*noise(50)+.085*noise(4)-1.05*air-2*coarse-1.3*seam-4.8*tie-2.1*bell(u,4)+.52*bell(u-13,1)
    C=ramp([157,154,144],7*noise(18)+7*noise(48)+impression*42+4*noise(2)+grain(7)-17*air-12*tie-6*seam-21*coarse+3*board)
    save('concrete',H,C,grain(.033)+.045*noise(.84)-.095*air,.71+grain(.05))
def skim():
    # Skim coat bridging over a different, exposed substrate.
    q=noise(15)+.36*noise(5)+.2*noise(1.28)+.09*noise(.45)
    edge=X-304+48*np.sin(Z/42)+16*q
    missing=smooth((edge+3)/4)
    raised=bell(edge+4,4)
    arr=np.hypot(X*.7+5,Z+100)
    marks=np.maximum(0,np.sin(.086*arr+.54*noise(54)))**9
    substrate=.58*noise(11)+.25*noise(2.2)
    craze=bell(X-256+.38*(Z-160)+3.5*noise(12)+.8*noise(2),.53)*smooth((Z-92)/24)
    H=.42*noise(72)+.17*noise(23)+.37*marks+.055*noise(3.2)+.44*raised+missing*(substrate-3.8)-.55*craze
    C=blend(ramp([214,207,182],noise(33)*4+grain(3)+marks*2-42*craze-4*raised),ramp([137,116,91],substrate*9+noise(2)*9+grain(10)),missing)
    save('plaster',H,C,(.02+.05*missing)*noise(.64)+grain(.013)-.18*craze,.79+missing*.07)
def road():
    x=X+noise(7)*.53+.18*noise(.94);z=Z+noise(6)*.47+.15*noise(.85)
    pts=rng.uniform([-2,-2],[362,230],(5250,2))
    d,i=cKDTree(pts).query(np.c_[x.ravel(),z.ravel()],k=2)
    a,b=d.T.reshape(2,*X.shape);idx=i[:,0].reshape(X.shape)
    t=rng.random(len(pts))[idx];tint=rng.normal(0,1,len(pts))[idx]
    rock=smooth((b-a-.23)*1.7)*smooth((4.8-a)*1.65)
    wear=smooth((X-207+.3*Z+12*noise(15))/75)
    known=rock*smooth((t-.32+.19*wear)*7)
    pit=rock*smooth((wear*.23-t)*17)
    H=noise(27)*.82+noise(6)*.32+.16*noise(1)+known*(.76+.36*tint+.22*noise(1.5))-pit*2.6
    C=blend(ramp([49,49,48],noise(25)*5+grain(7)),ramp([89,89,85],tint*21+8*noise(2)+grain(8)),known)
    C+=wear[...,None]*rgb([14,13,11]);C-=pit[...,None]*15
    save('asphalt',H,C,grain(.057)+.085*noise(.75),.66+.16*(1-known)+grain(.04))
def board():
    z=Z+6+1.23*noise(96,46)+.19*noise(21,6)
    plank=np.clip(np.floor(z/83),0,2)
    local=z%83
    gap=np.minimum(local,83-local)
    r=np.minimum(np.hypot((X-126)*.51,z-118),np.hypot((X-296)*.71,z-44))
    bend=13*bell(r,19)*np.sign(local-36)
    coord=np.hypot((X+plank*107-130)*.097,local+11+bend)+.8*noise(48,12)
    folds=np.sin(1.18*coord+.37*noise(11,2.7))
    band=smooth((folds-.16)*1.3)
    heart=bell(r,8.2);ring=np.sin(r*3)*bell(r,15)
    split=bell(local-62-1.15*noise(15,9)-.35*noise(4),.52)*smooth((112-X+7*noise(12))/57)*(plank==1)
    H=1.27*plank+1.15*((local-40)/40)**2+.18*noise(69,8)-.27*band+.18*ring-.88*heart-1.2*split-6.7*smooth((4-gap)/2.9)
    C=ramp([169,117,76],grain(4)+noise(41,1)*9+noise(36,21)*11-23*band-62*heart+16*ring-58*split-46*bell(gap,2))
    C+=plank[...,None]*rgb([9,12,11])
    save('timber',H,C,.051*noise(8,.62)+grain(.022)-.18*split,.59+.095*band)
def steel():
    # Folded steel sheet, fading paint, exposed steel and oxide have distinct responses.
    fold=np.abs(X-74)
    groove=smooth((9-fold)/5)
    radius=np.minimum(np.hypot(X-45,Z-38),np.hypot(X-45,Z-190))
    head=smooth((10-radius)/1.2)
    ridge=np.hypot((X-274)*.82,Z-107)
    H=.76*np.sin(X/96)*np.sin(Z/59)-groove*4.4+head*3-.41*bell(radius-10.5,1.6)-3.1*bell(ridge,23)+.54*bell(ridge-25,5)
    stress=1.62*bell(fold-5,3.4)+1.86*bell(radius-11,4.2)+1.12*bell(ridge-22,5)+1.44*bell(Z,12)
    erosion=stress+.57*noise(5)+.37*noise(1.53)+.14*noise(.51)
    exposed=smooth((erosion-1.54)*5)
    rust=smooth((erosion-1.84)*4)
    scratch=bell(X-208-.32*Z-.37*noise(11),.37)*bell(Z-82,27)
    M=sat((exposed+head+scratch)*(1-rust))
    streak=bell(X-42,4.8)*smooth((182-Z)/9)*smooth((Z-99)/68)
    C=blend(ramp([52,107,108],noise(38)*4+grain(1.4)),ramp([155,152,142],grain(8)),M)
    C=blend(C,ramp([133,66,33],grain(12)+noise(3)*9),sat(rust+streak*.54))
    save('metal',H,C,grain(.006)+.08*rust*noise(.7)-.043*scratch,.37+.43*rust-.09*M+.036*noise(31),M)
def stone():
    beds=Z+.35*X+8.6*np.sin(X/84)+1.12*noise(21)+.63*noise(6)
    cut=np.mod(beds,38)
    ledge=smooth((cut-21)/15)
    fissure=bell((X-106)-.35*Z+6*noise(17)+2*noise(4),1.9)
    relief=noise(37)*1.23+noise(10)*.42+noise(2)*.14
    seam=bell(cut-4,1.55)
    split=smooth((noise(29,18)+.18*noise(3)-.33)*4)*smooth((cut-3)/4)
    H=relief+ledge*3.1-1.7*seam-4.3*fissure-2.65*split
    C=ramp([182,147,107],11*noise(27)+7*noise(4)+grain(7)+7*ledge-13*seam-15*split+5*np.sin(beds*2.1)+4*relief)
    save('stone',H,C,grain(.04)+.059*noise(.75),.79+.05*noise(8))
def polymer():
    # A smooth molded housing. Flat lands are deliberate. Only the specified features get relief.
    d=np.hypot(np.maximum(abs(X-180)-112,0),np.maximum(abs(Z-114)-48,0))-33
    slot=bell(d,1.48)
    b=np.minimum(np.hypot(X-57,Z-54),np.hypot(X-303,Z-174))
    seat=smooth((8.2-b)/1.44)
    ribs=np.minimum(np.abs(X-111),np.abs(X-249))
    H=-1.12*slot+1.75*smooth((-d)/6)-seat*2.1-.28*bell(b,13)-.12*bell(ribs,7)
    pad=smooth((-d-8)/2)
    C=blend(ramp([67,76,81],grain(1)),ramp([105,117,122],grain(1)),pad)
    save('polymer',H,C,grain(.004)+noise(.65)*.003,.36+.04*pad+.014*noise(5))
def masonry(path):
    # Import exact original generator data. RGB rows on disk start at the top.
    with open(path/'mesh.f32','rb') as f:
        ny,nx=np.fromfile(f,dtype='<u4',count=2)
        surf=np.fromfile(f,dtype='<f4').reshape(ny,nx)
    def extract(key,n=1,t='u1'):
        b=(path/(key+'.png')).read_bytes();i=b.index(b'IDAT');l=struct.unpack('>I',b[i-4:i])[0]
        data=np.frombuffer(zlib.decompress(b[i+4:i+4+l]),dtype='u1').reshape(3601,-1)
        q=data[:,1:].copy().view(t).reshape(3601,4801,n)[::-1]
        return np.stack([map_coordinates(q[:,:,k].astype('f'),[(Z+269)*4,(X+520)*4],order=1) for k in range(n)],axis=2).squeeze()
    H=surf[269:498,520:881]
    save('brick',map_coordinates(H,[Z,X],order=1),extract('fired-clay',3),3*(extract('micro',1,'>u2')/65535-.5),extract('roughness')/255)
if __name__=='__main__':
    masonry(Path(sys.argv[1]))
    for i,task in enumerate([cast,skim,road,board,steel,stone,polymer]):
        rng=np.random.default_rng(410+i)
        task()
