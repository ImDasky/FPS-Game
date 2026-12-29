"""Proof equipment only: curve the actual studio heel into a continuous physical wall to remove the hard background horizon. Reuse the original packed mesh, material graph and lights; no screen compositor, digital prop/photo patching, concept or actors. Includes actual linked chair copies at native stack transforms."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[sys.argv.index('--')+1]);modes=sys.argv[sys.argv.index('--')+2:];s=bpy.context.scene;c=s.camera;mat=next(o for o in s.objects if o.name.startswith('Preview floor')).data.materials[0];verts=[];faces=[];N=72;profile=[(3.10,-.001)]
for j in range(1,17):
 a=(math.pi/2)*j/16;profile.append((3.10+.88*math.sin(a),.88*(1-math.cos(a))-.001))
profile.append((3.98,6.9))
for j,(rad,h)in enumerate(profile):
 for i in range(N):
  a=math.tau*i/N;verts.append((rad*math.cos(a),rad*math.sin(a),h))
 if j:
  for i in range(N):ii=(i+1)%N;faces.append(((j-1)*N+i,(j-1)*N+ii,j*N+ii,j*N+i))
me=bpy.data.meshes.new('Cyclorama inspection-only');me.from_pydata(verts,[],faces);me.materials.append(mat)
for p in me.polygons:p.use_smooth=True
ob=bpy.data.objects.new('Rounded photo studio return, no map geometry',me);bpy.context.collection.objects.link(ob)
s.cycles.samples=75;s.cycles.adaptive_threshold=.014;s.render.resolution_x=640;s.render.resolution_y=660;s.render.threads=2
poses={'master':((.93,1.36,.97),(0,-.019,.414),49),'nested':((1.19,1.41,.95),(0,.043,.49),47),'underside':((.31,.51,.219),(.075,.003,.422),48),'first-person':((-.82,1.05,1.61),(0,-.012,.46),46),'rear':((-.99,-1.19,.89),(0,-.01,.425),45),'neutral':((.19,1.50,.81),(0,-.007,.43),46),'clay':((.93,1.36,.97),(0,-.019,.414),49)}
items=[o for o in s.objects if o.type=='MESH' and o.name.startswith('SM_Valwen_')];assert sum(len(o.data.polygons)for o in items)==33808;clay=next(m for m in bpy.data.materials if 'Texture-free' in m.name);orig=[o.data.materials[0] for o in items];copies=[]
for k in modes:
 for o in copies:bpy.data.objects.remove(o,do_unlink=True)
 copies=[]
 for o,mt in zip(items,orig):o.data.materials[0]=clay if k=='clay' else mt
 if k=='nested':
  for j in range(1,4):
   for o in items:
    d=o.copy();d.data=o.data;bpy.context.collection.objects.link(d);d.location=Vector((0,.044*j,.064*j));copies.append(d)
 loc,t,f=poses[k];c.location=loc;c.rotation_euler=(Vector(t)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=f;s.render.filepath=str(r/'previews'/('studio-'+k+'.png'));bpy.ops.render.render(write_still=True);print('VALWEN_PHYSICAL_COVE',k,flush=True)
