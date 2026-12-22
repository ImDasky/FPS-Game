import bpy,json
from mathutils import Vector
s=bpy.context.scene
out={}
for o in s.objects:
 if o.hide_render:continue
 points=[o.matrix_world@Vector(p)*1000 for p in o.bound_box]
 out[o.name]=[o.type, o.users_collection[0].name,[[round(fn(a),1) for a in zip(*points)] for fn in (min,max)], [m.name if m else '' for m in getattr(o.data,'materials',[])],getattr(o.data,'body','') if o.type=='FONT' else '',o.visible_camera]
json.dump(out,open('Refinement/records/bounds.json','w'))
for m in bpy.data.materials:
 if m.users and m.use_nodes:print(m.name,m.users,[n.type for n in m.node_tree.nodes if n.type in ['BSDF_PRINCIPLED','BSDF_GLASS','EMISSION','TEX_IMAGE','BSDF_TRANSPARENT','BSDF_GLOSSY']])
print('Lights',[(o.name,list(o.location),o.data.energy) for o in s.objects if o.type=='LIGHT'])
print(s.cycles.samples,s.cycles.max_bounces,s.view_settings.exposure,s.view_settings.look,s.render.resolution_percentage,s.camera.name)
