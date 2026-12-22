def plate(x,y,z,w,h,m,text,sz):
 box(steel,x,y,z,w,54,h,5)
 box(m,x,y-36,z,w-23,19,h-20,3)
 title(bone,x,y-50,z,text,sz,0,.9)
 for u in (-1,1):
  for v in (-1,1):fasten(x+u*(w/2-44),y-47,z+v*(h/2-36),7)
def archway(x,y,z,r,sz,m):
 for j in range(19):
  a=j*pi/19+.003;t=(j+1)*pi/19-.003
  mesh(m,[(x+d*cos(b0),v,z+d*sin(b0)) for v in [y-160,y+139] for d,b0 in [(r,a),(r+sz,a),(r+sz,t),(r,t)]],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],6)
 if i!=2:
  for a in [-1,1]:box(m,x+a*(r+sz/2),y,z/2,sz,299,z,5)
def pipe(x,y,z,r,m,axis='Y'):
 def ptr(d):return (x,y+d,z) if axis=='Y' else (x+d,y,z)
 rod(m,ptr(-900),ptr(900),r,36)
 for t in (-850,-380,347,826):
  rod(steel,ptr(t),ptr(t+37),r+19,36)
  rod(nickel,ptr(t+36),ptr(t+48),r+13,36)
def valve(x,y,z,r,m):
 ring(m,(x,y,z),(x,y+1,z),r,21,30,36)
 for j in range(6):rod(m,(x,y+15,z),(x+r*cos(j*pi/3),y+15,z+r*sin(j*pi/3)),9)
 rod(steel,(x,y-24,z),(x,y+295,z),30,8)
def desk(x,y,w,m):
 box(m,x,y,568,w,905,1136,9)
 box(wood,x,y,1178,w+120,1051,95,8)
 for x1 in range(-int(w/2)+80,int(w/2),140):box(post,x+x1,y-469,521,109,42,924,4)
 for z in (93,950):box(steel,x,y-493,z,w+54,37,84,3)
 for k in range(9):
  box(cream if k%2 else bone,x-410+k*19,y,1230+7*k,399,306,7,1,U(-.28,.22))
 for j in range(6):
  box(choose([teal,iron,red,navy]),x+219+69*j,y,1430,65,305,410,4)
  box(cream,x+219+69*j,y-156,1521,42,11,103,1)
def rack(x,y,w,supplies):
 for a in (-1,1):
  for v in [-235,235]:box(steel,x+a*(w/2-32),y+v,1220,61,69,2439,4)
 for z in [168,731,1294,1857,2420]:
  box(wood,x,y,z,w,543,61,5)
  box(iron,x,y-282,z,w,31,63,3)
  if z>2000:continue
  for t in range(4):
   if R.random()<.15:continue
   u=x+(t-1.5)*w/4
   if supplies:
    box(choose([tin,steel,paint,teal]),u,y,z+201,w/4-46,419,333,8)
    box(iron,u,y-201,z+338,w/4-42,48,50,3)
    box(bone,u,y-215,z+205,171,18,63,2)
    title(ink,u,y-226,z+205,tag+' / '+str(10+t),42)
   else:
    rod(choose([tin,cream,red]),(u,y,z+29),(u,y,z+309),131,22)
    for z1 in [45,269]:rod(iron,(u,y,z+z1),(u,y,z+z1+19),139,22)
def instrument(x,y):
 box(steel,x,y,1130,1130,818,2260,16)
 box(paint,x,y-417,1130,1043,41,2170,7)
 for a in [-1,1]:
  dial(x+a*234,y-445,1811,148,cream)
  for j in range(4):
   for k in range(2):
    u=x+a*147+a*k*192;v=1333-j*139
    rod(iron,(u,y-434,v),(u,y-493,v),41)
    rod(choose([amber,red,teal,ink]),(u,y-493,v),(u,y-500,v),28)
  rod(zinc,(x+408*a,y,2240),(x+408*a,y,2740),51)
 fin(x,y-470,493,749,446,tin,8)
 plate(x,y-460,2110,522,125,iron,'CTRL   '+tag,76)
asset('Interior',val(['Customs office','Mountain store','Waterworks','Alternator hall','Signal room','Ticket hall','Pump room','Firing room','Grading house','Service hangar']))
# Deck has flush joints, raised wall guards and a 2 m central aisle to mid-depth.
if i in (0,1,5,6):
 for j in range(round(Wd/238)):
  step=Wd/round(Wd/238)
  box(timber,-A+step*(.5+j),L/2,-31,step-4,L,62,3)
else:
 for j in range(8):
  for k in range(7):
   box(choose([asphalt,rock,cement]) if i in (3,7) else cement,-A+Wd/8*(j+.5),L/7*(k+.5),-47,Wd/8-6,L/7-6,94,4)
 if i not in (2,):
  for a in [-1,1]:
   for t in range(8):box(accent,1550*a,L*(t+.5)/8,1,61,L/8-72,2)
for a in (-1,1):
 x=a*(A-182)
 box(iron,x,L/2,211,81,L,419,6)
 box(paint,x,L/2,1220,103,L,94,3)
 for u in [1120,1300]:
  rod(rust if u==1120 else zinc,(a*(A-u),124,H-804),(a*(A-u),L-160,H-804),56,18)
  for j in range(5):
   y=394+j*(L-881)/4
   rod(steel,(a*(A-u),y,H-849),(a*(A-u),y,H),23)
   rod(tin,(a*(A-u),y-45,H-804),(a*(A-u),y+45,H-804),74,24)
for j in range(3):
 y=1320+j*L*.313
 for a in [-1,1]:
  x=a*A*.425;h=H-703
  for t in [-657,657]:rod(iron,(x+t,y,h),(x+t,y,H+117),11)
  box(steel,x,y,h,1530,336,150,13);box(amber if i not in (3,4,9) else sky,x,y,h-85,1397,239,68,7)
  for v in range(-629,635,169):box(iron,x+v,y,h-127,9,261,12)
for j in range(10):
 x=(j-4.5)*Wd/10
 box(palette[1] if not i in (1,6) else post,x,L-188,H*.48,Wd/10-11,101,H*.947,3)
 box(iron,x-Wd/20,L-250,H/2,41,53,H)
for z in [260,1380,H-330]:box(steel,0,L-291,z,Wd,126,109,5)
for a in (-1,1):
 x=a*(A-920)
 if i in (3,4,6,7,9):
  for j in range(3):
   y=L*(.27+.217*j)
   rod(paint,(x,y,0),(x,y,H-291),154,24)
   for z in [116,1180,H-1011]:
    rod(steel,(x,y,z),(x,y,z+85),184,28)
   valve(x,y-376,1120,212,red)
if i in (3,4,6,8,9):
 # Return pipes, supports and feeds down to the instruments.
 for j in range(3):
  z=H-557-j*166
  rod([rust,zinc,paint][j],(-A+80,L-430,z),(A-80,L-430,z),53,24)
  for u in range(-int(A)+590,int(A),1290):
   rod(steel,(u-28,L-430,z),(u+28,L-430,z),69,20)
   box(steel,u,L-327,z,49,216,84,3)
 for a in [-1,1]:
  x=a*(A-1042)
  line(zinc,[(x,L-490,133),(x,L-490,H-1030),(x-a*129,L-468,H-890)],82,24)
  for z in range(312,H-1100,576):rod(iron,(x,L-490,z),(x,L-490,z+73),110,24)
if i==2:
 for t in [L*.38,L*.71]:
  for u in (-3350,0,3350):
   archway(u,t,2230,1396,279,choose(palette[2:]))
   box(cream,u,t,3980,3330,279,280)
   for a in ([-1,1] if u<0 else [1]):
    x=u+a*1675
    box(palette[3],x,t,1115,547,373,2230,9)
    for z,w,h,m in [(121,691,242,palette[1]),(272,632,64,cream),(2121,625,91,paint),(2220,700,105,cream)]:
     box(m,x,t,z,w,w*.72,h,6)
   box(cream,u,t,3840,247,364,391,8)
   box(azure,u,t-199,3840,167,48,243,5)
   for j in range(12):box(paint,u+(j-5.5)*275,t-156,4041,269,45,90,4)
if i in [0,5]:
 for a in (-1,1):
  x=a*(A-1930)
  if i==5:
   for t in range(3):
    y=1860+1320*t
    for u in [-1030,1030]:
     box(iron,x+u,y,225,103,630,450,11)
     box(paint,x+u,y+290,755,64,64,711,4)
    for k in range(5):
     box(wood,x,y-251+124*k,473,2500,109,47,7)
     box(wood,x,y+284,605+106*k,2500,67,89,4)
  else:rack(x,L*.54,2150,a<0)
 x=0 if i==0 else 2380
 y=L*.72
 desk(x,y,4240,paint)
 for u in [-1890,-625,625,1890]:box(paint,x+u,y,1799,93,211,1347,7)
 box(steel,x,y,2420,4140,277,137)
 for k in range(-14,15):rod(nickel,(x+k*131,y,1613),(x+k*131,y,2430),12)
 plate(x,y-147,2230,3020,378,paint,'TICKETS' if i==5 else 'DECLARATIONS',231)
 dial(x,L-322,3180,423,bone)
 for j in range(12):
  a=j*pi/6
  rod(iron,(x+313*cos(a),L-409,3180+313*sin(a)),(x+394*cos(a),L-409,3180+394*sin(a)),11)
 for u,z in [(287,171),(-128,226)]:rod(ink,(x,L-415,3180),(x+u,L-415,3180+z),16)
 rod(zinc,(x,L-404,3180),(x,L-430,3180),35)
 if i==5:
  x=-2110
  box(post,x,L-515,2130,4390,389,2670,11)
  plate(x,L-718,3140,4320,512,paint,'D E P A R T U R E S',269)
  for j,(time,dest) in enumerate([('07  48','SALT QUAY'),('08  07','NORTH PASS'),('08  35','MILL YARD'),('09  12','AIRFIELD'),('10  05','RELAY')]):
   z=2640-386*j
   box(ink,x,L-730,z,4240,106,350,8)
   for k,txt in enumerate([time,dest,'0'+str(j%3+1)]):
    title(cream if k==1 else ochre,x+[-1510,90,1670][k],L-786,z,txt,265)
   for u in [-945,1310]:box(zinc,x+u,L-790,z,19,20,306)
  for j in range(5):
   u=x-1360+715*j
   box(choose([post,red,iron]),u,L-1350,248,674,429,493,29)
   for a in [-1,1]:box(wood,u+a*225,L-1350,248,51,447,511,3)
   box(steel,u,L-1350,544,200,50,95,6)
  for u in (-1930,1150):rack(u+4230,L-862,2140,True)
 else:
  for u in (-2690,2690):rack(u,L-862,2260,True)
  for a in [-1,1]:
   u=a*1640
   plate(u,L-416,3010,1800,810,post,'',131)
   for j in range(7):
    v=u+(j-3)*212
    rod(steel,(v,L-450,3260),(v,L-535,3260),16)
    box(cream,v,L-547,3070,106,18,206,4)
    title(iron,v,L-560,3070,str(11+j),63)
    ring(zinc,(v,L-554,3190),(v,L-540,3190),81,9,12,22)
elif i==1:
 for k in range(3):
  for u in [-2780,2780]:rack(u,L*(.33+.257*k),2022,True)
 for j in range(10):
  x=-991+j*207
  box(choose([bone,red,ochre,navy]),x,L-1010,1131,137,114,2261,14)
  for z in [683,907,1151]:box(ink,x,L-1089,z,183,101,155,8)
 plate(0,L-481,2760,2940,487,red,'RESCUE    02',281)
elif i in (2,6):
 if i==6:
  for a in (-1,1):
   x=a*1732
   box(steel,x,L-518,1770,782,326,2970,14)
   for j in range(17):
    z=531+j*146
    box(bone,x-196*a,L-691,z,192 if j%2 else 329,34,24,1)
    if j%4==0:title(bone,x+139*a,L-699,z,str(10+j*5),145)
   rod(teal,(x,L-749,410),(x,L-749,3090),101,24)
   rod(amber,(x,L-749,410),(x,L-749,2170 if a>0 else 1670),111,24)
   for v in (493,2967):rod(nickel,(x,L-749,v),(x,L-749,v+91),147,24)
  plate(0,L-423,3470,4360,417,paint,'RESERVOIR   LEVEL',266)
 for u in [-3110,3110]:
  for y in [L*.33,L*.64]:
   rod(steel,(u,y,0),(u,y,351),897,32)
   rod(paint,(u,y,351),(u,y,1861),789,48)
   for z in (441,901,1628,1810):rod(tin,(u,y,z),(u,y,z+76),833,48)
   dial(u,y-787,1380,218,bone);valve(u,y-909,830,247,red)
   line(zinc,[(u,y,1860),(u,y,2570),(u+136,y,2770),(u+(1551 if u>0 else -1551),y,2770)],166,24)
 instrument(0,L-891);plate(0,L-343,2930,2640,400,paint,'PRESSURE',222)
elif i==3:
 plate(0,L-504,3470,3740,530,paint,'BUS   /   04',338)
 for j in range(6):
  x=(j-2.5)*582
  box(iron,x,L-548,1410,485,461,2730,12)
  for k in range(9):
   z=476+k*221
   rod(cream,(x,L-873,z),(x,L-873,z+92),175,24)
   rod(rust,(x,L-873,z+90),(x,L-873,z+221),78,24)
  line(zinc,[(x,L-873,2461),(x,L-873,2870),(x,L-605,3010),(x,L-605,H-908)],64,18)
 rail(0,L-1710,0,4040)
 for j in range(3):
  x=3281;y=2680+4107*j
  box(cement,x,y,217,3361,2728,433,12)
  rod(teal,(x,y-937,1920),(x,y+937,1920),1473,48)
  for t in range(12):rod(steel,(x,y-892+157*t,1920),(x,y-851+157*t,1920),1514,48)
  for r,m in [(1450,teal),(1200,iron),(530,teal),(255,zinc)]:
   rod(m,(x,y-930,1920),(x,y-1220+r*.15,1920),r,48)
  for k in range(20):
   a=k*pi/10
   rod(zinc,(x+536*cos(a),y-1151,1920+536*sin(a)),(x+1147*cos(a+.16),y-1101,1920+1147*sin(a+.16)),58)
  rail(x,y-1421,122,3040)
  instrument(-3120,y)
elif i==4:
 for j in range(5):instrument((j-2)*1231,L-1220)
 for a in (-1,1):
  desk(a*2690,L*.43,2470,iron)
  for j in (-1,1):
   x=a*2690+j*539
   box(steel,x,L*.43,1620,878,618,768,23)
   box(ink,x,L*.43-315,1620,741,51,557,14)
   line(sky,[(x-317+k*21,L*.43-350,1610+106*sin(k*.61+j)) for k in range(31)],5)
 plate(0,L-443,2974,2700,364,iron,'SIGNAL    05',240)
elif i==7:
 for u in (-3480,0,3480):
  for j in range(88):
   x=u+U(-1260,1260);y=L-2800-U(0,1350);r=U(9,73)
   stone(rock if j%5 else ink,x,y,r*.1,r,r*.83,r*.61,6)
 for u in (-3480,0,3480):
  box(rock,u,L-1500,1676,3220,1711,3350,8)
  archway(u,L-2530,1331,1106,350,rust)
  box(ink,u,L-2374,1260,2176,171,2262)
  for j in range(9):box(amber,u,L-2491,308+j*116,2081,70,43)
  for j in range(11):box(steel,u-955+j*191,L-2540,967,48,54,1741,2)
  lighting('Furnace',(u,L-2860,980),(u,L-5500,835),476,(1,.224,.039),1.88)
  for j in range(4):box(steel,u,L-1512,3510+j*401,1821-j*198,1633-j*161,391,8)
elif i==8:
 for a in [-1,1]:
  x=a*2770
  for j in range(7):
   y=2197+j*1309;z=1056+j*305
   for v in (-561,561):box(ochre,x+v,y,z*.5,133,121,z,3)
   rod(steel,(x-525,y,z),(x+525,y,z),165,24)
   for t in range(7):
    off=U(-251 if not j else -631,610)
    stone(rock,x+U(-327,327),y+off,z+324+.232*off,133,126,223)
   for a0 in [-1,1]:
    u=x+561*a0
    rod(steel,(u-80,y,z),(u+80,y,z),137,24)
    beam((u,y,211),(u,y+1219,z+230),73,72,iron)
  for a0 in [-1,1]:
   u=x+561*a0
   beam((u,1890,1205),(u,10900,3295),104,342,ochre)
   beam((u,1890,1380),(u,10900,3470),113,41,iron)
   for j in range(12):box(cream,u,2240+704*j,1280+163*j,111,129,195,2)
  beam((x,1890,1210),(x,10900,3300),1091,171,ink)
 instrument(0,L-960)
else:
 for a in (-1,1):
  x=a*4230
  for y in (3710,8580):rack(a*6580,y,2240,True)
  rod(steel,(x,4810,1990),(x,7010,1990),1420,48)
  for r,m in [(1382,tin),(1270,iron),(384,zinc)]:
   rod(m,(x,4860,1990),(x,4380+.26*r,1990),r,48)
  for j in range(24):
   a0=j*tau/24
   beam((x+321*cos(a0),4510,1990+321*sin(a0)),(x+1230*cos(a0+.166),4660,1990+1230*sin(a0+.166)),107,96,zinc)
  for u in [-1290,1290]:
   for v in [4950,6770]:
    box(steel,x+u,v,105,391,378,210,9)
    box(iron,x+u,v,44,489,471,87,9)
    beam((x+u,v,536),(x+u*.74,v,1230),202,231,ochre)
  for v in [4900,5260,6430,6880]:
   ring(nickel,(x,v,1990),(x,v+80,1990),1459,60,89,64)
  box(ochre,x,5861,380,3300,2402,376,14)
 for j in range(4):instrument(-2020+j*1333,L-1202)
 plate(0,L-410,2760,5260,483,navy,'ENGINE   TEST',310)
one('Interior')
