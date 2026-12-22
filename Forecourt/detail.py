"""Mineral inclusions around chipped joints and the grate. Seeded rays hit the actual mesh."""
from mathutils.bvhtree import BVHTree
def chips():
    rand=random.Random(38249)
    mats=[plain('Mineral %d'%i,c,.65) for i,c in enumerate([
        (.081,.074,.055),(.044,.038,.033),(.12,.113,.105),(.175,.152,.132),(.053,.063,.065)])]
    verts=[];faces=[];slots=[]
    for i in (3,4):
        for j in (1,2,3):
            slab=s.objects[f'Paving {i} {j}']
            tree=BVHTree.FromObject(slab,bpy.context.evaluated_depsgraph_get())
            for _ in range(1700):
                u,v=rand.uniform(4,1196),rand.uniform(4,1096)
                if rand.random()<.72:
                    gap=4+rand.expovariate(1/27)
                    if rand.random()<.5:u=rand.choice((gap,1200-gap))
                    else:v=rand.choice((gap,1100-gap))
                x=i*1200+u;y=-j*1100-v
                if abs(x-5400)<506 and abs(y+2020)<106:continue
                hit=tree.ray_cast(Vector((x*.001,y*.001,.1)),Vector((0,0,-1)))[0]
                if hit is None:continue
                z=hit.z*1000
                r=min(rand.lognormvariate(.12,.61),4.7)
                start=len(verts);ang=rand.random()*6.28
                mat=rand.randrange(len(mats))
                for t in range(6):
                    theta=ang+t*math.pi/3
                    a=r*rand.uniform(.65,1.16)
                    verts.append((x+a*math.cos(theta),y+.8*a*math.sin(theta),z-r*.27))
                verts.extend([(x+.09*r,y-.14*r,z+r*rand.uniform(.16,.58)),(x,y,z-1.35*r)])
                for t in range(6):
                    a=start+t;b=start+(t+1)%6
                    faces.extend([(a,b,start+6),(b,a,start+7)])
                    slots.extend([mat,mat])
    md=bpy.data.meshes.new('Fractured stone');md.from_pydata((np.array(verts)*.001).tolist(),[],faces)
    md.update()
    for m in mats:md.materials.append(m)
    md.polygons.foreach_set('material_index',np.array(slots,'i'))
    ob=add(new[0].users_collection[0],'Joint minerals',md,(0,0,0))
    ob['count']=len(verts)//8
    return ob

def backing():
    # Close the open underside of each joint so transmitted rays hit dark bedding.
    verts=[];faces=[]
    for along in (0,1):
        step=(1200,1100)[along]
        for i in (range(-4,14) if along==0 else range(-9,0)):
            center=i*step
            x0,y0,x1,y1,z=(center-2,-10998,center+2,-2,-97) if along==0 else (-5998,center-2,16798,center+2,-98)
            j=len(verts)
            verts.extend([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)])
            faces.append((j,j+1,j+2,j+3))
    md=bpy.data.meshes.new('Joint bedding')
    md.from_pydata((np.array(verts)*.001).tolist(),[],faces)
    md.update()
    md.materials.append(plain('Joint fill',(.014,.013,.011),.96))
    return add(new[0].users_collection[0],'Joint bedding',md,(0,0,0))
