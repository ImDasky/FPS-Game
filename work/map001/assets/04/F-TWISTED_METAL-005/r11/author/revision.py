"""Same original Karswell asset. R1.1 keeps exact R1 Near mesh and licensed maps, fixes aperture/end contour parity in Far, revises authored restricted coating wear. Run `python3 revision.py build|lod|verify`, Blender `--python revision.py -- render ...`. No copy of original Near or donors is a new deliverable."""
from pathlib import Path
import hashlib,json,sys
p=Path(__file__).resolve().parents[1];base=p.parent/'r1';pins=json.load(open(p/'author/base-pins.json'))
for n,h in pins.items():assert hashlib.sha256((base/'author'/n).read_bytes()).hexdigest()==h,n
mode=sys.argv[sys.argv.index('--')+1]if '--'in sys.argv else sys.argv[1];name={'build':'build.py','verify':'verify.py','lod':'lod_projection.py','render':'render.py','render-compact':'render.py'}[mode];s=(base/'author'/name).read_text()
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
if mode=='build':
 patch("result={k:make(k,nx,nz,rd)for k,nx,nz,rd in [('Near',18,10,[0.,.07,.16,.40,.69,1.]),('Far',12,6,[0.,.12,.43,1.])]}","near=json.load(open(P.parent/'r1/proof/source-geometry.json'))['Near'];assert hashlib.sha256((P.parent/'r1/production/meshes/SM_URB_Karswell_Near.obj').read_bytes()).hexdigest()==near['mesh_sha256'];result={'Near':near,'Far':make('Far',18,10,[0.,.07,.40,1.])}")
if mode=='lod':patch("for path in sorted((p/'production/meshes').glob('SM_URB_Karswell_'+name+'.obj')):","for path in sorted(((p.parent/'r1' if name=='Near'else p)/'production/meshes').glob('SM_URB_Karswell_'+name+'.obj')):")
if mode=='verify':
 patch("p/'author/source-pins.json'","p.parent/'r1/author/source-pins.json'");patch("p/'author/receiver-pins.json'","p.parent/'r1/author/receiver-pins.json'");patch('/04/F-TWISTED_METAL-005/r1/production','/04/F-TWISTED_METAL-005/r11/production');patch("shutil.copytree(p/'production',root/loc);shutil.copyfile(p/'author/verify.gd',root/'verify.gd');", "shutil.copytree(p/'production',root/loc);prior=root/a/'04/F-TWISTED_METAL-005/r1/production/meshes';prior.mkdir(parents=True);shutil.copyfile(p.parent/'r1/production/meshes/SM_URB_Karswell_Near.obj',prior/'SM_URB_Karswell_Near.obj');actual=(p.parent/'r1/author/verify.gd').read_text().replace('[6432,2688]','[6432,4192]');(root/'verify.gd').write_text(actual);")
if mode in ('render','render-compact'):
 patch("P/'author/source-pins.json'","P.parent/'r1/author/source-pins.json'");assert s.count("P/'author/receiver-pins.json'")==2;s=s.replace("P/'author/receiver-pins.json'","P.parent/'r1/author/receiver-pins.json'");patch("p=P/'production/meshes'/f'SM_URB_Karswell_{tier}.obj'","p=(P.parent/'r1'if tier=='Near'else P)/'production/meshes'/f'SM_URB_Karswell_{tier}.obj'");patch('[6432,2688]','[6432,4192]');patch('slot=sub(t,1,rr.outputs[0])','slot=mul(t,sub(t,1,rr.outputs[0]),add(t,.22,mul(t,.68,mul(t,ss(t,dx,.040,.100),add(t,.20,mul(t,.80,ss(t,dz,.0,.060)))))))');patch('(.0897,.12246,.09906,1),(.14145,.19311,.15621,1)','(.0351,.04992,.039,1),(.05535,.07872,.0615,1)');patch('(.105,.119,.111,1),mul(t,.42','(.057,.065,.056,1),mul(t,.42');patch('(.39,.41,.40,1),.27','(.22,.24,.22,1),.58');patch('add(t,.09,mul(t,.14,','add(t,.10,mul(t,.10,');patch('add(t,.48,mul(t,.34,rough)),add(t,.31,mul(t,.42,rough))','add(t,.55,mul(t,.31,rough)),add(t,.39,mul(t,.39,rough))');
 if mode=='render-compact':patch('s.render.resolution_x=780;s.render.resolution_y=550','s.render.resolution_x=600;s.render.resolution_y=424');patch('s.render.image_settings.quality=88','s.render.image_settings.quality=80');patch('[780,550]','[600,424]')
exec(compile(s,str(base/'author'/name),'exec'),{'__name__':'__main__','__file__':str(p/'author'/name)})
