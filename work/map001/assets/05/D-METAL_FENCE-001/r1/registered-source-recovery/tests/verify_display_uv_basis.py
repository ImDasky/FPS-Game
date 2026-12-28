#!/usr/bin/env python3
"""Check Godot native vs Wavefront UV orientation from the actual 8 Burnet OBJ files.
Input: first run native_uv_dump.gd in the original native host to get native-file JSON.
The output contains residual statistics; it does not fabricate UV or change any mesh.
"""
from pathlib import Path
import json,sys,numpy as np
from scipy.spatial import cKDTree
r=Path(sys.argv[1]);N=json.loads(Path(sys.argv[2]).read_text());out={}
for key,rows in N.items():
    ps=[];uv=[];nn=[]
    for s in (r/(key+".obj")).read_text().splitlines():
        t=s.split()
        if not t:continue
        if t[0]=="v":ps.append(list(map(float,t[1:4])))
        elif t[0]=="vt":uv.append(list(map(float,t[1:3])))
        elif t[0]=="vn":nn.append(list(map(float,t[1:4])))
    ps,uv,nn,nat=map(np.asarray,[ps,uv,nn,rows]);assert len(ps)==len(uv)==len(nn)
    tree=cKDTree(ps);good=[];neg=[];no_point=0;hits=0
    for q in nat:
        loc=tree.query_ball_point(q[:3],.00009)
        if not loc:no_point+=1;continue
        # UV seams may share a coordinate. Narrow by near-equal native normal.
        mat=nn[loc]@q[3:6];opt=np.asarray(loc)[mat>.985]
        if not len(opt):continue
        # Max U/V residual. Allow any legitimate matched corner at that physical vertex.
        a=uv[opt];actual=q[6:8];true=np.column_stack((a[:,0],1.-a[:,1]))
        yes=float(np.abs(true-actual).max(1).min());wrong=float(np.abs(a-actual).max(1).min())
        good.append(yes);neg.append(wrong);hits+=1
    assert no_point==0 and hits==len(nat)
    good=np.asarray(good);neg=np.asarray(neg)
    assert max(good)<.007 and (neg>.02).sum()>0.80*len(neg)
    out[key]={"native_vertices":len(nat),"matched":hits,"max_registered_uv_error":float(max(good)),"median_registered_uv_error":float(np.median(good)),"wrong_original_V_residual_above_0_02":int((neg>.02).sum()),"wrong_original_V_median_error":float(np.median(neg))}
j={"summary":"All eight retained native Godot OBJ imports use U,1-V relative to the original Wavefront. The renderer's shared native→Blender conversion flips V back. Passing U,V directly to it was a diagnostic-only material mirror. All source meshes and game materials remain byte-for-byte unchanged.","scope":"No GPU raster result or historical screenshot identity implied.","tier_checks":out};Path(sys.argv[3]).write_text(json.dumps(j,indent=2)+"\n");print([(k,v['native_vertices'],v['max_registered_uv_error'])for k,v in out.items()])
