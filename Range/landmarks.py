# Site-specific attached structure, anchored to a skirt or its own foundation.
asset('Annex',val(['Harbor beacon','Chimney and stack','Windcatcher','Steam main','Armored wing','Platform extension','Pump tower footing','Flue base','Conveyor','Observation post']))
side=val([-1,1,-1,-1,1,-1,1,-1,1,-1])
X=side*(A+1750);Y=2210
def plinth(x,y,z,w,d,m):
 box(m,x,y,z/2-610,w,d,z+1220,8)
 box(steel,x,y,z-62,w+178,d+221,168,4)
def stack(x,y,z,h,r,m):
 rod(m,(x,y,z),(x,y,z+h),r,44)
 for k in range(5):
  rod(zinc,(x,y,z+k*h/5),(x,y,z+k*h/5+87),r+47,44)
 rod(iron,(x,y,z+h-61),(x,y,z+h+80),r+76,48)
if i==0:
 X=-A-1750;Y=1280
 plinth(X,Y,907,3740,3410,rock)
 strip(cream,(X,Y,857),(X,Y,7800),1655,1181,36)
 for j in range(3):strip(red,(X,Y,1610+2040*j),(X,Y,2630+2040*j),1624-j*138,1554-j*138,36)
 rod(iron,(X,Y,7760),(X,Y,7940),1751,48)
 for j in range(20):
  a=j*tau/20
  rod(iron,(X+1640*cos(a),Y+1640*sin(a),7920),(X+1640*cos(a),Y+1640*sin(a),8790),31)
 for z in (8320,8790):ring(steel,(X,Y,z),(X,Y,z+10),1659,51,54,48)
 rod(amber,(X,Y,7910),(X,Y,9360),739,24)
 for j in range(10):
  a=j*tau/10
  rod(steel,(X+818*cos(a),Y+818*sin(a),7900),(X+818*cos(a),Y+818*sin(a),9450),73)
 strip(teal,(X,Y,9420),(X,Y,10100),1255,74,36)
 rod(iron,(X,Y,10080),(X,Y,11220),48)
 for x in (A+1381,A+3320):
  rod(post,(x,0,-210),(x,0,6840),83)
  rod(wood,(x-1030,0,4980),(x+1030,0,4980),62)
  for a in (-1,1):rod(iron,(x+a*1407,0,0),(x,0,6410),14)
elif i==1:
 x=A-917
 box(mortar,x,1007,3940,894,1100,8060,12)
 for j in range(26):
  for k in (-1,1):block(x+k*219,407,180+j*303,430,127,288,choose(palette))
 box(snow,x,1007,7960,1067,1232,167,16)
 stack(x,1007,7950,696,219,steel)
 for j in range(3):
  box(post,(-1+j)*3510,-137,H+718,170,189,1570,4)
 for j in range(4):
  box(wood,0,-167,H+j*509,7510-j*783,97,115,2)
 for a in [-1,1]:beam((a*3410,-227,H),(0,-227,H+2160),128,208,post)
 box(post,-3450,-1240,-78,2240,1670,172,7)
 for j in range(9):
  for k in range(8-j//2):
   x=-4361+248*k+j*74;z=U(102,135)+209*j
   rod(bark,(x,-1983,z),(x,-480,z),124,11)
   rod(wood,(x,-1994,z),(x,-1974,z),108,11)
elif i==2:
 X=-A-1190;Y=1043
 plinth(X,Y,7980,3270,2890,palette[3])
 for z in [264,3100,5361,5670,7660,8030]:box(cream,X,Y,z,3520,3130,122,4)
 for j in range(4):
  u=X-1128+753*j
  box(iron,u,Y-1450,6657,512,158,1583)
  for k in range(7):box(post,u,Y-1544,6030+k*209,535,149,53)
  box(palette[0],u,Y,8300,391,2524,611)
 for x in (-4380,4220):
  for a in [-1,1]:rod(post,(x+a*1870,-2680,0),(x+a*1870,-2680,3310),62)
  for k in range(13):
   u=x-1980+297*k
   for j in range(10):
    y=-278*j;z=3520-61*j
    mesh(red if k%3 else cream,[(u+du,y-278*t,z-61*t-60*sin(pi*j/9)) for du,t in [(0,0),(298,0),(298,1),(0,1)]],[(0,3,2,1)])
 for j in range(24):
  x=-7000+600*j;z=5910-1197*sin(j*pi/23)
  rod(ink,(x,-1960,z),(x+600,-1960,5910-1197*sin((j+1)*pi/23)),11)
  mesh(choose([red,teal,ochre,bone]),[(x,-1957,z),(x+415,-1957,z-69),(x+310,-2028,z-532)],[(0,2,1)])
elif i==3:
 for y in (1571,5320):stack(-A-1190,y,0,10970,921,palette[1])
 for x in [-A+660,A-690]:
  for j in range(2):
   u=x+j*373
   line(rust if j else teal,[(u,-646,0),(u,-646,H-2230),(u,-646,H-908),(u+182,-646,H-670),(u+615,-646,H-670)],159,24)
   for z in range(326,H-916,941):rod(zinc,(u,-646,z),(u,-646,z+111),184,24)
 for x in (-4900,3860):
  for j in range(41):
   u=x+U(-821,654);v=-389;z=H+59
   for k in range(R.randint(9,47)):
    t=u+U(-36,36);rod(greenleaf[0],(u,v,z),(t,v,z-74),5,5)
    blade(V((u,v,z)),U(-2.9,-.21),113,57,-83,12,choose(greenleaf));u=t;z-=74
elif i==4:
 for a in (-1,1):
  plinth(a*(A+2363),1683,2870,4890,6600,cement)
  for j in range(4):fin(a*(A+775+j*1100),-1676,1672,901,1162,steel,16)
  for j in range(7):
   x=a*(A-618+j*885)
   beam((x,-1922,2910),(x,-2170,4010),72,67,steel)
   for z in [3150,3420,3700]:rod(iron,(x,-1990,z),(x+a*891,-1990,z),12)
 for x in (-A+975,A-918):
  box(ochre,x,-555,466,419,901,952,4)
  for z in (156,518,876):box(iron,x,-556,z,436,923,114)
elif i==5:
 for a in (-1,1):
  plinth(a*(A+2807),2360,3910,5714,5500,palette[2])
  for x in range(4):
   u=a*(A+675+x*1410)
   box(green,u,-476,1930,1206,208,2409,9)
   for z in range(5):box(iron,u,-599,970+z*457,1210,54,31)
   box(post,u,-3080,1530,147,233,3150)
  box(green,a*(A+2807),-1640,3190,5660,3128,164,7)
 for j in range(17):
  box(iron,(j-8)*897,-3136,3134,195,230,222,7)
  box(cream,(j-8)*897,-3270,3134,85,40,114,3)
 for x in (-5100,5140):
  for y in [-4310,-3670]:box(steel,x,y,204,2470,117,411,8)
  for t in range(5):box(wood,x,-4320+t*144,433,2700,131,67,7)
elif i==6:
 X=A+1680
 plinth(X,2210,1860,3922,4120,rock)
 for a in [-1,1]:
  for j in range(3):
   x=a*(A-1469+j*672)
   line(teal,[(x,-3061,-730),(x,-3252,680),(x,-2958,1011),(x,-153,1011)],206,28)
   for y in (-2531,-1169):rod(rust,(x,y,1011),(x,y+132,1011),266,24)
  for j in range(10):
   x=a*(2310+j*279);y=-3398
   line(greenleaf[0],[(x,y,3264),(x+51,y,3102),(x-46,y,2820)],12)
   for k in range(R.randint(5,19)):blade(V((x,y,3240-k*72)),U(-3,-.2),127,48,-99,13,choose(greenleaf))
elif i==7:
 for a in (-1,1):
  x=a*(A+1710)
  plinth(x,622,3520,3450,4870,palette[1])
  archway(x,-1930,1740,1140,281,palette[3])
  box(ink,x,-1854,1170,2230,53,2280)
  for k in range(9):box(amber,x,-1902,276+k*143,2040,66,74,3)
  for k in range(9):box(iron,x-1000+k*250,-1939,1030,50,43,1950,4)
  lighting('Smelt',(x,-2321,1280),(x,-3540,120),326,(1,.17,.023),2.1)
 for j in range(4):stack(-A+1710+j*2610,3380,4710,5880+882*(j%2),624,palette[1])
elif i==8:
 X=A+2190;Y=1660
 plinth(X,Y,4380,4760,4800,palette[2])
 for y in (-3110,-1660):
  for z in [1760,2700]:beam((X-700,y,z+3430),(X+8220,y,z-910),215,187,ochre)
  for j in range(12):beam((X-700+j*731,y,5190-j*355),(X+31+j*731,y,5775-j*355),118,134,steel)
  for j in [0,5,10]:box(iron,X-700+j*731,y,(5190-j*355)/2-1360,268,270,5190-j*355+2720)
else:
 X=-A-2250;Y=960
 plinth(X,Y,8240,4310,4060,palette[3])
 fin(X,Y-2085,3310,3420,1475,tin,20)
 for a in (-1,1):
  for j in range(8):
   t=a*(B+117+j*314)
   box(navy,t,-337,1555,288,282,3073,4)
   box(ochre,t,-487,1240,291,43,340,2)
 x=A+1300;rod(steel,(x,-3050,0),(x,-3050,6050),56,20)
 for j in range(7):strip(red if j%2==0 else bone,(x+j*377,-3050,5760-j*67),(x+j*377+377,-3050,5693-j*67),353-j*39,314-j*39,28)
one('Annex')
if i in (4,6,8,9):
 placeasset(forge[tag+' Landmark'],X,Y,{4:3790,6:1860,8:4380,9:8240}[i],0,.88 if i==4 else 1)
if i in (3,4,5,7,8,9):
 placeasset(forge[tag+' Equipment'],A-1894,-1640,0,-.09,.75)
