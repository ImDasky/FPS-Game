"""Interchangeable, straight, 4 m bays. Origins sit on the finished floor."""
finish_name=val(['Limestone','Alpine pine','Ochre stone','Red brick','Cast concrete','Station brick','Teak','Clinker','Galvanized','Navy sheet'])
def bay(role,label):
 asset(role,finish_name+' '+label)
 active.use_fake_user=True
def trim(x,w,h=4000):
 # Back face, skirting and weather cap. Nothing crosses the 4 m grid.
 box(post if i in (1,6) else palette[1],x,252,h*.5,w-4,42,h-4,3)
 for v in (-1,1):
  u=x+v*(w*.5-56)
  box(steel,u,285,h*.5,78,85,h-12,5)
  for z in range(132,int(h),718):rod(nickel,(u,316,z),(u,345,z),14,8)
 box(iron,x,288,113,w-7,82,217,5)
 box(rock,x,-147,174,w-5,92,348,4)
 box(zinc,x,-192,358,w-6,63,32,2)
 box(paint,x,27,h-45,w-3,559,90,6)
 for v in [-1,1]:
  u=x+v*(w*.5-67)
  box(paint if not arch else palette[2],u,-146,h*.5,128,125,h-19,5)
  for z in range(123,int(h),639):fasten(u,-209,z,10)
bay('Solid','wall')
panel(-2000,2000,0,3960);trim(0,4000)
if i in (3,4,7,8,9):
 for j in range(2):
  u=-1450+258*j
  rod(iron if j else paint,(u,-231,0),(u,-231,4000),87,24)
  for z in range(231,3890,801):
   rod(zinc,(u,-231,z),(u,-231,z+52),109,24)
   box(iron,u,-125,z+27,114,239,47,4)
 fin(868,-198,2900,1255,680,zinc,10)
else:
 for x in [-1440,1440]:
  box(wood,x,-203,2100,123,214,3410,8)
  for z in [548,2056,3510]:fasten(x,-311,z,21)
 box(post,0,-193,3230,3560,156,159,7)
 for t in range(7):
  x=-1011+t*337
  rod(iron,(x,-268,3190),(x,-420,3190),24)
  rod(zinc,(x,-421,3190),(x,-421,3300),26)
end()
bay('Window','window')
w=val([1820,2040,1520,2430,2200,1880,1660,1580,2110,2790])
h=min(2590,wh);l=min(sill,3650-h)
for a in [-1,1]:
 x=a*(1000+w/4);b=2000-w/2
 panel(x-b/2,x+b/2,0,3960)
 box(palette[1],x,251,1980,b-3,38,3958,3)
 panelz=val([paint,post,cream,iron,steel,green,post,rust,ochre,zinc])
 box(panelz,a*1910,-137,2000,156,174,3971,6)
 for z in range(142,4000,609):fasten(a*1910,-225,z,14)
 box(paint,a*w/2,204,l+h/2,106,183,h+188,3)
for z in [l,l+h]:box(paint,0,191,z,w+172,223,108,5)
panel(-w/2,w/2,0,l);panel(-w/2,w/2,l+h,3960)
glazing(0,l+h/2,w,h,max(2,round(h/494)),round(w/512))
box(zinc,0,-157,l-58,w+266,410,55,5)
box(paint,0,27,3955,3997,559,90,6)
box(rock,0,-147,174,3995,92,348,4)
end()
bay('Passage','passage')
for a in [-1,1]:
 x=a*1550;panel(x-450,x+450,0,3960);trim(x,900)
 box(steel if not arch else palette[2],a*1179,0,1470,157,565,2940,6)
 for z in [210,2711]:box(paint,a*1195,0,z,185,616,182,7)
 box(iron,a*1570,-209,2110,189,197,521,6)
 box(amber,a*1570,-316,2110,143,92,402,8)
 for z in (1911,2110,2309):box(iron,a*1570,-355,z,173,52,26)
 for u in [-51,51]:rod(iron,(a*1570+u,-385,1910),(a*1570+u,-385,2310),9)
panel(-1100,1100,2920,3960)
box(paint,0,27,3955,2197,559,90,6)
box(wood if i in (1,6) else steel,0,0,2940,2750,602,217,6)
for a in [-1,1]:
 for x in [1160,1290]:fasten(x*a,-302,2940,21)
plate(0,-186,3450,2170,421,paint,sign,225)
end()
bay('Divider','low wall')
top=val([1130,960,1320,870,1220,920,820,1260,1060,730])
panel(-2000,2000,0,top-55);trim(0,4000,top)
if i in (0,6):
 for x in [-1770,0,1770]:
  rod(post,(x,0,top-12),(x,0,top+451),79,14)
  for z in [60,390]:rod(zinc,(x,0,top+z),(x,0,top+z+44),88,16)
 for x in [-1770,0]:
  line(cream,[(x+177*j,0,top+337-183*sin(j*pi/10)) for j in range(11)],24,9)
elif i in (3,8,9):rail(0,0,top,3700)
elif i in (1,5):
 for x in (-1621,-432,432,1621):box(post,x,-422,210,129,459,420,5)
 for j in range(5):box(wood,0,-258-89*j,445,3710,83,51,6)
 for j in range(3):box(wood,0,-239,555+109*j,3700,115,98,5)
elif i==2:
 for j in range(15):
  x=(j-7)*237
  box(azure,x,-151,986,228,103,224,7)
  mesh(cream,[(x+u,-206,986+z) for u,z in [(0,-95),(93,0),(0,95),(-93,0)]],[(0,1,2,3)])
else:
 for j in range(9):
  x=(j-4)*397
  box(iron,x,-176,top-239,391,102,217,3)
  box(accent if j%2 else ochre,x,-229,top-239,379,19,181,3)
  for a in [-1,1]:fasten(x+145*a,-241,top-239,11)
end()
