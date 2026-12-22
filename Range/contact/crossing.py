"""Fit the three 1 mm masters at the relay. No edits to the Range source."""
from pathlib import Path
import bpy,math
C=Path(__file__).resolve().parent
s=bpy.data.scenes['05 High signal'];bpy.context.window.scene=s
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
for c in bpy.data.collections:
 if c.asset_data:c.asset_clear();c.use_fake_user=False
s.name='Relay • Contact'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.outliner.orphans_purge(do_recursive=True)
exec((C.parents[1]/'Workshop/common.py').read_text())
def assembly(name):
 c=bpy.data.collections.new(name);c.asset_mark();c.asset_data.tags.new('Prototype')
 o=bpy.data.objects.new(name,None);o.instance_type='COLLECTION';o.instance_collection=c;s.collection.objects.link(o)
 return c,o
def newobj(n,d,fam):
 o=bpy.data.objects.new(fam+' • '+n,d);active.objects.link(o);return o
def install(kind,at,rot):
 with bpy.data.libraries.load(str(C/'plates'/(kind+'-patch.blend')),link=False) as (a,b):
  b.objects=[k for k in a.objects if k.startswith(kind+' •')]
 ob,=b.objects
 assert len(ob.data.polygons)==1080000
 active.objects.link(ob);ob.location=at;ob.rotation_euler=rot
 return ob
active,cover=assembly('Relay / Low screen')
cover.location=(1.47,-4.31,-.014)
install('cast',(-.8,-.203,-.985),(0,0,0))
install('plank',(.8,.203,-.985),(0,0,math.pi))
cement=finish('Bearing',(.161,.143,.12),.78,.02,.66)
group('01','Core and cap')
box(cement,0,0,646,1209,340,982,9)
box(iron,0,0,180,1260,468,96,9)
box(steel,0,0,1135,1290,474,64,8)
box(zinc,0,0,1170,1296,478,9,3)
for side in [-1,1]:
 x=side*609
 box(steel,x,0,594,81,456,1132,7)
 box(ochre,x+side*42,0,678,13,391,833,3)
 for z in [344,980]:
  for y in [-142,142]:
   rod(iron,(x+side*46,y,z),(x+side*54,y,z),31,24)
   rod(nickel,(x+side*51,y,z),(x+side*68,y,z),19,6)
 for face in [-1,1]:
  box(rust,x,face*229,682,93,9,872,2)
  for j in range(6):
   z=303+149*j
   rod(iron,(x,face*233,z),(x,face*238,z),19,24)
   rod(nickel,(x,face*238,z),(x,face*252,z),12,6)
group('02','Bearing shoes and anchors')
for x in (-464,464):
 box(iron,x,0,38,383,658,103,7)
 box(zinc,x,0,113,360,583,62,5)
 for y in [-274,274]:
  for u in [x-109,x+109]:
   rod(rust,(u,y,110),(u,y,152),32,24)
   rod(zinc,(u,y,152),(u,y,185),22,6)
   rod(steel,(u,y,185),(u,y,195),13,16)
group('03','End identifier')
for side in [-1,1]:
 x=side*660
 box(iron,x,0,740,16,291,309,3)
 title(bone,x+9*side,0,740,'05',173,math.pi/2*side)
flush()
active,verge=assembly('Relay / Wheel track and seed heads')
verge.location=(3.47,-5.54,-.054)
ground=install('rut',(-.8,-1.65,0),(-math.pi/2,0,0))
# Grade the receiving bed. Preserve the entire 1 mm sample and extend its edges into the soil.
def coord(j):
 p=ground.data.vertices[j].co;return Vector((p.x-.8,p.z-1.65,-p.y))*1000
host=max(next(o.instance_collection for o in s.objects if o.name.startswith('05 Terrain')).objects,key=lambda o:len(o.data.vertices))
for v in host.data.vertices:
 u=v.co-verge.location
 f=max(0,min(1,(.93-abs(u.x))/.31,(1.65-abs(u.y))/.81))
 if f:v.co.z+=(min(-.121,v.co.z)-v.co.z)*f
host.data.update()
from mathutils.bvhtree import BVHTree
bed=BVHTree.FromPolygons([p.co for p in host.data.vertices],[f.vertices[:] for f in host.data.polygons],all_triangles=True)
def bedlevel(x,y):return bed.ray_cast((x,y,2),(0,0,-1))[0].z
# Extend in the rut direction. Sample the actual receiving surface for the two run-outs.
group('04','Run-out')
soil=finish('Wet grit',(.149,.089,.049),.67,.01,.85)
for side in [-1,1]:
 pts=[];fs=[];uv=[]
 for j in range(151):
  w=j/150
  for k in range(301):
   x=k*4-600;y=side*(450+1320*w)
   shift=side*w*122+29*sin(w*5)*w
   v=coord(1201*(900 if side==1 else 0)+k*4)
   z=v.z
   if j:
    sample=coord(1201*round(450+side*(450-800*w))+k*4)
    z+=min(1,j/5)*(sample.z-z)
    z+=R.uniform(-1.8,1.8)
    fade=max(0,min(1,(w-.31-.047*sin(k/17)-.021*cos(k/4))*1.85))
    z+=(1000*(bedlevel(3.47+(x+shift)/1000,-5.54+y/1000)+.054)-45-z)*fade
   pts.append(((x+shift)*.001,y*.001,z*.001));uv.append((k/300,.5+side*(.5-.889*w)))
   if j*k:
    q=j*301+k
    face=(q-302,q-301,q,q-1);fs.append(face if side==1 else face[::-1])
 d=bpy.data.meshes.new('Runout');d.from_pydata(pts,[],fs);d.materials.append(ground.data.materials[0])
 layer=d.uv_layers.new();layer.data.foreach_set('uv',np.array(uv,dtype='f')[np.array(fs)].ravel())
 d.update();newobj('Tread return',d,'04')
# Bury the outside edges in irregular gravel shoulders.
for side in [-1,1]:
 pts=[];fs=[]
 for j in range(901):
  v=coord(j*1201+(1200 if side==1 else 0))
  for k in range(13):
   x=v.x+side*12*k
   pts.append((x,v.y,v.z-k*12+R.uniform(-2,2)*min(k,1)))
   if j*k:
    q=j*13+k;face=(q-14,q-13,q,q-1);fs.append(face if side==1 else face[::-1])
 mesh(soil,pts,fs)
flush()
for o in list(s.objects):
 if o.instance_collection and o.name.startswith(('05 Shrub','05 Accent','05 Groundcover','05 Rock')):
  u=o.location-verge.location
  if abs(u.x)<.96 and abs(u.y)<1.68:
   if abs(u.x)<.48: o.location.x=3.47+math.copysign(.68,u.x)
   o.location.z=bedlevel(o.location.x,o.location.y)-.021
group('05','Stem • sheath • blade • awn')
U=R.uniform;R.seed(449)
def grassmat(n,c):
 m,b=start(n);p=randompos();a=noise(48,4,p)
 v=mix((*c,1),remap(a,.24,.75,.41,1.39),1,'MULTIPLY')
 put(b.inputs[0],v);put(b.inputs['Roughness'],.57);put(b.inputs['Normal'],bump(noise(784,2,p),.00028,.46))
 out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
 put(out.inputs[0],node('MixShader',.31,b.outputs[0],node('BsdfTranslucent',v).outputs[0]).outputs[0])
 return m
leaves=[grassmat('Bent '+str(j),c) for j,c in enumerate([(.08,.084,.017),(.149,.184,.029),(.278,.273,.072),(.473,.297,.076),(.527,.392,.149)])]
Z=Vector((0,0,1))
def polar(a):return Vector((cos(a),sin(a),0))
def plant(p,a,h,l,w,m):
 v=[];f=[]
 for j in range(11):
  t=j/10;u=a+.37*t*t
  center=p+polar(u)*l*t*t+Z*h*(1.73*t-.87*t*t)
  width=w*(1.07-t)**.64*(.78+.22*sin(pi*t))
  bank=polar(u+pi/2)*width+Z*(.79*width*sin(4*t+a))
  v.extend([center-bank,center+polar(u)*width*.47,center+bank])
  if j:
   for k in (3*j-3,3*j-2):f.append((k,k+1,k+4,k+3))
 mesh(m,v,f)
for k in range(22):
 a=R.choice([-1,1]);u=600+round(a*U(289,543));v=R.randrange(34,866)
 root=coord(u+v*1201)-Z*13
 for j in range(24):
  theta=U(0,tau)
  plant(root,theta,U(62,257),U(29,185),U(2,8),R.choice(leaves[:4]))
 for j in range(3):
  a=U(0,tau);h=U(192,406);d=polar(a)*U(22,121)
  pts=[root+d*(q/8)**2+Z*h*q/8 for q in range(9)]
  line(leaves[1],pts,1.24,6)
  for t in range(16):
   p=pts[-1]+d*t*.014+Z*t*4
   plant(p,a+t*2.4,29,8,2.4,leaves[4])
   rod(leaves[3],p,p+Z*6+d*.014,1.1,5)
   rod(leaves[4],p,p+Z*U(26,56)+polar(a+t*2.4)*11,.39,4)
flush()
def view(name,p,t,lens):
 d=bpy.data.cameras.new(name);d.lens=lens;d.clip_start=.012;d.clip_end=260
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
fill=bpy.data.lights.new('Door spill','AREA');fill.energy=160;fill.shape='DISK';fill.size=3.1;fill.color=(1,.86,.68)
lamp=bpy.data.objects.new('Door spill',fill);s.collection.objects.link(lamp);lamp.location=(1.25,-1.481,2.179)
lamp.rotation_euler=(Vector((1.47,-4.1,.722))-lamp.location).to_track_quat('-Z','Y').to_euler()
s.camera=view('Standing',(1.46,-6.4,1.63),(.51,-.22,1.36),24)
view('Low',(1.46,-6.4,1.02),(.51,-.22,1.36),24)
view('Outer',(2.51,-5.53,1.112),(1.6,-4.49,.653),48)
view('Return',(.65,-2.78,1.04),(1.49,-4.18,.651),46)
view('Root',(3.12,-6.261,.38),(3.431,-5.51,.031),44)
view('Entry',(-.49,-8.42,1.63),(0,-.26,1.35),28)
view('Exit',(-.27,2.21,1.63),(.68,-5,.89),27)
view('Ground',(3.21,-6.863,1.63),(3.351,-5.45,.018),38)
view('Edge',(1.77,-4.89,.851),(1.45,-4.5,.7),59)
s.cycles.samples=14;s.render.resolution_x=1152;s.render.resolution_y=720
bpy.context.view_layer.update()
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.outliner.orphans_purge(do_recursive=True)
assert all(not ob.library for ob in bpy.data.objects)
bpy.ops.wm.save_as_mainfile(filepath=str(C/'Relay.blend'),compress=True)
