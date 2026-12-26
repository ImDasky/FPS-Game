"""Make original Godot resource/scene architecture for the ribbon frontage. Reuses the
existing exact K-PLASTER-001 K-CONCRETE-001 and A-DOOR_FRAME-002 finishes, without cloning bitmaps.
Paned lights and optical barrier shapes are independently addressable for future receiver systems.
"""
from pathlib import Path
import sys,json,math
from make_ribbon import Mesh
from build_glazing import solid,L,R,B,T,F,M1,M2
import make_ribbon
o=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'native';o.mkdir(exist_ok=True,parents=True);make_ribbon.OUT=o
def text(n,s):(o/n).write_text(s.strip()+'\n')
def vec(v):return ','.join(('%0.7f'%x).rstrip('0').rstrip('.') if x else '0' for x in v)
panes=[('Left',L+.045,M1-.022),('Wide',M1+.022,M2-.022),('Right',M2+.022,R-.045)]
for nm,a,b in panes:
 m=Mesh();bot=B+.044;top=T-.044;be=.0011
 pts=[(a+be,bot),(b-be,bot),(b,bot+be),(b,top-be),(b-be,top),(a+be,top),(a,top-be),(a,bot+be)]
 solid(m,pts,lambda x,y,t:(x,y,.1350 if t else .1280),1.);m.save('SM_URB_RibbonGlass_'+nm+'_006.obj')
text('MAT_URB_SeatedCommercialGlass_006.tres','''[gd_resource type="StandardMaterial3D" format=3]
[resource]
resource_name = "Clear slightly iron-tinted storefront glazing (static game art)"
transparency = 1
albedo_color = Color(0.70,0.84,0.805,0.16)
metallic = 0.0
metallic_specular = 0.52
roughness = 0.095
''')
# Fixed structural collision matches the commercial opening instead of blocking the rest
# of the fixture with a solid four-metre box. Use the canonical simpler macro meshes
# (not fine scanned sill bumps) for the two-sided static shell/sill shapes.
def col_obj(name):
 p=[];tris=[]
 for line in (o/name).read_text().splitlines():
  if line.startswith('v '):p.append(tuple(map(float,line[2:].split())))
  if line.startswith('f '):
   idx=[int(f.split('/')[0])-1 for f in line[2:].split()]
   tris.extend([p[idx[0]],p[idx[2]],p[idx[1]]])
 return tris
solidtris=col_obj('SM_URB_ThroughRibbonWall_LOD1_006.obj')
# Dedicated lower-cost explicit sloped sill collision follows both depth and grade; no tiny kerf contact.
def box_faces(xa,xb,za,zb,ya,upA,upB):
 p=[(x,y,z) for z,up in [(za,upA),(zb,upB)] for x,y in [(xa,ya),(xb,ya),(xb,up),(xa,up)]]
 rr=[]
 for face in [[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]:
  for a,b,c in ((0,1,2),(0,2,3)):rr.extend([p[face[a]],p[face[c]],p[face[b]]])
 return rr
for aa,bb in [(.215,1.370),(1.376,2.624),(2.630,3.785)]:
 solidtris+=box_faces(aa,bb,.083,.322,1.303,1.403,1.373)
text('COL_URB_RibbonOpenShellAndSill_006.tres','[gd_resource type="ConcavePolygonShape3D" format=3]\n[resource]\nbackface_collision = false\ndata = PackedVector3Array('+','.join(vec(v) for v in solidtris)+')')
h=['[gd_scene format=3]']
def ext(typ,path,ident):h.append('[ext_resource type="'+typ+'" path="'+path+'" id="'+ident+'"]')
pre='res://assets/map001/architecture/A-DOOR_FRAME-002/material/'
for k,p in [('skin','res://MAT_URB_Plaster_Painted_001.tres'),('sills','res://MAT_URB_Concrete_Cast_001.tres'),('frames',pre+'MAT_Frame_Powder.tres'),('rubber',pre+'MAT_Frame_Buffer.tres'),('glass','MAT_URB_SeatedCommercialGlass_006.tres')]:ext('Material',p,k)
ext('Shape3D','COL_URB_RibbonOpenShellAndSill_006.tres','static_shell')
parts=[('ThroughRibbonWall','skin'),('ThreeCastWeatherSills','sills'),('HollowRibbonFrames','frames'),('RecessedGlazingSeals','rubber')]
for n,mat in parts:
 for tag,extn in [('Near',''),('Far','_LOD1')]:ext('Mesh','SM_URB_'+n+extn+'_006.obj',n+tag)
ext('Mesh','SM_URB_InsetSillJointBeds_006.obj','bedsMesh')
for nm,a,b in panes:ext('Mesh','SM_URB_RibbonGlass_'+nm+'_006.obj','pane'+nm)
def box(n,x0,x1,y0,y1,z0,z1):
 h.extend(['[sub_resource type="BoxShape3D" id="shape_'+n+'"]','size = Vector3('+vec((x1-x0,y1-y0,z1-z0))+')'])
 return {'name':n,'pos':((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5)}
fr=[box('West',L,L+F,B+F,T-F,.079,.148),box('East',R-F,R,B+F,T-F,.079,.148),box('Head',L,R,T-F,T,.079,.148),box('Base',L,R,B,B+F,.079,.148)]
for i,x in enumerate((M1,M2)):fr.append(box('Mullion'+str(i+1),x-.0222,x+.0222,B+F,T-F,.0835,.1425))
pc=[box('Pane'+n,a,b,B+.044,T-.044,.128,.135) for n,a,b in panes]
h.extend(['[node name="WorkshopRibbonFrontage006" type="Node3D"]','metadata/asset_id = "A-WALL-006"','metadata/role = "4 x 4 x 0.25 m fixed decorative three-light commercial frontage. Local +Z street. Static only. No multiplayer destruction or real structural claim."'])
for tag in ['Near','Far']:
 h.append('[node name="'+tag+'" type="Node3D" parent="."]')
 for n,mat in parts:
  h.extend(['[node name="'+n+'" type="MeshInstance3D" parent="'+tag+'"]','mesh = ExtResource("'+n+tag+'")','material_override = ExtResource("'+mat+'")',('visibility_range_end = ' if tag=='Near' else 'visibility_range_begin = ')+'13.0'])
h+=['[node name="ContinuousBedJoints" type="MeshInstance3D" parent="."]','mesh = ExtResource("bedsMesh")','material_override = ExtResource("rubber")','[node name="Glazing" type="Node3D" parent="."]']
for (nm,aa,bb),pp in zip(panes,pc):
 par='Glazing/'+nm
 h+=['[node name="'+nm+'" type="StaticBody3D" parent="Glazing"]','collision_layer = 1','collision_mask = 0','[node name="ActualLaminatedSheet" type="MeshInstance3D" parent="'+par+'"]','mesh = ExtResource("pane'+nm+'")','material_override = ExtResource("glass")','cast_shadow = 0','[node name="IntactGlassContact" type="CollisionShape3D" parent="'+par+'"]','shape = SubResource("shape_'+pp['name']+'")','position = Vector3('+vec(pp['pos'])+')']
h+=['[node name="EnvelopeContact" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0','[node name="RealMasonryAndWeatheringSill" type="CollisionShape3D" parent="EnvelopeContact"]','shape = ExtResource("static_shell")','[node name="FrameContact" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
for b in fr:h+=['[node name="'+b['name']+'" type="CollisionShape3D" parent="FrameContact"]','shape = SubResource("shape_'+b['name']+'")','position = Vector3('+vec(b['pos'])+')']
text('PF_URB_WorkshopRibbonFrontage_006.tscn','\n'.join(h));print('Original runtime kit: 8 native LOD resources, 3 separately seated panes, 1 joint bed (12 total),',len(solidtris)//3,'static wall/sill triangles and separately addressable frame/glass collision.')
