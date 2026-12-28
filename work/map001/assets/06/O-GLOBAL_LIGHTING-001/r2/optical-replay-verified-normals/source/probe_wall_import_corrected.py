"""Actual CPU receiving Blender normals vs unchanged authored Wavefront source; tests source analog, not runtime framebuffer."""
import bpy,numpy as np,sys,json
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]);V=[];N=[];F=[];NI=[]
for r in p.read_text().splitlines():
 q=r.split()
 if q[:1]==['v']:V.append(list(map(float,q[1:4])))
 elif q[:1]==['vn']:N.append(list(map(float,q[1:4])))
 elif q[:1]==['f']:
  pr=[list(map(int,x.split('/')))for x in q[1:]];F.append([x[0]-1 for x in pr]);NI.append([x[2]-1 for x in pr])
vec=lambda p:(p[0],-p[2],p[1])
M=bpy.data.meshes.new('same Overcourt imported wall');M.from_pydata([vec(v)for v in V],[],F);M.update()
ns=np.array([vec(N[i])for q in NI for i in q]);
for po in M.polygons:po.use_smooth=True
M.normals_split_custom_set(ns.tolist())
native=np.array([list(n.vector)for n in M.corner_normals]);err=(ns-native);dist=np.linalg.norm(err,axis=1);maxerr=dist.max();result={'same_receiver':p.name,'actual_corner_normals':len(ns),'max_vector_difference':float(maxerr),'corners_error_over_0.02':int((dist>.02).sum()),'mean_vector_diff':float(dist.mean()),'angles_over_1deg':int((np.einsum('ij,ij->i',ns,native)<np.cos(np.deg2rad(1))).sum()),'scope':'Cycles receiver mesh by identical ordering as source/render_photometry.py; no Godot GPU inference'}
Path(sys.argv[sys.argv.index('--')+2]).write_text(json.dumps(result,indent=2)+'\n');print(result)
