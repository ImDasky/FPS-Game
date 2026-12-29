"""Actual freshly opened Blender before/after mesh arrays/materials parity; source normals only."""
from pathlib import Path
import sys,json,hashlib,bpy,math
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();H=R.parent/'brookmere'
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def scene(p):
 bpy.ops.wm.open_mainfile(filepath=str(p));meshes={};norm={};mats={}
 for q in bpy.data.objects:
  if q.type!='MESH':continue
  m=q.data
  meshes[q.name]=digest({'v':[list(v.co)for v in m.vertices],'f':[list(f.vertices)for f in m.polygons],'uv':{u.name:[list(c.uv)for c in u.data]for u in m.uv_layers},'transform':[list(x)for x in q.matrix_world],'material':[v.name for v in m.materials]})
  norm[q.name]=[list(x.vector)for x in m.corner_normals]
 for mat in bpy.data.materials:
  if not mat.name.startswith('Kinsley | '):continue
  nt=mat.node_tree
  mats[mat.name]=digest({'links':sorted((x.from_node.name,x.from_socket.name,x.to_node.name,x.to_socket.name)for x in nt.links),'images':{q.name:{'path':q.image.filepath,'sha':hashlib.sha256(Path(bpy.path.abspath(q.image.filepath)).read_bytes()).hexdigest()}for q in nt.nodes if q.type=='TEX_IMAGE'}})
 return meshes,norm,mats
a,b,m=scene(H/'Kinsley_Mews_Original_Editable_R1.blend');c,d,n=scene(H/'Kinsley_Mews_Actual_Punched_Sheet_Normal_R1-1.blend')
assert a==c and m==n
changes=[]
for k,v in b.items():
 if not k.startswith('Continuously_Punched_D_Curved_Front_Skin'):assert v==d[k],k
 else:
  ang=[]
  for x,y in zip(v,d[k]):
   cp=sum(i*j for i,j in zip(x,y));den=math.sqrt(sum(i*i for i in x)*sum(j*j for j in y));ang.append(math.degrees(math.acos(max(-1,min(1,cp/den)))))
  changes.append({'actual_front_mesh_object':k,'changed_corner_normals_over_0_05deg':sum(x>.05 for x in ang),'maximum_actual_corner_normal_delta_deg':max(ang),'total_corner_normals':len(ang)})
assert len(changes)==1 and changes[0]['changed_corner_normals_over_0_05deg']>0
out={'actual_geometry_arrays_and_object_transforms_material_assignments_exact':len(a),'actual_material_graph_source_image_digests_unchanged':len(m),'nonfront_object_corner_normals_exact':8,'actual_front_mesh_normal_change':changes}
(R/'r11-proof/actual-blender-normal-only-scene-parity.json').write_text(json.dumps(out,indent=2)+'\n');print('KINSLEY_R11_ACTUAL_SCENE',out,flush=True)
