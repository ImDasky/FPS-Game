"""Eldermere R1.1 source material revision: unchanged original both registered Near/Far geometry bodies, only metric fracture side source projection and physically worn cast pigment. No duplicate mesh or new texture. Run `python3 revision.py verify` and Blender `--python revision.py -- render beauty alternate` or `-- render-compact neutral`."""
from pathlib import Path
import hashlib,json,sys
p=Path(__file__).resolve().parents[1];base=p.parent/'r1';pins=json.load(open(p/'author/base-pins.json'))
for n,h in pins.items():assert hashlib.sha256((base/'author'/n).read_bytes()).hexdigest()==h,n
mode=sys.argv[sys.argv.index('--')+1]if '--'in sys.argv else sys.argv[1];name={'verify':'verify.py','render':'render.py','render-compact':'render.py'}[mode];s=(base/'author'/name).read_text()
for k,q in json.load(open(base/'proof/source-geometry.json')).items():assert hashlib.sha256((base/'production/meshes'/f'SM_URB_Eldermere_{k}.obj').read_bytes()).hexdigest()==q['mesh_sha256']
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
if mode=='verify':
 patch("p/'author/source-pins.json'","p.parent/'r1/author/source-pins.json'");patch("p/'author/receiver-pins.json'","p.parent/'r1/author/receiver-pins.json'");patch('/04/F-CONCRETE-007/r1/production','/04/F-CONCRETE-007/r11/production');patch("shutil.copytree(p/'production',root/loc);shutil.copyfile(p/'author/verify.gd',root/'verify.gd');", "shutil.copytree(p/'production',root/loc);prior=root/a/'04/F-CONCRETE-007/r1/production/meshes';shutil.copytree(p.parent/'r1/production/meshes',prior);shutil.copyfile(p.parent/'r1/author/verify.gd',root/'verify.gd');")
if mode in ('render','render-compact'):
 patch("P/'author/source-pins.json'","P.parent/'r1/author/source-pins.json'");assert s.count("P/'author/receiver-pins.json'")==2;s=s.replace("P/'author/receiver-pins.json'","P.parent/'r1/author/receiver-pins.json'");patch("p=P/'production/meshes'/f'SM_URB_Eldermere_{tier}.obj'","p=P.parent/'r1/production/meshes'/f'SM_URB_Eldermere_{tier}.obj'");patch("open(P/'proof/source-geometry.json')","open(P.parent/'r1/proof/source-geometry.json')")
 a=s.index('px=add(t,.31,');z=s.index('def mix(a,c,f):',a)
 s=s[:a]+'''px=add(t,.31,mul(t,xyz.outputs['X'],1/1.4));py=add(t,.76,mul(t,xyz.outputs['Y'],1/1.4));coord=t.nodes.new('ShaderNodeCombineXYZ');t.links.new(px,coord.inputs[0]);t.links.new(py,coord.inputs[1]);coord=coord.outputs[0]
sideX=t.nodes.new('ShaderNodeCombineXYZ');t.links.new(sub(t,.21,mul(t,xyz.outputs['Y'],1/1.4)),sideX.inputs[0]);t.links.new(add(t,.48,mul(t,xyz.outputs['Z'],1/1.4)),sideX.inputs[1]);sideZ=t.nodes.new('ShaderNodeCombineXYZ');t.links.new(add(t,.21,mul(t,xyz.outputs['X'],1/1.4)),sideZ.inputs[0]);t.links.new(add(t,.48,mul(t,xyz.outputs['Z'],1/1.4)),sideZ.inputs[1]);normalN=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(geo.outputs['Normal'],normalN.inputs[0]);nx=mathnode(t,'ABSOLUTE',normalN.outputs['X']);nz=mathnode(t,'ABSOLUTE',normalN.outputs['Y']);wx=mathnode(t,'DIVIDE',nx,add(t,add(t,nx,nz),.00001))
def tx(name,linear):
 path=paths[f'TEX_URB_Concrete_Cast_001_{name}.png'];v=[]
 for uv in [coord,sideX.outputs[0],sideZ.outputs[0]]:
  n=tex(t,path,linear,True);t.links.new(uv,n.inputs[0]);v.append(n.outputs[0])
 return mix(v[0],mix(v[2],v[1],wx),edge)
'''+s[z:]
 patch('(.97,.79,.42,1),(.95,.85,.63,1)','(.82,.58,.21,1),(.90,.77,.46,1)');patch('t.links.new(add(t,.38,mul(t,.14,rear)),nn.inputs[0])','nn.inputs[0].default_value=.38')
 if mode=='render-compact':patch('s.render.resolution_x=660;s.render.resolution_y=466','s.render.resolution_x=580;s.render.resolution_y=410');patch('s.render.image_settings.quality=84','s.render.image_settings.quality=80');patch('[660,466]','[580,410]')
exec(compile(s,str(base/'author'/name),'exec'),{'__name__':'__main__','__file__':str(p/'author'/name)})
