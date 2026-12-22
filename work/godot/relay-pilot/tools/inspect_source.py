import bpy
s=bpy.context.scene
for o in s.objects:
 c=o.instance_collection
 if c and c.name.startswith(('05 Facade','05 Shell','05 Interior','05 Approach','Relay / Low screen')):
  print('GROUP',c.name, 'offset',list(c.instance_offset),'placement',o.matrix_world)
  for q in c.objects:
   print(q.type,q.name,(len(q.data.vertices) if q.type=='MESH' else 0),[(p.name,list(p.diffuse_color[:3]),p.roughness) for p in q.data.materials if p][:3] if hasattr(q.data,'materials') else '')
