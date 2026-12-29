"""Original decorative warm floating fleck art, not a physical process, ignition, heat, light, weapon or actual material movement."""
from pathlib import Path
import json,numpy as np
from collections import Counter
r=Path(__file__).resolve().parents[1]
def shape(name,V,faces):
 V=np.asarray(V,float);F=[]
 for f in faces:
  f=list(f);a,b,c=V[f]
  if np.dot(np.cross(b-a,c-a),(a+b+c)/3-V.mean(0))<0:f=[f[0],f[2],f[1]]
  F.append(f)
 E=Counter(tuple(sorted((f[i],f[(i+1)%3])))for f in F for i in range(3));assert set(E.values())=={2}
 volume=sum(np.dot(V[a],np.cross(V[b],V[c]))/6 for a,b,c in F);assert volume>0
 (r/'production'/f'SM_URB_Corbelmere{name}_002.obj').write_text('# Original closed ornamental atmospheric art, no real process\n'+'\n'.join('v %.8f %.8f %.8f'%tuple(x)for x in V)+'\n'+'\n'.join('f %d %d %d'%tuple(i+1 for i in f)for f in F)+'\n')
 return {'name':name,'vertices':len(V),'triangles':len(F),'edges':len(E),'closed_every_edge_two_faces':True,'signed_volume_art_space':float(volume)}
# Warm, irregular flattened curved fleck profile distinct from Elmwick's roughly isotropic faceted glints.
V=[[.02,.02,.15],[-.04,-.03,-.09],[.50,.01,.015],[.26,.27,.035],[-.12,.39,-.045],[-.45,.04,.01],[-.34,-.28,.02],[.12,-.33,-.025],[.38,-.19,.025]]
F=[]
for i,a in enumerate(range(2,9)):
 b=2+(i+1)%7
 for k in [0,1]:F.append([k,a,b])
flake=shape('CurvedFleck',V,F)
V=[[.01,.01,.21],[-.04,-.02,-.14],[.43,.01,.01],[.02,.32,-.03],[-.41,.02,.05],[-.02,-.29,-.01]];F=[]
for i,a in enumerate(range(2,6)):
 b=2+(i+1)%4
 for k in [0,1]:F.append([k,a,b])
bead=shape('WarmLentil',V,F)
# Hand-authored slow local pose paths (no actual wind, heat or fire response).
rows=[
('copper-low-left',0,[.50,1.97,-3.14],[.74,2.16,-3.05],.044,.033,.00,.80,[.8,.37,.1],[1.1,.60,.38],[.74,.39,.15],.73),
('ochre-high-left',1,[.65,2.17,-2.91],[.85,2.33,-2.99],.034,.026,.07,.87,[.3,.7,.5],[.31,.63,.11],[.90,.57,.25],.70),
('near-center-soft',0,[.91,1.94,-2.93],[1.04,2.19,-2.87],.050,.035,.11,.82,[.25,-.3,.8],[.48,1.07,-.64],[.85,.49,.20],.76),
('muted-center-lentil',1,[1.10,2.12,-3.20],[1.25,2.31,-3.10],.034,.027,.19,.77,[.4,.1,.3],[1.15,-.46,.66],[.70,.41,.18],.62),
('near-high-copper',0,[1.20,2.18,-2.84],[1.34,2.32,-2.91],.042,.032,.02,.91,[.7,.69,.1],[.42,.65,.24],[.89,.56,.22],.64),
('central-dull-cinder-like-art',0,[1.31,1.98,-3.02],[1.49,2.15,-3.10],.045,.038,.14,.81,[.2,.2,.6],[.7,.5,-.48],[.65,.32,.10],.70),
('right-soft-lentil',1,[1.64,2.04,-2.90],[1.82,2.26,-2.94],.037,.029,.09,.88,[.1,.31,.8],[-.34,.45,.65],[.91,.59,.25],.74),
('rear-right-flake',0,[1.58,2.20,-3.16],[1.83,2.34,-3.06],.045,.038,.20,.77,[.5,.5,.7],[.6,-.5,.94],[.72,.38,.14],.67),
('far-right-warm-fleck',0,[1.83,1.96,-3.04],[2.00,2.14,-3.16],.041,.032,.27,.68,[.7,.1,.3],[.8,.39,-.6],[.88,.48,.16],.70),
('left-rear-pin-soft',0,[.53,2.08,-3.19],[.70,2.28,-3.12],.037,.029,.30,.68,[.3,.6,.2],[-.65,.22,.75],[.75,.43,.17],.58),
('upper-middle-lentil',1,[1.41,2.17,-3.08],[1.57,2.34,-2.96],.031,.025,.35,.63,[.3,.7,.5],[.12,.68,.11],[.94,.62,.29],.66)]
P=[{'id':n,'shape_role':i,'a':a,'b':b,'width':w,'length':l,'delay':d,'life':t,'ro':ro,'turn':spin,'color':c,'opacity':o,'side_phase':round(.31+j*.713,5)}for j,(n,i,a,b,w,l,d,t,ro,spin,c,o)in enumerate(rows)]
reg={'asset':'M-EMBER-002','name':'Corbelmere suspended warm ornamental flecks','revision':'R1','scope':'Purely fictional decorative atmospheric slow warm flecks, authored curved visual paths and closed artist shapes only. No actual heat, light source, ignition, combustion, weapon, hazardous material, electrical or physical particle process, collision, audio or game mechanics. No relationship to actual fire; optional art.','receiver_scene':'PF_MarwickEnclosedStairwellFixture_001.tscn','source_receiver_scope':'Exact original optional stair fixture physical and optical stock source; open lower void/not a complete room or gameplay movement test.','design_envelope_world_min':[.30,1.86,-3.26],'design_envelope_world_max':[2.20,2.40,-2.78],'visual_duration_s':8.4,'pieces':P}
(r/'production/art_profile.json').write_text(json.dumps(reg,indent=2)+'\n');(r/'production/CorbelmereData.gd').write_text('extends RefCounted\nconst PROFILE='+json.dumps(reg,separators=(',',':'))+'\n')
(r/'evidence/editable-closed-art.json').write_text(json.dumps({'source_roles':[flake,bead],'actual_enabled_shape_triangle_proxy':7*14+4*8,'scope':'Original closed nonphysical art shape roles, no actual material process.'},indent=2)+'\n')
