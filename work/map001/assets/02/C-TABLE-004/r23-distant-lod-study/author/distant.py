"""True projected-size tier for Tressa, 13–35 m. New original closed furniture rendering topology, never collision or the near build. No additional source images/materials."""
from pathlib import Path
import numpy as np,math,json
import geometry as g
r=Path(__file__).resolve().parents[1];roles=['tray','frame','rubber'];g.ROLES=roles
def swept(i):
 p=g.Part('distant_continuous_tubular_leg_'+str(i+1),'frame');base=g.ctrline(False)
 # The 0/8/16/24/32 original parametric supports are retained; extra bend samples preserve the curve at real silhouettes.
 cent=[g.loc(i,*base[k])for k in [0,4,8,12,16,20,24,28,32]];R,Y,T=g.basis(i);rings=[];n=8
 for j,c in enumerate(cent):
  tangent=cent[min(len(cent)-1,j+1)]-cent[max(j-1,0)];tangent/=np.linalg.norm(tangent);across=T-tangent*(T@tangent);across/=np.linalg.norm(across);orth=np.cross(tangent,across)
  rings.append([p.add(c+8.2*(math.cos(k*math.tau/n)*across+math.sin(k*math.tau/n)*orth)) for k in range(n)])
 rings=[[p.add(cent[0])]]+rings+[[p.add(cent[-1])]]
 for a,b in zip(rings,rings[1:]):p.connect(a,b)
 return p
def feet(i):
 R,Y,T=g.basis(i);pos=g.loc(i,217,0,13)
 return g.lathe('distant_rubber_shoe_'+str(i+1),'rubber',[(0,0),(7,0),(10.2,1.55),(10.15,5.65),(7.9,7.25),(0,7.25)],10,lambda q:pos+R*q[0]+Y*q[1]+T*q[2])
def bracket(i):
 p=g.Part('distant_collar_and_backing_'+str(i+1),'frame')
 # A genuinely solid low-cost approximation of the visible outside: actual socket stays in detailed Near and Far.
 ring8=[(-12.6,-10.0),(12.6,-10.0),(15.8,-7.),(15.8,14.),(13.,17.1),(-13.,17.1),(-15.8,14.),(-15.8,-7.)];rr=[]
 for depth in [113.,143.]:rr.append([p.add(g.loc(i,depth,487.1+y,x)) for x,y in ring8])
 dirs=[[p.add(g.loc(i,113,490.2,0))]]+rr+[[p.add(g.loc(i,143,490.2,0))]]
 for a,b in zip(dirs,dirs[1:]):p.connect(a,b)
 return p
# Top plate, dim return, leg bends, receiving silhouette and actual sole line retained; contact-fit gameplay mesh untouched.
tray=[(0,505.2),(240.,505.2),(248.,506.32),(255.,505.2),(258.8,504.8),(260.35,502.4),(260.35,495.5),(258.,493.15),(255.65,495.5),(255.65,497.4),(256.65,497.4),(256.65,495.5),(258.,494.15),(259.35,495.5),(259.35,502.4),(257.55,504.2),(255.,504.2),(248.,505.32),(240.,504.2),(0,504.2)]
parts=[g.lathe('distant_formed_tray_and_hem','tray',tray,28)]
for i in range(3):parts.extend([swept(i),bracket(i),feet(i)])
q=g.save('Distant',parts);(r/'proof/distant-mesh.json').write_text(json.dumps(q,indent=2)+'\n')
p=r/'production/Map001/Props/C-TABLE-004/PF_TressaCompactTable_R2.tscn';s=p.read_text()
if 'Distant_tray' not in s:
 s=s.replace('[ext_resource type="Material"', '\n'.join('[ext_resource type="ArrayMesh" path="res://Map001/Props/C-TABLE-004/meshes/SM_Tressa_R2_'+z+'_Distant.obj" id="Distant'+z+'"]' for z in roles)+'\n[ext_resource type="Material"',1)
 s=s.replace('visibility_range_end = 35.0\nvisibility_range_end_margin = 1.0','visibility_range_end = 13.0\nvisibility_range_end_margin = 0.35')
 out=''
 for z in roles:out+='[node name="Distant_'+z+'" type="MeshInstance3D" parent="."]\nmesh = ExtResource("Distant'+z+'")\nmaterial_override = ExtResource("'+z+'")\nvisibility_range_begin = 13.0\nvisibility_range_begin_margin = 0.35\nvisibility_range_end = 35.0\nvisibility_range_end_margin = 1.0\n\n'
 s=s.replace('[node name="StaticMovement"',out+'[node name="StaticMovement"')
 s=s.replace('R2.3-pressed-recovery-new-source','R2.3-pressed-optional-distant-study').replace('R2.2-recovery-new-source','R2.3-pressed-optional-distant-study');p.write_text(s)
print('ACTUAL_DISTANT_MESH',q['triangles'],'triangles, three submitted surfaces, ten closed original parts')
