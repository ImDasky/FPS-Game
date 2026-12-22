asset('Landmark',sign+' • '+place+' • '+themes[idx][6])
def mast(u,v,h,w,m):
 box(steel,u,v,61,w+220,w+220,122,6)
 box(m,u,v,h/2,w,w,h,6)
 for k in range(394,h,1150):box(iron,u,v,k,w+36,w+36,65,4)
def tower(u,v,h,r,m):
 rod(steel,(u,v,0),(u,v,189),r+107,48)
 rod(m,(u,v,180),(u,v,h),r,64)
 for z in range(386,h,813):ring(zinc,(u,v,z),(u,v,z+1),r+24,31,47,56)
 ring(iron,(u,v,h-74),(u,v,h),r+59,88,134,64)
 rod(tin,(u,v,h),(u,v,h+70),r+18,48)
if idx==0:
 for x in [-3250,3250]:
  for y in [-810,810]:
   mast(x,y,6570,338,accent)
   beam((x,y,3990),(x*.62,y,6310),182,176,accent)
  box(iron,x,0,440,623,2576,494,15)
  for y in (-818,818):rod(steel,(x-367,y,276),(x+367,y,276),276,32)
 for y in (-810,810):
  for z in (6160,7240):box(accent,0,y,z,7790,327,344,9)
  for j in range(9):beam((-3690+j*820,y,6160+1080*(j%2)),(-2870+j*820,y,7240-1080*(j%2)),142,137,accent)
 box(steel,-1388,0,5960,1500,2202,436,18)
 for x in (-1800,-980):rod(iron,(x,0,5800),(-1390,0,3640),39)
 ring(steel,(-1390,-99,3480),(-1390,1,3480),236,81,198)
elif idx==1:
 for x in (-946,946):
  turn(paint,(x,0,0),(x,0,1),[(0,944),(291,941),(1073,778),(2010,652),(2482,603),(3310,664),(3920,785),(3950,732),(3300,590),(2200,530),(0,829)],64)
  for j in range(24):
   a=tau*j/24
   line(tin,[(x+r*cos(a),r*sin(a),z) for z,r in [(0,948),(1090,780),(2120,656),(2670,627),(3330,666),(3900,785)]],16)
  ring(bone,(x,0,3880),(x,0,3900),835,108,126,60)
  ring(iron,(x,0,425),(x,0,445),954,113,210,60)
elif idx in (2,7):
 for j in range(3):
  x=-1270+1270*j;h=[5190,7000,5790][j] if idx==2 else 4990+j*410
  tower(x,0,h,461 if idx==2 else 328,skin)
  if idx==2:
   for z in (2140,h-1159):
    ring(steel,(x,0,z),(x,0,z+1),707,270,104)
    ring(ochre,(x,0,z+710),(x,0,z+720),714,35,34)
    for k in range(12):rod(ochre,(x+697*cos(k*tau/12),697*sin(k*tau/12),z),(x+697*cos(k*tau/12),697*sin(k*tau/12),z+733),16)
   line(rust,[(x,0,h),(x,0,h+346),(x+476,0,h+346),(x+633,0,h+189),(x+633,0,0)],80)
  else:
   for j in range(4):rod(accent if j%2 else bone,(x,0,h-j*415-489),(x,0,h-j*415-75),351,36)
elif idx==3:
 for j in (-1,0,1):
  u=j*1290
  for y in [-820,815]:
   mesh(paint,[(u-645,y,0),(u+645,y,0),(u+645,y,1360)],[(0,1,2)])
   beam((u-645,y,0),(u+645,y,1360),116,108,steel)
  for y in range(-810,831,204):beam((u-645,y,32),(u+645,y,1390),35,197,zinc)
  box(azure,u+616,0,633,31,1582,1238,4)
  for v in [-612,-205,205,612]:box(light,u+641,v,604,30,357,1074)
  for z in (278,748,1194):box(steel,u+654,0,z,51,1630,51,3)
elif idx==4:
 for x in [-830,830]:
  for y in [-580,580]:beam((x,y,0),(x*.21,y*.24,5880),108,116,paint)
 for j in range(6):
  r=830-j*105
  for a in [-1,1]:
   beam((a*r,-580+j*74,976*j),(-a*(r-105),-506+j*74,976*(j+1)),58,69,accent)
   box(paint,0,a*(580-j*74),j*976,2*r,88,84,4)
 rod(steel,(0,0,5100),(0,0,7710),73)
 rod(amber,(0,0,7670),(0,0,7810),116)
 for a,z in [(1,3130),(-1,4840)]:
  rod(steel,(0,0,z),(797*a,-110,z),120)
  turn(bone,(a*828,0,z),(a*1180,-990,z+218),[(0,61),(61,348),(267,786),(351,773),(128,321),(33,66)],52)
  rod(steel,(a*828,0,z),(a*1060,-691,z+150),51)
elif idx==5:
 for x in [-1710,1710]:
  mast(x,0,2970,202,paint)
  for y in [-1600,1600]:
   beam((x,0,1910),(x,y,3320),106,97,paint)
   beam((x,0,2890),(x,y,3320),154,199,paint)
 for a in [-1,1]:
  for j in range(13):beam((-1870+311*j,0,2970),(-1870+311*j,1510*a,3376),315,99,skin)
  box(accent,0,a*1490,3380,4040,161,195,5)
 box(iron,0,-873,2320,2332,137,534,6)
 title(bone,0,-947,2320,'NORTH   /   8',301)
 for a in [-1,1]:rod(steel,(a*897,-873,2490),(a*897,-873,3260),26)
elif idx==6:
 for a in [-1,1]:
  for b in [-1,1]:mast(a*915,b*915,3761,181,steel)
  for b in [-1,1]:beam((a*915,b*915,361),(-a*915,b*915,3550),86,94,tin)
 turn(paint,(0,0,0),(0,0,1),[(3060,214),(3850,1610),(6200,1610),(6690,22),(6600,19),(6050,1520),(3900,1520),(3070,165)],80)
 for z in range(3890,6200,501):ring(zinc,(0,0,z),(0,0,z+30),1640,52,74,72)
 rod(steel,(0,0,0),(0,0,3240),183)
 for j in range(15):box(tin,1134,-968,197+j*242,377,47,35,2)
 for u in (961,1304):rod(tin,(u,-968,0),(u,-968,3650),24)
elif idx==8:
 for x in [-1286,1286]:
  for y in [-755,755]:mast(x,y,4030,185,accent)
 for j in range(4):
  def corner(k,t):
   return ((-1 if k%4 in (0,3) else 1)*(300+t*1470),(-1 if k%4<2 else 1)*(260+t*857),1760+2340*t)
  mesh(paint,[corner(j,0),corner(j+1,0),corner(j+1,1),corner(j,1)],[(0,1,2,3)])
  beam(corner(j,0),corner(j,1),81,93,steel)
  for h in [.3,.65,1]:beam(corner(j,h),corner(j+1,h),57,75,steel)
 box(iron,0,0,1510,687,640,604,16)
 rail(0,-1070,4070,3320)
else:
 box(steel,0,0,220,3810,3160,441,6)
 box(paint,0,0,811,3550,2644,835,6)
 for y in (-1300,1300):
  box(navy,0,y,1940,3460,57,1500)
  for k in range(7):box(steel,-1710+570*k,y*1.05,1970,67,152,1601)
 for a in (-1,1):box(navy,a*1708,0,1940,57,2660,1510)
 box(iron,0,0,2790,4270,3780,258,7)
 box(accent,0,0,2930,4250,3730,72,3)
 rail(0,-1550,402,3676)
 for x in [-1200,-410,750]:
  rod(zinc,(x,0,2900),(x,0,4080+x*.3),32)
  rod(amber,(x,0,4080+x*.3),(x,0,4190+x*.3),66)
end()
asset('Equipment','Freestanding serviced prop. Ground pivot and negative Y working face.')
if idx in (0,5,8):
 box(paint,0,0,1000,3150,1830,2000,9)
 for y in [-918,918]:
  for k in range(17):box(paint,-1410+k*176,y,1000,71,106,1856,8)
  for z in [52,1948]:box(steel,0,y,z,3200,114,104,4)
  for x in [-1540,1540]:box(steel,x,y,1000,110,137,2000,5)
 box(bone,-605,-990,1410,1008,55,305,3)
 title(ink,-605,-1021,1410,'FR  /  '+str(677+idx),191)
 for k in range(4):rod(zinc,(1610,-661+k*429,76),(1610,-661+k*429,1920),34)
elif idx in (1,2,6):
 for x in [-470,470]:
  tower(x,0,1770+idx*33,394,paint)
  dial(x,-416,1214,140,bone)
  for z in [550,1470]:ring(accent,(x,0,z),(x,0,z+54),406,17,74)
 line(zinc,[(-470,0,1770),(-470,0,2190),(470,0,2190),(470,0,1770)],46)
 box(steel,0,0,61,2123,1160,122,9)
else:
 box(tin,0,0,723,1970,1076,1440,8)
 for a in (-1,1):
  box(paint,496*a,-557,731,965,48,1390,7)
  fin(a*491,-589,525,750,542,steel,10)
  dial(a*512,-592,1090,154,bone)
 for z in [68,1420]:box(iron,0,0,z,2102,1252,108,6)
 box(accent,0,-626,1410,2040,36,86,2)
end()
