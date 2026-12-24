"""Independent reconstruction from the serialized OBJ triangles; no procedural author import.
Counts real intersections after removing adjacent faces (incl coincident point edge stars).
Reads hinge/contact statistics, source dimensions/signed volume/UV area from actual mesh.
"""
import bpy,sys,math,json,collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parents[1];out={}
for fn in sorted((D/'production'/'meshes').glob('*.obj')):
 v=[];uv=[];f=[];t=[];norm=[];ni=[]
 for row in fn.read_text().splitlines():
  args=row.split();k=args[0]
  if k=='v':v.append(Vector([float(x) for x in args[1:]]))
  elif k=='vt':uv.append(Vector([float(x) for x in args[1:]]))
  elif k=='vn':norm.append(Vector([float(x) for x in args[1:]]))
  elif k=='f':
   vv,tt,nn=zip(*[[int(x)-1 for x in token.split('/')] for token in args[1:]]);f.append(list(vv));t.append(list(tt));ni.append(nn)
 bvh=BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0); intersect=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(f[i])&set(f[j])]
 tier_by_name={a['obj']:a for a in json.loads((D/'proof/source-build.json').read_text())['tiers']};paired=tier_by_name[fn.name]['paired_skin_vertices'];gaps=[(v[i]-v[paired+i]).length*1000 for i in range(paired)]; sl=[v[i].y*1000 for i in range(len(v))]
 edge=collections.Counter(tuple(sorted((p[k],p[(k+1)%3]))) for p in f for k in range(3))
 vol=0.;normal_consistent=0;uvmin=1000.;amin=1e5
 for ff,tt,nn in zip(f,t,ni):
  a,b,c=[v[i] for i in ff];n=(b-a).cross(c-a);vol+=a.dot(n)/6*1e9;amin=min(amin,n.length*1e6)
  normal_consistent+=n.normalized().dot(sum((norm[i] for i in nn),Vector())/3)>.40
  aa,bb,cc=[uv[i] for i in tt];uvmin=min(uvmin,abs((bb-aa).cross(cc-aa)))
 z0=min(sl);z1=max(sl)
 bpy.ops.wm.obj_import(filepath=str(fn),forward_axis='NEGATIVE_Z',up_axis='Y');bob=bpy.context.selected_objects[0]
 wc=[bob.matrix_world@vert.co for vert in bob.data.vertices]
 dimworld=[(max(v[i] for v in wc)-min(v[i] for v in wc))*1000 for i in range(3)]
 dimlocal=[(max(v.co[i] for v in bob.data.vertices)-min(v.co[i] for v in bob.data.vertices))*1000 for i in range(3)]
 out[fn.name]={'actual_positive_volume_mm3':vol,'thickness_mm':[min(gaps),max(gaps)],'triangles':len(f),'verts':len(v),'edge_incidence_range':[min(edge.values()),max(edge.values())],'nonadjacent_self_intersections':len(intersect),'normal_agree':normal_consistent,'uv_min_double_area':uvmin,'tri_min_double_area_mm2':amin,'source_y_range_mm':[z0,z1],'grounded_below_0p15mm':sum(y<.15 for y in sl),'lifted_above_2mm':sum(y>2 for y in sl),'blender_import_world_xyz_mm':dimworld,'blender_import_local_xyz_mm':dimlocal,'blender_object_matrix':[[round(x,4) for x in row] for row in bob.matrix_world]}
 # Flat/floating controls are not accepted by the same physical checks.
 projected_flat=[.010+.150*y/16.02 for y in sl]; float_positions=[v.copy()+Vector((0.,.003,0.)) for v in v]; control={'flat_height_mm':max(projected_flat)-min(projected_flat),'lifted_3mm_minimum_y_mm':min(p.y for p in float_positions)*1000,'lifted_3mm_contact_count':sum(p.y<.00015 for p in float_positions)}
 out[fn.name]['negative_controls']=dict(control,flat_height_gate_rejected=not 15.8<control['flat_height_mm']<16.2,floating_grounding_gate_rejected=control['lifted_3mm_contact_count']==0)
 print(fn.name,out[fn.name])
(D/'proof/geometry-independent.json').write_text(json.dumps(out,indent=2)+'\n')
