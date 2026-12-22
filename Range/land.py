# Ground mesh. Densest samples are at the door, the path and both sides of the camera.
def elev(x,y):
 a=max(0,abs(x)-A-150);b=max(0,-y,y-L)
 fall=min(1,max(a,b)/4900)
 z=-64+fall*(74*sin(x*.0014+sin(y*.002))+41*cos(y*.0033)+35*sin(x*.0045+y*.0028)+13*cos(x*.019+y*.016))
 z+=min(4100,(a+max(0,y-L))*.32)*(.68+.31*sin(.00056*x+.00036*y)+.22*cos(.00087*y-.00023*x))
 if i in (0,6):
  side=-1 if i==0 else 1
  z-=min(3450,max(0,side*x-2210+353*cos(y*.00066))*.65)*min(1,max(0,-y/2800))
 if i in (1,4,8):z+=min(2790,a*.47)*(.81+.35*cos(.00063*y))
 if i==9:z*=.54
 if i in (5,9):z=z*min(1,abs(y+7220)/3450)-45
 if i==1:z+=max(0,min(639,abs(x)-1130))*fall*.43
 if y<0:z-=max(0,1-abs(x)/1970)*min(fall,1)*32
 if y<0:
  pad=val([1710,1680,1720,1790,2920,1620,1460,1620,1470,6900])
  if i in (5,9) and abs(y+7200)<1399:z=min(z,-86)
  z=min(z,-85+max(0,abs(x)-pad)*.45)
 return z
near=80
xs=list(range(-36000,-10500,500))+list(range(-10500,10500,near))+list(range(10500,36001,500))
ys=list(range(-29000,-18000,500))+list(range(-18000,1000,near))+list(range(1000,36001,400))
import bisect
def surface(x,y):
 j=bisect.bisect_right(xs,x);k=bisect.bisect_right(ys,y);l,r=xs[j-1:j+1];f,b=ys[k-1:k+1]
 u=(x-l)/(r-l);v=(y-f)/(b-f)
 if u+v<=1:return elev(l,f)*(1-u-v)+elev(r,f)*u+elev(l,b)*v
 return elev(r,b)*(u+v-1)+elev(l,b)*(1-u)+elev(r,f)*(1-v)
asset('Terrain',val(['Littoral','Snowfield','Dunes','Wet clay','Fell','Cutting','Flood channel','Slag','Badlands','Infield']))
vv=[(x,y,elev(x,y)) for y in ys for x in xs];ff=[]
for k in range(len(ys)-1):
 for j in range(len(xs)-1):
  a=k*len(xs)+j;t=a+len(xs)
  ff.extend([(a,a+1,t),(a+1,t+1,t)])
mesh(soil,vv,ff)
if i in (0,6):
 box(wet,0,-8800,-414,69900,40100,20)
if i in (3,7):
 for x,y in [(-2920,-3780),(2240,-6150),(-720,-9460)]:box(wet,x,y,-144,2600,1750,6)
one('Terrain')
asset('Approach',val(['Quay walk','Log approach','Paved court','Service cobbles','Drain steps','Rail crossing','Timber jetty','Furnace setts','Ore rails','Apron']))
if i in (0,6,1):
 span=3300 if i!=6 else 2750
 for j in range(69):
  y=-127-251*j
  box(wood if j%7 else post,0,y,-81+U(-6,5),span,242,134,5,U(-.005,.005))
  for side in (-1,1):
   for v in (-53,54):rod(steel,(side*(span/2-180),y+v,-29),(side*(span/2-180),y+v,-4),10,8)
   if i==1:stone(snow,side*span*.49,y,-7,U(100,345),225,U(155,229))
 if i!=1:
  a=-1 if i==0 else 1
  for k in range(7):
   u=a*(span/2+115);v=-1380-2470*k
   rod(post,(u,v,-1208),(u,v,849),125,14)
   for z in (460,738):rod(steel,(u,v,z),(u,v,z+48),131,18)
   if k<6:
    for z in [308,673]:line(cream if i==0 else rust,[(u,v-t*247,z-187*sin(pi*t*.1)) for t in range(11)],22,8)
  for x in [-1030,1030]:box(post,x,-8660,-205,243,17300,180,8)
elif i in (5,8):
 for j in range(47):
  x=-15600+661*j
  if i==5:box(timber,x,-7160,-36,243,2614,163,7)
  else:box(wood,0,-331*j,-97,2870,175,141,7)
  for a in (-1,1):
   if i==5:box(iron,x,-7160+a*753,46,357,260,42,5)
 for a in (-1,1):
  for z,w,d in [(66,158,21),(132,51,118),(201,98,44)]:
   if i==5:box(steel,0,-7160+a*753,z,31400,w,d,4)
   else:box(steel,a*1010,-7715,z-89,w,15450,d,4)
 if i==5:
  for j in range(21):
   y=-141-j*276
   box(timber,0,y,-68,3030,265,135,5)
   for a in [-1,1]:
    rod(iron,(a*1300,y,-17),(a*1300,y,3),12,8)
  for j in range(11):box(wood,0,-7810+j*130,53,3160,124,207,5)
elif i in (9,4):
 for j in range(12):
  for k in range(-3 if i==9 else -1,4 if i==9 else 2):
   box(cement,k*1910,-766-j*1510,-125+U(-2,3),1898,1499,231,9)
  if i==9:
   box(ochre,0,-775-j*1510,-6,149,888,5)
   for a in (-1,1):box(bone,a*5190,-775-j*1510,-6,77,1500,5)
else:
 box(mortar,0,-7360,-102,2570,14720,104)
 for j in range(46):
  for k in range(-4,5):
   if abs(k)>=3 and R.random()<.24:continue
   x=k*520+(j%2)*246;y=-153-j*320
   box(choose([mortar,cement,asphalt,rock]) if i!=2 else choose(palette),x,y,-103+U(-29,9),U(482,518),U(284,318),165,15,U(-.019,.019))
 if i in (3,7):
  for k in range(7):box(zinc,2247,-1680-k*74,3,408,41,20,3)
for k in range(1550):
 x=choose([-1,1])*U(1680,7790);y=U(-15500,-235)
 if i in (4,9):x*=1.25
 z=surface(x,y);r=R.lognormvariate(2.7,.81)
 if z< -287 or abs(x)<(6900 if i==9 else 2300):continue
 stone(choose([soil,rock,rock,mortar]) if i!=1 else snow,x,y,z,r,r*.74,r*1.17,5)
one('Approach')
def scatter(role,x,y,scale1,depth=0):
 z=surface(x,y)
 if i in (0,6) and z< -300:return
 placeasset(role,x,y,z-depth,U(0,tau),scale1)
for j in range(val([30,83,19,69,33,37,70,15,24,28])):
 side=choose((-1,1));x=side*U(A+1310,26280);y=U(-6100,26870)
 if abs(y)<5800 and abs(x)<A+4120:continue
 scatter('Tree',x,y,U(.64,1.41),62)
for side in (-1,1):
 if i==0 and side<0 or i==6 and side>0:continue
 scatter('Tree',side*(A+2040),U(-2300,-1360),U(.78,1.08),70)
for role,N in [('Rock',64),('Shrub',83),('Groundcover',605),('Accent',164)]:
 for j in range(N):
  x=choose((-1,1))*U(2080 if i!=9 else 6800,14100);y=U(-14900,0)
  if i in (9,4) and abs(x)<(7050 if i==9 else 3170):continue
  if abs(x)<A+850 and y>-1320 or i==5 and abs(y+7160)<1500:continue
  if role in ['Rock','Shrub'] and abs(x)<4280 and y< -6800:continue
  if role=='Rock' and j<13:
   x=math.copysign(U(A+2570,A+10310),x);y=U(2000,L+2900)
  f=U(.55,1.56)
  if role=='Rock':f*=U(1.94,4.02) if j<13 else U(.19,1.1)
  if i in (1,7,8) and role in ('Groundcover','Accent'):f*=.6
  scatter(role,x,y,f,8)
# Layered distant relief with irregular outcrops.
active=bpy.data.collections.new(tag+' / Horizon');s.collection.children.link(active);group('Landscape','Escarpment')
for band in range(2):
 far=finish(tag+' Distant ridge '+str(band),[(.206,.226,.235),(.408,.465,.50)][band],.9,0,.28)
 V1=[];F1=[]
 for j in range(641):
  a=j*tau/640;h=(11310+3700*sin(6*a+i)+2540*cos(17*a)+1040*sin(a*34+2)+540*cos(a*78+i)+250*sin(132*a)+band*9400)*val([.54,1.37,.8,.69,1.31,.37,.77,.53,1.1,.31])
  for k in range(17):
   r=22200+band*19300+k*1810+1230*cos(22*a+.28*k)+742*sin(88*a+.32*k)+222*sin(308*a)
   h1=h+1380*sin(27*a+k*.36)+506*cos(91*a-k*.22)+245*sin(212*a+k*.51)+147*sin(289*a+1.6*k)
   if i in (4,8):
    t=k/16
    h1=.79*h+1790*sin(11*a+7*t)+1154*cos(23*a-3*t)+726*sin(47*a+11*t)+383*cos(105*a-13*t)+160*sin(173*a+17*t)
    r=26100+band*20400+k*1870+973*cos(13*a+.27*k)+470*sin(38*a+.46*k)
   V1.append(polar(a,r,-1370+(h1+1200)*(k/16)**1.29))
   if j*k:
    q=j*17+k;F1.extend([(q-18,q-1,q),(q-18,q,q-17)])
 mesh(far,V1,F1)
flush()
for o in active.objects:
 for f in o.data.polygons:f.use_smooth=True
