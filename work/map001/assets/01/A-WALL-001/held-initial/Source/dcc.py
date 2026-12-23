"""Private detached apron-screen DCC primitives; no project dependencies."""
import collections,hashlib,json
from pathlib import Path
import bpy
from mathutils import Vector
H0=Path(__file__).resolve().parent
MAP=H0/"Maps"
MATS={}
def must(q,t):
    if not q:raise RuntimeError(t)
def H(p):
    with p.open("rb")as f:return hashlib.file_digest(f,"sha256").hexdigest()
def J(p):
    return json.loads(p.read_text())
def S(p,j):
    with p.open("x")as f:json.dump(j,f,sort_keys=True,indent=2);f.write("\n")
def W(v):return [float(q)for q in v]
def det(a,b,c):return Vector(a).dot(Vector(b).cross(Vector(c)))
def oriented(v,f):
    z=sum(det(v[t[0]],v[t[j]],v[t[j+1]])/6 for t in f for j in range(1,len(t)-1))
    must(abs(z)>6.e-11,"zero-volume authored unit")
    return f if z>0 else [tuple(reversed(t))for t in f]
def ring_solid(rng):
    n=len(rng[0]);must(n>=3 and all(len(y)==n for y in rng),"wrong shell rings")
    v=[p for c in rng for p in c]
    f=[tuple(reversed(range(n)))]
    for k in range(len(rng)-1):
        f+=[(i+k*n,(i+1)%n+k*n,(i+1)%n+(k+1)*n,i+(k+1)*n)for i in range(n)]
    f.append(tuple(i+(len(rng)-1)*n for i in range(n)))
    return v,oriented(v,f)
def joined(solids):
    V=[];F=[];I=[];B=[]
    for i,(v,f) in enumerate(solids):
        off=len(V);V+=v;F.extend(tuple(off+j for j in t)for t in f)
        I.extend([i]*len(v));B.append([min(j[k]for j in v)for k in range(3)]+[max(j[k]for j in v)for k in range(3)])
    return V,F,I,B

def smooth_material(d):
    m=bpy.data.materials.new(d["stable_material_ID"]);m.use_nodes=True;m["stable_material_id"]=m.name
    N=m.node_tree.nodes;L=m.node_tree.links;p=N.get("Principled BSDF");t={}
    for i,(k,v)in enumerate(d["map_sources"].items()):
        q=MAP/v["name"];must(H(q)==v["sha256"],"new authored texture identity mismatch")
        u=bpy.data.images.load(str(q));u.colorspace_settings.name="sRGB"if k=="Base"else"Non-Color"
        u.pack();u.filepath="//Maps/"+q.name;u.packed_files[0].filepath=u.filepath
        n=N.new("ShaderNodeTexImage");n.image=u;n.location=(-650,330-i*220);t[k]=n
    a=N.new("ShaderNodeSeparateColor");a.location=(-330,55);L.new(t["Rough"].outputs["Color"],a.inputs[0]);L.new(a.outputs["Green"],p.inputs["Roughness"])
    b=N.new("ShaderNodeNormalMap");b.location=(-330,-150);b.inputs["Strength"].default_value=d["normal_author_strength"]
    L.new(t["Normal"].outputs["Color"],b.inputs["Color"]);L.new(b.outputs["Normal"],p.inputs["Normal"])
    L.new(t["Base"].outputs["Color"],p.inputs["Base Color"])
    p.inputs["Specular IOR Level"].default_value=.35;p.inputs["Metallic"].default_value=d["metallic"]
    return m
def sm(name,c,rough=.85):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*c,1.);p.inputs["Roughness"].default_value=rough
    return m
def mesh(name,kind,solids,parent,col,positive=True,phase=True):
    V,F,I,B=joined(solids)
    m=bpy.data.meshes.new(name+" visual");m.from_pydata(V,[],F);m.update(calc_edges=True)
    must(not m.validate(clean_customdata=False),"authoring correction should happen in enclosed geometry not export")
    o=bpy.data.objects.new(name,m);col.objects.link(o);o.parent=parent
    m.materials.append(MATS[kind])
    E=collections.defaultdict(list);T=m.uv_layers.new(name="Metres PBR")
    for p in m.polygons:
        nx,ny,nz=map(abs,p.normal);p.use_smooth=True
        for k in p.loop_indices:
            j=m.loops[k].vertex_index;x,y,z=m.vertices[j].co
            if nx>max(ny,nz):u,v=y,z
            elif nz>=ny:u,v=x,-y
            else:u,v=x,z
            sub=I[j]
            dx=(sub*.365535)%1. if phase else 0.
            dy=(sub*.729821)%1. if phase else 0.
            T.data[k].uv=(.041+u/.345+dx,.136+v/.298+dy)
        for e in p.edge_keys:E[e].append(p.index)
    for e in m.edges:
        adj=E[e.key];e.use_edge_sharp=len(adj)!=2 or m.polygons[adj[0]].normal.dot(m.polygons[adj[1]].normal)<.54
    must(set(len(q)for q in E.values())=={2},"closed individually authored visual shapes required "+name)
    o["edited_visual_family"]=kind;o["component_units"]=len(solids)
    m.calc_loop_triangles()
    return o
