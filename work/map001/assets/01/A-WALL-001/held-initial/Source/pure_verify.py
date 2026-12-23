"""Independent GLB verification against exact editable corner arrays; includes visible mating UV/normals."""
from pathlib import Path
import hashlib,json,struct,sys
import numpy as np
P=Path(__file__).resolve().parent; A=P/sys.argv[1]
R=json.loads((A/"A-WALL-001-authored-close.json").read_text())
V=json.loads((A/"A-WALL-001-pure-corners.json").read_text())
def H(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def assert_why(v,x):
 if not v:raise RuntimeError(x)
assert_why(H(A/"A-WALL-001-Editable.blend")==R["authoring_sha256"],"wrong arch master for stored proof")
def parse(which,i):
 f=A/("A-WALL-001-"+which+".glb");d=f.read_bytes()
 head=struct.unpack_from("<4sII",d)
 n,k=struct.unpack_from("<I4s",d,12);j=json.loads(d[20:20+n]); t,b=struct.unpack_from("<I4s",d,20+n);bin=d[28+n:28+n+t]
 assert_why(head==(b"glTF",2,len(d)) and k==b"JSON" and b==b"BIN\0","bad GLB")
 assert_why(H(f)==R[which.lower()+"_sha256"],"wrong exact payload")
 assert_why(len(j["scenes"])==1 and len(j["nodes"])==4 and len(j["meshes"])==3 and len(j["images"])==9 and len(j["materials"])==3,"wrong logical scene")
 assert_why(all(not set(o).intersection(("matrix","rotation","scale","translation","camera","skin"))for o in j["nodes"]),"changed metres or extra nodes")
 assert_why(not j.get("animations",[]) and not j.get("extensions",{}).get("KHR_lights_punctual"),"scene unexpectedly has time/cameras")
 def a(x):
  r=j["accessors"][x];b=j["bufferViews"][r["bufferView"]]
  n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[r["type"]]
  dt=np.dtype({5126:"<f4",5123:"<u2",5125:"<u4",5121:"u1"}[r["componentType"]])
  return np.ndarray((r["count"],n),dtype=dt,buffer=bin,
                    offset=b.get("byteOffset",0)+r.get("byteOffset",0),strides=(b.get("byteStride",n*dt.itemsize),dt.itemsize))
 def canon(t):
  p=t[:,:3].copy().astype(np.float32);p[p==0.]=0.; k=[tuple(q)for q in p]
  u=min(range(3),key=lambda i:k[i]);s=[u,(u+1)%3,(u+2)%3]
  return tuple(k[i]for i in s),t[s]
 H0={}
 for o in j["nodes"]:
  if "mesh" not in o:continue
  name=o["name"]; q=j["meshes"][o["mesh"]]["primitives"]
  assert_why(len(q)==1,"surprise extra material on a physical part")
  p=q[0];X=p["attributes"];M=j["materials"][p["material"]]
  assert_why(set(("POSITION","TANGENT","NORMAL","TEXCOORD_0"))<=set(X),"missing actual shading streams")
  p0,n0,uv,t0=(a(X[z]).astype(float)for z in ("POSITION","NORMAL","TEXCOORD_0","TANGENT"))
  assert_why(np.min(np.linalg.norm(t0[:,:3],axis=1))>.94 and np.max(abs(np.sum(n0*t0[:,:3],axis=1)))<.010 and
             set(np.unique(t0[:,3]))<={-1,1},"actual tangent quality or handedness")
  pbr=M["pbrMetallicRoughness"]
  q0=V[which.lower()][name]
  assert_why(M["name"]==q0["mat"] and "normalTexture" in M and "baseColorTexture" in pbr and
             "metallicRoughnessTexture" in pbr,"wrong authored material linkage")
  C=np.hstack([p0,n0,uv])[a(p["indices"]).reshape(-1,3)]
  W=np.asarray(q0["rows"])
  a0=dict(canon(x)for x in C);b0=dict(canon(x)for x in W)
  assert_why(len(C)==len(W)==len(a0)==len(b0) and a0.keys()==b0.keys(),"oriented authoring triangles changed")
  U=np.array([a0[x]for x in b0]).reshape(-1,8);V0=np.array(list(b0.values())).reshape(-1,8)
  md=float(np.max(abs(U[:,6:]-V0[:,6:])))
  a1=U[:,3:6];b1=V0[:,3:6]
  angle=float(np.rad2deg(np.arctan2(np.linalg.norm(np.cross(a1,b1),axis=1),np.sum(a1*b1,axis=1))).max())
  assert_why(md<.000005 and angle<.29,"UV and normals no longer match authored mesh")
  H0[name]={"exact_oriented_triangles":len(W),"maximum_UV_absolute_difference":md,
    "maximum_normal_angle_deg":angle,"stable_material":M["name"],"valid_explicit_tangents":True}
  if "Fired running bond" in name:
   t=np.concatenate([p0[:,1:],uv],axis=1)
   left={tuple(x)for x in np.round(t[abs(p0[:,0])<1e-7],6)}
   right={tuple(x)for x in np.round(t[abs(p0[:,0]-4.)<1e-7],6)}
   assert_why(left==right and len(left)>=80,"visible or end UV/geometry seam")
   # Compare exact section coordinates and UV keys, and then compare the
   # actual exposed surface directions geometrically (not equality of rounded
   # float normal component strings). End caps will face opposite directions.
   vis={}
   for u,n,w in zip(p0,n0,t):
    if n[2] <= .42:continue
    k0=0 if abs(u[0])<1e-7 else (1 if abs(u[0]-4.)<1e-7 else -1)
    if k0<0:continue
    vis.setdefault(tuple(np.round(w,6)),([],[]))[k0].append(n)
   e=[]
   for a1,b1 in vis.values():
    assert_why(a1 and b1,"visible outward seam vertex lost its longitudinal match")
    for cur in (a1,b1):
     for x in cur:
      e.append(min(float(np.rad2deg(np.arctan2(np.linalg.norm(np.cross(x,y)),np.dot(x,y))))
                   for y in (b1 if cur is a1 else a1)))
   assert_why(bool(e) and max(e)<.025,"visible lip imported normals differ by >.025 degrees")
   H0[name]["physical_seam_exact_matching_position_UV_corner_count"]=len(left)
   H0[name]["matched_exposed_seam_visible_normal_count"]=len(e)
   H0[name]["maximum_visible_seam_normal_angle_degrees"]=max(e)
 assert_why(sum(p["exact_oriented_triangles"]for p in H0.values())==R["triangles"][i],"bad verified scope")
 return {"portable_sha256":H(f),"parts":H0,"triangles":R["triangles"][i]}
r={k:parse(k,i)for i,k in enumerate(("Near","Far"))}
with (P/"A-WALL-001-Exact-Portable.json").open("x")as f:json.dump(r,f,sort_keys=True,indent=2);f.write("\n")
print("A-WALL-001 INDEPENDENT PORTABLE PASS",[(x,p["triangles"])for x,p in r.items()])
