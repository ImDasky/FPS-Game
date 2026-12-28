"""R2: preserve the accepted geometry of the R1 road/lids. Narrow the conspicuous R1 46mm bright flange to a physically folded 27mm cast receiver, insert a sloping scanned aggregate transition and a shallow protected ring land."""
from pathlib import Path
import argparse,sys,json,hashlib
import numpy as np
from PIL import Image
def go():
 ap=argparse.ArgumentParser()
 for k in ['r1source','r1stock','foundation','asphalt-height','out']:ap.add_argument('--'+k,required=True,type=Path)
 a=ap.parse_args();sys.path.insert(0,str(a.r1source.resolve()));import form_hollis as H
 heights=np.asarray(Image.open(a.asphalt_height),dtype=float)/65535;tread=np.asarray(Image.open(a.r1stock/'metal_plate_disp_1k.png'),dtype=float)/65535;assert H.sha(a.r1stock/'metal_plate_disp_1k.png')==H.PINS['disp']
 target={'asset_id':'D-ROAD-004','revision':'R2, physical shoulder trial only; still a single baseline asset','unit':'meter','upgrade':'R1 metal outer radius +46mm -> R2 +27 mm; raised optical land only +8.4 to +15.8 mm. Formed intervening -2.45 mm groove. Reuse exact 0.128m K-METAL-005 oxide micrograin; protected frame with no indiscriminate bright contact. The original tread and outside asphalt are neither repainted nor remeshed.','tiers':{}}
 H.MATS['ProtectedIron']=(.041,.045,.047,.23,.751)
 for near in [True,False]:
  tier='Near'if near else'Far';st=.016 if near else .031;fon=a.foundation/('D-ROAD-001-'+tier+'.glb');assert H.sha(fon)==H.PINS[tier];ins=H.read(fon);roles=[]
  for ix,(v,f)in enumerate(ins):
   u,t=H.trim(v,f);roles.append(('ExistingRoad'if ix==0 else'ExistingAsphaltMicrodetail','Asphalt'if ix==0 else'AsphaltDetail',u,t))
  (nm,v,f),pd=H.make_patch(ins[0][0],st,heights,near);newbed=[(v,f)];li=[];sub=[];scale=.5/.128
  for box in H.LIDS:
   n=box[0];groups,diag=H.make_lid(box,st,H.gaussian_filter(tread,2.4 if near else 7.,mode='wrap'),near);li.append(diag);cover,ed,_=groups;sub.append((cover[0],'WeatheredTread',cover[1],cover[2]));e=ed[1].copy();e[:,6:8]*=scale;sub.append((ed[0],'ProtectedIron',e,ed[2]))
   outer=H.ring(box,.046,st);m=len(outer);rr=[.046,.040,.033,.027];verts=[];uv=[];faces=[]
   for j,off in enumerate(rr):
    q=H.ring(box,off,st);u=q*.4+[.333,.176];y=np.full(m,-.0017)if j in [0,3]else (-.00085-.0003*j+(H.sample(heights,u)-.49)*.0018)
    verts.append(H.topxyz(q,y));uv.append(u)
    if j:
     j0=(j-1)*m;j1=j*m
     for i in range(m):k=(i+1)%m;faces.extend([[j0+i,j0+k,j1+k],[j0+i,j1+k,j1+i]])
   vv,ff=H.mesh(np.concatenate(verts),np.concatenate(uv),faces);newbed.append((vv,ff))
   shell=H.column(box,[(.027,-.0017),(.0253,-.0012),(.0236,-.00136),(.0214,-.00245),(.0197,-.00245),(.0172,-.0005),(.0158,.0004),(.0084,.0004),(.006,-.0007),(.0051,-.0025),(.0051,-.0157),(.0044,-.017),(-.013,-.017),(-.015,-.018),(-.015,-.0265),(.027,-.0265),(.027,-.0017)],st,n+'Receiver')
   H.welded_edges([shell]);e=shell[1].copy();e[:,6:8]*=scale;sub.append((shell[0],'ProtectedIron',e,shell[2]))
  nm,v,f=H.merge('RepairBed',newbed);roles.append((nm,'RepairAggregate',v,f));roles+=sub
  z=H.glb(a.out/('Hollis-'+tier+'.glb'),roles);z['physically_cut_bed']=pd;z['physical_lids']=li;target['tiers'][tier]=z;print(tier,z['total_triangles'],z['bytes'],z['sha256'],flush=True)
 (a.out/'geometry-register.json').write_text(json.dumps(target,indent=2)+'\n')
if __name__=='__main__':go()
