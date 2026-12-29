"""Build Henshaw's compact physical prefab, four original existing street connections, shared crossing material and real, graded court. No synthetic donor geometry."""
import sys,math,json
from pathlib import Path
import numpy as np
r=Path(sys.argv[1]);d=r/'production'
S=['[gd_scene load_steps=8 format=3]',''];E=lambda kind,p,id:f'[ext_resource type="{kind}" path="{p}" id="{id}"]';V=lambda x:", ".join(f'{n:.6f}'.rstrip('0').rstrip('.') if abs(n)>5.e-7 else '0' for n in x)
def nstr(name,kind,parent=None):return f'[node name="{name}" type="{kind}"'+(f' parent="{parent}"' if parent is not None else '')+']'
def instance(name,id,parent):return f'[node name="{name}" parent="{parent}" instance=ExtResource("{id}")]'
for i,part in enumerate(['Crossing','Corner']):
 for t,T in enumerate(['Near','Far']):S.append(E('PackedScene',f'res://henshaw/Henshaw{part}-{T}.glb',f'{i}{t}'))
S.append(E('Script','res://henshaw/henshaw_lod.gd','L'));S.append('')
P=np.array([[4.,8.],[4.,6.],[6.,4.],[8.,4.]]);D=np.diff(P,axis=0);ell=np.linalg.norm(D,axis=1);cut=np.r_[0,np.cumsum(ell)];normal=np.stack([-D[:,1]/ell,D[:,0]/ell],axis=1);M=[normal[0]]
for i in [1,2]:
 v=normal[i-1]+normal[i];M.append(v/(v@normal[i]))
M=np.array(M+[normal[-1]])
def smooth(a):a=min(1.,max(0.,a));return a*a*(3.-2.*a)
def point(q,s):
 k=np.searchsorted(cut[1:-1],s,side='right');f=(s-cut[k])/ell[k];return P[k]+f*D[k]+q*((1-f)*M[k]+f*M[k+1])
qv=[0,.001,.006,.015,.027,.12,.2,.28,.45,.65,.85,1.05,1.25,1.45,1.62,2.];cv=[.066,.076,.087,.095,.1,.1,.1,.1,.1,.1,.1,.1,.1,.1,.1,.1]
def h(q,s):return max(.005,float(np.interp(q,qv,cv))-.096*(1-smooth((abs(s-cut[-1]/2)-.44)/.66))*(1-smooth((q-.2)/1.42)))
tri=[]
def add(a,b,c,sub):
 a,b,c=map(np.array,[a,b,c]);nn=np.cross(b-a,c-a)
 if np.linalg.norm(nn)<.000000001:return
 # Godot native concave face convention clockwise looking onto the upward top.
 if nn[1]>0:b,c=c,b
 sub.extend([a,b,c])
border=[]
for quarter in range(4):
 ang=quarter*np.pi/2;turn=np.array([[np.cos(ang),np.sin(ang)],[-np.sin(ang),np.cos(ang)]])
 for p in P:border.append(turn@p)
for a,b in zip(border,border[1:]+border[:1]):
 add((0,0,0),(a[0],0,a[1]),(b[0],0,b[1]),tri)
def resource(id,flat):return [f'[sub_resource type="ConcavePolygonShape3D" id="{id}"]','backface_collision = true','data = PackedVector3Array('+V(np.array(flat).ravel())+')','']
S+=resource('road',tri);quarter=[]
stations=np.unique(np.r_[np.linspace(0,cut[-1],int(np.ceil(cut[-1]/.055))+1),cut,.5*cut[-1] + np.array([-1.10,-.44,0,.44,1.10])]);qstations=np.array(qv)
def pos(q,s,y=None):
 p=point(q,s);return np.array((p[0],h(q,s)if y is None else y,p[1]))
for s0,s1 in zip(stations,stations[1:]):
 for q0,q1 in zip(qstations,qstations[1:]):
  a,b,c,e=pos(q0,s0),pos(q1,s0),pos(q1,s1),pos(q0,s1);add(a,b,c,quarter);add(a,c,e,quarter)
 # Closed front face at the genuine rounded nose. Collision remains a simplified continuous support without individual 7 mm stone joints.
 a,b,c,e=pos(0,s0),pos(0,s1),pos(0,s1,-.17),pos(0,s0,-.17);add(a,b,c,quarter);add(a,c,e,quarter)
S+=resource('corner',quarter);S += [nstr('HenshawCross','Node3D'),'script = ExtResource("L")','',nstr('SourceGeometry','Node3D','.'),'']
for t,T in enumerate(['Near','Far']):
 pp='SourceGeometry/'+T;S += [nstr(T,'Node3D','SourceGeometry'),'',instance('Crossing','0'+str(t),pp),'']
 for k in range(4):S += [instance('Quarter'+str(k),'1'+str(t),pp),f'rotation = Vector3(0, {k*np.pi/2:.11f}, 0)','']
S += [nstr('SurfaceBody','StaticBody3D','.'),'collision_layer = 1','collision_mask = 0','',nstr('LevelCrossing','CollisionShape3D','SurfaceBody'),'shape = SubResource("road")','']
for k in range(4):S += [nstr('Landing'+str(k),'CollisionShape3D','SurfaceBody'),f'rotation = Vector3(0, {k*np.pi/2:.11f}, 0)','shape = SubResource("corner")','']
(d/'PF_Map001_HenshawCross.tscn').write_text('\n'.join(S));host=['[gd_scene load_steps=5 format=3]','',E('PackedScene','res://henshaw/PF_Map001_HenshawCross.tscn','H')]
for tag,label in [('R','D-ROAD-001'),('C','D-CURB-001'),('S','D-SIDEWALK-001')]:host.append(E('PackedScene','res://'+label+'.tscn',tag))
host+=['',nstr('HenshawLinkedOriginals','Node3D'),'',instance('Henshaw','H','.'),'']
# Standard donors start at their own near-left corner x=0 (road grows +X) and extend locally -Z. Left footway is mirrored by 180° rotation about its far end, NOT by inverting scale.
for k,a in enumerate([0.,math.pi/2,math.pi,3*math.pi/2]):
 dire=np.array([-math.sin(a),-math.cos(a)]);right=np.array([math.cos(a),-math.sin(a)]);port=8*dire
 for kind,id,where,yaw in [('OriginalRoad','R',port-4*right,a),('RightLimestone','C',port+4*right,a),('RightFootway','S',port+4*right,a),('LeftLimestone','C',port-4*right+4*dire,a+math.pi),('LeftFootway','S',port-4*right+4*dire,a+math.pi)]:
  host += [instance(kind+str(k),id,'.'),'position = Vector3('+V((where[0],0,where[1]))+')',f'rotation = Vector3(0, {yaw:.12f}, 0)','']
(d/'PF_Map001_Henshaw_Linked_Streets.tscn').write_text('\n'.join(host));print('native',len(tri)//3,len(quarter)//3,len(stations),len(qstations))
