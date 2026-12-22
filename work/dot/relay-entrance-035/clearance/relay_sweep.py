"""Read-only Blender 4.3.2 metric diagnostic for 05 Relay.
Run against the pinned SOURCE-REBUILT stock receiver, not the historical LFS
binary or R1/R2. No baked collision, navigation, player dimensions or DOT receipt.
"""
import argparse,hashlib,json,sys
from dataclasses import dataclass
from pathlib import Path
import bpy
import numpy as np
from math import sqrt
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import triangle_rect,bbox_distance2

BASE='be942a2dde57232413cd92770fc3d3f1032d11c0'
STOCK='4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e'
ORIGINAL_LFS='743011fcb08f5f1fdfa29b46cb4f8208c77b4e48cd01fdf02faa5f79de92e526'
SNAME='Relay / Low screen'
X=(-.60,-.40,-.20,0.,.20,.40,.60)
Z=(.15,.48,.85,1.02,1.63,1.95)
Y=(-9.,3.1)
PLACEMENTS=(('stock_right',1.47,0),('mirrored_left',-1.47,0),('planted_center',0.,56))
# Test inputs only. These are not recommended player dimensions.
SHAPES=(('narrow_tall',.18,1.70),('wide_tall',.30,1.70),('wide_short',.30,1.05))
BOTTOM=.035
EXTRA=.08
TOUCH_TOL=1.e-6
VISUAL_TYPES={'MESH','FONT','CURVE','SURFACE','META'}

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def ray(s,g,a,b):
    d=Vector(b)-Vector(a)
    hit,p,n,idx,o,_=s.ray_cast(g,a,d.normalized(),distance=d.length)
    return {'object':o.name,'xyz_m':[float(i) for i in p]} if hit else None

@dataclass
class Query:
    label:str
    x:float
    r:float
    h:float
    def __post_init__(self):
        self.z0=BOTTOM+self.r
        self.z1=BOTTOM+self.h-self.r
        assert self.z0<self.z1
        self.lo=np.array([self.x,Y[0],self.z0])
        self.hi=np.array([self.x,Y[1],self.z1])
        self.limit_d2=(self.r+EXTRA)**2
        self.witness=None
        self.tested_triangles=0
    def may_use(self,lo,hi):
        return self.limit_d2>1.e-16 and bbox_distance2(lo,hi,self.lo,self.hi)<=self.limit_d2+1.e-14
    def examine(self,T,lo,hi,owner,part):
        keep=bbox_distance2(lo,hi,self.lo,self.hi)<=self.limit_d2+1.e-14
        if not np.any(keep):return
        tri=T[keep];self.tested_triangles+=len(tri)
        ds,a,b=triangle_rect(tri,self.x,*Y,self.z0,self.z1)
        i=int(ds.argmin());v=float(ds[i])
        if v<=self.limit_d2:
            self.limit_d2=v
            self.witness={'root':owner,'part':part,'surface_point_m':a[i].tolist(),'spine_point_m':b[i].tolist()}
    def finish(self,s,g):
        d=sqrt(max(0.,self.limit_d2))-self.r
        a=(self.x,Y[0],BOTTOM+self.h/2);b=(self.x,Y[1],BOTTOM+self.h/2)
        thin=[ray(s,g,a,b),ray(s,g,b,a)]
        return {'gauge':self.label,'station_x_m':self.x,'radius_m':self.r,'total_height_m':self.h,
          'thin_midline_forward_first':thin[0],'thin_midline_reverse_first':thin[1],
          'geometry_contact':self.witness is not None and d<=TOUCH_TOL,
          'signed_surface_gap_m':d if self.witness else None,
          'gap_lower_bound_if_nearest_not_in_search_m':None if self.witness else EXTRA,
          'distance_triangles_tested':self.tested_triangles,
          'nearest_witness':self.witness}

def classify_legacy(s,g):
    tested=[]
    for x in X:
        for z in Z:
            a=(x,Y[0],z);b=(x,Y[1],z)
            for name,p,q in [('forward',a,b),('reverse',b,a)]:
                hit=ray(s,g,p,q)
                tested.append({'x_m':x,'z_m':z,'direction':name,'hit':hit})
    views={str(x):[ray(s,g,(x,-6.4,z),(0,.7,z)) for z in [1.02,1.63]] for x in [-1.46,1.46]}
    return {'tested':len(tested),'blocked':sum(t['hit'] is not None for t in tested),
            'thin_rays':tested,'separate_peek_rays_not_capsule':views}

def scan(dg,queries):
    # Blender's iterator reuses temporary evaluated ID wrappers. Consume a mesh
    # within that iteration; never retain those objects between iterations.
    counts={'evaluated_visual_instances':0,'broadphase_instances':0,'triangle_batches':0,
            'dropped_after_bound':0,'input_triangles_considered_for_bounds':0,'triangle_precision_runs':0}
    def records(inventory):
        for inst in dg.object_instances:
            o=inst.object
            if o.type not in VISUAL_TYPES or not inst.show_self:continue
            if inventory:counts['evaluated_visual_instances']+=1
            t=np.array(inst.matrix_world,dtype=np.float64)
            coords=np.array(o.bound_box,dtype=np.float64);unknown=np.all(coords==-1.)
            xyz=coords@t[:3,:3].T+t[:3,3];lo=xyz.min(axis=0);hi=xyz.max(axis=0)
            if not unknown and not any(q.may_use(lo,hi) for q in queries):
                if not inventory:counts['dropped_after_bound']+=1
                continue
            owner=inst.parent.name if inst.is_instance and inst.parent else '<scene>'
            key=(owner,o.name,tuple(t.ravel().round(7)))
            yield o,t,lo,hi,unknown,owner,key
    non_triangle=[];mesh_keys=set()
    for o,t,lo,hi,unknown,owner,key in records(True):
        if o.type=='MESH':
            mesh_keys.add(key);counts['broadphase_instances']+=1
        else:
            non_triangle.append(key)
    missing=[(k[0],k[1]) for k in non_triangle if k not in mesh_keys]
    if missing:raise ValueError('Potential visual inputs had no evaluated mesh surrogate: '+repr(missing))
    counts['non_mesh_proxies_paired_to_evaluated_meshes']=len(non_triangle)
    # Prefer frame/terrain panels. If they prove a closer surface, dense sheets
    # can be rejected with a conservative bound instead of changing geometry.
    for dense in (False,True):
        for o,t,objmin,objmax,unknown,owner,key in records(False):
            if o.type!='MESH':continue
            m=o.data
            if m is None:raise ValueError('Missing evaluated mesh '+str(key))
            if (len(m.polygons)>80_000)!=dense or not len(m.vertices):continue
            eligible=[q for q in queries if unknown or q.may_use(objmin,objmax)]
            if not eligible:continue
            m.calc_loop_triangles()
            c=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',c)
            w=c.reshape((-1,3)).astype(np.float64)@t[:3,:3].T+t[:3,3]
            i=np.empty(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',i)
            tris=i.reshape((-1,3))
            counts['input_triangles_considered_for_bounds']+=len(tris)
            for idx in range(0,len(tris),30000):
                T=w[tris[idx:idx+30000]];lo=T.min(axis=1);hi=T.max(axis=1)
                union=np.zeros(len(T),dtype=bool)
                eligible=[q for q in eligible if unknown or q.may_use(objmin,objmax)]
                if not eligible:break
                for q in eligible:
                    union|=bbox_distance2(lo,hi,q.lo,q.hi)<=q.limit_d2+1.e-14
                if not np.any(union):continue
                T=T[union];lo=lo[union];hi=hi[union];counts['triangle_batches']+=1
                for q in eligible:q.examine(T,lo,hi,owner,o.name)
    counts['triangle_precision_runs']=sum(q.tested_triangles for q in queries)
    return counts

def support_readback(s,g):
    survey=[];n=122
    for x in [-.90,-.60,-.30,0.,.30,.60,.90]:
        vals=[]
        for y in np.linspace(Y[0],Y[1],n):
            hit=ray(s,g,(x,float(y),BOTTOM),(x,float(y),-.55))
            if hit:
                zz=hit['xyz_m'][2];vals.append((float(y),BOTTOM-zz,hit['object']))
        survey.append({'x_m':x,'traces':n,'hit_count':len(vals),
                       'min_gap_and_location':min(vals,key=lambda v:v[1]) if vals else None,
                       'max_gap_and_location':max(vals,key=lambda v:v[1]) if vals else None,
                       'result_tuple':'[Y metres, downwards gap metres, visual object]'})
    return {'note':'Straight down from the fixed +0.035 m test base in stock only. This is point sampling, not support under a moving foot or step validation.',
            'casts':n*len(survey),'stations':survey}

def entry():
    args=argparse.ArgumentParser()
    args.add_argument('--out',required=True,type=Path)
    a=args.parse_args(sys.argv[sys.argv.index('--')+1:]);out=a.out.resolve()
    if out.exists():raise ValueError('Refusing to overwrite previous test output')
    p=Path(bpy.data.filepath).resolve();d0=digest(p)
    if d0!=STOCK or out==p:raise ValueError('Wrong receiver or unsafe output path')
    assert bpy.app.version_string=='4.3.2' and len(bpy.data.scenes)==1
    assert not bpy.data.objects.get('FORM / 05-PJ-01 cutter')
    s=bpy.context.scene;screen=s.objects[SNAME];original=screen.location.copy()
    assert abs(original.x-1.47)<1.e-6 and abs(original.y+4.31)<1.e-6
    settings={'base_commit':BASE,'rebuilt_stock_sha256_before':d0,'historical_lfs_pointer_sha256_not_read':ORIGINAL_LFS,
      'scene':s.name,'blender':bpy.app.version_string,'test_status':'exploratory / no release or production approvals',
      'route_y_m':list(Y),'stations_x_m':list(X),'legacy_heights_z_m':list(Z),'bottom_world_z_m':BOTTOM,
      'profiles_r_height_m':{k:[r,h] for k,r,h in SHAPES},
      'search_margin_m':EXTRA,'touch_tolerance_m':TOUCH_TOL,
      'algorithm':'Point distance to swept spine rectangle (continuous Y translation) versus all relevant evaluated render triangles; radius-thickening defines contact; reverse travel has the same swept set.',
      'limits':['No runtime collider, support/step/slope/movement, dynamic actors, navmesh, FOV, control speed, shooting checks or timing.',
         'Visual triangle surfaces, not solid occupancy checks. Kept visible instanced evaluated mesh surfaces, including available evaluated label geometry; no added collision volumes. Initial-in-solid containment is not a separate test.',
         'Fixed height base without following ground; captures only a straight stretch ending 3.1 m inside, not the whole layout.',
         'Input was rebuilt from pinned generator, not readback of the original Git LFS bytes. Side swap is not a second map.'],
      'cases':{}}
    try:
        for label,placement,want in PLACEMENTS:
            screen.location.x=placement;bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get()
            legacy=classify_legacy(s,dg)
            assert legacy['tested']==84 and legacy['blocked']==want,(label,want,legacy['blocked'])
            if label=='stock_right':settings['stock_point_only_support_survey']=support_readback(s,dg)
            qs=[Query(name,x,r,h) for name,r,h in SHAPES for x in X]
            counts=scan(dg,qs)
            results=[q.finish(s,dg) for q in qs]
            settings['cases'][label]={'screen_x_m':placement,'legacy':legacy,'scan_stats':counts,'results':results}
            print('PLACEMENT',label,'legacy blocked',legacy['blocked'],
               'contact counts',[(n,sum(r['gauge']==n and r['geometry_contact'] for r in results)) for n,*_ in SHAPES],counts,flush=True)
    finally:
        screen.location=original;bpy.context.view_layer.update()
    d1=digest(p);assert d0==d1
    settings['rebuilt_stock_sha256_after']=d1
    def pick(case,shape,x):return next(r for r in settings['cases'][case]['results'] if r['gauge']==shape and r['station_x_m']==x)
    def midpoint_clear(row):return not row['thin_midline_forward_first'] and not row['thin_midline_reverse_first']
    for case,edge in [('stock_right',.60),('mirrored_left',-.60)]:
        pos=pick(case,'wide_tall',0.);assert midpoint_clear(pos) and not pos['geometry_contact']
        small=pick(case,'narrow_tall',edge);assert midpoint_clear(small) and not small['geometry_contact']
        wb=pick(case,'wide_tall',edge)
        assert midpoint_clear(wb) and wb['geometry_contact'] and wb['nearest_witness']['root']==SNAME
        print('EDGE_WITNESS',case,edge,'gap narrower',small['signed_surface_gap_m'],'broad gauge',wb,flush=True)
    neg=pick('planted_center','wide_tall',0.)
    assert neg['geometry_contact'] and neg['nearest_witness']['root']==SNAME
    assert not midpoint_clear(neg)
    settings['control_result']={
       'positive':'both side positions center route wide gauge clear',
       'discriminant':'all inherited side-position thin rays and same-center thin midlines clear, wide gauge contacts screen at same-side ±0.60 m while same-height narrower gauge remains clear',
       'planted_negative':'source-probe X=0 screen blocks historic rays and the center sweep',
       'shape_proof':'certifies geometric contact with actual evaluated visible triangles, not character movement'}
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(settings,indent=2)+'\n')
    print('REPORT',out,flush=True)

if __name__=='__main__':entry()
