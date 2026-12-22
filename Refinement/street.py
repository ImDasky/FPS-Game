# Replace the old secondary geometry with the same architecture on primary and reflected rays.
for n,r in rec.items():
 if r['family']=='reflection':s.objects[n].hide_render=True;s.objects[n].hide_set(True)
group('reflection','East transfer')
glass=finish('Blue smoked glass',(.067,.121,.148),.206,.38,.37)
slate=finish('Old blue grey',(.167,.241,.254),.54,.31,.74)
box(cement,4500,-14003,-92,42000,6002,145,9)
box(steel,4500,-11038,-15,35000,80,10)
for k in range(-8,18):
 box(iron,k*1160,-13890,-19,6,5680,3)
 for j in range(15):box(iron,k*1160+j*77,-11038,-9,28,64,2)
for k in range(-3,5):
 x=5790+4550*k;y=-16900-(0 if -1<=k<=1 else (660 if k<0 else 2170));h=6540 if abs(k)<=1 else 5190
 group('reflection','Transfer '+str(k+6))
 box(slate,x,y-1650,h/2-100,4550,3300,h+200,9)
 box(iron,x,y+12,710,4548,54,1460,6)
 for i in range(36):box(zinc if k%3 else steel,x-2210+i*126,y+12,h/2+763,38,60,h-1526,6)
 box(steel,x,y+96,h-115,4548,359,221,8)
 box(zinc,x,y+157,h+5,4550,359,35,6)
 for z in (1540,4100):box(coat,x,y+63,z,4548,86,149,5)
 box(iron,x,y+77,h-886,4016,77,1027,8)
 for i in range(9):
  for j in range(2):box(R.choice([glass,glass,glass,slate,steel]),x-1760+i*440,y+126,h-1116+j*467,418,35,441,2)
 box(zinc,x,y+131,h-1417,4122,221,85,6)
 for i in range(3):box(steel,x+(i-1)*1340,y+164,h-876,24,88,1060,3)
 if k not in [-1,2]:
  box(iron,x,y+55,1804,3140,166,3698,5)
  for j in range(33):
   box(steel if k==0 else slate,x,y+137,j*104+43,2880,75,100,6)
   box(zinc,x,y+179,j*104+82,2880,13,9,2)
  for a in (-1,1):
   box(steel,x+a*1510,y+217,1760,139,264,3560,4)
   box(ochre,x+a*1510,y+362,721,145,40,1473,3)
   for z in range(160,1440,311):box(iron,x+a*1510,y+386,z,146,14,127)
   rod(ochre,(x+a*1660,y+1030,-21),(x+a*1660,y+1030,963),87,20)
   for z in (280,740):rod(iron,(x+a*1660,y+1030,z),(x+a*1660,y+1030,z+84),89,20)
  box(coat,x,y+183,3660,3310,396,417,12)
  box(steel,x,y+300,3912,3670,997,81,8)
  box(amber,x,y+426,3851,1042,119,50,6)
  title(bone,x,y+184,1960,'0'+str(k+6),1120,pi,.82)
  title(bone,x,y+384,3660,'T R A N S F E R     /     0'+str(k+6),207,pi)
 else:
  box(coat,x,y+64,1988,4030,73,3950,5)
  title(bone,x,y+109,2830,'DEPOT',808,pi,.88)
  for i in range(5):
   box(steel,x-1470+i*542,y+337,862,515,562,1740,17)
   for j in range(6):box(iron,x-1470+i*542,y+624,413+64*j,398,43,36,3)
   box(ochre,x-1470+i*542,y+624,1265,205,14,111,2)
 for z in (591,2720,h-490):box(steel,x-2060,y+127,z,193,200,55)
 rod(zinc,(x-2060,y+187,-19),(x-2060,y+187,h-170),72,20)
 if k in (-3,0,1):
  box(steel,x+840,y-804,h+365,1580,1240,768,22)
  for z in range(97,707,96):box(zinc,x+840,y-168,h+z,1410,90,30,4)
group('context','Return yard')
for x in (-6450,16450):
 box(steel,x,-10640,2260,864,16950,4810,22)
 for i in range(100):box(slate,x+(-1 if x>0 else 1)*455,-18600+i*161,2360,60,51,4750,7)
 box(zinc,x,-10640,4760,1170,17190,188,14)
for x in (2820,12620):
 rod(steel,(x,-14450,-20),(x,-14450,8230),97,18)
 for z in (6810,7270,7730):
  box(rust,x,-14450,z,1130,72,88,7)
  for a in (-455,455):rod(bone,(x+a,-14450,z+39),(x+a,-14450,z+226),55)
 for j in range(2):
  line(iron,[(x-9800+9800*q/20,-14450,7020+j*460-500*sin(pi*q/20))for q in range(21)],12)
# Service gantry, its clearance extends over the end of the apron.
for a in (-4850,14510):
 box(iron,a,-12620,3350,224,514,6800,9)
 for z in range(550,6650,1010):box(coat,a,-12620,z,295,578,120,5)
for y in (-12400,-12840):
 for z in (5640,6690):box(steel,4830,y,z,19590,101,141,5)
 for i in range(22):
  x=-4850+880*i
  rod(steel,(x,y,5640+(i%2)*1050),(x+880,y,6690-(i%2)*1050),44,8)
  rod(zinc,(x,y,5640),(x,y,6690),23,8)
for i in range(2):rod(rust if i else zinc,(-4900,-12620,5870+390*i),(14630,-12620,5870+390*i),146,24)
# Clerestory. Move the front of the solid monitor back to make room for deep, individually lit reveals.
o=s.objects['Monitor']
for v in o.data.vertices:
 if (o.matrix_world@v.co).y<1.4:v.co.y+=.675
for n in rec:
 if n.startswith('Upper shadow pocket'):s.objects[n].location.y+=.63
for j in range(4):
 x=1820+j*2780
 group('upper glass','Plenum '+str(j))
 for a in [-1,1]:
  box(steel,x+a*1297,1642,4100,53,731,838,2)
  box(steel,x,1645,4108+a*400,2590,748,42,3)
  rod(zinc,(x+a*534,1570,4296),(x+a*534,1570,4496),9)
  for z in (3880,4180):rod(steel,(x+a*1066,1350,z),(x+a*1066,1935,z),38)
 for z in [3800,3855,4120]:
  rod(rust if z==4120 else zinc,(x-1276,1778,z),(x+1276,1778,z),31,14)
 for u in range(3):
  off=x-1260+u*840
  rod(steel,(off,1670,3740),(off+840,1670,4480),29,8)
  box(slate,off+410,1921,4112,726,40,658,6)
 box(iron,x,1570,4365,1270,178,61,3)
 box([sky,iron,amber,sky][j],x,1516,4320,1190,86,41,6)
 for u in range(6):box(zinc,x-550+u*220,1467,4320,8,12,72)
# Layer real, rough camera-dependent reflections over the deposit maps. Keep the dust and transparency.
for name in ['Shop / Foundry glass','Shop / Dispatch • glazing with deposited dust']:
 m=M[name];tree=m.node_tree;pos=node('NewGeometry').outputs[0];out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
 em=next(n for n in tree.nodes if n.type=='EMISSION')
 put(em.inputs['Strength'],.15 if 'Foundry' in name else .23)
 g=node('BsdfAnisotropic');put(g.inputs['Color'],(.87,.93,.98,1))
 put(g.inputs['Roughness'],remap(noise(23),.27,.72,.057,.19))
 put(g.inputs['Normal'],bump(noise(5),.002,.39))
 f=remap(node('Fresnel',1.5).outputs[0],.04,.69,.146 if 'Foundry' in name else .083,.73)
 put(out.inputs[0],node('MixShader',f,feed(out,0),g.outputs[0]).outputs[0])
def practical(name,where,target,flux,size,color):
 l=bpy.data.lights.new(name,'AREA');l.energy=flux;l.color=color;l.shape='DISK';l.size=size
 o=newobj(name,l,fam);o.location=Vector(where)*.001;o.rotation_euler=(Vector(target)-Vector(where)).to_track_quat('-Z','Y').to_euler()
group('reflection','Transfer lights')
practical('Apron bounce',(6670,-10600,5350),(6810,-16600,2160),1280,10,(.84,.913,1))
group('upper glass','Flashing')
box(steel,6000,1336,4558,11574,136,134,3)
box(zinc,6000,1336,3657,11574,136,155,3)
for j in (0,1,2,3):
 x=1820+j*2780
 practical('Plenum practical '+str(j),(x,1550,4237),(x,1830,3910),[7,3,10,5][j],.5,[(.64,.83,1),(.58,.67,.76),(1,.63,.29),(.76,.86,.9)][j])
