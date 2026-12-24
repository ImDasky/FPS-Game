"""Original molded-polymer/paper/cap PBR atlas; deterministic 1024 author canvas,
512² native output (controlled small-prop budget). Authored localized physical wear;
no third-party photograph, trademark, field scan, or generic full-object noise pass.
"""
from pathlib import Path
import numpy as np,math,random,hashlib,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=Path(__file__).resolve().parents[1];T=P/'production/textures';N=1024;Y,X=np.mgrid[:N,:N];u=(X+.5)/N;v=1-(Y+.5)/N
A=np.zeros((N,N,3),float);A[:]=[143,162,151];R=np.full((N,N),148.,float);H=np.zeros((N,N),float)
# Body resin UV shell: deformation field coincides with the authored mold and loaded heel.
x=(u-.018)/.964*194-101;th=(v-.049)/.328*2*math.pi-math.pi;c=np.cos(th);s=np.sin(th);az=np.sign(s)*np.abs(s)**.64
body=v<.397;front=np.maximum(0,c)**2;idx=x-(-51.8+17.5*az)
stress=(np.exp(-((idx+6.5)/3.8)**2)+.58*np.exp(-((idx-8)/5.6)**2))*front*(.4+.6*np.exp(-((az+.3)/.65)**2))
seam=np.exp(-(c/.064)**2);contact=(np.maximum(0,-c))**3*np.clip(1-abs(x+55)/45,0,1);resin=1.1*np.sin(4.3*th+.015*x)+.42*np.cos(.057*x-2.8*th)
for ch,(k,sc) in enumerate([(12,6),(11,5),(8,7)]):A[:,:,ch]+=body*(resin+k*stress-3.2*contact-seam*1.6)
R+=body*(-21*contact+12.5*stress-5*seam)
# Local gently polished mold face: a satin highlight on the crown and cheek,
# originally matte .58. No albedo/normal edits and no texture noise to fake resin.
smooth=lambda a: np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
shoulder=smooth((x-39)/13)*smooth((87-x)/7)*body*smooth((v-.040)/.006)*smooth((.386-v)/.006)
toolpolish=33+17*(.5+.5*np.cos(th-.33))**1.6+4*np.exp(-((np.abs(th)-1.16)/.29)**2)
R-=shoulder*toolpolish
# Combed abrasion is constrained to the outer heel wear land. Never scatter it across
# the blank body. Local numbers are differences against the unabraded resin PBR.
bearing=np.exp(-((th-1.17)/.17)**2)*np.clip(1-abs(x+55)/34,0,1)*body
R-=17*bearing;A+=bearing[:,:,None]*np.array([3.5,4.5,3.4])
# Fine parallel drawdown at heel contact only. Unequal lines fade before the label field.
h=np.zeros_like(u)
for k,(xx,ang,span) in enumerate([(-73,-.72,23),(-62,-.96,18),(-68,-.50,16),(-52,-.84,10),(-81,-1.07,12),(-62,1.11,21),(-57,1.23,14),(-73,1.19,13)]):
 off=th-(ang+.009*(x-xx));scar=np.exp(-(off/.010)**2)*np.exp(-((x-xx)/span)**4)*body
 A+=scar[:,:,None]*np.array([11,12,10]);R+=17*scar;h-=20*scar
H+=h+body*(1.7*np.sin(.08*x+1.4*np.cos(th))+.8*seam)
# Dish and closure: warm cream recycled resin, slight selected rib contact, not metal.
cap=(v>=.405)&(v<=.557);ct=(u-.025)/.95*2*math.pi-math.pi;crest=(.5+.5*np.cos(16*ct))**2;span=np.clip(1-abs(v-.466)/.047,0,1)
for i,val in enumerate((68,87,89)):A[:,:,i]=np.where(cap,val+2.8*crest*span-.8*np.sin(2.4*ct),A[:,:,i])
R=np.where(cap,143-22*crest*span,R);H=np.where(cap,2.0*crest*span,H)
# Bare paper on cut/peeling underside reserved between islands.
back=(v>.555)&(v<.595);A=np.where(back[:,:,None],np.array([199,187,159]),A);R=np.where(back,212,R)
paper=v>=.595
fx=Image.new('L',(N,N),128);fd=ImageDraw.Draw(fx);rng=random.Random(209)
for i in range(8300):
 xx=rng.randrange(0,1024);yy=rng.randrange(12,417);le=rng.triangular(1,13,4);aa=rng.gauss(0,.52)
 fd.line([(xx,yy),(xx+le*math.cos(aa),yy+le*math.sin(aa))],fill=rng.choice((120,124,130,134,139)),width=1)
fib=np.asarray(fx).astype(float)-128;pu=(u-.024)/.952;pv=(v-.597)/.373
wear=np.clip((pu-.75)/.27,0,1)*np.clip((pv-.70)/.32,0,1); tide=np.exp(-((1-pu + .65*(1-pv)-.23)/.026)**2)*wear
for i,val in enumerate((213,208,179)):A[:,:,i]=np.where(paper,val+.48*fib-(4.0+i)*wear-(3.1+.8*i)*tide,A[:,:,i])
R=np.where(paper,205+.5*fib+4*wear,R);H=np.where(paper,.38*fib,H)
# Label occupies x=24..999; y=30..412. Typography is an original scene prop, no real brand.
def mask():return Image.new('L',(N,N),0)
dark,green,terr=mask(),mask(),mask();d,g,e=map(ImageDraw.Draw,[dark,green,terr])
def ft(n,s='DejaVuSansCondensed-Bold'):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+s+'.ttf',n)
def tx(draw,xy,txt,size,face='DejaVuSansCondensed-Bold'):draw.text(xy,txt,font=ft(size,face),fill=240)
g.rounded_rectangle((51,54,108,110),radius=10,outline=232,width=4)
for i in range(3):g.line([(61+i*12,95),(65+i*12,71),(69+i*12,77)],fill=236,width=3)
tx(g,(122,47),'NORTH BANK',32);tx(d,(124,88),'PUBLIC WASHHOUSE',15,'DejaVuSansMono')
tx(e,(751,59),'CIVIC SERVICE',23);d.line((51,125,975,125),fill=212,width=2)
tx(g,(46,133),'LINEN RINSE',90);tx(e,(787,127),'08',100)
g.rectangle((53,253,973,258),fill=220)
tx(d,(54,270),'LAUNDRY REFILL',37);tx(d,(57,326),'SUPPLY DEPT.    /    DISTR. 04',18,'DejaVuSansMono')
tx(g,(622,269),'RETURN PACK',24);tx(d,(623,308),'LOT  A21  /  08',17,'DejaVuSansMono')
for i in range(7):e.rectangle((624+37*i,348,642+37*i,352+(i%3)*2),fill=198)
cover=np.zeros_like(u)
for m,col in [(dark,[44,50,45]),(green,[53,89,83]),(terr,[149,82,56])]:
 p=np.asarray(m).astype(float)/255; alpha=p*np.clip(.95-.13*wear-np.clip(-fib*.005,0,.1),0,1)
 A=A*(1-alpha[:,:,None])+np.array(col)*alpha[:,:,None];cover=np.maximum(cover,p)
R-=17*cover
# Coordinates of normals are in physical millimetre pitch for the chart areas.
hy,hx=np.gradient(H); px=np.where(paper,77/(.952*N),194/(.964*N));py=np.where(paper,58/(.373*N),210/(.328*N));nx=-hx/(px*1000);ny=hy/(py*1000);nr=np.dstack((nx,ny,np.ones_like(nx)));nr/=np.linalg.norm(nr,axis=2)[:,:,None]
for suffix,data in [('BaseColor',A),('Roughness',R),('NormalGL',(nr*.5+.5)*255)]:
 im=Image.fromarray(np.uint8(np.clip(data,0,255))).resize((512,512),Image.Resampling.LANCZOS); path=T/f'TEX_URB_WashhouseRefill_002_{suffix}.png';im.save(path,optimize=True)
