"""Original soft-tinted irregular visual-only fleck art. No actual heat, ignition, real process or gameplay mechanism."""
from pathlib import Path
import json,numpy as np
from collections import Counter
r=Path(__file__).resolve().parents[1]
def body(name,V,ring):
 V=np.asarray(V,float);F=[]
 for k,a in enumerate(ring):
  b=ring[(k+1)%len(ring)]
  for pole in [0,1]:
   f=[pole,a,b];x,y,z=V[f]
   if np.dot(np.cross(y-x,z-x),(x+y+z)/3-V.mean(0))<0:f=[pole,b,a]
   F.append(f)
 E=Counter(tuple(sorted((f[i],f[(i+1)%3])))for f in F for i in range(3));assert set(E.values())=={2}
 volume=sum(np.dot(V[a],np.cross(V[b],V[c]))/6 for a,b,c in F);assert volume>0
 # Native UVs for softly attenuated ornamental outer silhouette, not a physics function.
 uv=V[:,:2]+.5
 obj=r/'production'/f'SM_URB_Corbelmere{name}_002.obj'
 obj.write_text('# Original closed decorative soft fleck R2\n'+'\n'.join('v %.8f %.8f %.8f'%tuple(x)for x in V)+'\n'+'\n'.join('vt %.8f %.8f'%tuple(x)for x in uv)+'\n'+'\n'.join('f '+' '.join(f'{i+1}/{i+1}'for i in f)for f in F)+'\n')
 return {'name':name,'vertices':len(V),'triangles':len(F),'edges':len(E),'all_edges_two_faces':True,'signed_volume_art_units':float(volume)}
# Irregular convex/notched shoulder profile, lower thickness, curved highlight.
flake=body('CurvedFleck',[[.035,-.012,.095],[-.045,.02,-.07],[.44,.025,.018],[.33,.21,.01],[.06,.40,-.03],[-.20,.29,-.022],[-.44,.12,.018],[-.48,-.09,.035],[-.23,-.33,.012],[.10,-.28,-.04],[.37,-.19,-.012]],list(range(2,11)))
lentil=body('WarmLentil',[[.02,.01,.16],[-.025,-.02,-.12],[.37,.04,.015],[.13,.31,-.025],[-.24,.22,.023],[-.40,-.08,.027],[-.01,-.30,-.022]],list(range(2,7)))
reg=json.loads((r.parent/'r1/production/art_profile.json').read_text());reg['revision']='R2';reg['scope']+=' R2 replaces horizontal presentation with staggered high/mid/low hand-authored small art paths, muted tones and UV-softened silhouette.'
A=[
([.50,1.92,-3.14],[.70,1.95,-3.05],.034,.028,.02,.86,[.59,.43,.28],.60),
([.65,2.31,-2.91],[.85,2.28,-2.99],.025,.021,.06,.86,[.78,.57,.37],.59),
([.91,2.10,-2.89],[1.04,2.03,-2.84],.035,.028,.13,.83,[.66,.49,.31],.68),
([1.10,2.30,-3.20],[1.25,2.34,-3.10],.023,.020,.24,.73,[.64,.48,.32],.53),
([1.20,1.94,-2.84],[1.34,2.12,-2.91],.033,.026,.05,.90,[.81,.59,.34],.60),
([1.31,2.22,-3.16],[1.49,2.18,-3.05],.032,.023,.17,.80,[.52,.37,.24],.55),
([1.64,1.93,-2.90],[1.82,1.96,-2.94],.027,.023,.09,.88,[.76,.56,.33],.62),
([1.58,2.32,-3.16],[1.83,2.27,-3.06],.031,.025,.22,.74,[.64,.46,.29],.52),
([1.83,2.12,-3.15],[1.99,2.05,-3.13],.027,.024,.30,.66,[.74,.50,.30],.57),
([.53,2.21,-3.19],[.70,2.34,-3.12],.025,.021,.34,.63,[.58,.44,.30],.48),
([1.41,1.92,-3.08],[1.57,2.00,-2.96],.023,.021,.40,.58,[.82,.63,.41],.57)]
for p,(a,b,w,l,d,t,c,o) in zip(reg['pieces'],A):
 p.update(a=a,b=b,width=w,length=l,delay=d,life=t,color=c,opacity=o)
(r/'production/art_profile.json').write_text(json.dumps(reg,indent=2)+'\n');(r/'production/CorbelmereData.gd').write_text('extends RefCounted\nconst PROFILE='+json.dumps(reg,separators=(',',':'))+'\n')
(r/'evidence/editable-closed-art.json').write_text(json.dumps({'source_roles':[flake,lentil],'actual_enabled_static_triangles':7*18+4*10,'scope':'Original closed irregular visual fleck profiles with actual UV source for soft silhouette. No actual material dynamics.'},indent=2)+'\n')
