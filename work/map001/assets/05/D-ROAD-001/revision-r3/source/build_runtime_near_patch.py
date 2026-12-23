"""Bounded actual runtime road micro-mesh test; replaces existing triangles (no overlay)."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,math
root=Path(__file__).resolve().parents[1];bpy.ops.wm.open_mainfile(filepath=str(root.parent/'D-ROAD-001/source/D-ROAD-001-Editable.blend'))
obj=bpy.data.objects['Road_Near'];old=obj.data
v=[tuple(v.co) for v in old.vertices];f=[];mats=[];w=81;i0=16;j0=29
def vi(i,j):return j*w+i
for p in old.polygons:
 xs=[old.vertices[k].co.x for k in p.vertices];ys=[old.vertices[k].co.y for k in p.vertices];cx=sum(xs)/len(xs);cy=sum(ys)/len(ys)
 if 1.60<cx<1.80 and 2.90<cy<3.10:continue
 f.append(tuple(p.vertices));mats.append(0)
outer=[[vi(i0,j0),vi(i0+1,j0),vi(i0+2,j0)],[vi(i0+2,j0),vi(i0+2,j0+1),vi(i0+2,j0+2)],[vi(i0+2,j0+2),vi(i0+1,j0+2),vi(i0,j0+2)],[vi(i0,j0+2),vi(i0,j0+1),vi(i0,j0)]]
h=np.load(root/'source/height-original.npy');low=np.load(root/'source/height-filtered.npy')
def sample(a,x,y):
 fx=(x/2.5%1)*2047;fy=(1-y/2.5%1)*2047;i=int(fx);j=int(fy);u=fx-i;t=fy-j
 return float((1-u)*(1-t)*a[j,i]+u*(1-t)*a[j,min(2047,i+1)]+(1-u)*t*a[min(j+1,2047),i]+u*t*a[min(j+1,2047),min(i+1,2047)])
def base(x,y):
 u=x*10;z=y*10;i=int(u);j=int(z);a=u-i;b=z-j
 return (1-a)*(1-b)*v[vi(i,j)][2]+a*(1-b)*v[vi(i+1,j)][2]+(1-a)*b*v[vi(i,j+1)][2]+a*b*v[vi(i+1,j+1)][2]
s=49;start=len(v);deltas=[]
for j in range(s):
 for i in range(s):
  x=1.64+.12*i/(s-1);y=2.94+.12*j/(s-1);e=min(x-1.64,1.76-x,y-2.94,3.06-y)
  t=max(0,min(1,e/.012));t=t*t*(3-2*t)
  delta=t*max(-.0025,min(.0025,.008*(sample(h,x,y)-sample(low,x,y))))
  deltas.append(delta);v.append((x,y,base(x,y)+delta))
def q(i,j):return start+j*s+i
for j in range(s-1):
 for i in range(s-1):f.append((q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)));mats.append(1)
inner=[[q(i,0) for i in range(s)],[q(s-1,j) for j in range(s)],[q(i,s-1) for i in range(s-1,-1,-1)],[q(0,j) for j in range(s-1,-1,-1)]]
for edge,ring in zip(outer,inner):
 mid=(s-1)//2
 for i in range(mid):f.append((edge[0],ring[i+1],ring[i]));mats.append(1)
 f.append((edge[0],edge[1],ring[mid]));mats.append(1)
 for i in range(mid,s-1):f.append((edge[1],ring[i+1],ring[i]));mats.append(1)
 f.append((edge[1],edge[2],ring[-1]));mats.append(1)
mesh=bpy.data.meshes.new('Actual road near plus bounded fitted patch');mesh.from_pydata(v,[],f);mesh.update();uv=mesh.uv_layers.new(name='Existing metre UV')
base_mat=old.materials[0];detail=base_mat.copy();detail.name='Same asphalt source - bounded near detail normal reduction'
for n in detail.node_tree.nodes:
 if n.bl_idname=='ShaderNodeNormalMap':n.inputs['Strength'].default_value=.25
mesh.materials.append(base_mat);mesh.materials.append(detail)
for p,mi in zip(mesh.polygons,mats):
 p.use_smooth=True;p.material_index=mi
 for li in p.loop_indices:
  co=mesh.vertices[mesh.loops[li].vertex_index].co;uv.data[li].uv=(co.x/2.5,co.y/2.5)
bm=bmesh.new();bm.from_mesh(mesh);loose=[x for x in bm.verts if not x.link_faces]
if loose:bmesh.ops.delete(bm,geom=loose,context='VERTS')
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
# Open single-sided road has no enclosed volume to choose outward orientation.
# Enforce the actual authored top surface normal, not arbitrary BMesh orientation.
bm.normal_update()
down=[p for p in bm.faces if p.normal.z<0]
if down:bmesh.ops.reverse_faces(bm,faces=down)
bm.normal_update()
assert all(p.normal.z>0 for p in bm.faces),"every open road face must face up"
bad=sum(len(e.link_faces)>2 for e in bm.edges);boundary=sum(e.is_boundary for e in bm.edges);bm.to_mesh(mesh);bm.free();obj.data=mesh
mesh.calc_loop_triangles()
assert bad==0 and boundary==240,(bad,boundary)
edge=[abs(v.co.z) for v in mesh.vertices if min(v.co.x,8-v.co.x,v.co.y,4-v.co.y)<.001]
q5,q95=np.percentile(deltas,[5,95])
rec={'near_triangles':len(mesh.loop_triangles),'surfaces':[sum(1 for t in mesh.loop_triangles if t.material_index==i) for i in range(2)],'original_near':6400,'far_unchanged':1600,'open_perimeter_edges':boundary,'source_face_winding':'all polygon normals +Z before GLTF Y-up export','nonmanifold_edges':bad,'original_outer_edge_max_m':max(edge),'patch_m':[.12,.12],'transition_m':.04,'pitch_mm':2.5,'patch_source_relative_p05_p95_mm':[float(q5*1000),float(q95*1000)],'patch_min_max_mm':[float(min(deltas)*1000),float(max(deltas)*1000)],'scope':'exact original source near replacement localized 20cm region; true metric interior raw-height residual, no layered mesh, outer coarse ring exact; physically authored amplitude, reduced underlying normal only patch role; original far/grade collider unchanged; no dynamic/GPU/native pixels'}
bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
bpy.ops.export_scene.gltf(filepath=str(root/'production/D-ROAD-001-Near.glb'),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_normals=True,export_texcoords=True,export_tangents=True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/D-ROAD-001-Editable.blend'))
(root/'evidence/runtime-patch-metrics.json').write_text(json.dumps(rec,indent=2));print(rec)
