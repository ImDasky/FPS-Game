"""Direct reopened geometry test: rays do not sample color, bump, shading or screenshots."""
import argparse,sys,bpy,bmesh,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
def run():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 sys.path.insert(0,str(Path(__file__).resolve().parent));import junction as J
 h=J.host_for(J.fixture_collection());c=J.fixture_collection()
 def digest(o):
    if o.type!='MESH':return None
    v=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',v)
    faces=np.array([j for f in o.data.polygons for j in f.vertices]+[len(f.vertices) for f in o.data.polygons],dtype='<i4')
    return hashlib.sha256(v.astype('<f4').tobytes()+faces.tobytes()).hexdigest()
 def tree():
    e=h.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=[tuple(x.co) for x in m.vertices];f=[tuple(int(j) for j in x.vertices) for x in m.polygons]
    b=bmesh.new();b.from_mesh(m);bad=sum(not edge.is_manifold for edge in b.edges);vol=b.calc_volume(signed=False);b.free()
    q={'vertices':len(v),'polygons':len(f),'nonmanifold_edges':bad,'volume_m3':vol,'materials':[mat.name for mat in m.materials],
       'material_slots_used':sorted(set(f.material_index for f in m.polygons))}
    ret=BVHTree.FromPolygons(v,f,all_triangles=False);e.to_mesh_clear();return ret,q
 def hit(t,origin,direction,axis):
    pos,_,_,_=t.ray_cast(tuple(c*.001 for c in origin),direction,4)
    return None if pos is None else float(pos[axis])*1000
 def delta(t,u,origin,direction,axis):
    e=hit(t,origin,direction,axis);f=hit(u,origin,direction,axis)
    if (e is None)!=(f is None):return None,True
    return (None if e is None else f-e),False
 retained_before={o.name:digest(o) for o in c.objects}
 J.switch(h,False);off,base=tree();J.switch(h,True);on,new=tree()
 assert base['nonmanifold_edges']==new['nonmanifold_edges']==0
 assert base['materials']==new['materials']==['Forge / Cast aggregate'] and base['material_slots_used']==new['material_slots_used']==[0]
 threshold=.02
 changed=[];frontmiss=0;adds=0;tested=0
 for x in np.arange(2682.5,2737,.5):
    for z in np.arange(1098.5,1259,.5):
       v,miss=delta(off,on,(x,-170,z),(0,1,0),1);frontmiss+=miss;tested+=1
       if v is not None and v>threshold:changed.append((float(x),float(z),float(v)))
       if v is not None and v < -threshold:adds+=1
 assert len(changed)>0 and adds==0 and frontmiss==0
 ret=[];sidemiss=0;addss=0;nside=0
 for y in np.arange(-111.25,-81,.5):
    for z in np.arange(1098.5,1259,.5):
       v,miss=delta(off,on,(2739,y,z),(-1,0,0),0);sidemiss+=miss;nside+=1
       if v is not None and v < -threshold:ret.append((float(y),float(z),float(-v)))
       if v is not None and v > threshold:addss+=1
 assert len(ret)>0 and addss==0 and sidemiss==0
 controls={}
 def test_control(name,coords,direction,axis):
    vals=[];bad=0
    for coord in coords:
       v,miss=delta(off,on,coord,direction,axis);bad+=miss
       if v is not None:vals.append(float(abs(v)))
    assert vals and max(vals)<threshold and bad==0,(name,max(vals),bad)
    controls[name]={'compared_hits':len(vals),'changed_hit_miss':bad,'max_abs_mm':max(vals)}
 # Other stations in same panel, electrical backing, original seam neighbor, rear surface and ends.
 test_control('left panel outside event',((x,-180,z) for z in np.arange(900,1750,19.) for x in np.arange(1440,2729,21.) if not (2690<x and 1098<z<1260)),(0,1,0),1)
 test_control('original mounting plane',((x,-190,z) for z in np.arange(1060,1622,13.) for x in np.arange(2268,2563,13.)),(0,1,0),1)
 test_control('right neighboring front',((x,-180,z) for z in np.arange(1103,1254,3.) for x in np.arange(2744,2794,2.)),(0,1,0),1)
 test_control('right neighboring return',((2739,y,z) for z in np.arange(1103,1254,3.) for y in np.arange(-107,12,4.)),(1,0,0),0)
 test_control('rear side behind notch',((x,51,z) for z in np.arange(1103,1255,3.) for x in np.arange(2695,2735,2.)),(0,-1,0),1)
 test_control('sound arris above and below',((x,-180,z) for z in [1040,1065,1095,1260,1280,1320] for x in np.arange(2698,2737,.5)),(0,1,0),1)
 # Planted failure: original stock has no relief at an interior point 10mm in from the nominal edge; the new cut has.
 pl=[]
 for x,z in [(2727.0,1167),(2722.0,1167),(2731.0,1167),(2711,1167),(2708,1154),(2731,1201)]:
    f=hit(off,(x,-170,z),(0,1,0),1);g=hit(on,(x,-170,z),(0,1,0),1)
    pl.append({'x_mm':x,'z_mm':z,'stock_y_mm':f,'candidate_y_mm':g,'loss_mm':g-f})
 assert pl[0]['loss_mm']>5 and abs(pl[0]['stock_y_mm']+111.5)<.001
 assert retained_before=={o.name:digest(o) for o in c.objects}
 def summary(data):
    b=np.array(data)
    return {'changed_samples':len(data),'coord1_extent_mm':[float(b[:,0].min()),float(b[:,0].max())],
     'z_extent_mm':[float(b[:,1].min()),float(b[:,1].max())], 'max_loss_mm':float(b[:,2].max()),
     'median_loss_among_changed_mm':float(np.median(b[:,2])),'max_at':list(map(float,b[np.argmax(b[:,2])]))}
 vol=(base['volume_m3']-new['volume_m3'])*1e6
 assert 1<vol<90,(base,new,vol)
 r={'part':'Relay 05 / front-right arris of the button-box host panel','case':'05-PJ-01','status':'HOLD; uncalibrated synthetic form',
 'base_commit':J.BASE_COMMIT,'blender':bpy.app.version_string,'scene':bpy.context.scene.name,
 'scope':'Source-replayed 05 original exterior facade; not a hydrated readback of the shipped Relay.blend.',
 'original_facade_objects':len(c.objects),'original_facade_faces':sum(len(o.data.polygons) for o in c.objects if o.type=='MESH'),
 'object':h.name,'base_data':h.data.name,'unchanged_raw_source_meshes':sum(d is not None for d in retained_before.values()),'host_raw_geometry_sha256':retained_before[h.name],
 'base':base,'candidate':new,'volume_removed_cm3':vol,'threshold_mm':threshold,'grid_pitch_mm':.5,
 'front':dict(summary(changed),sample_count=tested,missing_hits=frontmiss,outward_changes=adds),
 'return':dict(summary(ret),sample_count=nside,missing_hits=sidemiss,outward_changes=addss),
 'held_out':controls,'flat_failure_probes':pl,'units':'mm except where declared','nominal_face_y_mm':-111.5,
 'clearance_to_window_sill_lower_bound_mm':1395.5-1248,'clearance_to_backing_box_mm':(2737-34.8)-2563,
 'out_of_scope':['full installed scene readback','surface reference rights, scale and acceptance','collision','UE/LOD','movement or play'] }
 a.out.write_text(json.dumps(r,indent=2)+'\n');print('GEOMETRY_REPORT',json.dumps(r))
if __name__=='__main__':run()
