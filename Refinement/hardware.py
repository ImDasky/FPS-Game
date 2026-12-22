# Centred on each tube's measured damage locus. The point attribute travels with the dent.
for n,r in rec.items():
 if not n.startswith('Impact tube'):continue
 o=s.objects[n];j=int(r['sheet'][-1]);attr=o.data.attributes.new('Contact','FLOAT_VECTOR','POINT')
 for i,d in enumerate(attr.data):
  theta=(tau*(i%64)/64-3.9-j*.49+pi)%tau-pi
  d.vector=(theta*69,o.data.vertices[i].co.z*1000-548-j*14-theta*9,0)
 m,b=start('Contact '+str(j),o.data.materials[0]);v=node('Attribute');v.attribute_name='Contact'
 v=node('SeparateXYZ',v.outputs['Vector']);t=noise(123);f=noise(582,2)
 x=mathop('ABSOLUTE',v.outputs[0]);y=v.outputs[1]
 marks=[]
 for z,w,l in [(-26,1.9,33),(-16,3.4,51),(1,9,36),(13,2.5,39),(22,1.4,26)]:
  a=mathop('DIVIDE',x,l);d=mathop('DIVIDE',mathop('ABSOLUTE',mathop('SUBTRACT',y,z)),w)
  marks.append(mathop('ADD',a,d))
 d=marks.pop()
 for a in marks:d=mathop('MINIMUM',a,d)
 distress=mathop('SUBTRACT',mathop('ADD',d,remap(t,.28,.72,-.55,.66)),remap(f,.31,.69,-.48,.48))
 mask=remap(distress,1.32,1.12)
 base=mix(feed(b,0),(.124,.041,.012,1),mask)
 put(b.inputs[0],mix(base,(.38,.31,.22,1),remap(distress,.83,.47)))
 put(b.inputs['Roughness'],mix(feed(b,'Roughness'),.33,mask))
 put(b.inputs['Metallic'],mix(feed(b,'Metallic'),.74,mask))
 put(b.inputs['Normal'],bump(mathop("MINIMUM",distress,1.35),.00021,.42,feed(b,'Normal')))
 o.data.materials[0]=m
 group('barriers','Post '+str(j+1))
 x=[4735,7265,9335,11065][j]
 ring(zinc,(x,-328,797),(x,-328,817),61,5,5)
 for k in range(3):
  q=tau*k/3+.32;x1=x+47*cos(q);y1=-328+47*sin(q)
  rod(iron,(x1,y1,799),(x1,y1,802),6)
  rod(nickel,(x1,y1,802),(x1,y1,805),4.5,6)
 for k in range(87):
  q=tau*k/87
  rod(R.choice([steel,steel,rust]),(x+75*cos(q),-328+75*sin(q),15),(x+74*cos(q+.08),-328+74*sin(q+.08),20),R.uniform(3.4,5.5),7)
def retire(prefix):
 for n in rec:
  if n.startswith(prefix):s.objects[n].hide_render=True;s.objects[n].hide_set(True)
retire(('Outfall shoe','Outlet rim','Bore shadow'))
for x in (338,7440,11460):
 group('services','Cast outlet '+str(x))
 p=(x,-94,118);q=(x,-231,44)
 turn(steel,p,q,[(0,49),(102,46),(118,47),(124,54),(149,54),(155,52),(156,40),(151,39),(121,39),(105,38),(0,38)],48)
 ring(nickel,(x,-228.7,45.2),q,52.4,3.8,2.7,48)
 rod(iron,p,(x,-124,102),39,36)
 for z in (326,996,2076,3136):
  ring(iron,(x,-83,z-14),(x,-83,z),45.6,3,5)
  ring(nickel,(x,-83,z+6),(x,-83,z+12),46.4,3,3)
 for z in (186,716,1755,2510,3270):
  for a in (-1,1):
   box(steel,x+a*54,-68,z,32,26,46,3)
   rod(rust,(x+a*60,-86,z),(x+a*60,-4,z),7)
   rod(nickel,(x+a*60,-94,z),(x+a*60,-81,z),10,6)
# Roof fans. Sink backing, open rolled cowls, set twisted blades under a captured wire guard.
retire(('Fan surround','Fan grill shadow','Fan guard','Fan crown'))
for c in (1404,8764):
 group('roof','Air handler '+str(c))
 for u in (-362,362):
  x=c+u;y=3460
  rod(iron,(x,y,5252),(x,y,5258),292,64)
  turn(steel,(x,y,5250),(x,y,5328),[(0,310),(12,310),(18,289),(74,289),(83,298),(88,295),(88,272),(80,268),(4,268)],64)
  ring(zinc,(x,y,5338),(x,y,5342),293,21,4,64)
  for k in range(7):
   verts=[]
   for t in range(10):
    r=54+t*22.9;phi=tau*k/7+.27*(t/9)**2
    for j in (-1,1):
     a=phi+j*(.32-.012*t)
     verts.append((x+r*cos(a),y+r*sin(a),5293+j*(20-t*.81)+t*.76))
   mesh(zinc if c==8764 else slate,verts,[(i,i+1,i+3,i+2) for i in range(0,18,2)])
  for r in range(70,271,34):ring(steel,(x,y,5341),(x,y,5350),r,6,6,56)
  for k in range(8):
   a=k*tau/8
   rod(iron,(x,y,5349),(x+285*cos(a),y+285*sin(a),5349),5)
   rod(nickel,(x+285*cos(a),y+285*sin(a),5341),(x+285*cos(a),y+285*sin(a),5358),9,6)
  rod(steel,(x,y,5257),(x,y,5345),62,32)
  rod(zinc,(x,y,5345),(x,y,5364),55,32)
  rod(iron,(x,y,5364),(x,y,5372),23,6)
 for side in (-1,1):
  box(steel,c+side*714,3460,5259,61,1230,20,4)
  for v in (-500,0,500):rod(nickel,(c+side*714,3460+v,5268),(c+side*714,3460+v,5281),11,6)
 for i in range(3):
  line(zinc if i else rust,[(c-580+i*55,2849,4710),(c-580+i*55,2510,4710),(c-580+i*55,2450,4660),(c-580+i*55,2450,4639)],20)
  ring(steel,(c-580+i*55,2450,4643),(c-580+i*55,2450,4680),28,12,18)
 box(iron,c+286,2786,5190,376,22,81,3)
 title(bone,c+286,2773,5190,'AHU   /   '+('01' if c==1404 else '02'),64)
for i in range(3):
 x=9081+374*i;z=5257+i*76.5
 group('roof','Rain cap '+str(i))
 turn(zinc,(x,1980,z),(x,1980,z+10),[(36,153),(43,153),(94,47),(96,1),(87,1),(35,143)],48)
 for j in range(16):
  a=j*tau/16
  rod(iron,(x+135*cos(a),1980+135*sin(a),z-32),(x+135*cos(a),1980+135*sin(a),z+27),5,8)
 ring(steel,(x,1980,z-29),(x,1980,z),142,10,8)
group('roof','Folded pans')
for x in range(318,11910,534):
 box(slate,x,2730,4650,528,2785,16,4)
 box(zinc,x+259,2730,4668,19,2785,30,4)
 for y in (1512,2268,2772,3952):rod(steel,(x+259,y,4681),(x+259,y,4688),6,6)
for x in range(380,11900,1200):
 box(iron,x,126,3530,39,201,16,3)
 rod(zinc,(x,-40,3500),(x,224,3545),9)
# Vents. Lift handles, supported mesh screens, lower condensate returns and marker plates.
for a,x,y in [(1,12000,1740),(-1,0,1750)]:
 group('vents','Screen '+str(a))
 for u in range(-475,476,38):rod(steel,(x+a*174,y+u,1470),(x+a*174,y+u,2336),2.4,7)
 for h in range(1486,2332,44):rod(steel,(x+a*174,y-527,h),(x+a*174,y+527,h),2.2,7)
 for u in (-539,539):
  box(steel,x+a*192,y+u,1900,16,27,896,2)
  for z in (1540,1760,2030,2260):rod(zinc,(x+a*199,y+u,z),(x+a*211,y+u,z),11,6)
  for z in (1710,2060):
   line(nickel,[(x+a*(196+d),y+u,z+t) for d,t in [(0,-71),(31,-65),(39,-51),(39,51),(31,65),(0,71)]],7)
 box(zinc,x+a*210,y,1448,29,1126,32,2)
 box(iron,x+a*193,y-299,1551,12,279,77,3)
 title(bone,x+a*201,y-299,1551,'EXTRACT    '+('02' if a==1 else '01'),37,a*pi/2)
# Piers. Continue worn cast surface onto the two exposed return edges.
for n,r in rec.items():
 if not n.startswith('Pier / return'):continue
 o=s.objects[n];d=o.data;side=-1 if bounds[n][2][0][0]%1000<600 else 1
 side=-1 if n in ['Pier / return','Pier / return.002'] else 1
 for v in d.vertices:
  _,y,z=(o.matrix_world@v.co)*1000
  if y< -72:continue
  v.co.x-=side*.001*(R.random()**9*1.45+.23*(1+sin(z*.09)))
for x in (3600,8400):
 group('concrete','Pier anchorage '+str(x))
 for z in (891,2360,3130):
  ring(rust,(x,-89,z),(x,-110,z),14,5,6)
  rod(steel,(x,-90,z),(x,-94,z),10,14)
  rod(zinc,(x,-94,z),(x,-97,z),6,6)
group('structure','Foot flashing')
for a,b in [(4,4858),(7145,9458),(10945,11996)]:
 box(iron,(a+b)/2,-24,-11,b-a,4,12,1)
 for x in range(a+71,b,431):
  box(zinc,x,-26,-6,37,7,19,1)
  rod(steel,(x,-29,-5),(x,-35,-5),5,6)
# Instrument case hardware.
for fam,x,y,z,w in [('meter',3312,-253,1650,344),('switch',8050,-194,1430,292)]:
 group(fam,'Field seal '+fam)
 right=x+w/2-9
 for a in (-1,1):
  box(steel,right+8,y+6,z+84+a*16,29,31,25,2)
  rod(zinc,(right+9,y-10,z+84+a*16),(right+9,y-16,z+84+a*16),6,6)
 rod(nickel,(right+23,y-9,z+51),(right+23,y-9,z+117),5)
 line(steel,[(right+23,y-9,z+75),(right+28,y-21,z+37),(right+7,y-18,z+3),(right-5,y-15,z+67),(right+22,y-7,z+89)],1.4)
 rod(coat,(right+7,y-15,z+3),(right+7,y-24,z+3),12,16)
 ring(nickel,(right+7,y-24,z+3),(right+7,y-30,z+3),9,1.8,1.4,24)
 for dz in (-5,0,5):box(rust,right+7,y-24.4,z+3+dz,9,1.3,1)
 if fam=='meter':
  for j in range(16):rod(iron,(3436+12*cos(j*tau/16),-265,1632+12*sin(j*tau/16)),(3436+12*cos(j*tau/16),-267.5,1632+12*sin(j*tau/16)),1.1,6)
  box(steel,x,-277,1799,189,19,6,1)
 else:
  for i in range(12):
   a=tau*i/12
   rod(nickel,(x+48*cos(a),-218,1460+48*sin(a)),(x+48*cos(a),-222,1460+48*sin(a)),2,8)
# Dispatch window furniture, blind rail, spring stops and hanging timepiece.
group('room','Wall clock')
x=1756;y=2375;z=2150
rod(steel,(x,2498,z),(x,y,z),210,56)
rod(bone,(x,y,z),(x,y-5,z),184,56)
for i in range(12):
 a=tau*i/12
 rod(iron,(x+135*cos(a),y-7,z+135*sin(a)),(x+168*cos(a),y-7,z+168*sin(a)),8)
for dx,dz in [(-78,66),(135,5)]:rod(iron,(x,y-17,z),(x+dx,y-17,z+dz),10)
rod(coat,(x,y-8,z),(x,y-31,z),17,20)
group('room','Console')
box(glass,2240,837,1480,488,11,304,4)
for i in range(10):
 box(sky if i%4 else amber,2090,830,1593-23*i,R.randrange(66,142),3,6)
 for j in range(4):box(teal,2220+j*67,831,1593-23*i,41,3,8)
for i in range(4):
 box([steel,teal,coat,bone][i],1590+i*58,825,1391,53,274,314,4)
 box(card,1590+i*58,685,1400,35,7,95,1)
 rod(iron,(1590+i*58,682,1310),(1590+i*58,679,1310),10)
for n,r in rec.items():
 if n.startswith('Paper index'):
  a,b=bounds[n][2]
  for i in range(3):box(ink,a[0]+18,a[1]-.45,a[2]+12+i*9,R.randint(17,31),1,2)
group('window','Blind stop')
for x in (765,1516):
 box(steel,x,141,2462,64,140,65,4)
 rod(nickel,(x,70,2463),(x,60,2463),13,6)
line(bone,[(1500,211,2410),(1494,204,1789),(1507,203,1774),(1523,204,1789),(1513,211,2410)],1.8)
rod(steel,(1507,203,1760),(1507,203,1804),7)
group('office trim','Sill saddles')
for x in (589,3010):
 box(steel,x,-89,997,66,127,9,1.5)
 box(steel,x,-27,948,66,11,100,1.5)
 rod(zinc,(x,-146,995),(x,-33,925),10)
 for z in (914,971):rod(iron,(x,-30,z),(x,-41,z),10,6)
group('signs','Service sign cleats')
for x in (9760,10640):
 box(steel,x,-54,3220,63,107,39,3)
 box(zinc,x,-106,3209,47,15,35,2)
 rod(iron,(x,-112,3220),(x,-122,3220),8,6)
for x in (-6750,-3040,15050,18490):
 group('context','Shutter hardware '+str(x))
 box(iron,x,3174,1492,1770,44,297,5)
 for i in range(5):box(glass,x+(i-2)*342,3145,1492,319,22,251,12)
 for a in (-1,1):
  box(steel,x+a*842,3168,404,263,58,103,4)
  line(nickel,[(x+a*842+u,3139+t,404) for u,t in [(-98,0),(-83,-45),(83,-45),(98,0)]],14)
 box(coat,x,3178,54,2510,45,118,4)
# Set the flue throats below their rain caps, opening the air gap.
retire(('Shield','Rain skirt'))
for i in range(3):
 x=9081+374*i;z=5257+i*76.5
 group('roof','Screened throat '+str(i))
 ring(steel,(x,1980,z-49),(x,1980,z),155,65,13,48)
 rod(iron,(x,1980,z-36),(x,1980,z+24),104,40)
 for j in (-14,3,20):ring(zinc,(x,1980,z+j),(x,1980,z+j+1),138,6,4,48)
for c in (-10250,22250):
 group('context','Foundry '+str(c))
 for side in (-1,1):
  box(slate,c+side*4858,5940,2570,31,3220,5190,5)
  for k in range(24):box(steel,c+side*4882,4360+k*135,2570,39,28,5190,2)
  box(zinc,c+side*4883,5940,5100,124,3220,146,4)
 box(slate,c,4240,2560,9698,220,5240,8)
 for i in range(60):box(steel,c-4718+159*i,4107,2600,33,65,5120,4)
 box(steel,c,4590,5240,9920,1260,176,8)
 box(iron,c,4030,3930,9400,168,1090,10)
 for i in range(24):
  for j in range(2):box(R.choice([glass,glass,slate]),c-4496+391*i,3920,3690+482*j,348,70,442,4)
 for a in (0,1,2):
  x=c-3050+a*2950
  rod(steel,(x,5130,5270),(x,5130,6180+620*a),291,32)
  for z in [5320,6110+620*a]:rod(zinc,(x,5130,z),(x,5130,z+90),333,32)
  rod(iron,(x,5130,6270+620*a),(x,5130,6370+620*a),413,32)
# Seated gritty margins in the swept paths of the other drains. Leave intact panels between them.
from mathutils.bvhtree import BVHTree
group('ground','Spall fragments')
bpy.context.view_layer.update()
dep=bpy.context.evaluated_depsgraph_get();grit=0
for i,j in [(0,0),(3,0),(6,0),(7,0),(8,0),(9,0),(7,1),(8,1),(9,1),(7,2),(8,2),(9,2)]:
 slab=s.objects[f'Paving {i} {j}'];tree2=BVHTree.FromObject(slab,dep)
 for _ in range(392):
  u,v=R.uniform(4,1196),R.uniform(4,1096);gap=4+R.expovariate(.023)
  if R.random()<.66:u=R.choice((gap,1200-gap))
  else:v=R.choice((gap,1100-gap))
  x=i*1200+u;y=-j*1100-v
  hit=tree2.ray_cast(Vector((x*.001,y*.001,.1)),Vector((0,0,-1)))[0]
  if not hit:continue
  z=hit.z*1000;t=R.uniform(0,6.28);r=min(5,R.lognormvariate(.28,.61))
  if r<1:continue
  pts=[(x+r*cos(t+k*pi*.5),y+.75*r*sin(t+k*pi*.5),z-r*.36) for k in range(4)]
  pts.extend([(x+.28*r,y-.25*r,z+r*R.uniform(.15,.6)),(x,y,z-r*1.34)])
  mesh(M['Mineral '+str(R.randrange(5))],pts,[(k,(k+1)%4,4) for k in range(4)]+[((k+1)%4,k,5) for k in range(4)])
  grit+=1
s['Mill fragments']=grit
print('Seated fragments',grit)
