"""Release check of true mounted-side openings, finished profile change and cap quality."""
import json,numpy as np,sys
from pathlib import Path
s=Path(sys.argv[1]);base=Path(sys.argv[2]) if len(sys.argv)>2 else None
src=(Path(__file__).parent/'window_witness.py').read_text();ns={};exec(src[:src.index('report={}')],ns);cut=ns['cuts'];xy=ns['xy'];tri=ns['tri'];corn=ns['corn'];toward=ns['toward'];labs=ns['labels']
def digest(d):
 out={};ns['p']=d;cut.__globals__['tri'].cache_clear()
 for lv in ['Near','Far']:
  allg=[];minarea=[];worstangle=0;minquality=[]
  for i in range(4):
   whole=[]
   for dz in [.009,.013,.018,.023]:
    for t in [.17,.28,.39,.50,.61,.72,.83]:
     q=xy(i,dz,t);vals=cut(lv,labs[i],2,q);whole.append(vals)
     if len(vals)==6:allg.append([1000*(vals[2]-vals[1]),1000*(vals[4]-vals[3]),1000*(vals[3]-vals[2])])
   assert all(len(x)==len(whole[0]) for x in whole)
   ax=toward[i];pn=np.r_[-ax[1],ax[0],0];coords=tri(lv,labs[i]);sel=coords[np.max(abs((coords-np.r_[corn[i],0])@pn),axis=1)<2.e-6];a,b,c=sel.transpose(1,0,2);ab=b-a;ac=c-a;area=np.linalg.norm(np.cross(ac,ab),axis=1);n=np.cross(ac,ab)/area[:,None];q=area/(np.sum(ab*ab,axis=1)+np.sum(ac*ac,axis=1)+np.sum((b-c)**2,axis=1));minquality.append(float(np.min(q)));minarea.append(float(min(area)/2*1e6));worstangle=max(worstangle,float(np.degrees(np.arccos(np.clip(np.min(abs(n@pn)),0,1)))))
  arr=np.array(allg);out[lv]={'nominal_rear_open_channel_depth_mm_range':[] if len(arr)==0 else np.ptp(arr[:,0]).item(),'n_open_section_measurements':len(arr),'open_channel_min_max_mm':[] if len(arr)==0 else [[float(np.min(arr[:,j])),float(np.max(arr[:,j]))] for j in range(3)],'worst_metric_cut_normal_deviation_deg':worstangle,'smallest_actual_cap_triangle_area_mm2':min(minarea),'worst_triangle_twice_area_over_sum_edge_squared':min(minquality)}
 return out
final=digest(s);old=digest(base) if base else None
for L in ('Near','Far'):
 assert final[L]['n_open_section_measurements']==112
 a=final[L]['open_channel_min_max_mm'];assert a[0][0]>28 and a[1][0]>29 and 3.69<a[2][0]<=a[2][1]<3.71
 assert final[L]['worst_metric_cut_normal_deviation_deg']<.3
out={'actual_earlier_solid_stock':old,'actual_twin_open_back_channels':final,'scope':'Same native-profile core section at 112 representative points per LOD. Old R2 truly solid stock stopped rays; only current near/far have the two open-backed returns and rigid centre fold. Hole volume and support are fictional urban facade construction, not real engineering.','pass':True}
(s/'physical-open-rear-channels-and-cut.json').write_text(json.dumps(out,indent=2)+'\n');print(final)
