"""Actual native-to-Blender mesh readback. Set smoothing FIRST, then assign the exact corner normal.
Blender's encoded custom-normal frame changes when polygon smooth state changes after assignment."""
import numpy as np
def assign(mesh,vertex_normals,label,fail_degree=1.0):
 normals=np.asarray(vertex_normals,np.float64)
 for p in mesh.polygons:p.use_smooth=True
 idx=np.asarray([loop.vertex_index for loop in mesh.loops],dtype=np.int32);intended=normals[idx]
 mesh.normals_split_custom_set(intended.tolist())
 actual=np.asarray([n.vector[:] for n in mesh.corner_normals],np.float64)
 cos=np.sum(actual*intended,axis=1)/np.maximum(1.e-15,np.linalg.norm(actual,axis=1)*np.linalg.norm(intended,axis=1))
 deg=np.degrees(np.arccos(np.clip(cos,-1,1)));ret={'source':label,'corners':len(idx),'p95_deg':float(np.quantile(deg,.95)),'max_deg':float(deg.max()),'corners_exceeding_limit':int(np.sum(deg>fail_degree)),'limit_deg':fail_degree}
 if ret['corners_exceeding_limit']:raise ValueError('Native corner normals not faithfully represented: '+str(ret))
 return ret
