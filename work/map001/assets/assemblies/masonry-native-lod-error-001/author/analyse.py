"""Nonvisual exact native UV-chart comparison: same authored UV, actual triangle interpolation, actual normalized 16-bit source gradient, clipped bottom triangle projected area. No rendered images or GPU assertions."""
from pathlib import Path
import os,json,hashlib,zipfile,ast
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
P=Path(__file__).resolve().parents[1];out=Path(os.environ['MASONRY_LOD_SCRATCH']);arc=Path(os.environ['MASONRY_ORIGINAL_ARCHIVES']);src=json.loads((P/'proof/native-source-import.json').read_text());fixture=os.environ.get('MASONRY_LOD_FIXTURE','canonical');nx=int(os.environ.get('MASONRY_LOD_GRID_X','64'));ny=int(os.environ.get('MASONRY_LOD_GRID_Y','48'));ox,oy=(.377,.619) if fixture=='canonical' else (.211,.783);raw=(out/f'{fixture}-native-arrays.json').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(raw)==src['fixture_native_exports'][fixture]['sha256'];native=json.loads(raw);assert src['actual_native_export_arrays_identical_after_relocation']
def geom(data,flip):
 pos=np.asarray(data['positions'],dtype=np.float64);uv=np.asarray(data['uv'],dtype=np.float64).copy();nn=np.asarray(data['normals'],dtype=np.float64);faces=np.asarray(data['indices'],dtype=int).reshape(-1,3)
 if flip:uv[:,1]=1-uv[:,1]
 return {'p':pos,'uv':uv,'n':nn,'f':faces,'center':uv[faces].mean(axis=1)}
def choose_chart(g,r):
 a,b,c,d=r;v=g['center'];return np.flatnonzero((v[:,0]>=a)&(v[:,0]<=c)&(v[:,1]>=b)&(v[:,1]<=d))
def get_chart_data(g,faceids):
 trif=g['f'][faceids]; xy=g['uv'][trif]; physical=g['p'][trif];normal=g['n'][trif];cent=xy.mean(1);rad=np.max(np.linalg.norm(xy-cent[:,None,:],axis=2));
 det=(xy[:,1,0]-xy[:,0,0])*(xy[:,2,1]-xy[:,0,1])-(xy[:,1,1]-xy[:,0,1])*(xy[:,2,0]-xy[:,0,0]);assert np.min(np.abs(det))>1e-10
 jac=np.linalg.norm(np.cross(physical[:,1]-physical[:,0],physical[:,2]-physical[:,0]),axis=1)/np.abs(det)
 return {'tris':xy,'pos':physical,'normal':normal,'face_ids':faceids,'center':cent,'rad':rad,'tree':cKDTree(cent),'jac':jac,'det':det}
def interp(d,q):
 candidates=d['tree'].query_ball_point(q,r=d['rad']+1e-9,workers=1);positions=[];normals=[];jac=[];faceids=[];over=0;max_tie=0.
 for pt,ids in zip(q,candidates):
  ids=np.asarray(ids,int); tri=d['tris'][ids];p=pt-tri[:,0];a=tri[:,1]-tri[:,0];b=tri[:,2]-tri[:,0];det=d['det'][ids];u=(p[:,0]*b[:,1]-p[:,1]*b[:,0])/det;v=(a[:,0]*p[:,1]-a[:,1]*p[:,0])/det;w=1-u-v;ok=np.flatnonzero((u>=-1e-8)&(v>=-1e-8)&(w>=-1e-8));assert len(ok),pt
  if len(ok)>1:
   over+=1;Q=np.stack([w[ok],u[ok],v[ok]],1); pts=np.einsum('ij,ijk->ik',Q,d['pos'][ids[ok]]); max_tie=max(max_tie,float(np.max(np.linalg.norm(pts-pts[0],axis=1))))
  # on exact shared triangle edges choose the first; only position continuity is enforced, normal seams may remain original.
  o=ok[0];k=ids[o];W=np.array([w[o],u[o],v[o]]);positions.append(W@d['pos'][k]);normal=W@d['normal'][k];normals.append(normal/np.linalg.norm(normal));jac.append(d['jac'][k]);faceids.append(d['face_ids'][k])
 return np.asarray(positions),np.asarray(normals),np.asarray(jac),np.asarray(faceids),over,max_tie

def quant(x):
 return {'mean':float(np.mean(x)),'median':float(np.median(x)),'p95':float(np.quantile(x,.95)),'p99':float(np.quantile(x,.99)),'max':float(np.max(x))}
def w_quant(x,w):
 order=np.argsort(x);v=x[order];ww=w[order];cdf=np.cumsum(ww)/np.sum(ww);return {'weighted_mean':float(np.sum(x*w)/w.sum()),'weighted_median':float(np.interp(.5,cdf,v)),'weighted_p95':float(np.interp(.95,cdf,v)),'weighted_p99':float(np.interp(.99,cdf,v)),'max':float(np.max(x))}
def pct(x,w,t):return float(100*w[x>t].sum()/w.sum())
def clip(poly,ymax):
 out=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  inside=a[1]<=ymax;insideb=b[1]<=ymax
  if inside:out.append(a)
  if inside!=insideb:out.append(a+(b-a)*((ymax-a[1])/(b[1]-a[1])))
 return np.asarray(out)
def signed_area(poly):
 if len(poly)<3:return 0.
 a=poly[:,[0,2]];return float(np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1))*.5)
def bottom_contact(g,ids,threshold_mm):
 tri=g['p'][g['f'][ids]];full=np.asarray([signed_area(t)for t in tri]);below=np.asarray([signed_area(clip(t,threshold_mm/1000))for t in tri]);
 return {'bottom_projected_triangle_area_sum_mm2':float(np.abs(full).sum()*1e6),'height_clipped_projected_bottom_triangle_area_sum_mm2':float(np.abs(below).sum()*1e6),'bottom_projection_triangle_winding_positive':int((full>1e-16).sum()),'bottom_projection_triangle_winding_negative':int((full<-1e-16).sum()),'bottom_projection_triangle_winding_zero':int((np.abs(full)<=1e-16).sum()),'clipped_area_fraction_percent':float(100*np.abs(below).sum()/np.abs(full).sum())}
report={'support_id':'MAP001-SUPPORT-MASONRY-NATIVE-LOD-ERROR-001','baseline_delta':0,'integrated':False,'whole_visual':'Inherited original Veynor R3/Kilnmere R2 whole visual HOLD. Diagnostic only, no screenshot or art approval.','actual_native_export_sha256':sha(raw),'fixture':fixture,'sample_grid_xy':[nx,ny],'sample_offset_xy':[ox,oy],'sampling_method':'Staggered interior UV samples per each of six exact source charts; interpolation of actual native indexed triangle vertices and actual vertex normal values. Actual near triangle metric area Jacobian gives approximate represented area weights; UV sampling is dense but finite, not Hausdorff bound. Native imported UV vertically reversed relative to authored source charts, verified all triangles uniquely covered versus invalid unflipped control. Source 16-bit height map gradients normalized per texel and sampled at corresponding UV, never converted to physical displacement. Clipped bottom projection is the summed actual projected bottom triangle area, not collider/contact simulation.','assets':{}}
for name,a in native['assets'].items():
 rec=next(q for q in src['archive_ids']if name in q['name']);f=arc/rec['name'];assert hashlib.file_digest(f.open('rb'),'sha256').hexdigest()==rec['whole_sha256']
 with zipfile.ZipFile(f)as z:
  path=next(x for x in z.namelist()if x.endswith('/author/field.py'));field=z.read(path)
  charts=next(ast.literal_eval(x.value)for x in ast.parse(field).body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='charts'for t in x.targets))
 rows={};geos={};counts={}
 for tier,data in a.items():
  candidates={};covers={}
  for flip in [False,True]:
   g=geom(data,flip);mapped={k:choose_chart(g,r)for k,r in charts.items()};union=np.concatenate(list(mapped.values()));covers[str(flip)]={'matched_triangles':len(union),'unique_matched_triangles':len(np.unique(union)),'per_chart':{k:len(v)for k,v in mapped.items()}};candidates[flip]=(g,mapped)
  n=len(data['indices'])//3;assert covers['True']['matched_triangles']==covers['True']['unique_matched_triangles']==n and covers['False']['unique_matched_triangles']<n
  geos[tier]=candidates[True];counts[tier]=covers
 hpath=out/f'{name}_HeightSource16.png';hb=hpath.read_bytes();assert sha(hb)==src['source_height_maps'][name]['sha256'] and hb[24]==16
 height=np.asarray(Image.open(hpath));assert height.dtype==np.uint16 and height.ndim==2;H,W=height.shape;hh=height.astype(float)/65535.;gy,gx=np.gradient(hh);grad=np.hypot(gx,gy);assert np.ptp(hh)>0
 N=geos['Near'];F=geos['Far'];all_d=[];all_n=[];all_weight=[];all_delta_vert=[];max_tie=0.;actual_self=0.;shift_res=[]
 for chart,rect in charts.items():
  x0,y0,x1,y1=rect;u=(np.arange(nx)+ox)/nx;v=(np.arange(ny)+oy)/ny;uu,vv=np.meshgrid(u,v);q=np.column_stack([x0+(x1-x0)*uu.ravel(),y0+(y1-y0)*vv.ravel()]);ngeo=get_chart_data(N[0],N[1][chart]);fgeo=get_chart_data(F[0],F[1][chart]);np0,nn,nj,nfi,no,ntie=interp(ngeo,q);fp,fn,fj,ffi,fo,ftie=interp(fgeo,q)
  max_tie=max(max_tie,ntie,ftie);assert max_tie<1e-7
  # Actual translation-negative on copied native Near triangle position data, independent interpolation; known +1 mm along X.
  if chart=='top':
   qcheck=q[::47];pr,_,_,_,_,_=interp(ngeo,qcheck);selfpoint,_,_,_,_,_=interp(ngeo,qcheck);actual_self=max(actual_self,float(np.max(np.linalg.norm(pr-selfpoint,axis=1))*1000));ctrl={**ngeo,'pos':ngeo['pos']+np.array([.001,0.,0.])};moved,_,_,_,_,_=interp(ctrl,qcheck);shift_res=list(np.linalg.norm(moved-pr,axis=1)*1000);assert actual_self<1e-9 and np.max(np.abs(np.asarray(shift_res)-1))<1e-8
  delta=(fp-np0)*1000;d=np.linalg.norm(delta,axis=1);ang=np.rad2deg(np.arccos(np.clip(np.einsum('ij,ij->i',nn,fn),-1,1)));projection=np.einsum('ij,ij->i',delta,nn);weights=nj*(x1-x0)*(y1-y0)/len(q)*1e6
  height_at=map_coordinates(hh,[(1-q[:,1])*H-.5,q[:,0]*W-.5],order=1,mode='nearest');g_at=map_coordinates(grad,[(1-q[:,1])*H-.5,q[:,0]*W-.5],order=1,mode='nearest');hi=g_at>=np.quantile(g_at,.9);lo=g_at<=np.quantile(g_at,.5)
  k=int(np.argmax(d));k2=int(np.argmax(ang));rows[chart]={'query_count':len(q),'near_native_chart_triangles':len(N[1][chart]),'far_native_chart_triangles':len(F[1][chart]),'actual_near_surface_area_weight_sum_mm2':float(weights.sum()),'same_uv_3d_positional_error_mm':quant(d),'same_uv_native_normal_error_degrees':quant(ang),'absolute_delta_along_native_near_normal_mm':quant(np.abs(projection)),'absolute_vertical_difference_mm':quant(np.abs(delta[:,1])),'area_weighted_position_error_mm':w_quant(d,weights),'area_weighted_normal_error_degrees':w_quant(ang,weights),'represented_area_pct_positional_delta_above_0_25_0_5_1mm':{str(t):pct(d,weights,t)for t in [.25,.5,1.]},'represented_area_pct_native_normal_change_above_5_10_20deg':{str(t):pct(ang,weights,t)for t in [5,10,20]},'source_height_gradient_normalized_per_texel':quant(g_at),'source_height_normalized_min_max':[float(height_at.min()),float(height_at.max())],'height_gradient_top_decile_near_far_position_error_mm':quant(d[hi]),'height_gradient_lower_half_near_far_position_error_mm':quant(d[lo]),'height_gradient_top_decile_native_normal_error_deg':quant(ang[hi]),'height_gradient_lower_half_native_normal_error_deg':quant(ang[lo]),'worst_position_sample':{'source_chart_uv':q[k].tolist(),'near_triangle_id':int(nfi[k]),'far_triangle_id':int(ffi[k]),'native_near_position_mm':(np0[k]*1000).tolist(),'native_far_position_mm':(fp[k]*1000).tolist(),'delta_mm':delta[k].tolist(),'distance_mm':float(d[k])},'worst_native_normal_sample':{'source_chart_uv':q[k2].tolist(),'near_triangle_id':int(nfi[k2]),'far_triangle_id':int(ffi[k2]),'angle_degrees':float(ang[k2])},'numerical_triangle_edge_tie_count':[no,fo]}
  all_d.append(d);all_n.append(ang);all_weight.append(weights);all_delta_vert.append(np.abs(delta[:,1]))
 d=np.concatenate(all_d);ag=np.concatenate(all_n);w=np.concatenate(all_weight);c=[]
 for tol in [.01,.05,.1,.25,.5,1.]:
  n=bottom_contact(N[0],N[1]['bottom'],tol);f=bottom_contact(F[0],F[1]['bottom'],tol);nd=n['height_clipped_projected_bottom_triangle_area_sum_mm2'];fd=f['height_clipped_projected_bottom_triangle_area_sum_mm2'];c.append({'above_grade_tolerance_mm':tol,'near':n,'far':f,'far_minus_near_projected_support_area_mm2':fd-nd,'relative_far_vs_near_percent':100*(fd-nd)/nd if nd else None})
 a_tri=a['Near']['native_triangles'];f_tri=a['Far']['native_triangles'];report['assets'][name]={'original_author_field_path':path,'original_author_field_sha256':sha(field),'original_source_chart_bounds':charts,'native_uv_orientation_controls':counts,'source_16bit_height':{'dimensions':[W,H],'original_png_sha256':sha(hb),'actual_png_depth_bits':16,'distinct_input_height_sample_values':len(np.unique(height)).__int__(),'actual_min_max_uint16':[int(height.min()),int(height.max())],'physical_amplitude_claim':False},'near_native_triangles':a_tri,'far_native_triangles':f_tri,'native_triangle_reduction_pct':100*(a_tri-f_tri)/a_tri,'authored_switch_m':a['Near']['range_end_m'],'total_correspondence_queries':len(d),'near_surface_weighted_positional_error_mm':w_quant(d,w),'near_surface_weighted_native_shading_normal_difference_degrees':w_quant(ag,w),'represented_area_position_error_pct_above_mm':{str(t):pct(d,w,t)for t in [.25,.5,1.]},'represented_area_native_normal_error_pct_above_degrees':{str(t):pct(ag,w,t)for t in [5,10,20]},'max_actual_triangle_tie_position_m':max_tie,'near_self_interpolation_control_max_mm':actual_self,'copied_near_native_translation_control_samples':len(shift_res),'copied_near_native_translation_control_detected_mm_min_max':[min(shift_res),max(shift_res)],'charts':rows,'actual_bottom_triangle_projection_contact_height_thresholds':c}
 print(name,'actual chart correspondence',len(d),'near/far triangles',a_tri,f_tri,'weighted 3D mm',report['assets'][name]['near_surface_weighted_positional_error_mm'],'normal',report['assets'][name]['near_surface_weighted_native_shading_normal_difference_degrees'],'contact at .01',c[0]['relative_far_vs_near_percent'],flush=True)
(P/'proof'/('chart-lod-error.json' if fixture=='canonical' else 'chart-lod-error-relocated-sensitivity.json')).write_text(json.dumps(report,indent=2)+'\n')
