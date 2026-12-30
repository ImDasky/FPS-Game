"""Run headless Blender on exact original R1 packed editable, then -- original-lock JSON, output blend path, receipt JSON. No render; complete reconstructed file is transient verification, original packed data retained separately."""
import bpy,sys,json,hashlib,math,struct
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
lock=json.loads(Path(args[0]).read_text());out=Path(args[1]);receipt=Path(args[2])
p=Path(bpy.data.filepath)
assert hashlib.sha256(p.read_bytes()).hexdigest()==lock['original_sha_pins']['Meregate_Civic_Original_Editable_R1.blend']['sha256']
def geom_fingerprint(o):
 m=o.data
 a=[list(v.co) for v in m.vertices];pol=[list(p.vertices) for p in m.polygons];nr=[list(n.vector) for n in m.corner_normals]
 b=[a,pol,nr,[list(r) for r in o.matrix_world],[slot.material.name for slot in o.material_slots]]
 return hashlib.sha256(json.dumps(b,separators=(',',':')).encode()).hexdigest()
def uv_hash(o):
 return hashlib.sha256(b''.join(struct.pack('ff',*d.uv) for d in o.data.uv_layers.active.data)).hexdigest()
def image_digest(i):
 return hashlib.sha256(i.packed_file.data).hexdigest() if i.packed_file else None
objs={o.name:o for o in bpy.data.objects if o.type=='MESH'}
assert len(objs)==15
names=set(objs)
before={k:geom_fingerprint(o) for k,o in objs.items()};uvs={k:uv_hash(o) for k,o in objs.items()}
images_before={i.name:(tuple(i.size),i.filepath,image_digest(i)) for i in bpy.data.images}
o=objs['Separate_Circular_Enamel_Disk'];m=o.data
assert len(m.vertices)==322 and len(m.polygons)==640
uv=m.uv_layers.active.data;old=[tuple(u.uv) for u in uv];affected=set();sides=0
for p in m.polygons:
 v=[m.vertices[i].co for i in p.vertices];n=(v[1]-v[0]).cross(v[2]-v[0]);assert n.length>0
 if abs(n.z)/n.length>1e-8:continue
 sides+=1
 for i,co in zip(p.loop_indices,v):
  x,y,z=[round(a,7) for a in co];r=math.hypot(x,y);assert abs(r-.217)<1e-7 and .0399999<=z<=.0460001
  rho=.498-(.046-z)/.434;uv[i].uv=(round(.5+x/r*rho,6),round(.5+y/r*rho,6));affected.add(i)
assert sides==160 and len(affected)==480
assert {i for i,(a,b) in enumerate(zip(old,uv)) if a!=tuple(b.uv)}==affected
assert all(before[k]==geom_fingerprint(obj) for k,obj in objs.items())
assert all(uvs[k]==uv_hash(obj) for k,obj in objs.items() if k!=o.name)
after=uv_hash(o);assert after!=uvs[o.name]
assert images_before=={i.name:(tuple(i.size),i.filepath,image_digest(i)) for i in bpy.data.images}
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(out))
objs2={o.name:o for o in bpy.data.objects if o.type=='MESH'}
assert set(objs2)==names and all(before[k]==geom_fingerprint(obj) for k,obj in objs2.items())
assert all(uvs[k]==uv_hash(obj) for k,obj in objs2.items() if k!='Separate_Circular_Enamel_Disk')
assert uv_hash(objs2['Separate_Circular_Enamel_Disk'])==after
assert {i for i,(a,b) in enumerate(zip(old,objs2['Separate_Circular_Enamel_Disk'].data.uv_layers.active.data)) if a!=tuple(b.uv)}==affected
assert images_before=={i.name:(tuple(i.size),i.filepath,image_digest(i)) for i in bpy.data.images}
receipt.write_text(json.dumps({'objects':len(objs2),'original_triangle_total':8072,'side_triangles':sides,'only_changed_loop_count':len(affected),'all_original_mesh_geometry_transforms_and_normal_vectors_exact':True,'all_other_UVs_exact_and_unchanged':True,'face_unchanged_loops_exact':True,'all_original_image_paths_and_packed_bytes_exact':True,'original_face_UV_sha256':uvs['Separate_Circular_Enamel_Disk'],'corrected_face_UV_sha256':after,'actual_reopened_corrected_editable_transient':True,'scope':'Original exact editable R1 plus small deterministic editable UV patch; full regenerated packed scene temporary only, not duplicated in unique delta archive.'},indent=2)+'\n')
print('MEREGATE_EDITABLE_UV_ONLY_REOPENED',sides,len(affected),flush=True)
