"""New detached visual host, not a road, collider, load rating or real drainage design."""
from pathlib import Path
import bpy,bmesh,json,hashlib,math
from mathutils import Vector
root=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
# Closed visual cassette with exact grade, 0.300m x 4.0m, and local metal datum.
# No inherited support geometry. Seat and invert are authored game geometry witness points.
loops=[(.15,2.0,0),(.0922,.2765,0),(.0922,.2765,-.046),(.055,.248,-.046),(.055,.248,-.116)]
verts=[]
for wx,wy,z in loops:verts.extend((.15+x*wx,2+y*wy,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)])
verts.extend((.15+x*.15,2+y*2,-.154) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)])
faces=[]
for k in range(4):
 for i in range(4):j=(i+1)%4;faces.append((k*4+i,k*4+j,(k+1)*4+j,(k+1)*4+i))
faces.append((16,17,18,19));faces.append((23,22,21,20))
for i in range(4):j=(i+1)%4;faces.append((i,20+i,20+j,j))
mesh=bpy.data.meshes.new('Closed new detached precast host');mesh.from_pydata(verts,[],faces);mesh.update();bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(mesh);bm.free()
uv=mesh.uv_layers.new(name='world metre UV')
for p in mesh.polygons:
 for li in p.loop_indices:
  c=mesh.vertices[mesh.loops[li].vertex_index].co
  uv.data[li].uv=(c.x/1.4,c.y/1.4) if abs(p.normal.z)>.5 else ((c.x if abs(p.normal.y)>.5 else c.y)/1.4,c.z/1.4)
host=bpy.data.objects.new('New 0.300x4 receiver',mesh);sc.collection.objects.link(host)
m=bpy.data.materials.new('Concrete040 verified shared host');m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];n=m.node_tree.nodes;l=m.node_tree.links;position=n.new('ShaderNodeNewGeometry');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=1/1.4;l.new(position.outputs['Position'],scale.inputs[0])
for role,target,space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(root/'production/textures'/f'TEX_URB_Concrete_Cast_001_{role}.png'));t.image.colorspace_settings.name=space;l.new(scale.outputs['Vector'],t.inputs['Vector']);t.extension='REPEAT'
 if role=='NormalGL':nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
 else:l.new(t.outputs['Color'],bs.inputs[target])
mesh.materials.append(m)
bpy.ops.object.select_all(action='DESELECT');host.select_set(True);bpy.context.view_layer.objects.active=host
bpy.ops.export_scene.gltf(filepath=str(root/'production/D-GRATE-001-New-Host.glb'),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_tangents=True,export_texcoords=True,export_normals=True)
# Import exact prior original metal separately; no geometry/material edits.
p=root/'production/G160-Metal-Original.glb';assert hashlib.sha256(p.read_bytes()).hexdigest()=='77b54684b0389d273b6e8c58fe856fe65495f709f279f875b71a8c9288f8b158';before=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(p));metal=[o for o in sc.objects if o not in before and o.type=='MESH'];assert len(metal)==2
for o in metal:o.location+=Vector((.15,2,0))
sc.view_layers[0].update();bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/D-GRATE-001-Editable-Host-and-Original-Metal.blend'))
# Actual geometry ray tests using evaluated Blender mesh local coordinates.
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get();bv={o.name:BVHTree.FromObject(o,dg) for o in [host]+metal}
def hit(o,x,y,direction=-1,start=.2):
 inv=o.matrix_world.inverted();v=inv@Vector((x,y,start));vv=inv.to_3x3()@Vector((0,0,direction));co,n,i,dist=bv[o.name].ray_cast(v,vv,2)
 return None if co is None else (o.matrix_world@co).z
manifest=json.loads((root/'donor/manifest.json').read_text());open_rows=[]
for row in manifest['actual_aperture_rays']:
 x,y=row['xy_m'];x+=.15;y+=2
 vals=[hit(o,x,y) for o in [host]+metal]; vals=[v for v in vals if v is not None];assert vals and abs(max(vals)+.116)<.00001,(x,y,vals);open_rows.append(max(vals))
ring=next(o for o in metal if 'ring' in o.name.lower());seats=[]
for i in [-1,1]:
 for y in [-.24,-.12,0,.12,.24]:
  x=.15+i*.081; yy=2+y;lo=hit(ring,x,yy,1,-.2);hi=hit(host,x,yy,-1,.2);assert lo is not None and hi is not None;assert abs(lo-hi)<.00001,(x,yy,lo,hi);seats.append(lo-hi)
 for x0 in [-.05,-.025,0,.025,.05]:
  x=.15+x0;yy=2+i*.268;lo=hit(ring,x,yy,1,-.2);hi=hit(host,x,yy,-1,.2);assert lo is not None and hi is not None;assert abs(lo-hi)<.00001,(x,yy,lo,hi);seats.append(lo-hi)
mesh.calc_loop_triangles();rec={'metal_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'new_host_dimensions_m':[.3,4,.154],'host_triangle_count':len(mesh.loop_triangles),'metal_instances':len(metal),'open_slot_rays':len(open_rows),'open_hit_minmax_m':[min(open_rows),max(open_rows)],'actual_ring_host_samples':len(seats),'contact_max_abs_m':max(abs(s) for s in seats),'scope':'Detached original game-visual host; no actual map/planning, collider, engineering or real-world functionality. Native import and actual full views pending.'};(root/'evidence/source-receipt.json').write_text(json.dumps(rec,indent=2));print(rec)
