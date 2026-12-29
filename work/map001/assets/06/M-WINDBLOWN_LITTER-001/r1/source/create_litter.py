"""Original visual folded paper and leaf silhouettes with artist-keyframed motion.
No physical wind model, real-world process or gameplay interaction."""
from pathlib import Path
import json,numpy as np,math,hashlib
from collections import Counter
r=Path(__file__).resolve().parents[1]
def ribbon(name,front,uvs,nx,ny,thickness,kind):
 V=np.array(front,float);n=len(V);V=np.vstack([V,V-[0,0,thickness]])
 UV=np.array(uvs+uvs)
 faces=[]
 for iy in range(ny-1):
  for ix in range(nx-1):
   a=iy*nx+ix;b=a+1;c=a+nx;d=c+1
   for f in [(a,b,d),(a,d,c)]:
    faces.append(('front',f));faces.append(('reverse',(f[2]+n,f[1]+n,f[0]+n)))
 border=list(range(nx))+[i*nx+nx-1 for i in range(1,ny)]+[i for i in range(n-2,n-nx-1,-1)]+[i*nx for i in range(ny-1,0,-1)]
 # Correct traversal for all perimeter vertices.
 border=list(range(nx))+[i*nx+nx-1 for i in range(1,ny)]+list(range(n-2,n-nx-1,-1))+[i*nx for i in range(ny-2,0,-1)]
 for a,b in zip(border,border[1:]+border[:1]):faces.extend([('edge',(b,a,a+n)),('edge',(b,a+n,b+n))])
 edges=Counter(tuple(sorted((f[i],f[(i+1)%3])))for kind0,f in faces for i in range(3));assert set(edges.values())=={2}
 volume=sum(np.dot(V[a],np.cross(V[b],V[c]))/6 for _,(a,b,c) in faces);assert volume>0
 tris=[];colors=[];normals=[];uv=[]
 for side,f in faces:
  p=V[list(f)];N=np.cross(p[1]-p[0],p[2]-p[0]);N/=np.linalg.norm(N);st=UV[list(f)].mean(0)
  light=.84+.16*max(0.,np.dot(N,[.28,-.32,.905]))
  if kind=='paper':
   color=np.array([.54,.515,.455]) if side=='front' else np.array([.425,.397,.343])
   # Sparse broken typography-like marks, no actual authored words. Fixed per-face hue.
   if side=='front' and ((.25<st[1]<.42 and .12<st[0]<.82)or(.64<st[1]<.79 and .20<st[0]<.72)):color*=.71
   if side=='edge':color=np.array([.32,.288,.25])
  else:
   color=np.array([.25,.144,.064]) if side=='front' else np.array([.205,.126,.065])
   if abs(st[0]-.5)<.18 and side!='edge':color=np.array([.31,.216,.095])
   if side=='edge':color=np.array([.13,.08,.038])
   color*=.82+.18*st[1]
  color*=light
  for i in (f[0],f[2],f[1]):# Godot mesh winding clockwise.
   tris.append(list(V[i]));colors.append([*color,1.]);normals.append(list(N));uv.append(list(UV[i]))
 o=r/'production'/('SM_URB_Harrowby_'+name+'.obj')
 o.write_text('# Original editable decorative folded sheet\n'+'\n'.join('v %.8f %.8f %.8f'%tuple(v)for v in V)+'\n'+'\n'.join('f %d %d %d'%tuple(i+1 for i in f)for _,f in faces)+'\n')
 return {'shape':name,'closed_source_vertices':len(V),'triangles':len(faces),'closed_edges':len(edges),'signed_volume_art_units':float(volume),'vertices':tris,'normals':normals,'colors':colors,'uv':uv}
# Handmade curled, irregular sheet profile. Coordinates are normalized art model units.
P=[];U=[]
for j,(y,xs,zs) in enumerate([
 (-.48,[-.44,-.14,.15,.43],[.04,-.02,.065,.115]),
 (-.16,[-.48,-.16,.13,.47],[.00,-.025,.055,.04]),
 (.16,[-.43,-.13,.14,.43],[-.10,-.09,.025,.12]),
 (.47,[-.34,-.12,.12,.37],[.08,.055,.10,.18])]):
 for i,(x,z) in enumerate(zip(xs,zs)):P.append([x,y,z]);U.append([i/3,j/3])
paper=ribbon('PaperFold_001',P,U,4,4,.011,'paper')
P=[];U=[]
for j,(y,c,w,z) in enumerate([(-.49,-.05,.025,.045),(-.24,-.04,.22,-.035),(.03,.01,.29,-.095),(.27,.05,.20,.03),(.49,.09,.018,.10)]):
 for i,x in enumerate([c-w,c,c+w]):
  P.append([x,y,z+(.045 if i!=1 else 0)]);U.append([i/2,j/4])
leaf=ribbon('DryLeaf_001',P,U,3,5,.008,'leaf')
(r/'production/shapes.json').write_text(json.dumps({'shapes':[paper,leaf]},separators=(',',':'))+'\n')
# Deliberately hand-authored art keyframes, not a physical simulation or response to gameplay.
A=[
 {'id':'newsprint-long','shape':0,'start':[.55,.17,.95],'end':[1.52,.19,1.14],'rise':.52,'size':.162,'spin':[1.2,1.4,.2],'turn':[1.35,-.75,.84],'delay':.01,'life':.91,'tint':[.99,1.,1.]},
 {'id':'torn-sheet-small','shape':0,'start':[.85,.16,1.08],'end':[1.85,.22,1.28],'rise':.38,'size':.107,'spin':[.45,1.1,.9],'turn':[-.75,1.40,.43],'delay':.09,'life':.84,'tint':[.80,.77,.72]},
 {'id':'folded-sheet-pale','shape':0,'start':[.47,.16,1.21],'end':[1.23,.20,1.36],'rise':.38,'size':.124,'spin':[1.5,.35,.3],'turn':[1.00,1.22,.55],'delay':.19,'life':.77,'tint':[1.09,1.07,1.03]},
 {'id':'kraft-paper','shape':0,'start':[1.10,.17,.90],'end':[2.12,.16,1.16],'rise':.44,'size':.138,'spin':[.78,1.55,-.3],'turn':[-1.40,.92,-.74],'delay':.04,'life':.92,'tint':[.82,.70,.52]},
 {'id':'dry-leaf-amber','shape':1,'start':[.71,.13,.82],'end':[1.43,.17,.92],'rise':.27,'size':.112,'spin':[1.25,.75,-.14],'turn':[1.74,.50,-.52],'delay':.12,'life':.85,'tint':[1.09,1.08,.90]},
 {'id':'dry-leaf-muted','shape':1,'start':[1.29,.14,1.25],'end':[2.00,.20,1.52],'rise':.35,'size':.133,'spin':[.3,1.3,.9],'turn':[.85,-1.50,1.22],'delay':.22,'life':.72,'tint':[.76,.90,.93]}]
reg={'asset':'M-WINDBLOWN_LITTER-001','name':'Harrowby folded-paper and leaf decorative pass','revision':'R1','scope':'Purely cosmetic local one-shot original folded paper and dry leaf artwork moving on authored keyframes; not actual physical wind, real-world transport, gameplay, collider, damage, light, audio or dynamics.','receiver':'Exact retained original Wicklow ActualPavement and PrimaryEntrance; source original camera/PBR retained. No whole map claim.','duration_s':3.6,'distance_end_m':19.,'pieces':A}
(r/'production/art_profile.json').write_text(json.dumps(reg,indent=2)+'\n')
(r/'evidence/editable-shape-topology.json').write_text(json.dumps({'scope':'Actual source mesh generation, closed two-sided physical folded sheet geometry, not flat billboards.','source_roles':[{k:a[k]for k in ['shape','closed_source_vertices','triangles','closed_edges','signed_volume_art_units']}for a in [paper,leaf]],'actual_native_proxy_triangle_budget':4*paper['triangles']+2*leaf['triangles']},indent=2)+'\n')
(r/'production/HarrowbyData.gd').write_text('extends RefCounted\n# Generated original editable native data; rebuild with source/create_litter.py.\nconst SHAPES='+json.dumps([paper,leaf],separators=(',',':'))+'\nconst PROFILE='+json.dumps(reg,separators=(',',':'))+'\n')
