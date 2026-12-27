"""Comparative Godot OBJ import diagnostics using unchanged physical OBJ bytes, not changed expected counts."""
from pathlib import Path
import sys,hashlib
w,h=map(Path,sys.argv[1:3]);assert not h.exists();h.mkdir();(h/'project.godot').write_bytes((w/'fixtures/project.fixture').read_bytes())
K={'original02':(.2,True,True),'noUV2':(.2,False,True),'UV2_02':(.02,True,True),'UV2_002':(.002,True,True),'UV2_001':(.001,True,True),'noShadow':(.2,True,False)}
for n,(texel,UV,shadow) in K.items():
 for far in (False,True):
  old='SM_URB_SouterCopedOpenTransom'+('_LOD1' if far else '')+'_002.obj';nm=n+('-Far' if far else '-Near')+'.obj';q=w/'native'/old;(h/nm).write_bytes(q.read_bytes())
  tmp=(w/'native'/(old+'.import')).read_text().replace('res://assets/map001/architecture/A-WINDOW_FRAME-002/'+old,'res://'+nm).replace(old+'-'+hashlib.md5(('res://assets/map001/architecture/A-WINDOW_FRAME-002/'+old).encode()).hexdigest(),nm+'-'+hashlib.md5(('res://'+nm).encode()).hexdigest()).replace('generate_lightmap_uv2_texel_size=0.2','generate_lightmap_uv2_texel_size='+str(texel)).replace('generate_lightmap_uv2=true','generate_lightmap_uv2='+str(UV).lower()).replace('generate_shadow_mesh=true','generate_shadow_mesh='+str(shadow).lower());(h/(nm+'.import')).write_text(tmp)
gd='''extends SceneTree
func _initialize():
 var data={}
 for case_name in ['original02','noUV2','UV2_02','UV2_002','UV2_001','noShadow']:
  for tier in ['Near','Far']:
   var k=case_name+'-'+tier
   var M=load('res://'+k+'.obj') as Mesh;var a=M.surface_get_arrays(0)
   data[k]={'triangles':(a[Mesh.ARRAY_INDEX] as PackedInt32Array).size()/3,'uv2':(a[Mesh.ARRAY_TEX_UV2] as PackedVector2Array).size() if a[Mesh.ARRAY_TEX_UV2]!=null else 0,'native_lightmap_size_hint':M.lightmap_size_hint}
 var out=FileAccess.open(OS.get_environment('SOUTER_TRIALS'),FileAccess.WRITE);out.store_string(JSON.stringify(data,'  ')+'\\n');out.close();print(data);quit()
'''
(h/'trials.gd').write_text(gd)
