"""Blender 4.3+, exact Godot surface readback. NO fresh shape made for the photographed shoe.
Usage: blender -b --threads 4 -P source/render_cpu.py -- ROOT
Requires native receipt/Near.mesh.json plus the canonical prepared four-map Godot host.
"""
import bpy,json,sys,math,os
from pathlib import Path
from mathutils import Vector
P=Path(sys.argv[sys.argv.index('--')+1]).resolve()
D=json.loads((P/'receipt/Near.mesh.json').read_text())
def empty():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,col,rough=.75):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1)
    m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m
def cast():
    m=mat('K-CONCRETE-001 | original shared 1.4 m cast finish',(.35,.30,.23)); nt=m.node_tree;b=nt.nodes['Principled BSDF']
    def tex(k,mode):
        im=bpy.data.images.load(str(P/'native-clean/textures'/('TEX_URB_Concrete_Cast_001_'+k+'.png')),check_existing=True);im.colorspace_settings.name=mode
        nd=nt.nodes.new('ShaderNodeTexImage');nd.image=im;return nd.outputs['Color']
    bc=tex('BaseColor','sRGB');rough=tex('Roughness','Non-Color');ao=tex('AO','Non-Color')
    norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=1;nt.links.new(tex('NormalGL','Non-Color'),norm.inputs['Color'])
    # Mild ambient occlusion affects the colour in companion inspection only; Graphical
    # parity to Godot requires real rendered pixel comparison and is not asserted here.
    mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.18;nt.links.new(bc,mx.inputs[1]);nt.links.new(ao,mx.inputs[2])
    nt.links.new(mx.outputs[0],b.inputs['Base Color']);nt.links.new(rough,b.inputs['Roughness']);nt.links.new(norm.outputs['Normal'],b.inputs['Normal'])
    return m
def g(v):return v[0],-v[2],v[1]
def shoe():
    tri=D['indices']; faces=[(tri[i],tri[i+2],tri[i+1]) for i in range(0,len(tri),3)]
    mesh=bpy.data.meshes.new('native vertex/normal/UV readback');mesh.from_pydata([g(v) for v in D['verts']],[],faces);mesh.update()
    layer=mesh.uv_layers.new(name='NativeUV')
    for lp in mesh.loops:
        uv=D['uv'][lp.vertex_index];layer.data[lp.index].uv=(uv[0],1-uv[1])
    for p in mesh.polygons:p.use_smooth=True
    mesh.normals_split_custom_set_from_vertices([g(v) for v in D['normals']]);mesh.update()
    ob=bpy.data.objects.new('A-ARCHITECTURAL_TRIM-001 • near • actual native array',mesh);bpy.context.collection.objects.link(ob);return ob
def cube(name,loc,size,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);return o
def area(name,xyz,watts,size,colour,targ):
    dat=bpy.data.lights.new(name,'AREA');dat.energy=watts;dat.shape='DISK';dat.size=size;dat.color=colour;o=bpy.data.objects.new(name,dat);bpy.context.collection.objects.link(o);o.location=xyz;o.rotation_euler=(Vector(targ)-o.location).to_track_quat('-Z','Y').to_euler();return o
def camera(xyz,target,lens):
    dat=bpy.data.cameras.new("matched test");o=bpy.data.objects.new("fixed inspection camera",dat);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o;o.location=xyz;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();dat.lens=lens;dat.clip_start=.02;return o
def render(s,name):
    s.render.filepath=str(P/'preview'/(name+'.png'));bpy.ops.render.render(write_still=True)
empty();s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=104;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=0;s.render.resolution_x=720;s.render.resolution_y=512;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('neutral studio environment');s.world.use_nodes=True;bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.66,.70,.75,1);bg.inputs[1].default_value=.23
source=shoe();concrete=cast();clay=mat('untextured inspection clay',(.38,.38,.38));floor_mat=mat('plain calibration floor',(.16,.16,.16));source.data.materials.append(concrete)
floor=cube('plain calibration floor',(0,0,-.055),(20,20,.11),floor_mat)
light=area('raking key',(-.48,-.45,.33),26,.30,(1.0,.92,.82),(0,-.08,.15));area('bounce',(.42,.14,.60),7,.48,(.78,.86,1.0),(0,-.08,.14))
cam=camera((.47,-.91,.49),(0,-.10,.155),43)
if '--extra' not in sys.argv: render(s,'01-finish')
source.data.materials[0]=clay
if '--extra' not in sys.argv: render(s,'02-clay')
source.hide_render=True;box=cube('flat negative | same extents', (0,-.121,.160),(.5,.242,.32),clay)
if '--extra' not in sys.argv: render(s,'03-flat-negative')
box.hide_render=True;source.hide_render=False
cam.location=(-.53,-.76,.24);cam.rotation_euler=(Vector((0,-.125,.14))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=43
light.location=(.47,-.40,.30);light.rotation_euler=(Vector((0,-.09,.13))-light.location).to_track_quat('-Z','Y').to_euler()
if '--extra' not in sys.argv: render(s,'04-opposed-clay')
source.data.materials[0]=concrete
if '--extra' not in sys.argv: render(s,'05-opposed-finish')

if '--extra' in sys.argv:
    # Topology photograph generated by Blender's actual wireframe node on the
    # exact evaluated triangles read from native. No wire lines painted over the PNG.
    wiremat=mat('native triangle topology',(.50,.53,.54));nt=wiremat.node_tree;nd=nt.nodes.new('ShaderNodeWireframe');nd.use_pixel_size=True;nd.inputs[0].default_value=.59
    mx=nt.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.49,.51,.53,1);mx.inputs[2].default_value=(.020,.032,.042,1);nt.links.new(nd.outputs[0],mx.inputs[0]);nt.links.new(mx.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    source.data.materials[0]=wiremat;render(s,'06-native-topology')
    source.data.materials[0]=concrete;source.location=(.75,.018,0)
    # Actual verified A-WALL002 V7 near GLB, rendered in common glTF orientation.
    # Calibration shaft and floor are test fixtures, NOT new inventory items.
    f=P/'native-clean/map001/architecture/A-WALL-002/A-WALL-002-Near.glb'
    bpy.ops.import_scene.gltf(filepath=str(f),import_pack_images=True)
    fc=mat('non-deliverable neutral test shaft',(.37,.35,.31),.83)
    shaft=cube('scale gauge only | future pilaster socket',(0.75,.018-.079,.32+.79),(.374,.158,1.58),fc)
    bevel=shaft.modifiers.new('3 mm gauge edge','BEVEL');bevel.width=.003;bevel.segments=3
    light.location=(-.3,-.7,.75);light.rotation_euler=(Vector((.75,-.06,.14))-light.location).to_track_quat('-Z','Y').to_euler();light.data.energy=60;light.data.size=.7
    cam.location=(1.36,-1.05,.61);cam.rotation_euler=(Vector((.74,-.05,.31))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=44
    render(s,'07-wall-fit')
    cam.location=(1.38,-1.02,1.58);cam.rotation_euler=(Vector((.71,-.04,.21))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=46
    render(s,'08-first-person-height')
