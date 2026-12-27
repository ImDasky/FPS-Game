"""A-INT-007 R2.1 trial. A continuously folded, closed satin ceramic-panel carrier edge. The vertical bond
returns to actual mortar and bears on the existing steel carrier. Preserve all 30 original R2 meshes, original
scans, route, motion and collisions. Test an inconsistent top/left dark trench physically rather than paint it."""
from pathlib import Path
import sys,hashlib,json
s,nat,r2=map(Path,sys.argv[1:4]);nat.mkdir(parents=True,exist_ok=True)
assert hashlib.sha256((s/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(s));import part_io as io
# Profile in (inward offset from nominal opening, Z). Positive denotes inside moving panel.
# The 0.65mm formed return has no collision/gameplay role. Outer nose remains clear of actual fixed bed.
P=[(.00499,.134),(.00570,.134),(.00570,.14265),(.00545,.14335),(.00504,.14379),(.00446,.14404),(.00010,.14404),(-.00047,.14395),(-.00096,.14359),(-.00116,.14307),(-.00116,.14249),(-.00099,.14199),(-.00054,.14165),(.00066,.14133),(.00084,.14197),(-.00022,.14226),(-.00044,.14249),(-.00048,.14280),(-.00040,.14306),(-.00017,.14326),(.00010,.14333),(.00447,.14333),(.00478,.14320),(.00496,.14296),(.00499,.14265)]
L=[]
for far in (False,True):
 profile=[P[i] for i in (0,1,2,4,5,6,8,9,10,12,13,14,15,17,19,20,21,23,24)] if far else P
 rs=[io.contour(.6+d,1.2-d,.42+d,1.02-d,.009+(.0057-d),z,3 if far else 9) for d,z in profile];m=io.Mesh()
 for a,b in zip(rs,rs[1:]+rs[:1]):
  for i in range(len(a)):
   j=(i+1)%len(a);m.quad(a[j],a[i],b[i],b[j],.36)
 nm='SM_URB_AlderwickRolledCarrierLip'+('_LOD1' if far else '')+'_007.obj';io.OUT=nat;rec=m.save(nm);p=nat/nm
 with p.open('rb') as f:f.readline();rest=f.read()
 p.write_bytes(b'# Original A-INT-007 R2.1 true formed carrier-edge inspection trim, positive Z = room.\n'+rest)
 rec.update(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest());L.append(rec)
 source=(r2/'native'/('SM_URB_AlderwickHemmedLiftoutCarrier'+('_LOD1' if far else '')+'_007.obj.import')).read_text()
 old='SM_URB_AlderwickHemmedLiftoutCarrier'+('_LOD1' if far else '')+'_007.obj';base='res://assets/map001/architecture/A-INT-007/'
 (nat/(nm+'.import')).write_text(source.replace(hashlib.md5((base+old).encode()).hexdigest(),hashlib.md5((base+nm).encode()).hexdigest()).replace(old,nm))
q=(r2/'native/PF_URB_AlderwickTileInspectionWall_007.tscn').read_text().splitlines();ix=next(i for i,x in enumerate(q) if x.startswith('[node '))
for l in ['Near','Far']:
 nm='SM_URB_AlderwickRolledCarrierLip'+('_LOD1' if l=='Far' else '')+'_007.obj'
 q.insert(ix,'[ext_resource type="Mesh" path="res://assets/map001/architecture/A-INT-007/'+nm+'" id="RolledCarrierLip'+l+'"]')
 q+=['[node name="RolledCarrierLip" type="MeshInstance3D" parent="Panel/'+l+'"]','mesh = ExtResource("RolledCarrierLip'+l+'")','material_override = ExtResource("coat")',('visibility_range_end = 9.0' if l=='Near' else 'visibility_range_begin = 9.0')]
(nat/'PF_URB_AlderwickTileInspectionWall_007.tscn').write_text('\n'.join(q)+'\n')
print(json.dumps(L,indent=2))
