from pathlib import Path
P=Path(__file__).resolve().parent
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
for lib in ['common','extract']:exec(compile((P/(lib+'.py')).read_text(),lib,'exec'))
bpy.context.preferences.filepaths.save_version=0
catalog={}
def newobj(n,d,f):
 o=bpy.data.objects.new(f+' / '+n,d);active.objects.link(o);return o
def asset(kind,desc):
 global active,code
 code=tag+' '+kind
 active=bpy.data.collections.new(code);active.asset_mark();active.asset_data.description=place+' • '+desc
 for label in ('DOT',kind,place):active.asset_data.tags.new(label)
 catalog[code]=dict(place=place,role=kind,description=desc)
 group(kind,tag)
def end():
 flush()
 v=[o.matrix_world@Vector(p) for o in active.objects if o.type=='MESH' for p in o.bound_box]
 catalog[code].update(objects=len(active.objects),polygons=sum(len(o.data.polygons) for o in active.objects if o.type=='MESH'),extent_mm=[[round(min(a)*1000),round(max(a)*1000)] for a in zip(*v)])
def beam(p,q,w,d,m):
 a=Vector(p);b=Vector(q);v=(b-a).normalized();u=v.cross(Vector((0,1,0))).normalized()
 if u.length<.001:u=v.orthogonal().normalized()
 h=v.cross(u)
 mesh(m,[pt+i*w/2*u+j*d/2*h for pt in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],2)
def dial(x,y,z,r,m):
 rod(iron,(x,y,z),(x,y-70,z),r+22,32)
 rod(m,(x,y-69,z),(x,y-78,z),r,40)
 for j in range(14):
  a=j*.26-.18
  rod(steel,(x+.67*r*cos(a),y-80,z+.67*r*sin(a)),(x+.9*r*cos(a),y-80,z+.9*r*sin(a)),4)
 rod(rust,(x,y-84,z),(x+r*.43,y-84,z+r*.57),6)
def fin(x,y,z,w,h,m,k):
 box(iron,x,y,z,w,58,h,4)
 for j in range(k):
  v=z-h/2+(j+.5)*h/k
  box(m,x,y-41,v,w-20,112,18,3)
  box(zinc,x,y-98,v-8,w-20,8,16,1)
 for a in (-1,1):box(steel,x+a*w/2,y-44,z,28,132,h+24,3)
def fasten(x,y,z,r=12):
 rod(rust,(x,y+6,z),(x,y-3,z),r*1.47)
 rod(nickel,(x,y-3,z),(x,y-17,z),r,6)
def folded(x,y,z,w,h,paint,n):
 box(paint,x,y+24,z,w,48,h,3)
 for j in range(n):
  u=x-w/2+(j+.5)*w/n
  box(paint,u,y-24,z,39,62,h,3)
  for t in [-1,1]:fasten(u,y-54,z+t*(h/2-81),6)
def rail(x,y,z,width):
 for j in range(6):
  u=x+width*(j/5-.5)
  rod(accent,(u,y,z),(u,y,z+1010),22)
  rod(steel,(u,y,z),(u,y,z+180),34)
 for t in [476,1010]:rod(accent,(x-width/2-22,y,z+t),(x+width/2+22,y,z+t),23)
def slab(name,color):
 m,b=start(name);m.diffuse_color=(*color,1)
 p=randompos();a=noise(1.53,6,p);f=noise(360,2,p);mid=noise(48,4,p)
 c=mix((*color,1),remap(mix(a,mid,.34),.31,.72,.45,1.73),1,'MULTIPLY')
 c=mix(c,remap(f,.24,.76,.37,1.56),1,'MULTIPLY')
 put(b.inputs[0],mix(c,(.028,.022,.021,1),remap(f,.68,.76)))
 put(b.inputs['Normal'],bump(f,.0022,.71,bump(mid,.003,.68)));put(b.inputs['Roughness'],remap(a,.34,.66,.36,.86))
 return m
cement=slab('Cast aggregate',(.283,.262,.217))
asphalt=slab('Tar',(.088,.085,.08))
clay=slab('Red cinder',(.279,.093,.047))
dust=slab('Mortar',(.356,.29,.211))
navy=metal('Marine',(.017,.073,.125),.86)
red=metal('Vermilion',(.588,.064,.018),.76)
cream=metal('Cream',(.56,.48,.314),.44)
green=metal('Reseda',(.106,.225,.127),.71)
azure=metal('Ice',(.083,.313,.409),.58)
tin=metal('Aged zinc',(.29,.33,.296),.81)
themes=[
('01','Breakwater','QUAY  4',navy,ochre,tin,'Container hoist',4),
('02','Cold storage','COLD   /   02',azure,bone,steel,'Cooling towers',6),
('03','Refinery','LINE   13',rust,ochre,zinc,'Distillation columns',3),
('04','Turbine hall','TURBINE',teal,red,cream,'Sawtooth skylight',5),
('05','Relay ridge','RELAY  5',bone,red,steel,'Microwave mast',4),
('06','Railyard','TRACK   8',green,cream,rust,'Station canopy',7),
('07','Pump station','PUMP  07',navy,azure,tin,'Water tower',5),
('08','Kiln works','KILN  /  3',steel,red,clay,'Chimney bank',3),
('09','Ore loading','CRUSHER',ochre,iron,cement,'Feed hopper',4),
('10','Airfield','APRON  9',tin,ochre,navy,'Control cabin',6)]
for idx,(tag,place,sign,paint,accent,skin,landmark,n) in enumerate(themes):
 R.seed(790+idx)
 pane=glass(place,(.72+.014*idx,.84,.89),.21+.046*idx,.033)
 warmer=idx in [0,2,3,5,7,8];light=amber if warmer else sky
 asset('Extractor','720 mm square service cassette with 340 mm recess below mounting face')
 axial(0,0,0,idx,paint,tag);end()
 asset('Portal','4 m cell, closed receiving door, base centre, front on negative Y')
 w=[2870,2490,1860,2750,1540,3140,2210,2660,3010,3260][idx];h=[2990,3080,2660,2830,2280,2900,2540,3130,3210,3070][idx]
 box(iron,0,490,2000,4000,820,4000,7)
 for a in (-1,1):
  x=a*(1000+w/4)
  folded(x,0,2000,2000-w/2,3900,skin,4 if w<2750 else 2)
  box(steel,a*1910,-56,2000,158,257,4000,6)
  box(paint,a*1910,-193,2000,177,31,4000,4)
  box(accent,a*1910,-214,496,178,26,991,3)
  for z in [167,474,781]:box(iron,a*1910,-231,z,178,10,118)
  for z in (1050,2610,3770):fasten(a*1910,-209,z,15)
  box(steel,a*(w/2+43),-54,h/2,101,183,h,5)
  for z in range(152,h,352):fasten(a*(w/2+43),-145,z)
  box(iron,a*(w/2+143),-100,h-357,112,188,389,8)
  box(light,a*(w/2+143),-197,h-357,68,32,310,6)
 if idx in [1,3,4,6,9]:
  for a in (-1,1):
   box(paint,a*(w/4+5),-16,h/2,w/2-17,124,h-47,9)
   for z in [187,h-176]:box(tin,a*w/4,-97,z,w/2-33,47,110,4)
   if idx in [3,9]:beam((a*96,-115,242),(a*(w/2-75),-115,h-238),88,37,accent)
   else:
    box(steel,a*w/4,-109,1710,w*.31,64,526,6)
    box(navy,a*w/4,-146,1710,w*.29,19,466,9)
    for t in range(4):box(zinc,a*w/4,-163,1560+t*94,w*.302,22,16,2)
   line(nickel,[(a*105,y,z) for y,z in [(-71,1050),(-155,1050),(-155,1410),(-71,1410)]],21)
 else:
  for j in range(28):
   z=(j+.5)*h/28
   box(paint if j>5 else steel,0,-18,z,w-20,95,h/28-4,5)
   box(zinc,0,-70,z+h/56-10,w-20,9,9,2)
  title(bone,0,-80,h*.54,tag,950,0,.78)
  box(steel,0,-105,70,w,133,140,5)
 folded(0,0,(4000+h)/2,3640,4000-h,skin,23)
 box(steel,0,-138,h+88,w+347,414,175,9)
 box(accent,0,-271,h+174,w+452,547,57,4)
 box(iron,0,-124,3660,3030,192,487,14)
 title(bone,0,-224,3660,sign,321,0,.91)
 for a in (-1,1):
  for z in [3490,3830]:fasten(a*1428,-222,z)
  box(light,a*w*.27,-264,h-17,w*.32,97,47,4)
 box(zinc,0,-34,3965,4000,630,70,6);end()
 asset('Glazing','4 m office module, actual clear panes and recessed back volume')
 box(steel,0,1270,1975,4000,136,3940,5)
 for j in (0,1):
  box(steel,0,595,50+j*3890,4000,1240,100,6)
  box(tin,0,-112,1007+j*2203,3960,423,82,4)
 for a in [-1,1]:box(paint,1919*a,540,2000,162,1304,4000,4)
 folded(0,0,3605,3650,708,skin,19)
 box(cement,0,0,472,3650,228,942,5)
 box(paint,0,-126,585,3650,62,444,4)
 for a in (-1,1):fin(a*999,-165,586,1260,319,steel,5)
 for j in range(n+1):box(paint,-1830+3660*j/n,-75,2107,61,122,2140,4)
 rows=2 if idx%2 else 3
 for j in range(rows+1):box(paint,0,-75,1055+j*2100/rows,3660,128,54,3)
 for j in range(n):
  for k in range(rows):
   u=-1830+3660*j/n;v=1055+k*2100/rows
   mesh(pane,[(u,-43,v),(u+3660/n,-43,v),(u+3660/n,-43,v+2100/rows),(u,-43,v+2100/rows)],[(0,1,2,3)])
   for z in (v+65,v+2100/rows-63):fasten(u,-137,z,7)
 for a in (-1,1):
  box(iron,a*898,688,2877,1440,237,118,5)
  box(light,a*898,688,2800,1340,187,58,9)
  for u in [-507,507]:rod(steel,(a*898+u,688,2925),(a*898+u,688,3980),14)
  for j in range(4):box(R.choice([tin,paint,iron]),a*898-500+j*330,1085,1730,296,240,1220,5)
 for z in (1530,2510):rod(accent,(-1880,950,z),(1880,950,z),41)
 if idx%3==0:
  for j in range(8):box(tin,-981,78,3060-j*95,1690,153,37,4)
 box(zinc,0,-37,3965,4000,594,70,4);end()
 asset('Service wall','4 m return with access panels, pipe runs and switch station')
 box(skin,0,431,1999,4000,852,3998,8)
 for j in range(4):
  x=-1500+j*1000
  if (j+idx)%3==0:folded(x,-64,2100,986,3620,paint,7)
  else:
   for k in range(3):
    box(skin,x,-36,718+k*1220,986,77,1207,5)
    for a in (-415,415):
     for z in [194,1237]:fasten(x+a,-76,z+k*1220)
 box(steel,0,-67,141,4000,234,282,5)
 for j in range(2+idx%3):
  u=-1620+j*257
  rod(accent if j==0 else zinc,(u,-241,0),(u,-241,3960),86,24)
  for z in range(273,3880,835):
   rod(steel,(u,-241,z),(u,-241,z+79),107,24)
   box(iron,u,-139,z+36,135,228,103,3)
 for j in range(1+idx%2):fin(768,-187,3010-j*866,1710,749,tin,9)
 box(steel,817,-186,1294,1218,307,970,9)
 box(paint,817,-352,1294,1159,73,895,6)
 title(bone,817,-395,1567,'E   /   '+tag,160)
 dial(562,-390,1208,139,bone);fin(1042,-423,1192,413,297,steel,6)
 for u in [490,605,950]:rod(iron,(u,-196,0),(u,-196,850),33)
 box(zinc,0,-37,3965,4000,594,70,4);end()
 exec(compile((P/'identity.py').read_text(),'identity','exec'))
arrange()
(P/'records/assets.json').write_text(json.dumps(catalog,indent=1))
bpy.data.libraries.write(str(P/'Industrial-Kit.blend'),{bpy.data.collections[k] for k in catalog},fake_user=True,compress=True)
