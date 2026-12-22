import bpy
for k in ['Foundry / stock','Shop / Foundry glass','Shop / Dispatch • glazing with deposited dust','Cast glass 0','Proof / concrete']:
 m=bpy.data.materials[k]
 print(k,[(n.name,[(i.name,i.links[0].from_node.name) for i in n.inputs if i.is_linked])for n in m.node_tree.nodes])
for n in ['Board','End board','Impact tube','Cooler','freight.Cargo','Enamel cladding','Upper shadow pocket','Bore shadow','Fan guard','Fan grill shadow','Monitor','Cast pier 0','Pier / return','freight.Back wall','freight.Wired glass']:
 o=bpy.context.scene.objects[n]
 print(n,len(o.data.vertices),o.data.users,list(o.dimensions),list(o.scale),o.parent,[m.type for m in o.modifiers])
