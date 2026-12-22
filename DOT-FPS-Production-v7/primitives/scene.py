"""Run in a fresh, background Blender session, e.g. see README."""
from pathlib import Path
import bpy,bmesh,math,sys,json
from mathutils import Vector
base=Path(sys.argv[sys.argv.index('--')+1]).resolve()
target=base/'Section-study.blend'
if target.exists():raise RuntimeError('Select a fresh build folder')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='MILLIMETERS'
def flat(name,color):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    shader=m.node_tree.nodes.get("Principled BSDF")
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=.71
    return m
body=flat('Diagnostic body',(.54,.57,.56))
edge=flat('Cut region • false color',(.76,.25,.067))
floor=flat('Stage',(.075,.095,.114))
manifest=json.loads((base/'manifest.json').read_text())
stats=[]
for k,rec in enumerate(manifest['meshes']):
    name=rec['id'];v=[];f=[]
    for line in (base/(name+'.obj')).read_text().splitlines():
        if line.startswith('v '):v.append(tuple(float(x)*.001 for x in line.split()[1:]))
        if line.startswith('f '):f.append(tuple(int(x)-1 for x in line.split()[1:]))
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f);m.update()
    if m.validate():raise ValueError('Blender repaired mesh')
    bm=bmesh.new();bm.from_mesh(m)
    vol=bm.calc_volume(signed=True)*1e9
    cnt=sum(not e.is_manifold for e in bm.edges)
    if cnt or vol<=0:raise ValueError('Mesh failed independent check')
    size=rec['extent_mm']
    cut=size[0]*size[1]*size[2]-vol
    if abs(cut-rec['removed_mm3'])>.1:raise ValueError('Blender volume mismatch')
    stats.append({'fixture':name,'open_or_nonmanifold_edges':cnt,'removed_mm3':cut})
    bm.free()
    ob=bpy.data.objects.new(name,m);scene.collection.objects.link(ob)
    ob.location=(-size[0]*.0005,(1-k)*.078-.03,0)
    ob['classification']='SYNTHETIC / TEST ONLY'
    m.materials.append(body);m.materials.append(edge)
    top=size[2]*.001
    for p in m.polygons:
        if p.normal.z>0 and p.center.z<top-1e-7:p.material_index=1
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-.00005))
bpy.context.object.name='Table';bpy.context.object.data.materials.append(floor)
def aim(o,t):
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(.125,-.44,.49))
cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=.30
cam.data.clip_start=.001
aim(cam,(0,-.003,.02));scene.camera=cam
for pos,pow,size in [((-.11,-.16,.30),2.5,.17),((.22,.17,.22),1.0,.14)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object;l.data.energy=pow;l.data.shape='DISK';l.data.size=size
    aim(l,(0,0,0))
scene.world=bpy.data.worlds.new('neutral');scene.world.color=(.13,.13,.13)
scene.render.engine='CYCLES';scene.cycles.samples=30;scene.cycles.use_denoising=False
scene.render.resolution_x=1024;scene.render.resolution_y=1024;scene.render.resolution_percentage=100
scene.render.filepath='//Section-study.png'
scene.render.image_settings.file_format='PNG'
bpy.ops.object.select_all(action='DESELECT')
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.shading.color_type='MATERIAL'
        a.spaces.active.overlay.show_overlays=False
(base/'blender-check.json').write_text(json.dumps({'version':bpy.app.version_string,'results':stats},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
bpy.ops.render.render(write_still=True)
