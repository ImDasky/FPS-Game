"""Independent actual authored OBJ face intersection; no source formula height evidence mistaken for exported geometry."""
from pathlib import Path
import json,numpy as np,hashlib
r=Path(__file__).resolve().parents[1];prev=r.parent/'repair-mortar-r1';P=r/'production';E=r/'evidence';sh=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def read(file):
 v=[];F=[]
 for line in file.read_text().splitlines():
  if line.startswith('v '):v.append(list(map(float,line.split()[1:])))
  elif line.startswith('f '):F.append([int(x.split('/')[0])-1 for x in line.split()[1:]])
 return np.asarray(v)*1000,np.asarray(F)
def hit(v,F,x,z):
 t=v[F];m=(np.min(t[:,:,0],axis=1)<=x)&(np.max(t[:,:,0],axis=1)>=x)&(np.min(t[:,:,2],axis=1)<=z)&(np.max(t[:,:,2],axis=1)>=z);T=t[m]
 for q in T:
  uv=q[:,[0,2]];M=np.column_stack((uv[0]-uv[2],uv[1]-uv[2]));a=np.linalg.solve(M,np.array([x,z])-uv[2]);w=np.r_[a,1-a.sum()]
  if min(w)>=-1e-8:return float(np.dot(w,q[:,1]))
 raise ValueError((x,z))
rows=[];files={}
for tier in ['Near','Far']:
 n='SM_Bramwell_RepairContact_'+tier+'.obj';f1=prev/'production'/n;f2=P/n;files[tier]=[sh(f1),sh(f2)];v1,f_1=read(f1);v2,f_2=read(f2)
 for z in [520.,630.,725.,810.,910.]:
  for x in [350.,360.,370.,377.,382.,387.,395.,410.,435.]:
   a=hit(v1,f_1,x,z);b=hit(v2,f_2,x,z);rows.append({'tier':tier,'x_mm':x,'z_mm':z,'first_actual_surface_y_mm':a,'revised_actual_surface_y_mm':b,'actual_delta_mm':b-a})
out={'scope':'Independent exported OBJ triangle-plane probes at same real x,z; no generated source formula substituted. Different photometric donor source and thicker rolled shoulder are real geometry. Local comparisons only.','mesh_hashes':files,'actual_profiles':rows,'number_of_actual_probes_each_revision':len(rows),'max_signed_delta_mm':max(q['actual_delta_mm']for q in rows),'max_abs_delta_mm':max(abs(q['actual_delta_mm'])for q in rows)}
(E/'actual-triangle-contact-profile-comparison.json').write_text(json.dumps(out,indent=2)+'\n');print(out['number_of_actual_probes_each_revision'],out['max_signed_delta_mm'],out['max_abs_delta_mm'])
