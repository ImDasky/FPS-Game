# Recess the stock to take the folded edge and closure. Keep the old clearance envelope.
for n,i in rec.items():
 if i['family']!='interior':continue
 lo,hi=bounds[n][2];x=(lo[0]+hi[0])/2;y=(lo[1]+hi[1])/2;o=s.objects[n]
 small=x>9000
 if n.startswith(('End board','Board','Crimped angle','Strap tie','Corner shoe','Pressed band','ID backing','Packing slip','Mark F','freight.Cargo','service.Cargo','freight.Steel band','service.Steel band','freight.Corner strap','service.Corner strap')):
  if n.startswith('End board'):o.location.x+=(-1 if x>(10521 if small else 6520) else 1)*.012
  elif '.Cargo' in n or '.Steel band' in n:o.scale.x*=1-24/(hi[0]-lo[0])
  if n.startswith('Mark F') and small:o.data.body='S'+o.data.body[-2:]
  if small and y>3880 and n.startswith(('End board','Board','service.Cargo')):o.data.materials[0]=teal;o['sheet_mapping']='tool chest'
  if small and y<3880 and lo[2]>722 and n.startswith(('End board','Board','service.Cargo')):o.data.materials[0]=steel;o['sheet_mapping']='steel case'
for c,w,cx,half,lane in [(6000,2000,6520,425,'03'),(10200,1200,10521,187,'04')]:
 small=c>9000
 for j,(y,z) in enumerate([(3320,362),(3320,1086),(4370,362)]):
  tag=('S' if small else 'F')+'0'+str(3+j)
  group('interior','Case '+tag);h=half-12
  strap=(teal if j==2 else zinc) if small else (iron if j!=1 else steel)
  # Base packers under the two bottom cases, bearing pads between the two tiers.
  for a in (-1,1):
   box(iron,cx+a*(half-58),y,z-360,65,841,5,1)
   box(strap,cx+a*(half-58),y,z+357,65,839,5,1)
   for dy in [-381,381]:
    box(strap,cx+a*(h+3),y+dy,z,6,74,706,1.3)
    box(strap,cx+a*(h-19),y+dy*.999,z+356,49,72,5,1)
    for dz in (-311,311):
     box(zinc,cx+a*(h+7),y+dy,z+dz,4,81,86,1.2)
     rod(iron,(cx+a*(h+9),y+dy,z+dz),(cx+a*(h+12),y+dy,z+dz),9,6)
   for dy in (-323,323):
    for b in range(6):
     t=z-242+b*96+R.uniform(-6,6);q=y+dy+R.uniform(-4,4)
     rod(rust,(cx+a*(h-.5),q,t),(cx+a*(h+.55),q,t),6.3)
     rod(nickel,(cx+a*h,q,t),(cx+a*(h+1.6),q,t),4.5)
   for dy in [-250,250]:
    box(strap,cx+a*(h+1.7),y+dy,z,4,26,717,.7)
    box(nickel,cx+a*(h+4),y+dy,z+124,4,31,44,1)
    for dz in (110,136):box(iron,cx+a*(h+6),y+dy,z+dz,1.4,21,3)
    box(strap,cx,y+dy,z+360,2*h+5,26,3,.7)
   for dz in (-308,308):
    box(steel,cx+a*(h+4),y,z+dz,4,702,50,1.4)
    for dy in (-198,198):rod(nickel,(cx+a*(h+6),y+dy,z+dz),(cx+a*(h+10),y+dy,z+dz),7,6)
   # Stamped hand grip and bridge with two eyes.
   box(iron,cx+a*(h+1.2),y,z+149,3,202,76,1)
   for dy in (-77,77):
    box(zinc,cx+a*(h+4.2),y+dy,z+149,5,30,70,1)
    rod(steel,(cx+a*(h+6),y+dy,z+170),(cx+a*(h+10),y+dy,z+170),6,6)
   line(nickel,[(cx+a*(h+6),y+t,z+dz) for t,dz in [(-76,148),(-64,124),(64,124),(76,148)]],5)
   # Rebuild the plain rear in individually pinned boards with two return angles.
   box(strap,cx+a*(h-32),y+427,z,53,12,702,2)
   for dz in (-301,0,301):rod(nickel,(cx+a*(h-32),y+433,z+dz),(cx+a*(h-32),y+439,z+dz),8,6)
  for b in range(1,6):
   box(ink,cx,y+423.5,z-290+96*b,2*h-46,2,3)
  box(bone,cx,y+425,z+97,min(265,h*1.25),3,74,1)
  title(ink,cx,y+427,z+96,tag+'   /   '+str(206+j+int(small)*10),44,pi,.79)
  # Side marks are in the reverse view as well as next to the player.
  x=cx-h
  if small and j:
   for dz in (-189,-66,57):
    box(iron,x-1,y,z+dz,3,464,119,1)
    box(teal if j==2 else steel,x-3,y,z+dz,3,452,112,1)
    box(zinc,x-6,y,z+dz+18,7,263,27,1)
    box(ink,x-9,y,z+dz+12,2,238,10)
    box(ochre,x-5,y+178,z+dz+2,2,51,28)
  else:
   box(card,x-1,y+70,z-52,2,252,166,.6)
   title(ink,x-2.4,y+70,z-4,'DEPOT  /  '+tag,32,-pi/2)
   title(ink,x-2.4,y+70,z-109,'04-27    NET  '+str(86+j*17)+' KG',18,-pi/2)
   for t in range(-100,101,5):box(ink,x-2.25,y+70+t,z-55,.55,R.choice([1,2,4]),48)
   for t in (-160,-105):
    box(ink,x-1,y+t,z-47,2,15,87)
    mesh(ink,[(x-2,y+t-24,z-11),(x-2,y+t,z+31),(x-2,y+t+24,z-11)],[(0,1,2)])
   box(ink,x-1,y-133,z-103,2,107,9)
  # Toggle clamp over the front straps.
  for u in (-1,1):
   a=cx+u*306*(.44 if small else 1)
   box(iron,a,y-448,z+228,31,10,82,2)
   box(nickel,a,y-455,z+221,19,8,50,2)
   rod(zinc,(a-19,y-458,z+242),(a+19,y-458,z+242),6)
   for dz in (-224,-128,26,173):rod(iron,(a,y-447,z+dz),(a,y-450,z+dz),4)
  if j==1:
   title(bone if small else ink,cx,y-434.5,z-175,'TOOLS' if small else 'KEEP   DRY',59 if small else 70,0,.72)
 # Back glazing. Wire-reinforced opaque light well with a solid room limit.
 group('interior','Light well '+lane)
 span=1088 if small else 1760
 for n,i in rec.items():
  if n.startswith(('service.' if small else 'freight.')+'Wired glass'):
   lo,hi=bounds[n][2];x=(lo[0]+hi[0])*.5;z=(lo[2]+hi[2])*.5
   o=s.objects[n]
   m,b=start('Acid etched '+lane);v=noise(38,4);grain=noise(454,2)
   base=(.43,.625,.68,1) if small else (.97,.66,.32,1)
   put(b.inputs[0],mix(base,remap(v,.22,.78,.25,.82),1,'MULTIPLY'))
   put(b.inputs['Emission Color'],base);put(b.inputs['Emission Strength'],remap(noise(1.6),.24,.76,.16,.84))
   put(b.inputs['Normal'],bump(grain,.0006,.65));put(b.inputs['Roughness'],.32);o.data.materials[0]=m
   for k in range(1,10):rod(steel,(lo[0]+k*(hi[0]-lo[0])/10,5959,lo[2]),(lo[0]+k*(hi[0]-lo[0])/10,5959,hi[2]),1.3,6)
   for k in range(1,8):rod(steel,(lo[0],5959,lo[2]+k*53),(hi[0],5959,lo[2]+k*53),1.2,6)
 for side in (-1,1):
  box(teal,c+side*(span/2+25),5943,1842,59,119,1400,4)
  box(steel,c+side*(span/2+18),5879,1842,15,13,1370,2)
 for z in (1152,2523):
  box(steel,c,5918,z,span+131,183,56,4)
  box(zinc,c,5828,z,span+134,18,47,3)
 box(steel,c,5986,552,w+132,35,1095,4)
 box(iron,c,5960,139,w+122,45,163,3)
 for x in range(c-w//2,c+w//2+1,165):box(zinc,x,5965,643,7,13,834,1)
 box(teal,c,5944,769,span*.75,38,418,6)
 title(bone,c,5922,818,'SERVICE' if small else 'FREIGHT',150,0,.87)
 title(bone,c,5922,683,'BAY    /    '+lane,85)
 for side in (-1,1):
  x=c+side*(w/2+94)
  group('interior','Wall chase '+lane+str(side))
  for u in (0,44):
   pts=[(x-side*41,387,2300+u),(x-side*41,5775,2300+u),(x-side*41,5820,2284+u),(x-side*41,5841,2241+u),(x-side*41,5841,852+u)]
   line(zinc if u else rust,pts,14)
  for y in (1060,1760,2740,3400,4090,4850,5680):
   box(steel,x-side*25,y,2323,52,42,116,2)
   for z in (2280,2364):rod(nickel,(x-side*51,y,z),(x-side*59,y,z),6,6)
  for y in ([1180,4520] if side<0 else [1690,4610]):
   box(iron,x-side*30,y,2203,60,273,333,3)
   box(teal,x-side*63,y,2203,13,259,312,3)
   for z in range(2120,2210,17):box(steel,x-side*73,y,z,11,179,8,1.3)
   box(bone,x-side*71,y,2277,3,177,42)
   title(ink,x-side*73,y,2277,'P-'+lane+' / '+str(y//10),29,-side*pi/2,.9)
  for y in (1070,1690,2690,3300,4230,4760,5500):
   # Coupled rail shoes, side wear and recessed fasteners.
   box(iron,x-side*21,y,322,45,70,200,3)
   for dz in (233,408):rod(nickel,(x-side*43,y,dz),(x-side*53,y,dz),10,6)
   for k in range(9):
    q=R.randint(-130,130);l=R.randint(28,224)
    box(R.choice([rust,iron,nickel]),x-side*66.4,y+q,R.randint(300,359),1.3,l,R.uniform(1,4))
  for y in (969,1690,2740,3310,4190,4740,5520):
   for z in (1395,1570):rod(steel,(x,y,z),(x-side*4,y,z),6,8)
  # Route numbers on the enamel band, viewed from inside.
  for y in (1090,3040,4530):
   title(iron,x-side*1.4,y,1481,lane+'    /    '+('ACCESS' if small else 'LOADING'),109,-side*pi/2,.77)
  for y in (602,2150,3730,5140):
   for z in (928,1820):
    box(steel,x-side*91,y,z,6,121,196,2)
    box(ochre,x-side*95,y,z,3,87,121,1)
    for dz in (-81,81):rod(nickel,(x-side*94,y,z+dz),(x-side*99,y,z+dz),8,6)
  group('lining','Strike '+lane+str(side))
  x=c+side*(w/2+47);depth=260 if small else 220
  for z in [501,987,1705,1990]:
   box(iron,x,depth+9,z,65,10,177,2)
   box(zinc,x,depth+17,z,57,7,156,2)
   rod(steel,(x+side*24,depth+23,z-56),(x+side*24,depth+23,z+56),11)
   for dz in (-61,61):rod(iron,(x-side*12,depth+19,z+dz),(x-side*12,depth+26,z+dz),7,6)
  for z in (519,1127,1840):
   box(steel,x,-15,z,45,5,98,2)
   box(ochre,x,-18,z,34,3,64,1)
   for dz in (-41,41):rod(nickel,(x,-17,z+dz),(x,-20,z+dz),4,8)
 group('lights','Fluorescent '+lane)
 L=696 if small else 1160
 for y in [602,2150,3730,5140]:
  box(steel,c,y,2740,L+88,213,35,5)
  for a in [-1,1]:
   box(steel,c+a*L/2,y,2713,45,205,81,5)
   box(zinc,c,y+a*78,2714,L,13,57,2)
   rod(iron,(c-L/2,y+57*a,2686),(c+L/2,y+57*a,2686),4)
   rod(iron,(c+a*L/2,y,2720),(c+a*(w/2-30),y,2720),11)
  for k in range(-5,6):
   x=c+k*(L-56)/10
   line(steel,[(x,y-83,2709),(x,y-73,2684),(x,y+73,2684),(x,y+83,2709)],3)
 group('ground','Joint '+lane)
 for y in range(840,6000,1210):
  box(iron,c,y,.25,w+110,6,.6)
  for a in (-1,1):
   for k in range(24):box(R.choice([steel,cement]),c+a*w*.27+R.uniform(-81,81),y+R.uniform(-380,380),.29,R.uniform(.8,3),R.uniform(10,135),.38)
