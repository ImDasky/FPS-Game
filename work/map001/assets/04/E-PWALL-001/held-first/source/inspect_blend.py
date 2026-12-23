"""Read back the saved Blender vertices for each cut cell. Does not change the .blend."""
import collections,hashlib,json,math
from pathlib import Path
import bpy

root=Path(__file__).resolve().parent.parent
saved=Path(bpy.data.filepath)
assert saved.resolve()==(root/"source/E-PWALL-001.blend").resolve(), "wrong editable source"
raw=json.loads((root/"proof/source_metrics.json").read_text())["states"]
states = ("Damaged","Destroyed","Wrong_FlatCut","Damaged_LOD1","Destroyed_LOD1")
result={}
minute=1e-8
for name in states:
    lod=name.endswith("_LOD1")
    variant=name.removesuffix("_LOD1")
    n=(5,5,5) if lod else (9,10,8)
    retained=[(i,j,k) for i in range(n[0]) for j in range(n[1]) for k in range(n[2])
              if i in (0,n[0]-1) or j in (0,n[1]-1) or k in (0,n[2]-1)]
    cells=[]
    for row in raw[name]["course"]:
        obj_name=f'{variant}_Course_{row["row"]:02d}'+("_LOD1" if lod else "")
        obj=bpy.data.objects[obj_name]
        polygons=collections.defaultdict(list)
        for f in obj.data.polygons:
            clusters={x//len(retained) for x in f.vertices}
            assert len(clusters)==1,(obj_name,"unexpected face spanning source cells")
            polygons[clusters.pop()].append(f)
        for index,b in enumerate(row["stock"]):
            if not b[4]: continue
            start=index*len(retained)
            vertices=[obj.data.vertices[start+i].co for i in range(len(retained))]
            min_axial=[]
            for axis in range(3):
                lanes=collections.defaultdict(list)
                for p,v in zip(retained,vertices):
                    key=tuple(p[i] for i in range(3) if i!=axis)
                    lanes[key].append(v[axis])
                min_axial.append(min(x2-x1 for lane in lanes.values() for x1,x2 in zip(lane,lane[1:])))
            # For bounded coordinates, translating before the tetrahedral sum also limits cancellation.
            local_origin=vertices[0]
            signed_liters=0.
            tiny=0
            for f in polygons[index]:
                ids=[i-start for i in f.vertices]
                a=vertices[ids[0]]-local_origin
                for i,j in zip(ids[1:-1],ids[2:]):
                    v=vertices[i]-local_origin
                    w=vertices[j]-local_origin
                    signed_liters+=a.dot(v.cross(w))*1000/6
                    if (v-a).cross(w-a).length<1e-10: tiny+=1
            ends=[v.x for p,v in zip(retained,vertices) if p[0]==n[0]-1]
            span=max(ends)-min(ends)
            if variant=="Wrong_FlatCut":
                assert span<minute,(name,b[0],"non-flat negative")
            else:
                assert span>.021,(name,b[0],"unexpectedly shallow cut")
            assert all(x>=-minute for x in min_axial),(name,b[0],min_axial)
            assert signed_liters>.10 and tiny==0,(name,b[0],signed_liters,tiny)
            cells.append({"id":b[0],"part":obj_name,"min_ordered_axis_gap_mm":[round(x*1e3,5) for x in min_axial],
                          "signed_volume_art_only_liters":round(signed_liters,5),"cut_x_span_mm":round(span*1e3,5),
                          "degenerate_faces":tiny})
    result[name]=cells
receipt={"pass":True,"gate":"Reopened editable Blender mesh, every clipped brick on all three lattice axes.",
         "not_simulation":"Numbers characterize only the authored mesh topology; they do not model physical loads or damage.",
         "source_sha256":hashlib.sha256(saved.read_bytes()).hexdigest(),"app":bpy.app.version_string,"states":result}
(root/"proof/edited_volume_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
print("E-PWALL-001 editable cut volumes PASS:",sum(map(len,result.values())),result.keys())
