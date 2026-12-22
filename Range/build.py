"""Generate independent environment pieces and ten Blender scenes. Coordinates in mm."""
import bpy,sys,json,uuid,math,random
from pathlib import Path
P=Path(__file__).resolve().parent;W=P.parent/'Workshop'
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(compile((W/'common.py').read_text(),'common','exec'))
kit=(W/'kit.py').read_text()
exec(kit[kit.index('def beam'):kit.index('themes=')])
bpy.context.preferences.filepaths.save_version=0
from mathutils import Vector as V
from math import sqrt,exp,atan2
args=sys.argv[sys.argv.index('--')+1:]
def read(k):exec(compile((P/(k+'.py')).read_text(),k,'exec'),globals())
# hue, primary trim, stone, soil, leaf, structural width/depth/eave, opening, roof rise, lighting
sites=[
 ('Salt quay','CUSTOMS',teal,ochre,(.68,.546,.368),(.287,.229,.147),(.157,.21,.072),11600,8300,4360,2990,1750),
 ('Icebound','NORTH   PASS',red,cream,(.212,.158,.119),(.759,.847,.923),(.048,.105,.065),9800,10400,4350,2490,4080),
 ('Dry cistern','WELL   03',azure,cream,(.583,.278,.105),(.523,.29,.136),(.196,.264,.062),13500,9700,4650,3720,0),
 ('Green current','DYNAMO',teal,ochre,(.312,.083,.041),(.097,.092,.062),(.115,.24,.038),12500,13500,6330,3960,1800),
 ('High signal','RELAY   /   05',iron,red,(.287,.264,.223),(.152,.133,.101),(.268,.271,.089),11300,9900,3540,2840,0),
 ('Copper line','EAST   JUNCTION',green,cream,(.428,.127,.052),(.177,.144,.099),(.581,.158,.018),15600,8000,4750,2740,2110),
 ('Floodplain','INTAKE',green,ochre,(.371,.264,.124),(.079,.071,.042),(.067,.255,.041),10600,9900,4370,3070,2530),
 ('Ash court','KILN    8',rust,red,(.217,.089,.055),(.074,.063,.054),(.24,.182,.056),12200,11300,5350,3210,1410),
 ('Split ridge','MILL   /   9',ochre,iron,(.478,.253,.133),(.268,.157,.087),(.181,.24,.105),10900,12600,5390,3780,2270),
 ('Grass strip','HANGAR    10',navy,ochre,(.243,.245,.211),(.183,.151,.076),(.212,.303,.067),16800,14500,3200,10800,5130)]
with bpy.data.libraries.load(str(W/'Forge-Library.blend'),assets_only=True,link=False) as (src,dst):
 dst.collections=sorted(c for c in src.collections if c.endswith(('Landmark','Equipment')))
forge={o.name:o for o in dst.collections}
for c in dst.collections:c.asset_clear();c.use_fake_user=False
catalog={};manifest={};blocks={}
def newobj(n,d,fam):
 o=bpy.data.objects.new(tag+' / '+n,d);active.objects.link(o);return o
def asset(role,label):
 global active,key
 key=tag+' '+role+' • '+label
 active=bpy.data.collections.new(key);active.asset_mark()
 active.asset_data.description=place+' / '+label
 for t in (place,role,'Range'):active.asset_data.tags.new(t)
 blocks[tag,role]=active
 catalog[key]=dict(site=place,code=tag,role=role,label=label)
 group(role,label)
def end():
 flush()
 v=[o.matrix_world@V(p) for o in active.objects if o.type=='MESH' for p in o.bound_box]
 catalog[key].update(objects=len(active.objects),faces=sum(len(o.data.polygons) for o in active.objects if o.type=='MESH'),bounds=[[round(min(a)*1000),round(max(a)*1000)] for a in zip(*v)])
def putobj(n,d=None):
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);return o
def placeasset(role,x=0,y=0,z=0,a=0,size=1):
 c=blocks[tag,role] if type(role)==str else role
 o=putobj(c.name);o.instance_type='COLLECTION';o.instance_collection=c;o.location=V((x,y,z))*.001
 o.rotation_euler.z=a;o.scale=[size]*3 if type(size)!=tuple else size
 return o
def one(role):
 end();placeasset(role)
def multicolor(c,t):return tuple(min(.96,k*t) for k in c)
def strata(name,c,axis=(1,1,1),gloss=.68,grain=1):
 m,b=start(name);m.diffuse_color=(*c,1)
 p=scale(randompos(),axis)
 d=noise(2.7,6,p);q=noise(31,4,p);f=noise(374,2,p);pores=remap(f,.644,.74)
 colr=mix((*c,1),remap(mix(q,d,.62),.253,.726,.34,1.64),1,'MULTIPLY')
 colr=mix(colr,remap(f,.23,.75,.36,1.54),.84,'MULTIPLY')
 put(b.inputs[0],mix(colr,(.014,.012,.008,1),mult(.84,pores)))
 put(b.inputs['Normal'],bump(sub(f,pores),.0016*grain,.68,bump(q,.006*grain,.65,bump(d,.018*grain,.56))))
 put(b.inputs['Roughness'],remap(mix(q,f,.36),.31,.69,gloss-.251,gloss+.196))
 return m
def foliage(name,c):
 m,b=start(name);v=noise(31,3,randompos())
 color=mix((*c,1),remap(v,.26,.715,.48,1.462),1,'MULTIPLY')
 put(b.inputs[0],color);put(b.inputs['Roughness'],.59);put(b.inputs['Normal'],bump(v,.001,.42))
 out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
 put(out.inputs[0],node('MixShader',.31,b.outputs[0],node('BsdfTranslucent',color).outputs[0]).outputs[0])
 return m
snow=strata('Rime',(.785,.849,.93),grain=.35)
bark=strata('Bark',(.115,.061,.031),(3,3,.36))
wood=strata('Sawn grain',(.277,.141,.059),(.17,3.1,5.9),grain=.36)
post=strata('Post grain',(.161,.078,.027),(4,4,.16),grain=.42)
timber=strata('Plank grain',(.206,.096,.039),(4,.15,3),grain=.33)
mortar=strata('Bedding',(.162,.153,.131))
tile=strata('Fired tile',(.445,.102,.032),grain=.77)
wet=finish('Standing water',(.018,.067,.071),.18,.26,.11)
b=wet.node_tree.nodes.get('Principled BSDF')
put(b.inputs['Normal'],bump(noise(2.3,5,scale(pos,(.65,2.1,1))),.019,.5))
put(b.inputs['Roughness'],.129)
put(b.inputs['Coat Weight'],.9)
window=glass('Factory',(.80,.884,.895),.52,.065)
highlight=finish('Milk glass',(.734,.821,.898),.32,.07,.09,1.4)
def strip(m,p,q,r,t,N=7):
 a=V(p);v=V(q)-a
 if v.length<1.e-6:return
 u=v.orthogonal().normalized();w=v.normalized().cross(u)
 mesh(m,[a+v*k+(r if k==0 else t)*(u*cos(j*tau/N)+w*sin(j*tau/N)) for k in (0,1) for j in range(N)],[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
U=R.uniform;choose=R.choice
Z=V((0,0,1))
def polar(a,r=1,h=0):return V((cos(a)*r,sin(a)*r,h))
def stone(m,x,y,z,w,d,h,N=8):
 v=[];f=[];a0=U(0,6)
 fac=[U(.72,1.24) for _ in range(N)]
 for k,(r,top) in enumerate(((.75,-.52),(1,-.12),(.81,.284),(.53,.46))):
  for j in range(N):
   a=a0+j*tau/N;rr=r*fac[j]*U(.9,1.08)
   v.append((x+w*rr*cos(a),y+d*rr*sin(a),z+h*(top+U(-.109,.066))))
   if k:
    p=(k-1)*N+j;t=(k-1)*N+(j+1)%N
    f.extend([(p,t,t+N),(p,t+N,p+N)])
 mesh(m,v,f+[tuple(reversed(range(N))),tuple(range(N*3,N*4))])
def lighting(n,p,t,energy,colour,size):
 d=bpy.data.lights.new(n,'AREA');d.energy=energy;d.color=colour;d.shape='DISK';d.size=size
 return aim(n,d,p,t)
def aim(n,d,p,t):
 o=putobj(n,d);o.location=V(p)*.001;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();return o
for i,(place,sign,paint,accent,hue,earth,leaf,Wd,L,H,G,rise) in enumerate(sites):
 tag='%02d'%(i+1)
 if args and tag not in args:continue
 R.seed(49812+i*53);s=bpy.context.scene if not manifest else bpy.data.scenes.new(place)
 s.name=tag+' '+place;A=Wd/2;B=G/2;manifest[tag]=dict(place=place,width=Wd,depth=L,eave=H,clear=G,sign=sign)
 palette=[strata(tag+' Face '+str(j),multicolor(hue,t),(1.2,1.5,1.9)) for j,t in enumerate((.57,.8,1,1.11,1.25))]
 soil=strata(tag+' Earth',earth,(1,1.3,1),.43 if i in (3,6) else .76,1.84)
 rock=strata(tag+' Talus',multicolor(earth,.63),(1.3,1.3,3.2))
 greenleaf=[foliage(tag+' Blade '+str(j),multicolor(leaf,t)) for j,t in enumerate((.34,.74,1.16,1.7))]
 def val(seq):return seq[i]
 for module in ('botany','land','walls','rooms','landmarks','stage','bays'):read(module)
 print('Built',s.name,len(s.objects),flush=True)
arrange()
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
(P/'records/assets.json').write_text(json.dumps(catalog,indent=1))
(P/'records/sites.json').write_text(json.dumps(manifest,indent=1))
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Environments.blend'),compress=True)
