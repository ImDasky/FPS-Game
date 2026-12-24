# Blender 4.3.2 CPU readback of the exact vertices/faces/finish masks exported
# by Godot, not a second hand-modelled hero asset. Detached proof-only stage.
import bpy, json, sys, pathlib, math, os
from mathutils import Vector
root=pathlib.Path(__file__).resolve().parents[1]; out=root/'evidence'/'r2';out.mkdir(exist_ok=True)
tex=pathlib.Path(os.environ['DGRATE_ASPHALT_MAP_DIR']).resolve()
g=json.loads((root/'runtime/native-mesh.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU'
scene.cycles.samples=48;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.025
scene.cycles.seed=18;scene.cycles.max_bounces=5;scene.render.resolution_x=800;scene.render.resolution_y=600;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
# Read native +Y-up as Blender +Z-up. Reversal corrects Godot clockwise winding.
cv=lambda p:(p[0],-p[2],p[1])
verts=[cv(p) for p in g['p']];idx=g['idx'];faces=[(idx[i],idx[i+2],idx[i+1]) for i in range(0,len(idx),3)]
def obj(name,vs,fs):
    m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
    o=bpy.data.objects.new(name,m);scene.collection.objects.link(o);return o
ins=obj('D-GRATE-002 actual Godot Mesh.readback',verts,faces)
for p in ins.data.polygons:p.use_smooth=True
ins.data.normals_split_custom_set_from_vertices([cv(p) for p in g['n']])
attr=ins.data.color_attributes.new(name='CastMasks',type='FLOAT_COLOR',domain='POINT')
for i,row in enumerate(g['c']): attr.data[i].color=(*row,1)
uv=ins.data.uv_layers.new(name='native-uv0')
for p in ins.data.polygons:
    for j in p.loop_indices: uv.data[j].uv = g['u'][ins.data.loops[j].vertex_index]
def pbr(name,col,rough,metal=0.):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    return m,bs,n,m.node_tree.links
cast,bs,n,l=pbr('Casts · native per-vertex finish',(.08,.09,.09),.62,.73)
a=n.new('ShaderNodeAttribute');a.attribute_name='CastMasks';sep=n.new('ShaderNodeSeparateColor');l.new(a.outputs['Color'],sep.inputs['Color'])
def mathop(op,x,y):
    t=n.new('ShaderNodeMath');t.operation=op
    if hasattr(x,'is_output'):l.new(x,t.inputs[0])
    else:t.inputs[0].default_value=x
    if hasattr(y,'is_output'):l.new(y,t.inputs[1])
    else:t.inputs[1].default_value=y
    return t.outputs[0]
def mix(f,c1,c2):
    o=n.new('ShaderNodeMixRGB');o.blend_type='MIX';l.new(f,o.inputs[0])
    for i,col in [(1,c1),(2,c2)]:
        if hasattr(col,'is_output'):l.new(col,o.inputs[i])
        else:o.inputs[i].default_value=(*col,1)
    return o.outputs[0]
pol,oxide0,t=sep.outputs['Red'],sep.outputs['Green'],sep.outputs['Blue']
mico=n.new('ShaderNodeTexImage');mico.image=bpy.data.images.load(str(root/'source/CastSkin_51mm.png'));mico.image.colorspace_settings.name='Non-Color';mico.extension='REPEAT'
uvnode=n.new('ShaderNodeTexCoord');vs=n.new('ShaderNodeVectorMath');vs.operation='SCALE';vs.inputs['Scale'].default_value=10.546875;l.new(uvnode.outputs['UV'],vs.inputs[0]);l.new(vs.outputs['Vector'],mico.inputs['Vector'])
channels=n.new('ShaderNodeSeparateColor');l.new(mico.outputs['Color'],channels.inputs[0]);rh=channels.outputs['Red'];rr=channels.outputs['Green'];ro=channels.outputs['Blue']
ox=mathop('MINIMUM',.94,mathop('MULTIPLY',oxide0,mathop('ADD',.61,mathop('MULTIPLY',.87,ro))))
mc=mix(pol,(.037,.049,.049),(.131,.151,.150));fc=mix(ox,mc,(.104,.052,.029))
az=n.new('ShaderNodeVectorMath');az.operation='SCALE';l.new(fc,az.inputs[0]);l.new(mathop('ADD',.84,mathop('MULTIPLY',t,.28)),az.inputs['Scale']);l.new(az.outputs[0],bs.inputs['Base Color'])
l.new(mathop('SUBTRACT',.86,mathop('MULTIPLY',ox,.64)),bs.inputs['Metallic'])
rg=mathop('ADD',mathop('SUBTRACT',.757,mathop('MULTIPLY',pol,.292)),mathop('ADD',mathop('MULTIPLY',ox,.155),mathop('MULTIPLY',mathop('SUBTRACT',rr,.52),.33)));l.new(rg,bs.inputs['Roughness'])
pore=n.new('ShaderNodeBump');pore.inputs['Strength'].default_value=1.0;pore.inputs['Distance'].default_value=.000170;l.new(rh,pore.inputs['Height']);l.new(pore.outputs['Normal'],bs.inputs['Normal'])
ins.data.materials.append(cast)
# Detached visual host: actual known CC0 Asphalt033 color/normal/roughness/AO
# at original 2.5m tile pitch. Only the decorative insert ships.
ash,bh,ns,lk=pbr('Reused ambientCG Asphalt033 CC0 original maps',(.085,.069,.051),.85)
def img(fn,non):
    q=ns.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(tex/fn));q.image.colorspace_settings.name='Non-Color' if non else 'sRGB';q.extension='REPEAT';return q.outputs['Color']
ac=img('TEX_URB_Asphalt_Dry_001_BaseColor.png',False);ar=img('TEX_URB_Asphalt_Dry_001_Roughness.png',True);an=img('TEX_URB_Asphalt_Dry_001_NormalGL.png',True);ao=img('TEX_URB_Asphalt_Dry_001_AO.png',True);normal=ns.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.75;lk.new(an,normal.inputs['Color']);lk.new(normal.outputs['Normal'],bh.inputs['Normal']);lk.new(ar,bh.inputs['Roughness'])
mul=ns.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.28;lk.new(ac,mul.inputs[1]);lk.new(ao,mul.inputs[2]);lk.new(mul.outputs[0],bh.inputs['Base Color'])
def rounded(a,r,steps=10):
    rxy=[]
    for k in range(4):
        center=((1 if k in [0,3] else -1)*(a-r),(1 if k in [0,1] else -1)*(a-r))
        for j in range(steps+1):
            ang=(k+j/steps)*math.pi*.5;rxy.append((center[0]+r*math.cos(ang),center[1]+r*math.sin(ang)))
    return rxy
bound=rounded(.2704,.0524);nsid=len(bound)
def stage(name,rings,material):
    vs=[];fs=[]
    for a,z in rings:
        for x,y in a:vs.append((x,y,z))
    for ring in range(len(rings)-1):
        for i in range(nsid):
            j=(i+1)%nsid;st=ring*nsid
            fs.append((st+i,st+j,st+nsid+j,st+nsid+i))
    ob=obj(name,vs,fs);ob.data.materials.append(material)
    uv=ob.data.uv_layers.new(name='2.5m documented Asphalt033 pitch')
    for p in ob.data.polygons:
        for j in p.loop_indices:
            co=ob.data.vertices[ob.data.loops[j].vertex_index].co;uv.data[j].uv=(co.x/2.5+.27,co.y/2.5+.31)
    return ob
asphalt=stage('Detached actual Asphalt033 contact fixture',[(rounded(1.25,.51),-.0012),(bound,-.0012),(bound,-.089)],ash)
pit,_,_,_=pbr('Neutral shaded test recess',(.049,.044,.037),.98)
floor=obj('Detached underside for real depth',[(-.272,-.272,-.079),(.272,-.272,-.079),(.272,.272,-.079),(-.272,.272,-.079)],[(0,1,2,3)]);floor.data.materials.append(pit)
clay,_,_,_=pbr('Neutral clay',(.29,.285,.273),.78)
wire,bw,nw,lw=pbr('Actual triangulation · wire inspection',(.4,.43,.42),.64)
wn=nw.new('ShaderNodeWireframe');wn.use_pixel_size=True;wn.inputs['Size'].default_value=.7
mx=nw.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.36,.39,.38,1);mx.inputs[2].default_value=(.021,.031,.030,1);lw.new(wn.outputs[0],mx.inputs[0]);lw.new(mx.outputs[0],bw.inputs['Base Color'])
collmat,_,_,_=pbr('Negative control: mask added only in diagnostic',(.19,.183,.173),.8)
filled=obj('Wrong fill: thin horizontal insert only in negative control',[(-.22,-.22,-.0043),(.22,-.22,-.0043),(.22,.22,-.0043),(-.22,.22,-.0043)],[(0,1,2,3)]);filled.data.materials.append(collmat);filled.hide_render=True
def aim(ob,target):ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,location,energy,size,color):
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size;data.color=color;o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=location;aim(o,(0,0,-.003));return o
key=light('Shallow soft daylight',(-.73,-.4,.78),38, .45,(1,.885,.75));fill=light('Cool canopy fill',(.37,.79,.88),27,.85,(.78,.88,1.0))
world=bpy.data.worlds.new('Neutral ambient');world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.62,.72,.82,1);bg.inputs[1].default_value=.28;scene.world=world
bpy.ops.object.camera_add();camera=bpy.context.object;scene.camera=camera;camera.data.type='ORTHO';camera.data.clip_start=.005;camera.data.clip_end=30
def shot(keyname,pos,tgt,span,material=None,filled_on=False):
    camera.data.ortho_scale=span;camera.location=pos;aim(camera,tgt);filled.hide_render=not filled_on;ins.material_slots[0].material=material or cast;asphalt.material_slots[0].material=clay if material==clay else ash
    scene.render.filepath=str(out/(keyname+'.png'));bpy.ops.render.render(write_still=True)
shots=[
('01-beauty',(.52,-.77,.70),(0.,.005,-.004),.88,None,False),
('02-alternate',(-.61,.70,.50),(.002,.003,-.002),.90,None,False),
('03-neutral-clay',(.45,-.67,.39),(.002,.004,-.007),.77,clay,False),
('04-identical-wrong-fill',(.45,-.67,.39),(.002,.004,-.007),.77,clay,True),
('05-native-topology',(.28,-.34,.76),(0.,.0,-.003),.78,wire,False),
('06-grazing-detail',(.36,-.45,.24),(.065,-.048,-.007),.35,None,False)]
for i,item in enumerate(shots):
    shot(*item)
# Shore scale specimen: half-metre physical comparison bar and 10-cm marks;
# it exists only in the detached proof scene, not in the shippable prefab.
def box(name,xyz,dims,mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.name=name;o.dimensions=dims;o.data.materials.append(mat);return o
dark,_,_,_=pbr('Scale charcoal',(.035,.039,.039),.7);ivory,_,_,_=pbr('Scale ivory',(.72,.69,.59),.73)
for j in range(5):box('proof 10cm scale block '+str(j),(-.2+j*.10,-.325,.006),(.10,.024,.005),ivory if j%2==0 else dark)
shot('07-half-metre-scale',(0,-.03,.96),(0.,-.035,-.002),.91)
(out/'render-readback.json').write_text(json.dumps({'origin':'exact Godot ArrayMesh positions/triangles/normals/vertex mask/UV from native validation; Blender CPU Cycles translated PBR inspection material, NOT an in-engine screen or target GPU capture','samples':48,'seed':18,'size':[800,600],'matched_clay_and_wrong_fill':True,'asphalt':'ambientCG Asphalt033 CC0 recovered original four maps; held only in proof; not delivered as part of fret','shots':[r[0] for r in shots]+['07-half-metre-scale'],'near_triangles':len(faces),'near_vertices':len(verts),'limits':'native 51.2mm microheight/roughness/oxidation texture translated into Blender at identical UV scale; renderer shader response is not guaranteed identical; no shader/device parity, in-map placement, target GPU budget or public-realm functionality inferred'},indent=2)+'\n')
