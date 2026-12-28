"""Show the reusable game module in the *actual* three-neighbor native fixture. Read original Godot placement transforms rather than guessing or dressing the picture. All original street meshes bind the retained scans."""
from pathlib import Path
import hashlib,sys,math,json,re
from mathutils import Matrix
def arg(key):
 ix=sys.argv.index(key);v=Path(sys.argv[ix+1]);del sys.argv[ix:ix+2];return v
ref=arg('--reference-program');found=arg('--foundation');fixture=arg('--fixture');evidence=arg('--register');source=ref.read_text()
def read_nodes(path):
 ls=path.read_text().splitlines();nodes={};cur=None
 for line in ls:
  if line.startswith('[node'):
   m=re.search('name="([^"]+)"',line);cur=m.group(1);nodes[cur]={'position':[0.,0.,0.],'rotation':[0.,0.,0.]}
  elif cur and line.startswith(('position = Vector3(','rotation = Vector3(')):
   key,v=line.split(' = Vector3(');nodes[cur][key]=[float(c) for c in v[:-1].split(',')]
 return nodes
def matrix(n):
 x,y,z=n['position'];r=n['rotation'];assert abs(r[0])+abs(r[2])<1.e-8;return Matrix.Translation((x,-z,y))@Matrix.Rotation(r[1],4,'Z')
def additions():
 import bpy
 donors={};pins={'Road':'a4320230e323d5580c97fc4167abca3a55bd941282fc0f79c97b864aa2b2e98c','Curb':'90b63bee409d679dc0d2730d2d004ef04f9820d6a22785b297a5ec9495a3c23d','Walk':'412bb670a4c22031628e0ada59b80142c8d0cfca89e2319d23be06cf88eb6e66'}
 for kind,f,ms in [('Road','D-ROAD-001',['Map001 Asphalt','Map001 Asphalt']),('Curb','D-CURB-001',['Map001 Limestone','Map001 CurbJoint']),('Walk','D-SIDEWALK-001',['Map001 CastSlab','Map001 WalkJoint'])]:
  glb=found/(f+'-Near.glb');assert hashlib.sha256(glb.read_bytes()).hexdigest()==pins[kind];before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(glb.resolve()),import_pack_images=False);new=[o for o in bpy.data.objects if o not in before];objs=[o for o in new if o.type=='MESH'];assert len(objs)==1;od=objs[0];g=od.data;loc=od.matrix_world.copy();g.materials.clear()
  for m in ms:g.materials.append(bpy.data.materials[m])
  donors[kind]=(g,loc)
  for ob in new:bpy.data.objects.remove(ob,do_unlink=True)
 outer=read_nodes(fixture);inner=read_nodes(found/'StreetSegment_001.tscn');records={};summed=0;positions=[]
 for marker in ['SouthApproach','NorthApproach','EastApproach']:
  for item in ['Road','LeftCurb','RightCurb','LeftWalk','RightWalk']:
   kind='Road'if item=='Road'else'Curb'if item.endswith('Curb')else'Walk';g,loc=donors[kind];tr=matrix(outer[marker])@matrix(inner[item])@loc;ob=bpy.data.objects.new(marker+' '+item+' | integrated optical fixture',g);bpy.context.scene.collection.objects.link(ob);ob.matrix_world=tr;g.calc_loop_triangles();records[ob.name]={'native_asset':kind,'native_real_triangles':len(g.loop_triangles),'applied_source_space_matrix':[list(v)for v in tr]};summed+=len(g.loop_triangles)
   for c in ob.bound_box:positions.append(tr@Vector(c))
 assert len(records)==15;doc={'asset':'D-INTERSECTION-001 R2 review fixture, not a level or new inventory item','native_adjacent_mesh_placements':records,'3_original_shared_meshes':pins,'total_original_neighbor_instance_triangles':summed,'source_global_extents':[[min(v[k]for v in positions)for k in range(3)],[max(v[k]for v in positions)for k in range(3)]],'fixture_bytes_sha256':hashlib.sha256(fixture.read_bytes()).hexdigest(),'inner_native_scene_bytes_sha256':hashlib.sha256((found/'StreetSegment_001.tscn').read_bytes()).hexdigest(),'engine_actual_physics':'See native 94/94 ×2 and measured character/collision contacts, separate from the CPU source image.'};evidence.write_text(json.dumps(doc,indent=2)+'\n')
marker='bpy.ops.mesh.primitive_plane_add(size=120';assert source.count(marker)==1;source=source.replace(marker,'additions()\n'+marker)
marker2="for v in k.views.split(','):";assert source.count(marker2)==1;source=source.replace(marker2,"views.update({'assembly':((24.,-16.2,20.4),(7.2,8.4,-.04),34,930,660),'approach-eye':((5.6,-1.55,1.62),(8.08,4.8,.08),34,850,555)})\n"+marker2)
from mathutils import Vector
exec(compile(source,str(ref),'exec'),dict(globals(),__name__='__main__',__file__=str(ref)))
