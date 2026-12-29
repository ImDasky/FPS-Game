"""Closed original ornamental visual glint shape refinement. No actual electrical/ignition or functional systems."""
from pathlib import Path
import json,numpy as np
from collections import Counter
r=Path(__file__).resolve().parents[1]
def glint(name,V,ring):
 V=np.asarray(V,float);F=[]
 for j,a in enumerate(ring):
  b=ring[(j+1)%len(ring)]
  for k in [0,1]:
   f=[k,a,b];x,y,z=V[f]
   if np.dot(np.cross(y-x,z-x),(x+y+z)/3-V.mean(0))<0:f=[k,b,a]
   F.append(f)
 E=Counter(tuple(sorted((f[i],f[(i+1)%3])))for f in F for i in range(3));assert set(E.values())=={2}
 vol=sum(np.dot(V[a],np.cross(V[b],V[c]))/6 for a,b,c in F);assert vol>0
 (r/'production'/f'SM_URB_Ravensill{name}_002.obj').write_text('# Original closed nonphysical ornamental glint R2\n'+'\n'.join('v %.8f %.8f %.8f'%tuple(x)for x in V)+'\n'+'\n'.join('f %s'%(' '.join(str(i+1)for i in f))for f in F)+'\n')
 return {'shape':name,'source_vertices':len(V),'source_triangles':len(F),'all_edges_two_incident':True,'source_edges':len(E),'signed_volume_art_units':float(vol)}
# Oval irregular shoulders/tipped ends, shorten visual stroke; visibly broad compact separate glint forms.
core=glint('CoreChip',[[.02,.52,0],[-.06,-.48,0],[.54,.05,.02],[.02,-.06,.52],[-.45,.07,-.02],[-.06,.03,-.46]],[2,3,4,5])
chip=glint('ShoulderedChip',[[.10,.48,.03],[-.08,-.51,-.02],[.52,.06,.04],[.27,-.13,.43],[-.28,.02,.46],[-.51,.11,-.045],[-.21,.025,-.39],[.24,-.09,-.41]],[2,3,4,5,6,7])
reg=json.loads((r.parent/'r1/production/art_profile.json').read_text());reg['revision']='R2';reg['scope']+=' R2 shape and art opacity refinement only: broaden short local ornaments and reduce pin-streak proportions; keep exact source anchors, positions, rotations, phases and local one-shot timing.'
dims=[(.014,.022,0),(.011,.029,1),(.012,.030,1),(.0105,.033,1),(.011,.023,1),(.013,.021,0),(.0115,.027,1)]
tone=[[1.,.95,.82],[1.,.80,.49],[1.,.78,.45],[1.,.76,.44],[1.,.90,.67],[1.,.95,.78],[1.,.80,.48]]
alpha=[.99,.93,.92,.89,.91,.98,.92]
for i,p in enumerate(reg['pieces']):
 p['width'],p['length'],p['shape_role']=dims[i];p['color']=tone[i];p['opacity']=alpha[i]
(r/'production/art_profile.json').write_text(json.dumps(reg,indent=2)+'\n');(r/'production/RavensillData.gd').write_text('extends RefCounted\nconst PROFILE='+json.dumps(reg,separators=(',',':'))+'\n')
(r/'evidence/editable-closed-art.json').write_text(json.dumps({'source_roles':[core,chip],'static_native_triangle_upper_bound':2*8+5*12,'scope':'Two original closed compact glint shape roles with broad irregular shoulders; no actual electrical or hazardous function.'},indent=2)+'\n')
