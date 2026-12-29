"""Re-use the repository's verified renderer for exact Godot-decoded arrays; author inspection cameras.
Run after assemble_native.py. Do not present offline CPU frames as captured Godot GPU pixels.
"""
from pathlib import Path
import argparse,math,hashlib
pa=argparse.ArgumentParser();pa.add_argument('--receiver',type=Path,required=True);pa.add_argument('--previous',type=Path,required=True);pa.add_argument('--bench',type=Path,required=True);a=pa.parse_args();d=Path(__file__).resolve().parents[1];a.bench.mkdir(parents=True,exist_ok=True);fixture=d/'fixtures/PF_CressetSnapAssembly_009.tscn'
s=fixture.read_text().split('[node name="Eye"')[0].split('[node name="YardEye"')[0].rstrip()+'\n'; # previous generated scene, no historic files are patched.
def v3(p):return 'Vector3('+','.join('%.9f'%v for v in p)+')'
for name,pos,target,fov in [('YardEye',(3.12,1.58,3.65),(1.91,1.84,-.46),50),('ReturnEye',(.95,1.52,.94),(2.63,2.34,-.72),59),('MortarEye',(1.19,1.55,-.17),(1.74,1.48,-.829),43),('WholeBay',(3.9,1.55,5.02),(1.75,1.85,-.22),48)]:
 dx,dy,dz=[q-p for p,q in zip(pos,target)]
 s+='\n[node name="'+name+'" type="Camera3D" parent="."]\nposition = '+v3(pos)+'\nrotation = '+v3((math.atan2(dy,math.hypot(dx,dz)),math.atan2(-dx,-dz),0))+'\nfov = '+str(fov)+'\nnear = 0.025\nfar = 50.0\n'
fixture.write_text(s);(a.receiver/fixture.name).write_text(s)
orig=(a.receiver/'read_native_street_geometry.gd').read_text()
for x,y in [('PF_WicklowStreetRoom_008','PF_CressetSnapAssembly_009'),('StreetEye','YardEye'),('WICKLOW_NATIVE_ARRAYS','CRESSET_NATIVE_ARRAYS')]:assert x in orig;orig=orig.replace(x,y)
(a.receiver/'extract_cresset_geometry.gd').write_text(orig)
# Strict source-version pin, adapters fail if the shared renderer changes until reviewed.
shared_renderer=a.previous/'source/photograph_godot_receiver.py'
assert hashlib.sha256(shared_renderer.read_bytes()).hexdigest()=='1e1dff5fef801525bb6399e7545f3ffd9e770902dfea56bf8a530be788458829'
rr=shared_renderer.read_text()
def swap(x,y):
 global rr
 assert x in rr,x;rr=rr.replace(x,y)
swap("clay=mode=='clay'","clay=mode in ('clay','flat-negative','topology')")
swap("if clay:p.inputs['Base Color'].default_value=(.36,.36,.36,1.);p.inputs['Roughness'].default_value=.77;return cm","""if clay:
  p.inputs['Base Color'].default_value=(.39,.39,.39,1.);p.inputs['Roughness'].default_value=.78
  if mode=='topology':
   wire=nt.nodes.new('ShaderNodeWireframe');wire.use_pixel_size=True;wire.inputs[0].default_value=.52;mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.52,.58,.63,1.);mix.inputs[2].default_value=(.015,.029,.049,1.);nt.links.new(wire.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
  return cm""")
swap("sign=0.\n if len(ns)","""if mode=='flat-negative' and 'CressetResealedInfill' in g['resource']:
  front=v[:,1]<1.016;v[front,1]=.830
  if len(ns)==len(v):ns[front]=[0.,-1.,0.]
 sign=0.
 if len(ns)""")
swap("aimed(sunob,(-1.1,2.75,2.3),(2.,1.0,.1))","aimed(sunob,(-2.8,2.78,.75),(2.25,1.55,-.73))")
swap("pr.energy=34.","pr.energy=0.") # no imaginary light installed under the alcove
swap("scene.cycles.seed=20261228","scene.cycles.seed=20261229")
swap("Map001 / A-WALL-008 Wicklow","Map001 / A-WALL-009 Cresset Yard")
swap("Native sun direction, clear late daylight","Grazing daylight comparison lamp")
swap("Gradient sky (no studio cards), native sun direction and native practical lamp location; CPU exposure and clear glass Fresnel translated, not native renderer equivalence. Real imported normal/roughness/albedo maps; indirect contact from path tracing, not multiplied AO; derivative-capped Godot atlas footprint does not transfer exactly to Cycles. No new set dressing.","Common gradient sky, 13.1 degree raking sun, no extra point light; deliberately calibrated CPU-only inspection rig. Real imported PBR, source displacement, indirect contact; no claim native renderer parity. Clay, topology and flat-negative modes disable all textures and normal maps; negative flattens only infill face to original median plane and preserves camera/lighting and all other geometry.")
swap("WICKLOW_ACTUAL_RENDER","CRESSET_ACTUAL_RENDER")
(a.bench/'source_geometry_camera_cpu.py').write_text(rr)
