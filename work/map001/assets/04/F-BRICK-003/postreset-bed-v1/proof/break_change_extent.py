"""Independent first-surface x-rays sampled over the full broken plane to quantify where the native mesh change occurred. Not shaded pixels."""
from pathlib import Path
import json,numpy as np,os
P=Path(__file__).resolve().parents[1];O=Path(os.environ.get('BRACKEN_ORIGINAL',str(P.parent/('r2'if(P.parent/'r2/production').is_dir()else'Bracken')/'production')))
Y=np.linspace(.00013,.04989,199);Z=np.linspace(-.02082,.02187,173)
def sample(f):
 p=[];t=[]
 for l in f.read_text().splitlines():
  if l.startswith('v '):p.append(list(map(float,l[2:].split())))
  if l.startswith('f '):t.append([int(x.split('/')[0])-1 for x in l[2:].split()])
 V=np.array(p)[np.asarray(t)];R=np.full((len(Y),len(Z)),-np.inf)
 for q in V:
  if q[:,0].max()<.04:continue
  a,b,c=q;u=b-a;v=c-a;det=u[1]*v[2]-u[2]*v[1]
  if abs(det)<1e-15:continue
  yi,yj=np.searchsorted(Y,[q[:,1].min()-1e-11,q[:,1].max()+1e-11]);zi,zj=np.searchsorted(Z,[q[:,2].min()-1e-11,q[:,2].max()+1e-11])
  if yi>=yj or zi>=zj:continue
  dy=Y[yi:yj,None]-a[1];dz=Z[None,zi:zj]-a[2];w=(dy*v[2]-dz*v[1])/det;h=(u[1]*dz-u[2]*dy)/det;m=(w>=0)&(h>=0)&(w+h<=1);x=a[0]+w*u[0]+h*v[0]
  sl=R[yi:yj,zi:zj];np.maximum(sl,np.where(m,x,-np.inf),out=sl)
 return R
out={}
for t in ('Near','Far'):
 a=sample(O/'meshes'/(t+'_Body.obj'));b=sample(P/'production/meshes'/(t+'_Body.obj'));finite=np.isfinite(a)&np.isfinite(b)
 with np.errstate(invalid='ignore'):delta=(a-b)*1000
 roi=((Y[:,None]>=.014)&(Y[:,None]<=.030)&(Z[None,:]>=-.008)&(Z[None,:]<=.009));far=finite&~roi;ring=np.abs(delta[far]);v=delta[finite&roi]
 out[t]={'original_and_new_total_joint_native_sites':int(finite.sum()),'silhouette_coverage_xor_sites':int(np.count_nonzero(np.isfinite(a)^np.isfinite(b))),'outside_16x17mm_window_sites':len(ring),'outside_equal_within_0_01mm':int(sum(ring<.01)),'outside_max_mm':float(ring.max()),'outside_p95_mm':float(np.quantile(ring,.95)),'inside_positive_max_deeper_mm':float(v.max()),'inside_greater_0_5mm_count':int(sum(v>.5))}
 # The previous small window is retained as a control rather than retroactively enlarged.
 # The current feature was deliberately extended to the fourth pore in Near.
 outer=finite&~((Y[:,None]>=.012)&(Y[:,None]<=.033)&(Z[None,:]>=-.009)&(Z[None,:]<=.014));v=np.abs(delta[outer]);out[t]['outside_full_21x23mm_bed_plus_pore_window']={'sites':len(v),'unchanged_within_0_01mm':int((v<.01).sum()),'median_mm':float(np.median(v)),'max_mm':float(v.max()),'p95_mm':float(np.quantile(v,.95))}
print(out);(P/'proof/physical-change-extent.json').write_text(json.dumps(out,indent=2)+'\n')
