# Landmark-specific ground and secondary silhouettes.
if idx==0:
 instance('Equipment',-7090,-2250,0,0,'08')
 for y in (-6800,-7200):
  box(steel,0,y,11,23520,76,20,4)
  for j in range(-17,18):box(iron,j*603,y,13,206,187,25,3)
elif idx==1:
 for a in [-1,1]:
  for h in range(3):
   x=a*(6220+452*h)
   line(tin,[(x,-449,0),(x,-449,2860),(x,-449,3551),(x+a*186,-449,3721),(x+a*455,-449,3721)],146,24)
   for z in (511,2607,3096):rod(steel,(x,-449,z),(x,-449,z+85),175,24)
elif idx==2:
 for y in (-4140,-2080):
  for a in [-1,1]:mast(a*5630,y,4690,191,steel)
  box(steel,0,y,4490,11730,220,244,8)
 for x in (-9290,-5630,-2330,2330,5630,10110):
  box(iron,x,-3110,4578,193,2274,130,4)
  if abs(x)>8000:mast(x,-3110,4578,215,steel)
  for k in range(3):
   y=-2640-k*470
   ring(steel,(x-66,y,4830),(x+66,y,4830),235,38,132,24)
 for j in range(3):
  rod([rust,ochre,tin][j],(-9800,-2640-j*470,4830),(10660,-2640-j*470,4830),204,24)
  for x in range(-8600,10000,2190):rod(steel,(x,-2640-j*470,4830),(x+89,-2640-j*470,4830),244,24)
elif idx==3:
 box(steel,-6720,5500,3250,5500,3110,6500,23)
 box(tin,-6720,5500,6534,5950,3250,68,7)
 instance('Landmark',-6720,5500,6568,0,'03')
elif idx==4:
 for a in [-1,1]:
  for j in range(3):
   u=6250*a+j*991;v=-5250+a*1050
   box(navy,u,v,1290,942,211,1801,5)
   for k in range(6):box(tin,u,v-115,483+k*322,962,33,14,2)
   rod(zinc,(u,v,0),(u,v,477),46)
elif idx==5:
 for y in (-6850,-8290):
  box(steel,0,y,111,25000,83,146,4)
  box(zinc,0,y,197,25000,137,29,4)
 for j in range(-20,21):box(rust,j*616,-7570,30,233,2420,65,4)
elif idx==6:
 for k in range(3):
  y=-6520-k*663
  rod(azure,(-9500,y,622),(-2840,y,622),246,36)
  rod(steel,(-3020,y,622),(-2910,y,622),315,32)
  box(cement,-3810,y,187,536,649,390,5)
  rod(steel,(-2875,y,622),(-2820,y,622),254,36)
  for a in range(8):
   rod(nickel,(-2824,y+214*cos(tau*a/8),622+214*sin(tau*a/8)),(-2790,y+214*cos(tau*a/8),622+214*sin(tau*a/8)),17,6)
  box(cement,-8230,y,187,536,649,390,5)
  for x in (-4490,-6755):rod(zinc,(x,y,622),(x+66,y,622),289,32)
elif idx==7:
 for j in [-1,1]:
  instance('Landmark',j*7970,1666,4150,0,'08')
  mast(j*6720,-3310,5180,191,steel)
  box(iron,j*6720,-3310,5350,1200,213,449,12)
  for a in (-1,1):box(amber,j*6720+a*267,-3422,5350,471,28,344,5)
elif idx==8:
 for y in (-927,-1554):
  beam((-8720,y,550),(0,y,5180),214,127,steel)
  beam((-8720,y,1130),(0,y,5760),193,111,ochre)
  for j in range(15):
   x=-8720+580*j
   beam((x,y,550+j*308),(x+580,y,1438+j*308),96,84,steel)
 for x in (-5330,-2710):mast(x,-1250,int(550+(8720+x)*.531),218,steel)
else:
 for j in range(12):
  for a in [-1,1]:
   box(bone,a*(2756+j*406),-8010,2,266,2034,3,0,a*.4)
 for x in (-8000,8000):
  mast(x,-3210,5100,163,steel)
  box(iron,x,-3210,5290,1560,161,346,6)
  for j in range(4):box(sky,x-570+j*380,-3310,5280,319,40,263,6)
