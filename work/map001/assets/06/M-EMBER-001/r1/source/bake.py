from pathlib import Path
import json,math
from collections import Counter
import numpy as np
r=Path(__file__).resolve().parents[1]
j=json.loads((r/'source/registered-original-pavement-glints.json').read_text());m=j['motes'];assert len(m)==14
s='''[gd_resource type="Resource" load_steps=2 format=3]
[ext_resource type="Script" path="ElmwickProfile.gd" id="1"]
[resource]
script=ExtResource("1")
'''
for a,b in [('anchors','anchor'),('drifts','drift'),('spin_initial','spin_initial_xyz'),('spin_cycles','spin_cycles_xyz')]:
 s+=a+'=PackedVector3Array('+', '.join('%.9f'%x for q in m for x in q[b])+')\n'
for a,b in [('waves','wave'),('births','birth'),('diameters_m','diameter_m'),('tone_seeds','tone_seed')]:
 s+=a+'=PackedFloat32Array('+', '.join('%.9f'%q[b] for q in m)+')\n'
s+='period_s=12.0\n';(r/'production/PROF_URB_ElmwickGlints_001.tres').write_text(s)
# One authored closed asymmetrical faceted glint. Physical silhouette changes with rotation.
v=np.array([[.50,.03,.025],[-.45,-.065,.065],[.018,.61,.004],[-.045,-.39,-.025],[.01,.035,.34],[-.04,-.025,-.29]],float)
ring=[0,4,1,5];faces=[]
for i in range(4):
 for pole in [2,3]:
  tri=[pole,ring[i],ring[(i+1)%4]]
  x,y,z=v[tri]
  if np.dot(np.cross(y-x,z-x),(x+y+z)/3-v.mean(0))<0:tri=[tri[0],tri[2],tri[1]]
  faces.append(tri)
edges=Counter(tuple(sorted((f[i],f[(i+1)%3]))) for f in faces for i in range(3))
vol=sum(np.dot(v[f[0]],np.cross(v[f[1]],v[f[2]]))/6 for f in faces)
assert len(v)==6 and len(faces)==8 and len(edges)==12 and set(edges.values())=={2} and vol>0
o=r/'production/SM_URB_ElmwickGlint_001.obj';o.write_text('# Original closed stylized faceted game decoration, no physical device\n'+'\n'.join('v %.8f %.8f %.8f'%tuple(a) for a in v)+'\n'+'\n'.join('f %d %d %d'%tuple(x+1 for x in f) for f in faces)+'\n')
(r/'evidence/actual-closed-shape.json').write_text(json.dumps({'vertices':6,'triangles':8,'undirected_edges':12,'all_edges_two_incident_faces':True,'nominal_unit_space_signed_volume':float(vol),'basis':'Actual editable mesh check, closed geometry, original artistic shape.'},indent=2)+'\n')
