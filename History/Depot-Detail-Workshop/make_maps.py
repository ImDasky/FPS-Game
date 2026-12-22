"""Manufacture registered physical fields for two enclosures, their badges and cast posts.
All art here starts with numeric fields and vector artwork, no input photographs."""
import numpy as np, math,json
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
P=Path(__file__).resolve().parent/'build';P.mkdir(exist_ok=True)
report={}
def init(w,h,rate,seed):
    global X,Z,rng,U,V,noise,W,H,R
    R=rate;W=w;H=h
    U,V=int(w*rate),int(h*rate);Z,X=np.indices((V,U),dtype='f');X=(X+.5)/R-W/2;Z=H/2-(Z+.5)/R
    rng=np.random.default_rng(seed)
    def noise(x,y=None):
        y=y or x
        a=rng.standard_normal((int(h/y)+5,int(w/x)+5),dtype='f')
        return map_coordinates(a,[(H/2-Z)/y+1,(X+W/2)/x+1],order=1)*1.47
def s(x):return np.clip(x,0,1)
def mix(a,b,t):return a+(np.asarray(b,dtype='f')-a)*s(t)[...,None]
def save(k,base,rough,metal,bump):
    for n,a in [('color',base),('data',np.stack([s(rough),s(metal),s(bump)],2)*255)]:
        Image.fromarray(np.rint(np.clip(a,0,255)).astype('uint8')).save(P/(k+'-'+n+'.png'))
def coat(k,w,h,color,seed):
    init(w,h,4,seed)
    fleck=noise(.72);d=noise(4,3);long=noise(33,48);sand=noise(.26);streak=noise(2.5,53)
    e=np.minimum(w/2-abs(X),h/2-abs(Z))
    t=30 if k=='switch' else 96
    rad=np.hypot(X,Z-t)
    ch=0;run=0;ring=0
    for a in (-1,1):
        for b in (-1,1):
            x=a*(w/2-17);z=b*(h/2-17)
            dist=np.hypot(X-x,Z-z)
            ring+=np.exp(-((dist-8)/3.6)**2)
            run+=np.exp(-((X-x+fleck*.4+1.6*d)/4.6)**2)*s((z-Z-6)/6)*s(1+(Z-z+2*streak)/rng.uniform(37,113))
    for i in range(108):
        x=rng.uniform(-w/2,w/2);z=rng.uniform(-h/2,h/2)
        if i%2:x=rng.choice([-1,1])*(w/2-rng.uniform(0,11))
        else:z=rng.choice([-1,1])*(h/2-rng.uniform(0,13))
        a,b=rng.uniform(.8,7,2);ch=np.maximum(ch,1-np.hypot((X-x)/a,(Z-z)/b))
    worn=np.exp(-e/4.5)
    bend=np.abs(rad-86) if k=='switch' else np.maximum(abs(X)-112,abs(Z-t)-64)
    hand=np.exp(-((rad-96)/22)**2)*s((X-10)/58) if k=='switch' else np.exp(-((X-119)/24)**2-((Z+14)/27)**2)
    halo=np.exp(-np.abs(bend)/4)
    scratches=Image.new('L',(U,V));dr=ImageDraw.Draw(scratches)
    for i in range(75):
        x=rng.uniform(0,U);z=rng.uniform(0,V)
        dr.line((x,z,x+rng.uniform(-51,88),z+rng.uniform(-27,69)),fill=int(rng.integers(55,249)),width=int(rng.integers(1,4)))
    scar=np.asarray(scratches,dtype='f')/255
    field=1.65*worn+.74*ch+.51*ring+.20*long+.27*d+.23*fleck+.085*sand+.31*halo+scar*.83
    chip=s((field-1.14)*3.2);prime=s((field-.92)*4.3)
    oxide=s((d*.42+long*.27+fleck*.21+.55+ring*.49))*chip
    original=np.array(color,'f')*(1+.039*long+.031*d+.034*sand+.027*streak+.06*hand)[...,None]
    base=mix(original,[129,68,43],prime*.94)
    base=mix(base,[131,124,109],chip)
    base=mix(base,[88,43,27],oxide*.95)
    stain=s(.24*halo+.32*ring+.15*worn+.18*s(-long-1.1)+.115*scar+.12*hand*fleck)
    base=mix(base,[39,35,29],stain)
    base=mix(base,[107,54,25],run*s(.44+.17*d+.1*streak))
    rough=.49-.13*hand+.04*fleck+.04*d+.04*sand+.22*oxide-.18*(chip-oxide)+.18*stain
    bump=.62+.041*sand+.035*fleck+.04*d-.45*chip-.14*scar+.06*oxide
    save(k,base,rough,chip-oxide,bump)
    report[k]=dict(exposed_pct=round(float((chip>.5).mean()*100),2),edge_pct=round(float((chip[e<7]>.5).mean()*100),2),center_pct=round(float((chip[e>40]>.5).mean()*100),2))
def pier():
    init(130,3400,1,810)
    grit=noise(1);d=noise(4);course=noise(27,61);wave=noise(41,152);line=noise(2,230)
    depth=.48*wave+.15*d+.088*grit+.08*line
    pits=0
    for i in range(360):
        x,z=rng.uniform(-65,65),rng.uniform(-1700,1700)
        if i<90:x=rng.choice([-1,1])*rng.uniform(58,65)
        r=min(7,.55+1.05*rng.pareto(1.9))*(1.85 if i<90 else 1)
        pits=np.maximum(pits,s(1.3-np.hypot((X-x)/r,(Z-z)/(r*1.16))+.12*d)*r*.8)
    edge=65-np.abs(X);chip=s((5.3-edge+1.32*course+.71*d+.25*grit)/7)
    depth=depth-.95*pits-10*chip**2
    salt=s(.62*grit+.27*d+.1*line-.81)
    value=1+.075*wave+.045*course+.035*line+.067*grit+.031*d-.37*s(pits)+.17*salt-.11*chip
    base=np.array([140,136,123],'f')*value[...,None]
    base=mix(base,[86,67,52],s(.31*chip+.32*((-Z-100)/1600)+.05*line))
    save('pier',base,.72+d*.051+grit*.049,np.zeros_like(X),.52+.095*grit+.13*d-.32*s(pits))
    np.save(P/'pier.npy',gaussian_filter(depth,.53))
    report['pier']=dict(peak_to_peak_mm=round(float(np.ptp(depth)),2),centres=360)
def ink(name,w,h,draw):
    init(w,h,5,830+w)
    buf=Image.new('RGB',(U,V),(222,212,182));pen=ImageDraw.Draw(buf)
    black=(25,30,29);ivory=(221,216,191);red=(161,43,21)
    def rect(x,y,u,v,c,edge=None):pen.rectangle([x*R,y*R,u*R,v*R],fill=c,outline=edge,width=R)
    def txt(x,y,t,size,c=black,anchor='ma',font='SansCondensed-Bold'):
        ft=ImageFont.truetype('DejaVu'+font+'.ttf',round(size*R))
        pen.text((x*R,y*R),t,fill=c,font=ft,anchor=anchor)
    def path(pts,c,b=1):pen.line([(x*R,y*R) for x,y in pts],fill=c,width=int(R*b))
    def poly(pts,c):pen.polygon([(x*R,y*R) for x,y in pts],fill=c)
    if name=='tag':
        rect(0,0,w,h,black);rect(2,2,w-2,h-2,ivory);rect(3,3,54,h-3,(235,169,36))
        poly([(28,6),(5,47),(51,47)],black);poly([(28,11),(10,44),(46,44)],(235,169,36))
        poly([(32,16),(24,29),(29,27),(24,42),(36,23),(30,25)],black)
        rect(54,3,w-3,24,black);txt(117,6,'ISOLATOR',17,ivory)
        txt(117,28,'LINE 03    /    YARD',10);txt(117,41,'FREIGHT   •   E-17',6.7)
    if name=='dial':
        rect(0,0,w,h,(30,33,30))
        for x,y,t in [(89,10,'I'),(161,78,'0')]:txt(x,y,t,15,ivory)
        for i in range(13):
            a=math.pi*i/24
            path([(89+q*math.sin(a),89-q*math.cos(a)) for q in [57,63 if i%3 else 68]],ivory,1.1 if i%3 else 2.3)
        txt(89,145,'ROTARY',6.6,ivory)
    if name=='serial':
        rect(0,0,w,h,(44,52,53));rect(1,1,w-1,h-1,(178,175,157));rect(2,2,w-2,h-2,(39,46,45))
        txt(w/2,4,'DEPOT   /   07',9,ivory)
        txt(w/2,15,'NO. 71-0346',6.2,ivory,font='SansMono')
    if name=='gauge':
        rect(0,0,w,h,ivory)
        for i in range(41):
            a=(i-20)*.051;ink=red if i>34 else black
            path([(w/2+q*math.sin(a),87-q*math.cos(a)) for q in [55,64 if not i%5 else 69]],ink,1.1 if i%5 else 1.8)
            if not i%10:txt(w/2+77*math.sin(a),83-77*math.cos(a),str(i*3),6,ink)
        txt(w/2,42,'LOAD',9)
        txt(w/2,56,'YARD   07',5)
        path([(w/2,86),(w/2+25,24)],red,2)
    if name=='unit':
        rect(0,0,w,h,black);rect(2,2,w-2,h-2,ivory);txt(w/2,4,'DS   /   07',19)
        txt(w/2,25,'DISPATCH   •   WEST',7.6)
    sm=.96+.056*noise(.4)+.029*noise(4)
    body=np.asarray(buf,dtype='f')*sm[...,None]
    band=np.minimum(w/2-abs(X),h/2-abs(Z));aged=s(.12*noise(.3)+.04*noise(1.2)+np.exp(-band/1.7)*.31-.03)
    body=mix(body,[110,72,43],aged)
    save(name,body,.47+.05*noise(.54),np.zeros_like(X),.5+.038*noise(.4))
if __name__=='__main__':
    coat('switch',292,412,[222,147,38],43);coat('meter',343,496,[105,136,137],84);pier()
    for n,w,h in [('tag',184,54),('dial',178,178),('serial',82,24),('gauge',176,86),('unit',129,36)]:ink(n,w,h,None)
    (P/'metrics.json').write_text(json.dumps(report,indent=2))
