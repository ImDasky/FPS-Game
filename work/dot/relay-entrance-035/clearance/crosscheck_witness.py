"""Native Blender ray-cast cross-check of the analytical side witness.
Only reads the pinned stock receiver. No source objects are removed or saved.
The core-only A/B asks whether a gauge still touches when small dress parts
are ignored for this single query. It does not assign collision roles.
"""
import argparse, json, math, sys
from pathlib import Path
from mathutils import Vector
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relay_sweep import digest, STOCK, SNAME, ray
def run():
    ap=argparse.ArgumentParser();ap.add_argument('--report',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    p=Path(bpy.data.filepath)
    if digest(p)!=STOCK or a.out.exists():raise ValueError('Wrong stock or unsafe output')
    r=json.loads(a.report.read_text())
    if r['rebuilt_stock_sha256_before']!=STOCK:raise ValueError('Wrong report')
    s=bpy.context.scene;screen=s.objects[SNAME];old=screen.location.copy()
    resp={}
    try:
        for mode,isign in [('stock_right',1),('mirrored_left',-1)]:
            row=r['cases'][mode]
            screen.location.x=row['screen_x_m'];bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get()
            q=next(z for z in row['results'] if z['station_x_m']==isign*.6 and z['gauge']=='wide_tall')
            w=q['nearest_witness'];edge=Vector(w['spine_point_m']);wpos=Vector(w['surface_point_m'])
            direction=Vector((float(isign),0.,0.))
            boundary_ray=ray(s,dg,edge,edge+direction*.60)
            # The solver can choose a perimeter vertex of a planar cap; such an
            # exact edge ray isn't stable in Blender's float32 ray caster. Aim
            # through the center of that same original disk, not slightly behind it.
            # crossing.py: the cap centers are Y ±142 mm and Z 344/980 mm in the screen instance.
            candidates=[(screen.location.y+yy,screen.location.z+zz) for yy in (-.142,.142) for zz in (.344,.980)]
            yz=min(candidates,key=lambda t:(t[0]-wpos.y)**2+(t[1]-wpos.z)**2)
            assert math.hypot(yz[0]-wpos.y,yz[1]-wpos.z)<=.0191
            sp=Vector((edge.x,*yz))
            re=ray(s,dg,sp,sp+direction*.60)
            assert re and re['object']==w['part'] and abs(re['xyz_m'][0]-wpos.x)<2.e-5,(w,re)
            can={'total_evaluated_matching_screen_fastener_instances':0,'total_evaluated_matching_screen_core_instances':0,
                 'analytical_boundary_witness':w,'native_ray_at_boundary_point':boundary_ray}
            for i in dg.object_instances:
                ob=i.object
                if not i.show_self or ob.type!='MESH' or not i.is_instance or not i.parent or i.parent.name!=SNAME:continue
                if ob.name not in [w['part'],'01 • Core and cap']:continue
                fast=(ob.name==w['part'])
                key='screen_fastener' if fast else 'screen_core'
                can['total_evaluated_matching_'+key+'_instances']+=1
                m=i.matrix_world.copy()
                tolocal=m.inverted();local_dir=(tolocal.to_3x3()@direction).normalized()
                h,xyz,n,idx=ob.ray_cast(tolocal@sp,local_dir,distance=.60)
                assert h,(ob.name,key)
                world=m@xyz
                # The projected point lies on the test spine's horizontal
                # radius at exactly the witness Y/Z; no time or sweep start.
                d=(world-sp).length
                can[key]={'mesh_object':ob.name,'screen_instance_root':i.parent.name,
                    'persistent_id':list(i.persistent_id),'surface_point_m':list(world),
                    'spine_point_m':list(sp),'radial_distance_m':d,'wide_gauge_signed_gap_m':d-q['radius_m'],
                    'evaluated_material_slots':[x.name for x in ob.data.materials],
                    'visible_camera':ob.visible_camera,
                    'source_collision_modifier':any(m.type=='COLLISION' for m in ob.original.modifiers),
                    'source_rigid_body':ob.original.rigid_body is not None}
            assert can['total_evaluated_matching_screen_fastener_instances']==1
            assert can['total_evaluated_matching_screen_core_instances']==1
            assert abs(can['screen_fastener']['surface_point_m'][0]-wpos.x)<2.e-5
            assert can['screen_core']['wide_gauge_signed_gap_m']<-.025
            resp[mode]=dict(can,native_scene_ray_witness=re)
    finally:
        screen.location=old;bpy.context.view_layer.update()
    assert digest(p)==STOCK
    summary={'stock_sha256_before_after':STOCK,
        'method':'Native lateral ray through the original fastener face center reproduces the analytical X plane; an exact boundary-point ray is retained separately because tiny edge rays are not stable. Object-local rays test one unique evaluated fastener and one unique core instance at the inset Y/Z.',
        'definition':'signed gap = spine-to-surface distance minus authored radius; a negative gap is a render-surface overlap witness, not a runtime penetration depth.',
        'conclusion':'The nearest fastener witness is not duplicated. Even omitting small hardware for the core-only query, the wide fixture still reaches a visible part of the stock core at that Y/Z. Neither is an engine collider.',
        'cases':resp}
    a.out.write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':run()
