"""Complete 1.5m streetscape lead from original terminal joints and cropped/resized authored stone/slab units. Unit-length bevel zones, mortar and photographic metric UV scale preserved, not a node scaled to 37.5%."""
from pathlib import Path
from calver_header import identify
import argparse,sys,json
import numpy as np
def cutoff(v,f,joint):
 t=-v[:,2];q=t[f];keep=q.max(1)<(1.5 if joint else 2.)+1e-6;end=q.min(1)>3.5 if joint else np.zeros(len(f),bool);sel=f[keep|end];idx,inv=np.unique(sel,return_inverse=True);vv=v[idx].copy();old= -vv[:,2];vv[old>3.5,2]+=2.;return vv,inv.reshape(-1,3)
def form(v,f,curb,photo):
 t=-v[:,2];old=t.copy();start=1. if curb else 0.;lo=start+.022;hi=2.-.022;trim=np.minimum(np.maximum(t-lo,0),hi-lo)/(hi-lo)*.5;new=t-trim
 scale=np.where((t>lo)&(t<hi),1-.5/(hi-lo),1.)
 # On long limestone faces telescope the actual original sample, not the grain. At each registered vertex use its chart's local physical UV derivative projected on longitudinal +t. End caps keep original chart as their normal is axial.
 if photo:
  # The original asset's build_curb.py defines longitudinal U = t - owning stone index, clamped, and a separate cross-axis U on sawn end faces. Preserve that exact construction instead of estimating gradients or warping an atlas.
  uv=v[:,6:8];sector=np.where(old>=1.,1.,0.);native=np.clip(old-sector,0,1);is_long=np.abs(uv[:,0]-native)<2e-5;old_u=uv[:,0].copy();uv[is_long,0]=np.clip(new[is_long]-sector[is_long],0,1)
  changed=np.abs(old_u-uv[:,0])
 else:changed=np.zeros(len(v))
 v[:,2]=-new;nn=v[:,3:6];nn[:,2]/=scale;nn/=np.maximum(1.e-20,np.linalg.norm(nn,axis=1)[:,None]);tan=v[:,8:11];tan[:,2]*=scale;tan-=nn*np.sum(tan*nn,axis=1)[:,None];tan/=np.maximum(1e-20,np.linalg.norm(tan,axis=1)[:,None])
 return v,{'old_nominal_span':2.,'new_nominal_span':1.5,'unchanged_terminal_edge_zone_m':.022,'only_interior_axial_scale':float(1-.5/(hi-lo)),'actual_span_m':[-float(v[:,2].max()),-float(v[:,2].min())],'source_uv_changed_vertices':int((changed>1e-6).sum())}
def go():
 p=argparse.ArgumentParser()
 for c in ['foundation','hollis','palmer','out']:p.add_argument('--'+c,type=Path,required=True)
 a=p.parse_args();sys.path.insert(0,str(a.hollis.resolve()));sys.path.append(str(a.palmer.resolve()));import form_hollis as H;from build_curve import read
 H.MATS.update({'Limestone':(.38,.34,.27,0,.78),'Kerf':(.20,.19,.17,0,.81),'Footpath':(.32,.31,.29,0,.76),'FootJoint':(.23,.22,.20,0,.81)});doc={'asset':'D-INTERSECTION-001, Calver Yard R1 adapter, not another asset','instances_per_assembled_junction':4,'tiers':{}}
 for tier in ['Near','Far']:
  parts=[];details={}
  for role,n in [('Curb','D-CURB-001'),('Walk','D-SIDEWALK-001')]:
   for i,(v,f)in enumerate(read(a.foundation/(n+'-'+tier+'.glb'))):
    vv,ff=cutoff(v,f,i!=0);vv,diag=form(vv,ff,role=='Curb',role=='Curb'and i==0);name=role+('Joint'if i else'Body');parts.append((name,{'Curb':['Limestone','Kerf'],'Walk':['Footpath','FootJoint']}[role][i],vv,ff));details[name]=diag
  path=a.out/('CalverLead15-'+tier+'.glb');rr=identify(path,'CalverLead15'+tier,H.glb(path,parts));rr['adaptation']=details;doc['tiers'][tier]=rr;print(tier,rr['total_triangles'],rr['bytes'],rr['sha256'],flush=True)
 (a.out/'adapter-register.json').write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':go()
