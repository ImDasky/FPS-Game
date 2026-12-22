"""Author a strip library, jamb returns and cylindrical barrel jackets."""
import bake as B
from bake import np,unit,mix,png,P,Image,ImageDraw,ImageFont
from math import pi
import json
W,H=1178,974
A=np.zeros((H,W,3),'uint8');D=np.zeros_like(A);I={}
def lay(key,x,y,rgb,d):
    h,w=rgb.shape[:2];I[key]=[x+4,y+4,w,h]
    for a,c in zip([A,D],[rgb,d]):
        a[y:y+h+8,x:x+w+8]=np.pad(np.clip(c,0,255).astype('uint8'),((4,4),(4,4),(0,0)),mode='edge')
def make(key,x,y,w,h,c,seed,kind='flat',color1=None):
    B.init(w,h,w,h,seed);u,v,N,R=B.X,B.Y,B.N,B.rnd
    lo=N(91);mid=N(16);m=N(4);f=R.standard_normal(u.shape,dtype='f');st=N(2,47)
    E=np.minimum(np.minimum(u,w-u),np.minimum(v,h-v))
    rim=np.exp(-E/6)
    scratches=Image.new('L',(w,h));pen=ImageDraw.Draw(scratches)
    for _ in range(int(w*h/1050)):
        i=R.uniform(0,w);j=R.uniform(.4*h,h)
        pen.line((i,j,i+R.uniform(-35,35),j+R.uniform(-12,12)),int(R.uniform(65,230)),int(R.choice([1,1,2])))
    scratch=np.asarray(scratches)/255
    intensity=.98+.044*lo+.034*mid+.025*m+.047*f+.036*st
    a=np.asarray(c,'f')*intensity[...,None]
    running=0;contact=0;paint=.5;bare=.95
    zone=unit((v/h-.78)*4)
    if kind=='post':
        rim=np.exp(-np.minimum(v,h-v)/7)
        theta=2*pi*u/w
        contact=unit(1-((np.minimum(abs(u-w*(.22+.11*(seed%4))),w-abs(u-w*(.22+.11*(seed%4))))/86)**2+((v-(230+(seed%4)*117))/55)**2))
        contact=unit(contact*(1+.62*N(34,3)))
        running=.5*zone
        for j in [119,186,397,465]:
            rim+=.38*np.exp(-abs(v-j)/6)
        zone+=.22*np.cos(theta*2+seed)
    if kind=='trim':
        for j in [102,388,714,1003]:
            d=np.hypot((u-w*.5),v-j)
            rim+=.67*np.exp(-abs(d-6)/3)
            running=running+unit((v-j)/10)*unit(1-(v-j)/110)*np.exp(-((u-w*.5+.91*m+1.2*mid)/3.8)**2)
        contact=.5*unit((v/h-.56)*3)*unit(1-u/w)
    if kind=='stripe':
        chevron=(((u+v*.47)%150)<78).astype('f')
        a=mix(a,([42,41,37]*np.ones_like(a))*intensity[...,None],chevron)
    if kind=='lining':
        a=mix(a,np.array([43,83,83])*(intensity-.07)[...,None],unit((v-h*.57+1.3*f)/1.5))
        a=mix(a,[199,141,60],unit((12-abs(v-h*.55)+f)*2))
        rim+=.48*np.exp(-abs(v-h*.574)/3)
        running=.38*zone
    if kind=='wood':
        grain=N(130,3.5)+.69*N(36,1.5);line=np.sin(v*.32+.56*lo+mid*.38+np.sin(u/82)+.13*f)
        a*=1+(.069*grain+.042*line+.03*N(79,7))[...,None]
        for i in range(4):
            dx=u-R.uniform(0,w);dy=v-R.uniform(0,h)
            r=np.hypot(dx*.4,dy)
            a*=1-(unit(1-r/24)*(.21+.18*np.sin(r*1.4))+unit(1-r/8)*.56)[...,None]
        lay(key,x,y,a,255*np.stack([unit(.67+.061*f),f*0,unit(.57+.041*grain+.04*line+.04*f-.13*scratch)],2));return
    if kind=='iron':
        rim*=.56;bare=.73;paint=.46
        a*=1+(.07*mid+.097*m+.039*st)[...,None]
        a=mix(a,[92,54,33],unit(.31*mid+.16*lo+.23*m+.09*f+.27*zone-.16))
    if kind=='deck':
        rim*=.25;bare=0;paint=.58
        a*=1+(.024*mid+.09*m+.04*f)[...,None]
        a*=1-(.23*unit(1-abs(u-w*.24)/60)+.16*unit(1-abs(u-w*.73)/43))[...,None]
    if kind=='tin':
        rim*=.45;bare=.69;paint=.41
        a*=1+(.063*st+.046*m)[...,None]
    salt=unit(.58*mid+.27*m+.22*f-.32)
    weather=unit(.54+.27*N(44,93)+.13*mid)
    score=.16*mid+.13*m+.103*f+.084*lo+(.34+.67*weather)*rim+.28*zone+.61*contact+.13*st+.75*scratch
    primer=unit((score-.67)*7);lost=unit((score-.82)*8);oxide=unit(.46+.36*m+.18*lo+.3*mid+.24*zone-.36*contact)
    a=mix(a,[151,141,114],primer);a=mix(a,[130,125,108],lost)
    a=mix(a,np.array([102,54,32])*(1+.23*m+.15*f)[...,None],oxide*lost)
    a=mix(a,[78,46,31],running*(.79+.12*st))
    a=mix(a,[53,45,36],zone*(.31+.17*st+.31*mid+.1*lo))
    a=mix(a,[47,46,42],unit((.41*rim+.11*mid+.093*m+.09*f-.14)*.74))
    r=unit(paint+.056*m+.048*mid+.047*f+.17*oxide*lost+.07*zone+.036*st-.14*contact)
    me=unit((bare if kind in ['iron','tin'] else .04+lost*bare)*(1-oxide*(.59 if kind=='iron' else 1)))
    b=unit(.66+.038*m+.056*f-.22*primer-.18*lost+.07*oxide*lost-.2*scratch+.021*st)
    lay(key,x,y,a,255*np.stack([r,me,b],2))
make('steel',0,0,1170,966,[97,95,88],7664,'iron')
png('stock-color',A);png('stock-data',D)
(P/'index.json').write_text(json.dumps(dict(size=[W,H],parts=I),indent=2))
