#!/usr/bin/env python3
"""Independent face-corner test of the R3 texture unfold (OBJ, not an image)."""
import json,argparse,hashlib
from pathlib import Path
import numpy as np

def read(path):
    v=[];u=[];n=[];face=[];group=[];cur=None
    for line in path.read_text().splitlines():
        t=line.split()
        if not t:continue
        if t[0]=="v":v.append(list(map(float,t[1:])))
        if t[0]=="vt":u.append(list(map(float,t[1:])))
        if t[0]=="vn":n.append(list(map(float,t[1:])))
        if t[0]=="g":cur=t[1]
        if t[0]=="f":
            ids=np.array([list(map(int,a.split("/")))for a in t[1:]])-1
            assert ids.shape==(3,3);face.append(ids);group.append(cur)
    f=np.array(face)
    return np.array(v)[f[:,:,0]],np.array(u)[f[:,:,1]],np.array(n)[f[:,:,2]],np.array(group)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--base",required=True,type=Path);ap.add_argument("--candidate",required=True,type=Path);ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
    sky=json.loads((a.base/"evidence/registered-original-granite-atlas.json").read_text());aw,ah=sky["atlas_dimensions"];w,h=sky["tile_px"]
    data={"scope":"Face-corner identity + actual source texel-density on the twelve original lower fronts. New correction from the old R1 branch, not a recovery of historical R2. No grade, pixels or GPU implied.","tiers":{},"unchanged":{}}
    for tier in ["Near","Far"]:
        name="OldWorkedGranite-"+tier+".obj"
        p,uv,n,g=read(a.base/"production"/name);p2,uv2,n2,g2=read(a.candidate/"production"/name)
        assert np.array_equal(p,p2)and np.array_equal(n,n2)and np.array_equal(g,g2)
        front=np.max(abs(p[:,:,0]),axis=1)<1e-10
        assert np.array_equal(uv[~front],uv2[~front])
        coord=np.column_stack(((-p[front,:,2]).reshape(-1),p[front,:,1].reshape(-1))).reshape(-1,3,2)
        aaa=coord[:,1:,:]-coord[:,0:1,:];du=uv[front,:,0]*aw;dv=uv[front,:,1]*ah;dv2=uv2[front,:,1]*ah
        def grads(vals):return np.linalg.solve(aaa,(vals[:,1:]-vals[:,0:1])[:,:,None])[:,:,0]
        gradold=grads(dv);gradnew=grads(dv2);gu=grads(du)
        assert np.array_equal(uv[front,:,0],uv2[front,:,0])
        lower=np.min(p[front,:,1],axis=1)<-.10
        assert np.count_nonzero(lower)>100 and np.all(np.abs(gradold[lower,1])<365) and np.all(np.abs(gradold[lower,1])>360)
        assert np.max(abs(np.abs(gradnew[:,1])-1024))<.12 and np.max(abs(gu[:,1]))<.05 and np.max(abs(gu[:,0]-1024))<1.1
        keys={};verts=p[front];ff=g[front]
        for i,(gr,tr)in enumerate(zip(ff,verts)):
            for k,(x,y,z)in enumerate(tr):
                key=gr,z
                if key not in keys or y>keys[key][0]:keys[key]=(y,uv[front][i,k,1],uv2[front][i,k,1])
        delta=max(abs(v0-v1)*ah for y,v0,v1 in keys.values())
        assert delta<.001
        minmargin=10000;groups={}
        for gr in np.unique(ff):
            slot=int(gr[-2:])-1;sel=(ff==gr);sp=sky["selected"][slot];x0,y0=sp["atlas_origin_px"]
            u=uv2[front][sel,:,0]*aw-x0;v=(1-uv2[front][sel,:,1])*ah-y0
            m=float(min(u.min(),(w-u).min(),v.min(),(h-v).min()));minmargin=min(minmargin,m);groups[gr]=int(sel.sum())
        assert len(groups)==12 and minmargin>3
        rec={"old_file_sha":digest(a.base/"production"/name),"new_file_sha":digest(a.candidate/"production"/name),"all_face_triangles":len(p),"unchanged_nonfront_faces":int((~front).sum()),"front_triangles":int(front.sum()),"lower_triangles_in_negative_control":int(lower.sum()),"twelve_groups":groups,"old_lower_v_pixels_per_m_range":[float(np.min(abs(gradold[lower,1]))),float(np.max(abs(gradold[lower,1])))],"new_full_front_v_pixels_per_m_range":[float(abs(gradnew[:,1]).min()),float(abs(gradnew[:,1]).max())],"new_u_pixels_per_m_range":[float(gu[:,0].min()),float(gu[:,0].max())],"upper_lip_verified_vertices":len(keys),"worst_original_to_new_lip_register_error_px":delta,"minimum_to_atlas_cell_border_px":minmargin}
        data["tiers"][tier]=rec
        for comp in ["CroppedDutchman","SeatedJoints"]:
            f=comp+"-"+tier+".obj";s=digest(a.base/"production"/f);assert s==digest(a.candidate/"production"/f);data["unchanged"][f]=s
    a.output.write_text(json.dumps(data,indent=2)+"\n");print([(k,v["front_triangles"],v["old_lower_v_pixels_per_m_range"],v["new_full_front_v_pixels_per_m_range"])for k,v in data["tiers"].items()])
if __name__=="__main__":main()
