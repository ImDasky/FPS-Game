"""Blender 4.3 authoring preview for the synthetic bay. Run in a fresh background process."""
import bpy,sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector
root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if '--negative-control' not in sys.argv:raise RuntimeError('Legacy box fixture. Use --negative-control after the folder for a rejection test. Use ../brick for physical relief.')
dst=root/'Depot-03.blend'
if dst.exists():raise RuntimeError('Use a fresh output directory')
def read(f):return json.loads((root/f).read_text())
for f,h in read('manifest.json')['checksums'].items():
    if hashlib.sha256((root/f).read_bytes()).hexdigest()!=h:raise RuntimeError('changed '+f)
s=read('geometry.json')
W,H=[v/1000 for v in s['size_mm']]
L,R,T=[v/1000 for v in s['clear_mm']]
mid=(L+R)/2
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC'
def link(ob):sc.collection.objects.link(ob);return ob
def mat(name,col,metal=0.,rough=.68,signal=False,grain=64):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
    nodes=m.node_tree.nodes;wire=m.node_tree.links.new;b=nodes.get('Principled BSDF')
    b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    b.location=(640,180);nodes.get('Material Output').location=(950,180)
    def node(kind,x,y):
        n=nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    coord=node('TexCoord',-1200,50)
    n=node('TexNoise',-840,100)
    wire(coord.outputs['Object'],n.inputs[0]);n.inputs['Scale'].default_value=grain;n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.72
    ramp=node('ValToRGB',-550,230)
    ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[1].position=.82
    for el,k in zip(ramp.color_ramp.elements,[.42,1.38]):el.color=(*(a*k for a in col),1)
    wire(n.outputs[0],ramp.inputs[0]);output=ramp.outputs[0]
    if signal or name=='Slab':
        clouds=node('TexNoise',-890,610);wire(coord.outputs['Object'],clouds.inputs[0])
        clouds.inputs['Scale'].default_value=3.9;clouds.inputs['Detail'].default_value=8.;clouds.inputs['Roughness'].default_value=.75
        tr=node('ValToRGB',-625,620);wire(clouds.outputs[0],tr.inputs[0])
        tr.color_ramp.elements[0].position=.32;tr.color_ramp.elements[0].color=(.32,.285,.245,1)
        tr.color_ramp.elements[1].position=.64;tr.color_ramp.elements[1].color=(1.,1.,.98,1)
        mul=node('MixRGB',-298,620);mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.78
        wire(output,mul.inputs[1]);wire(tr.outputs[0],mul.inputs[2]);output=mul.outputs[0]
    b0=node('Bump',-430,-100)
    b0.inputs['Strength'].default_value=.48;b0.inputs['Distance'].default_value=.0014 if not metal else .00046
    wire(n.outputs[0],b0.inputs['Height']);normal=b0.outputs[0]
    if signal:
        def sample(label,x):
            t=node('TexImage',x,-510);t.image=atlas[label];t.extension='CLIP';wire(coord.outputs['UV'],t.inputs[0]);return t.outputs[0]
        shade=node('MixRGB',-120,330);shade.blend_type='MULTIPLY'
        shade.inputs[2].default_value=(.21,.17,.125,1)
        wire(sample('stain',-1000),shade.inputs[0]);wire(output,shade.inputs[1]);output=shade.outputs[0]
        fresh=node('MixRGB',185,340);fresh.inputs[2].default_value=(.40,.19,.082,1)
        wire(sample('exposure',-675),fresh.inputs[0]);wire(output,fresh.inputs[1]);output=fresh.outputs[0]
        bump=node('Bump',220,0);bump.invert=True;bump.inputs['Strength'].default_value=.88;bump.inputs['Distance'].default_value=.006
        wire(sample('cut',-340),bump.inputs['Height']);wire(normal,bump.inputs['Normal']);normal=bump.outputs[0]
    wire(output,b.inputs['Base Color']);wire(normal,b.inputs['Normal'])
    return m
atlas={}
for k in ['stain','exposure','cut']:
    img=bpy.data.images.load(str(root/(k+'.png')));img.colorspace_settings.name='Non-Color';img.pack();atlas[k]=img
iron=mat('Blue iron',(.044,.068,.078),.52,.45)
edge=mat('Dull zinc',(.19,.208,.202),.72,.37)
teal=mat('Bottle green enamel',(.036,.16,.145),.21,.44)
stripe=mat('Oxide gold',(.88,.329,.036),.19,.50)
ink=mat('Deep slate',(.018,.029,.033),.22)
white=mat('Chalk lettering',(.88,.836,.66))
mortar=mat('Cement',(.21,.19,.15),grain=125)
concrete=mat('Cast edge',(.26,.26,.24),grain=22)
ground=mat('Slab',(.16,.17,.175),grain=24)
floor=mat('Studio floor',(.042,.065,.079),grain=1)
lamp=mat('Work light',(.81,.65,.32))
sh=lamp.node_tree.nodes.get('Principled BSDF')
sh.inputs['Emission Color'].default_value=(1,.76,.43,1)
sh.inputs['Emission Strength'].default_value=4
def newmesh(name,verts,faces,mats,inds=None,bevel=0):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
    ob=link(bpy.data.objects.new(name,data))
    for m in mats:data.materials.append(m)
    if inds is not None:
        for face,ix in zip(data.polygons,inds):face.material_index=ix
    if bevel:
        mod=ob.modifiers.new('Edge treatment','BEVEL');mod.width=bevel;mod.segments=2;mod.harden_normals=True
    return ob
def rect(v,f,x,y,z,w,d,h):
    i=len(v)
    v.extend((x+a*w,y+b*d,z+c*h) for a,b,c in [(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)])
    f.extend(tuple(i+j for j in group) for group in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def box(name,x,y,z,w,d,h,m,bev=.002):
    v=[];f=[];rect(v,f,x,y,z,w,d,h);return newmesh(name,v,f,[m],bevel=bev)
def pole(name,A,B,r,m,seg=16):
    a,b=Vector(A),Vector(B)
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=(a-b).length,location=(a+b)/2)
    ob=bpy.context.object;ob.name=name;ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();ob.data.materials.append(m)
    return ob
def label(name,text,x,y,z,size,m):
    data=bpy.data.curves.new(name,'FONT');data.body=text;data.align_x='CENTER';data.align_y='CENTER';data.size=size;data.extrude=.001
    ob=link(bpy.data.objects.new(name,data));ob.location=(x,y,z);ob.rotation_euler[0]=math.pi/2;data.materials.append(m)
    return ob
# The three backing slabs define the test opening.
for i,b in enumerate(s['slabs_xz']):
    x,z,x1,z1=[a/1000 for a in b]
    box('Mortar backing %d'%i,x,.018,z,x1-x,.202,z1-z,mortar,.001)
palette=[]
for i,k in enumerate([.73,.81,.87,.92,1.,1.05,1.11,1.17,1.26]):
    palette.append(mat('Fired clay %02d'%i,(.336*k,.119*k**1.5,.055*k**2),signal=True,grain=90))
for i,k in enumerate([.76,.95,1.06]):palette.append(mat('Painted clay %d'%i,(.035*k,.125*k,.129*k),signal=True))
palette.append(mat('Boundary stripe',(.68,.482,.231),signal=True))
verts=[];faces=[];idx=[]
for cell in s['brick_faces']:
    x,z,x1,z1=[a/1000 for a in cell['rect_mm']];y=cell['setback_mm']/1000
    rect(verts,faces,x,y,z,x1-x,.02-y,z1-z)
    ix=cell['tone'] if z>.90 else (12 if z>.8 else 9+cell['tone']%3)
    idx.extend([ix]*6)
ob=newmesh('Unit shells • linked color and relief',verts,faces,palette,idx,.0032)
uv=ob.data.uv_layers.new(name='FacadeXZ')
for f in ob.data.polygons:
    for loop in f.loop_indices:
        v=ob.data.vertices[ob.data.loops[loop].vertex_index].co
        uv.data[loop].uv=(v.x/W,v.z/H) if f.normal.y<-.99 else (-2,-2)
# Handed assembly rules. Every solid trim is outside the opening.
for sign,u in [(-1,L),(1,R)]:
    x=u-.085 if sign<0 else u
    box('Jamb',x,-.068,0,.085,.29,T,iron,.006)
    box('Return seam',x+.027,-.081,0,.028,.016,T,edge)
    x=L-.25 if sign<0 else R+.12
    box('Impact rail',x,-.115,0,.13,.125,1.08,stripe,.011)
    for z in [.10,.45,.80]:
        box('Dark band',x-.002,-.118,z,.134,.131,.135,ink,.005)
        for q in [.028,.102]:pole('Anchor',(x+q,-.123,z+.067),(x+q,-.115,z+.067),.010,edge,6)
    box('Rail foot',x-.042,-.162,0,.214,.17,.082,iron,.007)
    for z in [.13,.8,1.45,2.25]:
        pole('Rivet',(u+sign*.044,-.09,z),(u+sign*.044,-.077,z),.008,edge,8)
box('Lintel',L-.20,-.074,T,R-L+.4,.323,.19,iron,.009)
for z in [T+.005,T+.162]:box('Lintel flange',L-.23,-.103,z,R-L+.46,.36,.026,edge,.004)
for i in range(12):
    x=L-.134+(R-L+.268)*i/11
    pole('Bolt',(x,-.088,T+.092),(x,-.071,T+.092),.014,edge,6)
box('Cap',-.04,-.058,H-.06,W+.08,.329,.087,iron,.009)
box('Drip edge',-.044,-.072,H+.026,W+.088,.357,.025,edge,.004)
for x in (L-.20,R+.16):
    box('Awning bracket',x,-.351,T+.32,.047,.376,.054,iron)
    pole('Brace',(x+.023,-.03,T+.18),(x+.023,-.31,T+.35),.017,iron)
box('Weather hood',L-.275,-.411,T+.369,R-L+.55,.45,.043,teal,.008)
box('Front hem',L-.28,-.423,T+.334,R-L+.56,.02,.076,iron)
box('Strip light case',mid-.54,-.208,T+.276,1.08,.101,.066,ink,.007)
box('Diffuser',mid-.489,-.215,T+.28,.978,.054,.034,lamp,.004)
# Fixed-format graphic plate remains within the right-hand wing.
p=R+(W-R)*.58
box('Bay plaque',p-.344,-.054,1.56,.688,.055,.65,iron,.009)
box('Enamel',p-.327,-.061,1.576,.654,.009,.619,teal,.003)
label('Bay code','03',p,-.067,1.947,.449,white)
label('Service ID','D E P O T',p,-.067,1.679,.079,white)
for a in (-.303,.303):
    for z in [1.60,2.17]:pole('Fixing',(p+a,-.067,z),(p+a,-.055,z),.008,edge,8)
for x in [.135,.24]:
    pole('Feed pipe',(x,-.072,.08),(x,-.072,H-.06),.035,edge)
    for z in (.21,1.25,2.44,H-.17):
        box('Bracket',x-.058,-.076,z-.019,.116,.096,.038,iron)
        pole('Collar',(x,-.072,z-.024),(x,-.072,z+.024),.044,iron)
b=.44
box('Cabinet',b,-.174,1.19,.316,.18,.555,iron,.011)
box('Cabinet door',b+.011,-.188,1.202,.294,.022,.53,edge,.007)
box('Safety tag',b+.066,-.192,1.53,.177,.005,.089,stripe)
label('Supply marking','  400 V  ',b+.153,-.197,1.573,.041,ink)
box('Meter window',b+.059,-.196,1.648,.196,.019,.047,ink)
box('Meter glass',b+.068,-.198,1.654,.16,.005,.032,teal)
for x in (b+.026,b+.286):
    for z in (1.22,1.708):pole('Cabinet screw',(x,-.195,z),(x,-.18,z),.007,edge,8)
for i in range(6):box('Vent',b+.05,-.197,1.26+i*.025,.218,.012,.009,ink)
for x in (b+.078,b+.194):
    pole('Conduit',(x,-.08,0),(x,-.08,1.2),.023,iron)
# Presentation base has no gameplay function.
box('Plinth',-.17,-1.23,-.175,W+.34,2.3,.17,ground,.019)
for x in (.10,L-.26,R+.20,W-.16):
    box('Bay marking',x,-1.22,-.005,.058,.96,.003,stripe,0)
for x in (L,R):box('Saw joint',x,-1.222,-.005,.008,2.285,.002,ink,0)
box('Threshold',L,-.15,-.005,R-L,.46,.005,edge,0)
for i in range(8):box('Ridge',L+.01,-.11+i*.049,-.0008,R-L-.02,.008,.0008,ink,0)
box('Studio ground',-100,-100,-.216,200,200,.04,floor,0)
# Test the evaluated geometry at the aperture, including trim on the front plane.
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
tested=0
for raw in list(sc.objects):
    o=raw.evaluated_get(dg)
    corners=[o.matrix_world@Vector(v) for v in o.bound_box]
    xx=[p.x for p in corners]; zz=[p.z for p in corners]
    if raw==ob:
        for cell in s['brick_faces']:
            x,z,xx1,zz1=[a/1000 for a in cell['rect_mm']]
            assert xx1<=L or x>=R or z>=T
    elif max(zz)>.00001 and min(zz)<T-.00001 and max(xx)>L+.00001 and min(xx)<R-.00001:raise RuntimeError('Aperture intrusion '+raw.name)
    tested+=1
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(W*.5+3.08,-10,4.38))
cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=max(W+1.86,H*1.67+.72);aim(cam,(W/2,-.05,H*.457));sc.camera=cam
for pos,power,size,color in [((-.9,-3.6,6.3),780,3.0,(1,.84,.65)),((W+2.3,-2.5,3.9),420,4.6,(.67,.84,1)),((W*.4,2.8,5.6),960,3.2,(.69,.85,1)),((mid,-.15,T+.24),12,.8,(1,.64,.26))]:
    bpy.ops.object.light_add(type='AREA',location=pos);a=bpy.context.object;a.data.energy=power;a.data.size=size;a.data.color=color
    aim(a,(W*.5,0,1) if power!=12 else (mid,0,0))
sc.world=bpy.data.worlds.new('ambient');sc.world.color=(.22,.26,.31)
sc.render.engine='CYCLES';sc.cycles.samples=116;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3
sc.render.resolution_x=1440;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
sc.render.filepath='//Depot-03.png';sc.render.image_settings.file_format='PNG'
sc.view_settings.look='AgX - Medium High Contrast'
bpy.ops.object.select_all(action='DESELECT')
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL';a.spaces.active.overlay.show_overlays=False
(root/'stage-report.json').write_text(json.dumps(dict(version=bpy.app.version_string,objects_checked=tested,brick_rectangles=len(s['brick_faces']),clear_width_mm=round((R-L)*1000),clear_height_mm=round(T*1000),status='Envelope checked on object bounds and source brick rectangles. No engine collision tested.'),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
bpy.ops.render.render(write_still=True)
