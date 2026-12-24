"""True optical section taken from the canonical Godot export. Diagnostic cut, not new production geometry.
Args: native_obj_dir paint_bake_dir screen_eval_dir views_json out_dir ."""
import bpy,sys,runpy,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix,geometry
argv=sys.argv[sys.argv.index('--')+1:];assert len(argv)==5
base=Path(__file__).resolve().parent;sys.argv.append('NO_STANDARD_RENDER');I=runpy.run_path(str(base/'render_witness.py'),run_name='__main__')
s=I['s'];out=I['out'];native=I['native'];shell=I['shell'];paint=I['paint'];sha=I['sha'];o_me=shell.data
for ob in [I[k] for k in ['shell','head','wrong','screen','bg','card','strip']]:ob.hide_render=True
clip_eps=1e-9;V=[];N=[];uv=[];face=[];seg=[];cap_faces=0
def emit(parts):
 ids=[]
 for pos,no,UV in parts:ids.append(len(V));V.append(tuple(pos));N.append(tuple(no.normalized()));uv.append(tuple(UV))
 for j in range(1,len(ids)-1):face.append((ids[0],ids[j],ids[j+1]))
lookup=[]
# Recover exact exported authored normals (not Blender's recomputation) in native vertex order.
for row in (native/'native-shell.obj').read_text().splitlines():
 if row.startswith('vn '):lookup.append(Vector(tuple(map(float,row.split()[1:]))))
for pol in o_me.polygons:
 seq=[]
 for li in pol.loop_indices:
  lp=o_me.loops[li];v=o_me.vertices[lp.vertex_index];seq.append((v.co.copy(),lookup[lp.vertex_index],o_me.uv_layers.active.data[li].uv.copy()))
 result=[];points=[]
 for j,a in enumerate(seq):
  b=seq[(j+1)%len(seq)];a_in=a[0].y>=0;b_in=b[0].y>=0
  if a_in:result.append(a)
  if a_in!=b_in:
   t=-a[0].y/(b[0].y-a[0].y);q=(a[0].lerp(b[0],t),a[1].lerp(b[1],t).normalized(),a[2].lerp(b[2],t));q[0].y=0.;result.append(q);points.append(q[0].copy())
 if len(result)>=3:emit(result)
 if len(points)==2:seg.append(points)
# Assemble the exact two closed contours cut from the shell, no guessed profile or manual geometry.
adj={};coords={}
def key(p):return tuple(round(float(v),7) for v in (p.x,p.z))
for a,b in seg:
 x=key(a);y=key(b)
 if x==y:continue
 coords[x]=a;coords[y]=b;adj.setdefault(x,set()).add(y);adj.setdefault(y,set()).add(x)
assert all(len(v)==2 for v in adj.values()),str([(k,v) for k,v in adj.items() if len(v)!=2][:6])
unused=set(adj);loops=[]
while unused:
 st=min(unused);prev=None;cur=st;verts=[]
 while cur in unused:
  unused.remove(cur);verts.append(coords[cur]);candidate=sorted(adj[cur]-({prev} if prev else set()));nxt=candidate[0];prev,cur=cur,nxt
 assert cur==st
 loops.append(verts)
assert len(loops)==2
side_count=len(face);crossareas=[]
for lo in loops:
 coords2=[Vector((p.x,p.z,0.)) for p in lo];area=abs(sum(a.x*b.z-b.x*a.z for a,b in zip(lo,lo[1:]+lo[:1]))*.5);crossareas.append(area)
 for tri in geometry.tessellate_polygon([coords2]):
  poly=[lo[i] for i in tri];normal=(poly[1]-poly[0]).cross(poly[2]-poly[0]); 
  if normal.y>0:poly=[poly[0],poly[2],poly[1]]
  emit([(p,Vector((0,-1,0)),Vector((p.x/.384,p.z/.384))) for p in poly]);cap_faces+=1
me=bpy.data.meshes.new('native shell physically sectioned at Y0');me.from_pydata(V,[],face);me.update()
for j,f in enumerate(me.polygons):f.use_smooth=True;f.material_index=1 if j>=side_count else 0
me.normals_split_custom_set_from_vertices(N);ly=me.uv_layers.new(name='native UV or section planar')
for l in me.loops:ly.data[l.index].uv=uv[l.vertex_index]
ob=bpy.data.objects.new('sectioned study of actual Godot receiving mesh',me);s.collection.objects.link(ob);mat,_=I['mmat']('neutral inspection-cut face (not a new production finish)',(.50,.47,.39),.6);me.materials.append(paint);me.materials.append(mat)
for j,f in enumerate(me.polygons):f.material_index=1 if j>=side_count else 0
# A direct enough view to see the sheet thickness yet oblique enough to retain the real formed side.
camera=I['camera'];ca=I['ca'];target=Vector((.188,0.,-.010));pos=Vector((.225,-.215,.040));bk=(pos-target).normalized();rt=Vector((0,0,1)).cross(bk).normalized();up=bk.cross(rt);camera.location=pos;camera.rotation_euler=Matrix((rt,up,bk)).transposed().to_euler();ca.ortho_scale=.057;ca.type='ORTHO'
s.render.resolution_x,s.render.resolution_y=720,460;s.cycles.samples=144
I['area']('controlled diagonal inspection cut',(.124,-.190,.105),(.196,0,-.015),1.4,.22,.12,(1,.94,.82))
I['area']('narrow return bounce',(.238,.046,-.160),(.193,0,-.014),.65,.032,.16,(.88,.92,1))
file=out/'08-physical-center-section.png';s.render.filepath=str(file);bpy.ops.render.render(write_still=True)
rec={'scope':'The actual validated native shell is clipped at Y=0. Two surviving closed profiles are reconstructed from mesh/plane intersection, not designed from a hand-drawn section. Cut face in a neutral inspection swatch. Cycles CPU, not a game screenshot.','native_shell_stream_sha256':sha(native/'native-shell.obj'),'original_native_triangles':len(o_me.polygons),'plane_y_m':0.,'left_and_right_closed_sections':len(loops),'contour_vertices':[len(x) for x in loops],'planar_cross_section_areas_m2':crossareas,'close_ortho_width_m':.057,'camera_position_m':list(pos),'camera_target_m':list(target),'new_diagnostic_cut_triangles':cap_faces,'frame_sha256':sha(file),'geometry_not_written_back':True}
(out/'section-ledger.json').write_text(json.dumps(rec,indent=2)+'\n')
