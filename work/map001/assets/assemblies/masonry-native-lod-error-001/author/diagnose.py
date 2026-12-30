"""Independent exact geometry cross-check at the recorded worst native normal query per chart; evaluate both sample lattices, exact near chart area vs quadrature weights, and report real localized geometry-vs-shading issue."""
from pathlib import Path
import os,json,hashlib,numpy as np
P=Path(__file__).resolve().parents[1];scratch=Path(os.environ['MASONRY_LOD_SCRATCH']);sha=lambda b:hashlib.sha256(b).hexdigest();witness=json.loads((P/'proof/native-source-import.json').read_text());result={}
for fixture,report_name in [('canonical','chart-lod-error.json'),('relocated','chart-lod-error-relocated-sensitivity.json')]:
 f=P/'proof'/report_name;a=json.loads(f.read_text());raw=(scratch/f'{fixture}-native-arrays.json').read_bytes();assert sha(raw)==witness['fixture_native_exports'][fixture]['sha256'];native=json.loads(raw);report={}
 for name,r in a['assets'].items():
  items={};b=native['assets'][name];mesh={}
  for tier in ['Near','Far']:
   d=b[tier];p=np.asarray(d['positions']);uv=np.asarray(d['uv']);uv[:,1]=1-uv[:,1];n=np.asarray(d['normals']);tri=np.asarray(d['indices']).reshape(-1,3);mesh[tier]={'p':p,'uv':uv,'n':n,'f':tri,'centers':uv[tri].mean(1)}
  for chart,x in r['charts'].items():
   bounds=r['original_source_chart_bounds'][chart];g=mesh['Near'];uvc=g['centers'];u0,v0,u1,v1=bounds;ix=np.flatnonzero((uvc[:,0]>=u0)&(uvc[:,0]<=u1)&(uvc[:,1]>=v0)&(uvc[:,1]<=v1));assert len(ix)==x['near_native_chart_triangles'];P0=g['p'][g['f'][ix]];actual_area=float(np.linalg.norm(np.cross(P0[:,1]-P0[:,0],P0[:,2]-P0[:,0]),axis=1).sum()*.5*1e6);approx_area=x['actual_near_surface_area_weight_sum_mm2'];sample=x['worst_native_normal_sample'];q=np.asarray(sample['source_chart_uv']);face_normals=[];shade_normals=[];coords=[];weights=[];faces=[]
   for tier in ['Near','Far']:
    g=mesh[tier];ti=sample[tier.lower()+'_triangle_id'];ids=g['f'][ti];pp=g['p'][ids];u=g['uv'][ids];nn=g['n'][ids];w=np.linalg.solve(np.vstack((u.T,np.ones(3))),np.r_[q,1]);assert np.min(w)>=-1e-8;sn=w@nn;sn/=np.linalg.norm(sn);gn=np.cross(pp[1]-pp[0],pp[2]-pp[0]);gn=-gn/np.linalg.norm(gn) # Godot clockwise mesh indices.
    face_normals.append(gn);shade_normals.append(sn);coords.append((w@pp*1000).tolist());weights.append(w.tolist());faces.append(ti)
   angle=lambda x,y:float(np.rad2deg(np.arccos(np.clip(x@y,-1,1))))
   sa=angle(*shade_normals);ga=angle(*face_normals);assert abs(sa-sample['angle_degrees'])<1e-6
   items[chart]={'exact_near_native_triangle_surface_area_mm2':actual_area,'grid_quadrature_area_estimate_mm2':approx_area,'relative_quadrature_area_error_percent':100*(approx_area-actual_area)/actual_area,'actual_worst_shading_query_source_chart_uv':q.tolist(),'native_near_far_triangle_ids':faces,'actual_barycentric_weights':weights,'reconstructed_native_shading_normal_angle_degrees':sa,'actual_near_far_geometric_face_normal_angle_degrees':ga,'actual_near_geometric_vs_shading_normal_angle_deg':angle(face_normals[0],shade_normals[0]),'actual_far_geometric_vs_shading_normal_angle_deg':angle(face_normals[1],shade_normals[1]),'actual_near_far_query_points_mm':coords}
  report[name]=items
 result[fixture]={'actual_sixtyfour_or_eighty_grid_chart_report_sha256':sha(f.read_bytes()),'actual_native_export_sha256':sha(raw),'charts':report}
(P/'proof/actual-geometric-facet-diagnosis.json').write_text(json.dumps({'scope':'Independent reconstruction of stored worst shading angle at identical UV sample, true indexed native triangle geometric cross products using Godot clockwise orientation. Exact near chart triangle area cross-checks the sampling metric Jacobian estimate. No source or material changes.','fixtures':result},indent=2)+'\n')
for k,r in result.items():
 for n,a in r['charts'].items():
  d=a['back'];print(k,n,'back geometric facet delta',d['actual_near_far_geometric_face_normal_angle_degrees'],'shading delta',d['reconstructed_native_shading_normal_angle_degrees'],'max chart area quadrature error %',max(abs(x['relative_quadrature_area_error_percent'])for x in a.values()),flush=True)
