"""Fixture-bound reproducible study; exact original driver prefix creates geometry/materials/cameras.
blender -b -t 2 --python render_daylight.py -- <exact original photograph_kingswell_r2.py> <native export dir> <existing Godot host> <output dir> <WholeEye|BondEye> <overcast|directional> <beauty|clay>
No duplicated geometry/texture donor. All exact source bytes verified before loading. No Godot GPU equivalence or photometric lux claim.
"""
import sys,json,hashlib,math
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=sys.argv[sys.argv.index('--')+1:]; driver,native,host,output=map(Path,a[:4]);cam,rig,mode=a[4:];output.mkdir(parents=True,exist_ok=True)
loc=Path(__file__).resolve().parent; config=json.loads((loc/'lighting-rigs.json').read_text()); lock=json.loads((loc/'exact-input-lock.json').read_text()); common=config['common']; specs=config['rigs'][rig];assert cam in common['camera'] and mode in common['modes']
assert sha(driver)==lock['original_driver']['sha256']
for src,entries in ((native,lock['native_export']),(host,lock['godot_host_resources'])):
 for name,item in entries.items():
  p=src/name;assert p.stat().st_size==item['bytes'] and sha(p)==item['sha256'], p
# The existing driver exact prefix is executed without modifying its source. Only the original lighting/render tail is replaced.
code=driver.read_text(); marker="world=bpy.data.worlds.new('Outdoor horizon, no studio cards')"; assert code.count(marker)==1; prefix=code.split(marker,1)[0]; assert prefix.rstrip().endswith('scene.camera=co');oldsys=sys.argv[:];sys.argv=sys.argv[:sys.argv.index('--')+1]+list(map(str,[native,host,output,cam,common['samples_max'],mode]));exec(compile(prefix,str(driver),'exec'),globals());sys.argv=oldsys
# Prefix variables loaded from real native readback and fixed camera. All common rendering settings shared.
scene=bpy.context.scene;scene.view_settings.exposure=common['exposure_ev'];scene.view_settings.gamma=common['gamma'];scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=95;scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8';scene.render.resolution_x,scene.render.resolution_y=common['raster'];scene.render.resolution_percentage=100;scene.cycles.seed=common['seed'];scene.cycles.use_denoising=False
world=bpy.data.worlds.new('Study: physically broad sky '+rig);scene.world=world;world.use_nodes=True;n=world.node_tree.nodes;ln=world.node_tree.links;bg=n.get('Background');t=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');ln.new(t.outputs['Normal'],sp.inputs[0]);r=n.new('ShaderNodeValToRGB');r.color_ramp.interpolation='EASE';r.color_ramp.elements[0].position=0.;r.color_ramp.elements[0].color=(*specs['sky_horizon_rgb_linear'],1.);r.color_ramp.elements[1].position=1.;r.color_ramp.elements[1].color=(*specs['sky_zenith_rgb_linear'],1.);ln.new(sp.outputs['Z'],r.inputs[0]);ln.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=specs['sky_strength']
el,az=map(math.radians,(specs['sun_elevation_deg'],specs['sun_azimuth_deg_from_positive_z_toward_positive_x']));shaft=Vector((math.cos(el)*math.sin(az),math.sin(el),math.cos(el)*math.cos(az)));sun_to_scene=Bv(shaft)*-1
if specs['sun_energy']:
 sun=bpy.data.lights.new('Natural 15 degree sun','SUN');sun.energy=specs['sun_energy'];sun.color=specs['sun_rgb'];sun.angle=math.radians(specs['sun_diameter_deg']);sunob=bpy.data.objects.new('Study sun',sun);scene.collection.objects.link(sunob);sunob.rotation_euler=sun_to_scene.to_track_quat('-Z','Y').to_euler()
# Distinct physical evidence: camera samples ray-cast actual terrain/wall surface, then test same real geometry toward sun.
# Only actual corner masonry visible first hits and direct-facing surfaces; actual short occluders <=50mm are real geometric contact shadow, not texture.
if mode=='clay' and rig=='directional':
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();camera=scene.camera;ray_origin=camera.matrix_world.translation.copy();w,h=common['raster']; frame=camera.data.view_frame(scene=scene);xs=[x.x/(-x.z) for x in frame];ys=[x.y/(-x.z) for x in frame];towards=Bv(shaft).normalized();records=[]
 for yy in range(3,h,4):
  for xx in range(3,w,4):
   u=(xx+.5)/w;v=1.-(yy+.5)/h;dv=Vector((min(xs)+(max(xs)-min(xs))*u,min(ys)+(max(ys)-min(ys))*v,-1.));d=(camera.matrix_world.to_3x3()@dv).normalized();hit,pos,normal,index,obj,matrix=scene.ray_cast(deps,ray_origin,d,distance=30.)
   if not hit or not obj or not obj.name.startswith('Corner·Visual·'):continue
   cosine=float(normal.dot(towards)); occl=None
   if cosine>=.32:
    okay,spot,*rest=scene.ray_cast(deps,pos+normal*.0006,towards,distance=8.)
    if okay:occl=float((spot-pos).length)
   records.append([xx,yy,obj.name,round(cosine,5),None if occl is None else round(occl,7)])
 (output/(cam+'-physical-samples.json')).write_text(json.dumps({'schema':['x_px','y_px','native_node','sun_incidence_cosine','first_toward_sun_hit_m_or_null'],'spacing_px':4,'ray_eps_m':.0006,'classification':'direct-facing cos>=.32; actual occlusion 0.001<=distance<=.05m indicates geometric near-contact, >.05m architectural shadow; null visible direct sun','source_camera':info,'records':records},separators=(',',':'))+'\n')
img=output/(cam+'-'+rig+'-'+mode+'.jpg');scene.render.filepath=str(img);bpy.ops.render.render(write_still=True)
rec={'asset_id':'R-LIGHT-002','original_fixture':'A-CORNER-005 Kingswell R2 actual tested Godot receiving assembly, intact source; candidate whole art remains held','source_driver_sha256':lock['original_driver']['sha256'],'original_native_export_match':True,'native_geometry_manifest_sha256':sha(native/'native-geometry-manifest.json'),'source_placements':len(j['objects']),'distinct_native_surfaces':len(j['meshes']),'source_materials':len(j['materials']),'drawn_surface_placements':drawn,'visible_triangles':sum(j['meshes'][k]['tris'] for obj in j['objects'] for k,h in obj['parts']),'camera':info,'camera_name':cam,'rig':rig,'mode':mode,'settings':specs,'common':common,'Blender':bpy.app.version_string,'render_engine':'CPU Cycles; source geometry not a Godot GPU screenshot','jpeg_sha256':sha(img)}
(img.with_suffix('.json')).write_text(json.dumps(rec,indent=2)+'\n');print('ACTUAL_LIGHT_STUDY',img,sha(img),drawn,flush=True)
