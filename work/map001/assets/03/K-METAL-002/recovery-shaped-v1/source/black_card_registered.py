"""Actual source-metal vs disabled-metal negative at fixed camera/incoming light.
Reusable below-eye source capture from original native arrays. This optical diagnosis does not change scanned pigment, roughness or the asset."""
from pathlib import Path
import sys
args=sys.argv[sys.argv.index('--')+1:];root=Path(__file__).resolve().parents[1];base=root/'source/render_actual_native.py';s0=base.read_text();split='ledger=[]\nfor name,t,kind in';assert s0.count(split)==1
# Build all true data from the isolated completed import using unchanged extraction/material functions.
exec(compile(s0.split(split)[0],str(base),'exec'),globals())
for t,oblist in parts.items():
 for i,ob in enumerate(oblist):
  ob.hide_render=(t!='Near')
  if t=='Near':ob.data.materials[0]=edge if i else formed
# Newly measured view is deliberately along the width to expose the sheet edge. No furniture or props are added.
o.location=(.42,-.43,-.062);point(o,(.188,0,.137));c.lens=40
box.hide_render=True;card.hide_render=True;sun.hide_render=True;stemw=w.node_tree.nodes.get('Background');stemw.inputs[0].default_value=(.31,.34,.38,1);stemw.inputs[1].default_value=.16
# The two softbox sources are scene-light geometry/area, not painted highlights or changes to the sample.
a=area('Tall neutral portal / reflection source',(-.56,-.30,.29),22.,.20,.83)
b=area('Cool diffuse surround opening',(.54,-.34,.73),2.1,.54,.42)
def blackflag(name,center,wh,at):
 c0=Vector(center);up=Vector((0,0,1));face=(Vector(at)-c0).normalized();side=up.cross(face).normalized();up=face.cross(side).normalized()
 pts=[c0+side*sx*wh[0]/2+up*sy*wh[1]/2 for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 me=bpy.data.meshes.new(name);me.from_pydata(pts,[],[(0,1,2,3)]);me.materials.append(mat('Black felt reflection card',(.005,.005,.006),.98,0));x=bpy.data.objects.new(name,me);s.collection.objects.link(x);x.visible_camera=False;return x
blackflag('Bounded real reflection flag',(.09,-.49,.23),(.17,.95),(.186,0,.16))
# Same real normals/roughness/color for a deliberate dielectric miswire; only the metallic term changes.
wrong=formed.copy();wrong.name='Wrong dielectric instead of the actual scan metal';bb=wrong.node_tree.nodes.get('Principled BSDF');q=bb.inputs['Metallic']
for link in list(q.links):wrong.node_tree.links.remove(link)
q.default_value=0.;ledger=[]
for name,active in [('06-source-metal-black-card-edge',formed),('07-wrong-dielectric-same-card',wrong)]:
 parts['Near'][0].data.materials[0]=active;f=out/(name+'.png');s.render.filepath=str(f);bpy.ops.render.render(write_still=True);ledger.append({'name':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()});(out/'actual-alternate-reflection-control.json').write_text(json.dumps({'source':'Same cameras/light/actual native geometry and original authored source. Material field roughness/base/normal unchanged; only metallic socket disabled on negative. Independent initial whitebox optical review found form clear but soft stock came across as cement/felt. These optical frames are studio comparisons, not game or target-device captures.','frames':ledger},indent=2)+'\n');print(f.name,flush=True)
