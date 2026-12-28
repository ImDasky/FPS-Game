"""Genuine matched area-light moves, gray controls and registered mask, using actual serialized Godot geometry.
The neutral lightbox is not a map. A change in lighting while dry and wet surfaces remain fixed is an optical diagnostic."""
import sys,json,hashlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];r1=Path(args[0]).resolve();sf=r1/'source/render_measured_rain.py';assert hashlib.sha256(sf.read_bytes()).hexdigest()==json.loads((r1/'evidence/native-and-first-six-frames.json').read_text())['files']['source/render_measured_rain.py']['sha256'];saved=list(args);sys.argv=[sys.argv[0],'--',*args[1:4]]
s=sf.read_text().split('frames=[]')[0].replace("host/'Map001/Materials/K-ASPHALT-002'","host/'Map001/Materials/K-ASPHALT-002-R2'").replace("else T/'TEX_URB_Asphalt_Dry_001_NormalGL.png'","else D/'Serein_BedOpticalGL.png'")
anchor="l.new(nm.outputs['Normal'],b.inputs['Normal']);return m";assert anchor in s
s=s.replace(anchor,'''
 if wet:
  split=n.new('ShaderNodeSeparateColor');l.new(tex(D/'Serein_RainRetention.png','Non-Color'),split.inputs[0]);w=n.new('ShaderNodeMapRange');w.interpolation_type='SMOOTHSTEP';w.clamp=True;w.inputs['From Min'].default_value=.92;w.inputs['From Max'].default_value=1.;l.new(split.outputs['Red'],w.inputs['Value']);inv=n.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1.;l.new(w.outputs['Result'],inv.inputs[1]);q=n.new('ShaderNodeVectorMath');q.operation='SCALE';l.new(nm.outputs['Normal'],q.inputs[0]);l.new(inv.outputs[0],q.inputs['Scale']);up=n.new('ShaderNodeCombineXYZ');l.new(w.outputs['Result'],up.inputs['Z']);ut=n.new('ShaderNodeVectorMath');ut.operation='ADD';l.new(q.outputs['Vector'],ut.inputs[0]);l.new(up.outputs['Vector'],ut.inputs[1]);un=n.new('ShaderNodeVectorMath');un.operation='NORMALIZE';l.new(ut.outputs['Vector'],un.inputs[0]);l.new(un.outputs['Vector'],b.inputs['Normal'])
 else:l.new(nm.outputs['Normal'],b.inputs['Normal'])
 return m''')
exec(compile(s,str(sf),'exec'),globals())
# Actual negative-fill card opposite the white area light, physically reflected by the optical surface.
def sheet():
 m=bpy.data.meshes.new('Studio negative-fill card mesh');m.from_pydata([(-.245,-.31,0),(.245,-.31,0),(.245,.31,0),(-.245,.31,0)],[],[(0,1,2,3)]);m.update();ob=bpy.data.objects.new('Movable charcoal reflection card for inspection only',m);sc.collection.objects.link(ob);m.materials.append(simple('Dark matte card',(.008,.011,.014),.97));ob.visible_camera=False;return ob
dark=sheet();sc.view_settings.exposure=-.52
def placement(side):
 L=side=='left';key.location=(-.085 if L else .59,-.86,.395);key.data.size=.49;key.data.size_y=.58;key.data.energy=6.8;point(key,(.214,-.24,0))
 dark.location=(.55 if L else -.105,-.8,.385);dark.rotation_euler=(Vector((.214,-.24,0))-dark.location).to_track_quat('Z','Y').to_euler()
 fill.data.energy=10.;fill.data.color=(.9,.94,1.);rim.data.energy=4.5;rim.data.color=(.91,.92,1.);world.inputs[1].default_value=.19
def mk_debug():
 m=bpy.data.materials.new('Registered wet coverage and exact surface domain');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;root=n.get('Material Output');im=n.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(host/'Map001/Materials/K-ASPHALT-002-R2/Serein_RainRetention.png'),check_existing=True);im.image.colorspace_settings.name='Non-Color';se=n.new('ShaderNodeSeparateColor');l.new(im.outputs[0],se.inputs[0]);co=n.new('ShaderNodeCombineColor');co.inputs['Green'].default_value=1;co.inputs['Blue'].default_value=0;l.new(se.outputs['Red'],co.inputs['Red']);em=n.new('ShaderNodeEmission');l.new(co.outputs[0],em.inputs[0]);l.new(em.outputs[0],root.inputs['Surface']);return m
debug=mk_debug();black=simple('zero debug side',(.0,.0,.0),1.);frames=[]
def take(name,tag,side,flavor,close):
 placement(side)
 for (k,ss),ob in mesh.items():
  ob.hide_render=k!=tag
  ob.data.materials[0]=(black if ss else debug) if flavor=='mask' else clay if flavor=='clay' else cut if ss else mats[k]
 if flavor=='clay':key.data.energy=5.;fill.data.energy=1.4;rim.data.energy=18.;world.inputs[1].default_value=.17
 if close:
  aim=(.165,-.277,-.002);pos=(.114,-.032,.084);cd.lens=51.;sc.render.resolution_x=790;sc.render.resolution_y=514
 else:aim=(.218,-.205,0.);pos=(.19,.386,.342);cd.lens=47;sc.render.resolution_x=848;sc.render.resolution_y=530
 cam.location=pos;point(cam,aim)
 ismask=flavor=='mask';sc.view_settings.view_transform='Raw' if ismask else 'AgX';sc.view_settings.exposure=0. if ismask else -.52;sc.render.film_transparent=ismask;sc.render.image_settings.color_mode='RGBA' if ismask else 'RGB';sc.cycles.samples=4 if ismask else 56;sc.cycles.adaptive_threshold=.02
 dest=out/(name+'.png');sc.render.filepath=str(dest);bpy.ops.render.render(write_still=True);frames.append({'name':dest.name,'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'native':tag,'studio_light_side':side,'mode':flavor,'camera':list(pos),'target':list(aim),'key_real_position':list(key.location),'card_real_position':list(dark.location),'native_mesh_loaded':proof['mesh'][tag]['mesh']})
 (out/'actual-r2-studio.json').write_text(json.dumps({'renderer':bpy.app.version_string+' Cycles CPU using genuine native R2 capture arrays. No Godot game/GPU, map reflection or performance claim.','studio':'A .49x.58m 6.8W studio aperture and a separate physically modeled charcoal card exchange sides. Fixed fill, camera, exposure and actual materials across two folded light conditions. Mask red=authored optical coverage, green=actual material domain.','source_vertex_transfers':nerr,'frames':frames},indent=2)+'\n');print(name,flush=True)
for spec in [('01-wet-left-window','WetNear','left','pbr',False),('02-dry-left-window','ExposedBed','left','pbr',False),('03-wet-right-window','WetNear','right','pbr',False),('04-dry-right-window','ExposedBed','right','pbr',False),('05-wet-geometry-shallow','WetNear','left','clay',True),('06-exposed-geometry-shallow','ExposedBed','left','clay',True),('07-registered-wet-region','WetNear','left','mask',False),('08-wet-at-first-person-distance','WetNear','right','pbr',True),('09-unfilled-at-first-person-distance','ExposedBed','right','pbr',True)]:take(*spec)
