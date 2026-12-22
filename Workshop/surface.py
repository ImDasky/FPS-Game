mint=metal('Recoat',(.131,.277,.268),.54)
tin=metal('Oxidised zinc',(.246,.263,.23),.78)
lead=metal('Lead grey',(.125,.161,.179),.88)
oxide=metal('Red oxide',(.422,.111,.049),.76)
light=metal('Chalk grey',(.451,.438,.362),.55)
blue=metal('Dock blue',(.045,.118,.215),.61)
# Stable piece-level variation. Weathering follows gravity, interrupted by local repair panels.
def panelmat(label,base):
 m,b=start(label,base);p=randompos();st=node('SeparateXYZ',node('TexCoord').outputs['Generated']).outputs
 z=st[2];seam=minimum(st[1],sub(1,st[1]))
 a=noise(21,5,scale(p,(2,2,.15)));f=noise(307,3,p)
 border=remap(seam,0,.077,1,0)
 apron=remap(z,.256,.05,0,1)
 wash=add(mult(.53,apron),mult(.55,border))
 mark=remap(add(mix(a,f,.34),mult(wash,.32)),.725,.826)
 worn=mix(feed(b,0),(.017,.014,.009,1),mult(wash,.47))
 put(b.inputs[0],mix(worn,(.121,.044,.019,1),mark));put(b.inputs['Normal'],bump(mark,.00037,.6,feed(b,'Normal')))
 return m
palette=[panelmat('Apron '+str(j),m) for j,m in enumerate((teal,mint,lead,light,tin,blue,ochre,oxide))]
for n in sorted(rec):
 o=s.objects[n]
 if n.startswith('Enamel cladding'):
  assert abs(centre(o).x)>4800
  x,y,z=centre(o);i=round((y-885)/1130);side=x<6000 or 8600<x<10200;small=x>8600
  if z<1000:
   m=([0,0,1,0,2] if not small else [5,2,5,1,5])[(i+int(side)*2)%5];replace(o,palette[m])
  elif z>2000:replace(o,palette[[3,4,3,3,4][(i+int(side))%5]])
  elif i==4:replace(o,palette[7 if small else 6])
 elif n.startswith('Cabinet door'):
  x=centre(o).x;j=min(range(5),key=lambda k:abs(x-[-3540,-2100,-889,12990,14920][k]))
  replace(o,palette[[0,4,5,2,1][j]])
 elif n.startswith('Rolling steel'):
  x,y,z=centre(o);j=min(range(4),key=lambda k:abs(x-[-6750,-3040,15050,18490][k]))
  replace(o,(steel,teal,lead,oxide)[j] if z<690 or 2490<z<2680 else (tin,light,zinc,lead)[j])
 elif n.startswith('Ribs'):
  replace(o,R.choice([tin,zinc,tin,tin,lead]))
 elif n.startswith('Mill / Wall chase') and o.type=='FONT' and ('ACCESS' in n or 'LOADING' in n):
  x,y,z=o.location*1000
  if y>4000:o.data.body='04   /   TOOLS' if x>8500 else '03   /   STORE'
  elif y>2400:o.data.body='KEEP   CLEAR' if x>8500 else 'LOAD   LIMIT'
 elif n.startswith('Mill / Folded pans') and o.data.materials[0].name.endswith('Old blue grey'):
  retire(o)
 elif n.startswith('Apron sheet'):
  replace(o,R.choice([tin,zinc,light,tin]))
 elif n.startswith('Mill / Transfer ') and o.type=='MESH':
  mat=o.data.materials[0].name
  j=int(n.split('Transfer ')[1].split('.')[0])
  if mat=='Mill / Old blue grey':replace(o,[tin,light,lead,light,lead][j%5])
  if mat=='Mill / Galvanised':replace(o,[zinc,tin,light,zinc][j%4])
group('roof','Lapped deck')
for i,x in enumerate(range(318,11910,534)):
 for j,(y,h) in enumerate(((1982,1290),(3377,1494)) if i%3 else ((2220,1766),(3615,1018))):
  box(R.choice([tin,tin,zinc,lead]),x,y,4650,528,h,16,3)
  if j:box(zinc,x,y-h/2,4660,515,24,5,1)
  for a in [-184,179]:rod(steel,(x+a,y-h/2+18,4656),(x+a,y-h/2+18,4665),6,6)
# Keep replacements within side-wall recesses. Bowed patch at a trolley impact with a screwed patch flange.
for i,x in enumerate([4906,7094,9506,10894]):
 a=1 if i%2==0 else -1
 group('interior','Wall repair '+str(i))
 for j in range(5):
  y=885+j*1130
  for z in (517,1132,1701):
   for offset in [-494,494]:
    rod(rust,(x-a,y+offset,z),(x+a*2,y+offset,z),11,10)
    rod(nickel,(x+2*a,y+offset,z),(x+a*6,y+offset,z),7,6)
  if (j+i)%3==1:
   v=[];f=[]
   for u in range(24):
    for k in range(12):
     d=8-6*math.exp(-((u-10)/4)**2-((k-5)/2)**2)+R.uniform(-.37,.37)
     v.append((x+a*d,y+(u-11.5)*26,843+(k-5.5)*29))
     t=u*12+k
     if k*u:f.append((t-13,t-1,t,t-12))
   mesh(mint if i<2 else lead,v,f)
   box(steel,x+a*1,y,843,3,612,332,1)
   for u in [-278,0,278]:
    for z in (700,986):rod(zinc,(x,y+u,z),(x+a*12,y+u,z),7,6)
   for k in range(28):
    t=835+R.uniform(-39,35)
    line(R.choice([rust,iron,nickel]),[(x+a*8.5,y+q,t+q*.045) for q in (-255,R.uniform(-220,89))],R.uniform(.55,1.6),5)
  if j==(1 if i%2 else 2):
   box(iron,x+a*12,y,1998,41,540,357,5)
   box(oxide if i==3 else teal,x+a*35,y,1998,9,508,327,3)
   for k in range(9):box(steel,x+a*46,y,1902+24*k,24,425,9,2)
   for u in (-230,230):
    for z in (1862,2134):rod(zinc,(x+a*39,y+u,z),(x+a*48,y+u,z),7,6)
  if j==3-i%2:
   box(iron,x+a*4,y+122,1109,11,367,136,2)
   title(bone,x+a*11,y+122,1111,['FR  /  45','LIFT  2','S  /  18','B  172'][i],66,a*pi/2,.84)
for j,x in enumerate([-3540,-2100,-889,12990,14920]):
 group('context','Field cabinet '+str(j))
 box(iron,x+263,466,1110,260,18,118,3)
 title(bone,x+263,455,1113,'DB    '+str(17+j),70)
 for k in range(3):
  u=x+171+89*k
  rod(ink,(u,476,971),(u,450,971),27,24)
  rod([amber,teal,oxide][(k+j)%3],(u,450,971),(u,443,971),16,20)
 if j%2:
  for k in range(3):box(steel,x+275,450,652+45*k,303,50,14,3)
 else:
  for u in [-395,414]:box(zinc,x+u,456,744,14,33,1134,3)
for j,x in enumerate([-6750,-3040,15050,18490]):
 group('context','Roller '+str(j))
 box(iron,x,3161,2291,1195,60,395,5)
 title(bone,x,3129,2305,['B   /   06','C   /   03','A   /   15','A   /   18'][j],253,0,.84)
 for side in (-1,1):
  box(ochre,x+side*1290,3091,709,67,41,1420,2)
  for z in range(130,1450,240):box(iron,x+side*1290,3067,z,71,9,77,1)
# Daylight factory glazing across the yard and individual high-bay lights at eye level.
group('reflection','Packing floor')
for j in range(-1,3):
 x=5790+4550*j;y=-16900-(2170 if j==2 else 0);h=6540 if j<=1 else 5190
 for k in range(9):
  if (j*11+k)%5 in [0,1,3]:
   box(sky if j%2 else amber,x-1760+k*440,y+146,h-1090,370,11,65,3)
 for k in (-1,1):
  u=x+k*1801
  box(iron,u,y+115,2880,136,227,834,4);box(amber,u,y+239,2880,84,24,732,4)
  for z in (2530,2880,3230):box(steel,u,y+262,z,131,23,25,2)
# West terminating wall seen down the side lane. Continue foreground scale to the exposed end.
group('context','End of siding')
box(tin,-13500,1300,2040,1070,10900,4480,15)
for k in range(58):box(zinc,-12937,-3910+178*k,2010,92,66,4320,5)
box(steel,-12920,1300,4260,710,10900,180,9)
for k in range(5):
 y=-3100+k*1880
 box(steel,-12856,y,3010,153,1690,1050,9)
 for j in range(5):
  for l in range(2):box(blue if (j+l+k)%4 else lead,-12761,y-648+j*324,2770+l*478,52,298,454,3)
 rod(oxide,(-12675,y-897,-123),(-12675,y-897,4300),81,16)
# Yard light uprights create real parallax across the office lights.
group('reflection','Siding lanterns')
for x in (-3450,11250):
 y=-9000
 rod(steel,(x,y,-22),(x,y,5150),61,20)
 rod(iron,(x,y,-22),(x,y,375),137,20)
 for z in (98,283,3270,4082,5020):rod(zinc,(x,y,z),(x,y,z+31),78,20)
 box(steel,x,y,4970,1530,116,142,5)
 for a in (-1,1):
  box(iron,x+a*552,y,5120,421,240,308,13)
  box(sky,x+a*552,y+123,5114,364,18,252,4)
  for q in range(4):box(steel,x+a*552-150+q*100,y+145,5114,8,12,263,2)
