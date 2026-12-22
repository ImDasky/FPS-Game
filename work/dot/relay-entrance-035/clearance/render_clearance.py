"""Registered top-down Blender readout. Overlays are diagnostic, not asset edits.
Reads the actual stock screen and apron. Never save a .blend; display swept
footprints at constant height above the view; they are not contact geometry.
"""
import argparse, hashlib, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relay_sweep import STOCK

def run():
    p=argparse.ArgumentParser();p.add_argument('--report',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==STOCK
    r=json.loads(a.report.read_text())
    assert r['rebuilt_stock_sha256_before']==r['rebuilt_stock_sha256_after']==STOCK
    a.out.mkdir(parents=True,exist_ok=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.cycles.seed=54;sc.cycles.use_adaptive_sampling=False
    sc.cycles.max_bounces=2;sc.cycles.transparent_max_bounces=2
    sc.render.use_persistent_data=True;sc.render.resolution_x=860;sc.render.resolution_y=620
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    # A top-down orthographic diagnostic crop of actual Relay source geometry.
    cd=bpy.data.cameras.new('TEST readout camera');cd.type='ORTHO';cd.ortho_scale=3.45;cd.clip_end=29.
    cm=bpy.data.objects.new(cd.name,cd);sc.collection.objects.link(cm)
    cm.location=(.81,-4.31,8.);cm.rotation_euler=(0,0,0);sc.camera=cm
    light=bpy.data.lights.new('TEST flat daylight','SUN');light.energy=1.4
    o=bpy.data.objects.new(light.name,light);o.rotation_euler=(.24,-.44,0)
    sc.collection.objects.link(o)
    # Visible in camera only: don't cast diagnostic marks or their light onto the parent.
    def mat(n,c):
        m=bpy.data.materials.new(n);m.use_nodes=True
        tr=m.node_tree;tr.nodes.clear();out=tr.nodes.new('ShaderNodeOutputMaterial');v=tr.nodes.new('ShaderNodeEmission')
        v.inputs['Color'].default_value=(*c,1.);v.inputs['Strength'].default_value=2.
        tr.links.new(v.outputs[0],out.inputs['Surface']);return m
    teal=mat('TEST clear',(.015,1.,.63));amber=mat('TEST contact',(1.,.275,.025));white=mat('TEST thin trace',(.8,.90,1.))
    D=1.95
    guide=[]
    def poly(n,pts,m,z=D):
        d=bpy.data.meshes.new(n);d.from_pydata([(x,y,z) for x,y in pts],[],[tuple(range(len(pts)))]);d.materials.append(m);d.update()
        v=bpy.data.objects.new(n,d);sc.collection.objects.link(v)
        for k in ['visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow']:setattr(v,k,False)
        guide.append(v)
    def seg(x,y,xx,yy,m,w=.010,z=D):
        d=math.hypot(xx-x,yy-y);ex=-(yy-y)*w/2/d;ey=(xx-x)*w/2/d
        poly('TEST path ink',[(x+ex,y+ey),(x-ex,y-ey),(xx-ex,yy-ey),(xx+ex,yy+ey)],m,z)
    def dot(x,y,m,r):
        poly('TEST nearest point',[(x+r*math.cos(j*math.tau/32),y+r*math.sin(j*math.tau/32)) for j in range(32)],m,D+.008)
    mode=[('narrow_tall',teal,'clear-narrow.png'),('wide_tall',amber,'contact-wide.png')]
    sliced=r['cases']['stock_right']['results']
    for key,color,name in mode:
        result=next(v for v in sliced if v['gauge']==key and v['station_x_m']==.60)
        x=result['station_x_m'];rad=result['radius_m']
        for xx in [x-rad,x+rad]:
            seg(xx,-6.,xx,-2.6,color,.010)
        for i in range(21):
            y=-6.+i*.17
            seg(x,y,x,y+.091,white,.006,D+.003)
        # YZ closest points are reported at single geometry witnesses, not earliest hit time.
        q=result['nearest_witness'];surf=q['surface_point_m'];spine=q['spine_point_m']
        if q['root']=='Relay / Low screen':
            seg(*spine[:2],*surf[:2],color,.014,D+.006)
            dot(*surf[:2],color,.025)
        out=a.out/name
        if out.exists():raise ValueError('Use a new render directory')
        sc.render.filepath=str(out)
        bpy.ops.render.render(write_still=True)
        for obj in guide:bpy.data.objects.remove(obj,do_unlink=True)
        guide.clear()
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==STOCK
if __name__=='__main__':run()
