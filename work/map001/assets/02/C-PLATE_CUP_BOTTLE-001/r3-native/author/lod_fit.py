"""Bidirectional sampled transfer. Caution: samples are not an analytic global bound."""
from pathlib import Path
import json,numpy as np
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parent.parent;b=r/'project/Map001/Props/C-PLATE_CUP_BOTTLE-001/meshes'
def parse(p):
 vs=[];fs=[]
 for x in p.read_text().splitlines():
  if x[:2]=='v ':vs.append(tuple(float(v) for v in x.split()[1:4]))
  if x[:2]=='f ':fs.append(tuple(int(v.split('/')[0])-1 for v in x.split()[1:4]))
 v=np.array(vs);f=np.array(fs);return (v, f,BVHTree.FromPolygons(vs,fs,all_triangles=True))
lods={tag:parse(b/('SM_RookMug_'+tag+'.obj')) for tag in ['Near','Far']};out={}
for a,b in [('Near','Far'),('Far','Near')]:
 v,f,_=lods[a];tree=lods[b][2];samples=np.vstack([v,v[f].mean(axis=1)]); d=np.asarray([tree.find_nearest(tuple(x))[3] for x in samples])*1000
 mesh_v=d[:len(v)];worst=int(np.argmax(mesh_v));out[a+'_to_'+b]={'samples':len(d),'median_mm':float(np.median(d)),'mean_mm':float(d.mean()),'p95_mm':float(np.percentile(d,95)),'max_sample_mm':float(d.max()),'max_vertex_mm':float(mesh_v.max()),'worst_vertex_position_mm':(v[worst]*1000).round(5).tolist()}
out['scope']='Vertices and triangle centroids in reopened OBJ files, bidirectional sample distances; not target GPU or an exact global error bound.'
p=r/'proof/lod-fit.json';p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
