"""Native Fenwick prefab with collision-preserving mouth, liner floor and 18 pitch-registered punched openings. Decorative badge and 14 vertical cast flutes do not inflate the movement proxy."""
from pathlib import Path
import math,numpy as np,json
from geometry import pierced
P=Path(__file__).resolve().parents[1]/'production';A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-002';URI='res://Map001/Props/B-TRASH_CAN_DUMPSTER-002/';roles=('stone','enamel','zinc','rubber','liner','mark')
def fmt(q):return ','.join('%.7f'%float(i)for i in q)
def V(r,y,i,n):
 a=math.tau*i/n;return (math.sin(a)*r/1000,y/1000,math.cos(a)*r/1000)
def proxy(profile,n=28):
 qs=[]
 for (r,y),(s,z) in zip(profile,profile[1:]):
  for i in range(n):
   j=(i+1)%n;a=V(r,y,i,n);b=V(r,y,j,n);c=V(s,z,j,n);d=V(s,z,i,n)
   if r:qs.extend((a,c,b))
   if s:qs.extend((a,d,c))
 return qs
proxies={'CastShellAndShoe':proxy([(150,0),(192,0),(201,14),(207.5,47),(212,130),(224.4,618),(222.8,637),(213,637),(185,65),(150,8),(150,0)]),
 'OpenSpunRim':proxy([(222.8,766),(230,777),(227,783),(220,786.5),(186,780),(155,767),(150,759),(150,743),(153,741),(153,758),(157,765),(220,783.8),(227,778),(221,766)]),
 'ClosedReceivingVessel':proxy([(0,76.5),(49,76.5),(55,74.3),(61,74.3),(66,77),(145,77),(156,85),(158,95),(188.8,735),(193,747),(197.2,746),(199,742),(196,737),(190.2,730),(159,92),(153,78),(147,75),(68,75),(62,72),(52,72),(48,74),(0,74)])}
# Jolt ray on the exact longitudinal triangle edge at rear once fell through the
# .077 m inner floor to the lower .075 m shell. A second staggered annular landing
# face 0.08 mm beneath that planar patch closes the collider seam only. The
# 48–66 mm lower pressed gutter is conformed, not flattened or raised; hollow vessel remains open.
stagger=proxy([(0,76.42),(49,76.42),(55,74.22),(61,74.22),(66,76.92),(144,76.92)],37);ph=.04314;c,s=math.cos(ph),math.sin(ph)
proxies['ClosedReceivingVessel'] += [(c*x+s*z,y,-s*x+c*z) for x,y,z in stagger]
g=pierced(True);v,f,n,rec=g.inspect();rad=np.hypot(v[:,0],v[:,2]);outer=np.all(np.abs(rad[f]-.2228)<1.e-6,axis=1);proxies['CrownOpenings']=v[f[outer]].reshape(-1,3)
ex=[];n=[]
for name in roles:
 ex.append(f'[ext_resource type="Material" path="{URI}materials/MAT_Fenwick_{name}.tres" id="m{name}"]')
 for lv in (['Near','Far'] if name=='mark' else ['Near','Far','Distant']):ex.append(f'[ext_resource type="ArrayMesh" path="{URI}meshes/SM_Fenwick_{name}_{lv}.obj" id="{lv}{name}"]')
for name,qs in proxies.items():n.append('[sub_resource type="ConcavePolygonShape3D" id="'+name+'"]\nbackface_collision = true\ndata = PackedVector3Array('+','.join(fmt(v) for v in qs)+')')
n.append('[node name="FenwickCivicReceptacle" type="Node3D"]\nmetadata/asset_id = "B-TRASH_CAN_DUMPSTER-002"\nmetadata/footprint_m = Vector2(0.4605,0.4605)\nmetadata/height_m = 0.78665\nmetadata/pivot = "Foot center on Y=0. Project scale: meters; badge front +Z"\nmetadata/use = "Static civic street prop; hollow mouth and liner, no game item or inventory interaction."')
for lv,start,end in [('Near',0.,4.5),('Far',4.5,12.),('Distant',12.,32.)]:
 for role in (roles[:-1] if lv=='Distant' else roles):n.append(f'[node name="{lv}_{role}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{lv}{role}")\nmaterial_override = ExtResource("m{role}")\nvisibility_range_begin = {start}\nvisibility_range_end = {end}\nvisibility_range_fade_mode = 0')
n.append('[node name="StaticMovement" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0')
for k in proxies:n.append(f'[node name="{k}" type="CollisionShape3D" parent="StaticMovement"]\nshape = SubResource("{k}")')
(A/'PF_FenwickCivicReceptacle.tscn').write_text('[gd_scene load_steps='+str(1+len(ex)+len(proxies))+' format=3]\n\n'+'\n'.join(ex)+'\n\n'+'\n\n'.join(n)+'\n')
(P/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Fenwick cold QA"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
d={'scope':'Real perforated movement proxy uses the front skin of the registered low-detail planform. The 2.4mm sheared inner return is intentionally render geometry. Liner, 18 windows, bottom, and crown remain physically open/closed at correct stations; badge relief, flutes are visual not collision. A 0.08 mm conforming subfloor skin prevents a real observed shared-edge ray falling onto the liner underside. Not a map benchmark.','triangles':{k:len(v)//3 for k,v in proxies.items()}}
(P.parent/'proof/collision.json').write_text(json.dumps(d,indent=2)+'\n');print(d)
