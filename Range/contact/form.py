"""Synthetic, dimensioned material trials for the relay-side crossing. One grid unit = 1 mm."""
from pathlib import Path
from PIL import Image
import numpy as np,sys,json
from scipy.ndimage import zoom,gaussian_filter
P=Path(__file__).resolve().parent/'data'
z,x=np.mgrid[:901,:1201].astype('f')
def sat(a):return np.clip(a,0,1)
def f(s,w=None):
 a=rng.standard_normal((max(2,round(901/s)),max(2,round(1201/(w or s)))),dtype='f')
 b=zoom(a,(901/a.shape[0],1201/a.shape[1]),order=3)
 return (b-b.mean())/b.std()
def paint(rgb,matte,coat):
 return rgb+(np.array(matte,dtype='f')-rgb)*sat(coat)[:,:,None]
def base(c,v):return np.array(c,dtype='f')*v[:,:,None]
def pits(count,low,high,aspect=1):
 out=np.zeros_like(x)
 for _ in range(count):
  a,b=rng.integers([0,0],[1201,901]);r=low+(high-low)*rng.random()**3
  t=r*aspect*rng.uniform(.46,1.38)
  sl=np.s_[max(0,int(b-t)):int(b+t+1),max(0,int(a-r)):int(a+r+1)]
  out[sl]=np.maximum(out[sl],r*np.sqrt(sat(1-((x[sl]-a)/r)**2-((z[sl]-b)/t)**2)))
 return out
def cast(reject=False):
 # Board offsets, compressed lips and grout fins across a vertical pour joint.
 h=1.52*f(200)+.47*f(36)+.18*f(8)+.12*fine
 u=x-586+.7*f(103)+.31*f(8)
 v=z+.92*f(26,213)+.26*f(5,21)
 d=(v+31)%148
 h+=np.take([.5,-1.2,1.2,-.6,1.43,-.9,1.18],((v+31)//148).astype(int))+.23*f(2,89)
 h+=sat(1-abs(d-5)/3.6)*1.81-3.71*sat(1-np.minimum(d,148-d)/3.5)
 h+=1.82*sat(1-abs(u+13)/4)-10*sat((11-abs(u))/7)+1.65*(u>0)
 void=pits(1950,1,8)*sat(.72+.24*macro)
 if not reject:
  void=sat(.42+.33*macro+.17*grain)*void*.73+sat(fine-1.96)*1.12
  h+=.33*f(3)+.11*f(1.8,21)
 h-=void*.91
 tie=np.zeros_like(h);bleed=tie.copy();plug=tie.copy()
 for a in (181,461,743,1023):
  for b in (169,476,774):
   r=np.hypot(x-a,z-b)+.36*grain+.21*fine
   h+=1.3*sat(1-abs(r-24)/2)-16*sat((21-r)/6)-3*sat((7-r)/1.6)
   tie+=sat((21-r)/5);plug+=sat(7-r)
   bleed+=sat(1-np.abs(x-a+1.68*grain+3*macro)/(8+3*macro.clip(-1,2)))*sat((b-z)/18)*sat(1-(b-z)/rng.uniform(40,261))
 # Adjacent break, torn arris and trapped stones. Same distance field drives the coating loss.
 dist=np.minimum(np.hypot((u-6)*1.24,(z-421)*.67)-41,np.hypot((x-955)*.75,(z-558)*1.64)-49)
 dist=np.minimum(dist,np.abs(u)*1.21+np.abs(z-598)*.43-19)+8*grain+3.4*f(4)+1.2*fine
 chip=sat((9-dist)/13)
 h-=chip*(9+sat(-dist/27)*7+grain*1.34+fine*.82)
 aggregate=sat((f(3.3)+.33*fine-.32)*3)*chip
 h+=aggregate*2.6
 fracture=abs(z-551-.26*(x-913)+7*f(32)+2.32*f(6)+.63*fine)
 fissure=sat((2.7-fracture)/2.3)*sat((x-663)/237)
 h-=fissure*3.9
 damp=sat(.26+f(91,8)*.18+f(101,23)*.19+macro*.22+(.39-z/649))
 col=base([161,155,143],1+.076*macro+.039*grain+.085*fine-.18*damp-.1*tie-.084*void+.034*f(1.8,61))
 if not reject:
  col*=1+(.034*f(21,161)+.047*f(16)+.05*sat(fine-1)-.021*f(2,115)+.048*np.sin(np.floor((v+31)/148)*4))[:,:,None]
  col=paint(col,[99,82,59],sat(f(117,7)*.28+.33)*sat((598-z+.41*grain)/165)*.56)
 col=paint(col,[96,87,78],chip*.76);col=paint(col,[187,170,141],aggregate*.82)
 col=paint(col,[104,56,27],bleed*.79+plug*.89)
 stripe=sat((43-abs(z-308)+.52*grain+fine)/1.6)*sat(.99+.4*grain+.42*fine+.36*macro-void-chip*5-(abs(u)<7))
 col=paint(col,[215,145,42],.88*stripe)
 return h,col,.78-.28*stripe-.24*damp+.06*fine,.49+(.16 if reject else .085)*fine+.046*grain-.18*sat(void)+.12*aggregate
def timber():
 # End splits, knots, waning paint, fastener crush and different cupping on each plank.
 v=z+23+.63*f(13,156)+.17*grain
 k=np.floor(v/145).astype(int);d=v%145;edge=np.minimum(d,145-d)
 u=x-534-(k%2)*379+.5*grain
 a=x-361-(k%3)*206;b=d-72-21*np.sin(k*1.7)
 r=np.hypot(a*.51,b)
 knot=np.exp(-r/34)
 phase=d+.031*x+np.sin(.014*x+2*k)*2.7+f(10,158)*1.43+np.sign(b)*knot*23
 rings=np.sin(phase*1.45)+.46*np.sin(phase*3.8)
 fiber=.74*f(1.6,56)+.32*f(3,138)+.31*rings
 gouge=sat((-fiber-1.01)*2)*sat(.8+f(25,72))
 h=np.take([0,-1.4,2.6,-1.2,1,-2,1.5],k)+.18*fiber+.45*f(27,166)+2.1*((d-72)/72)**2+.37*knot*rings+.095*f(6,56)
 loss=sat((7+1.21*grain+.45*fine-np.minimum(edge,abs(u)))/5)
 h-=loss*12+gouge*.97
 split=abs(d-62-2.8*np.sin(x*.038)-.16*u-.86*f(4,9)-.26*fine)
 h-=5*sat(1-split/2)*sat((138-abs(u))/95)
 nail=sat(1-(np.hypot(abs(u)-28,edge-27)-4))
 h-=sat((11-np.hypot(abs(u)-28,edge-27))/6)*3.1-nail*1.71
 coat=sat(1.04+.67*f(8,37)+.43*f(5)+.31*f(26)+.18*fiber+.25*fine+.85*macro-1.3*gouge-1.1*sat((27-edge)/18)-loss*3-nail*2)
 h+=coat*.47
 c=base([154,111,76],1+.18*fiber+.065*fine+.06*macro-.49*knot-.26*gouge)
 c=paint(c,base([56,92,93],1+.18*fiber+.13*macro+.11*fine),coat)
 c=paint(c,[94,77,58],nail)
 return h,c,.79-.23*coat+.076*fine-.27*nail,.48+.062*fine+.061*fiber
def ballast():
 t=x-614-.13*(z-400)+2.52*grain
 track=sat((174-abs(t))/26)
 rib=np.abs(((z+abs(t)*.42+.97*grain)%83)-41)
 tread=track*sat((20-rib)/7)*sat((abs(t)-13)/8)*sat(.93+.22*macro+.12*grain)
 stones=pits(3554,1.7,22)
 mound=stones*sat(.52+.16*grain+.22*macro-.84*track)
 h=5*f(151)+1.4*f(29)+(1-.72*track)*(1.2*grain+.41*fine+.91*f(4))-track*9.2-tread*12+mound
 wet=sat(.21-.026*h+.21*macro)
 c=base([129,98,70],1-.37*wet+.088*macro+.12*fine+.11*grain)
 c=paint(c,base([153,143,126],1+.092*fine+.15*grain),sat(mound*.6))
 return h,c,.87-wet*.62+.04*fine,.49+.17*fine+.061*grain
def save(name,method,seed):
 global rng,fine,grain,macro
 rng=np.random.default_rng(seed);fine=f(1);grain=f(9);macro=f(75)
 h,c,q,m=method()
 h=gaussian_filter(h,.54).astype('<f4')
 D=P/name;D.mkdir(exist_ok=True)
 with (D/'mesh.f32').open('wb') as out:
  out.write(np.array(h.shape,'<u4').tobytes());h.tofile(out)
 for label,data in [('color',c),('roughness',255*q),('micro',255*m)]:
  Image.fromarray(np.clip(data,0,255).astype('uint8')[::-1]).save(D/(label+'.png'))
 meta=dict(seed=seed,params={'patch_mm':[200,1200,1200,900]},sample_shape=h.shape,percentiles_mm=np.round(np.percentile(h,[0,5,50,95,100]),3).tolist())
 (D/'model.json').write_text(json.dumps(meta,indent=1));print(name,meta,flush=True)
for j,(name,method) in enumerate([('cast',cast),('plank',timber),('rut',ballast)]):
 if len(sys.argv)==1 or name in sys.argv:save(name,method,140013+j)
if 'reject' in sys.argv:save('reject',lambda:cast(True),140013)
