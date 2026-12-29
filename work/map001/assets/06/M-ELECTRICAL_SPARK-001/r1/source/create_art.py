"""Original local ornamental glint artwork on inert modeled window-pull hardware.
No electrical equipment/circuit, actual spark/ignition process, real-world mechanism, dangerous equipment or gameplay."""
from pathlib import Path
import json,numpy as np
from collections import Counter
r=Path(__file__).resolve().parents[1]
# Closed tapered ornamental glint, unit art-space geometry, not a physical particle model.
V=np.array([[0,.52,0],[0,-.48,0],[.5,.065,.02],[.02,.04,.45],[-.47,.01,-.02],[-.04,.055,-.41]])
F=[]
for i,a in enumerate([2,3,4,5]):
 b=[2,3,4,5][(i+1)%4]
 for k in [0,1]:
  t=[k,a,b];x,y,z=V[t]
  if np.dot(np.cross(y-x,z-x),(x+y+z)/3-V.mean(0))<0:t=[k,b,a]
  F.append(t)
E=Counter(tuple(sorted((a[i],a[(i+1)%3])))for a in F for i in range(3));assert set(E.values())=={2}
volume=sum(np.dot(V[a],np.cross(V[b],V[c]))/6 for a,b,c in F);assert volume>0
(r/'production/SM_URB_RavensillGlint_001.obj').write_text('# Original closed ornamental game glint\n'+'\n'.join('v %.8f %.8f %.8f'%tuple(x)for x in V)+'\n'+'\n'.join('f %s'%(' '.join(str(i+1)for i in f)) for f in F)+'\n')
# Native local artist-authored poses, no actual electrical source or causal real-world model.
P=[
 dict(id='ivory-core',a=[.681,.631,-.185],b=[.686,.620,-.197],width=.009,length=.022,delay=.04,life=.30,ro=[.55,.1,.72],turn=[.08,.12,.24],color=[1.0,.91,.71],opacity=.94),
 dict(id='pale-left-feather',a=[.676,.628,-.187],b=[.627,.576,-.218],width=.0048,length=.042,delay=.06,life=.49,ro=[.36,.9,-.68],turn=[.42,.17,.25],color=[.97,.73,.36],opacity=.88),
 dict(id='warm-right-accent',a=[.688,.629,-.188],b=[.732,.579,-.221],width=.0053,length=.045,delay=.10,life=.41,ro=[-.34,.15,.69],turn=[.21,.26,.20],color=[1.0,.67,.29],opacity=.82),
 dict(id='fine-low-glint',a=[.682,.621,-.194],b=[.693,.536,-.244],width=.0042,length=.051,delay=.125,life=.53,ro=[-.2,.45,.14],turn=[.30,.08,.10],color=[.88,.61,.28],opacity=.76),
 dict(id='warm-upper-tip',a=[.680,.636,-.188],b=[.701,.666,-.224],width=.0044,length=.029,delay=.15,life=.34,ro=[.45,.6,.51],turn=[-.18,.27,-.14],color=[.96,.80,.48],opacity=.80),
 dict(id='second-ivory-flash',a=[.684,.630,-.189],b=[.688,.612,-.199],width=.0076,length=.019,delay=.43,life=.26,ro=[-.2,.65,-.6],turn=[.12,-.1,.4],color=[1.,.87,.66],opacity=.91),
 dict(id='second-slender-return',a=[.683,.623,-.194],b=[.65,.557,-.25],width=.0045,length=.039,delay=.46,life=.45,ro=[.17,-.5,-.42],turn=[.26,.24,.16],color=[.98,.66,.31],opacity=.79)]
reg={'asset':'M-ELECTRICAL_SPARK-001','name':'Ravensill inert hardware ornamental glint','revision':'R1','scope':'Purely fictional local one-shot ornamental glint visual with artist-authored poses. Attached only as a placement reference to inert architectural window pull geometry. No actual electrical system, heat, light source, real spark generation, combustion, ignition, weapon, gameplay, audio or collision.','original_receiver_scene':'PF_HolbeckEnclosedRoomFixture_003.tscn','original_inert_prop_mesh':'Frame/Visual/InnerPull','registered_prop_anchor_xy_m':[.680,.636],'anchor_actual_interior_surface_z_expected_m':-.1544,'visual_only_duration_s':1.20,'pieces':P}
(r/'production/art_profile.json').write_text(json.dumps(reg,indent=2)+'\n')
(r/'production/RavensillData.gd').write_text('extends RefCounted\nconst PROFILE='+json.dumps(reg,separators=(',',':'))+'\n')
(r/'evidence/editable-closed-art.json').write_text(json.dumps({'vertices':len(V),'triangles':len(F),'all_edges_two_incident':True,'signed_volume_artist_units':float(volume),'registered_instances':len(P),'enabled_static_triangle_proxy':len(F)*len(P),'scope':'Actual original closed editable ornamental visual geometry. No equipment or real process.'},indent=2)+'\n')
