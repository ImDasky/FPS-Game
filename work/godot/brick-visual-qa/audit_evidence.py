#!/usr/bin/env python3
"""Offline physical/visible one-feature gate; no rendering, source writes or game launch."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

MASTER="57aa1310464ba9128ae66b1f878ca31a86ce2ff4846aa23ff7b46573548a0b9a"
UPSTREAM="be942a2dde57232413cd92770fc3d3f1032d11c0"
RELAY="4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(p):
    b=p.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()


def read(p):
    return json.loads(p.read_text())


def pic(p):
    with Image.open(p) as im:
        return np.asarray(im.convert("RGB"),dtype=np.float32),dict(im.info)


def luma(a):
    return np.tensordot(a,[.2126,.7152,.0722],axes=1)


def core(a):
    h,w=a.shape[:2]
    return a[int(h*.2):int(h*.8),int(w*.2):int(w*.8)]


def pixel_gate(h_mm, contrast):
    return h_mm>=2 and contrast>=10 # Lower bar for a visibly 3D brick-like feature, not a realism score.


def main(a):
    qa, workspace = a.qa, a.workspace
    render=qa/"render"
    files=read(qa/"source-git-blobs.json")
    assert len(files)==12 and all(git(qa/"src"/path)==v for path,v in files.items())
    g=qa/"src/brick/relief"
    assert sha(g/"mesh.f32")==MASTER and (g/"model.json").read_bytes()==(qa/"src/examples/archive-model.json").read_bytes()
    assert (qa/"fresh-geometry-diagnosis.json").read_bytes()==(qa/"src/examples/brick-diagnostics.json").read_bytes()
    v=np.fromfile(g/"mesh.f32",dtype='<f4',offset=8).reshape(901,1201)
    assert np.isfinite(v).all()
    info=read(qa/"fresh-geometry-diagnosis.json")
    rows=read(g/"model.json")["rows"]
    marked=next(d for d in rows if d["prior_event"] and d["prior_event"]["pinned"])
    h0,h1=np.percentile(v,[5,95])
    range_mm=float(h1-h0)
    exact_spread=float(v.max()-v.min())

    original=workspace/"relay-scene/evidence/archived-controls"
    old=read(original/"provenance.json")
    assert old["commit"]==UPSTREAM
    archived=[]
    for rel,id,path,size,checksum in old["archived_not_new_progress"]:
        p=original/path
        arr,metadata=pic(p)
        assert sha(p)==checksum and git(p)==id and arr.shape[:2]==tuple(size[::-1])
        archived.append({"source_path":rel,"git_blob":id,"file_sha256":checksum,"size_px":size,
                         "camera":metadata.get("Camera"),"samples":metadata.get("cycles.ViewLayer.samples")})
    l,_=pic(original/"DOT-FPS-Production-v7_examples_relief-clay.png")
    r,_=pic(original/"DOT-FPS-Production-v7_examples_relief-clay-right.png")
    reversal=core(gaussian_filter(luma(l)-luma(r),1.3))
    assert np.mean(reversal>6)>.05 and np.mean(reversal<-6)>.05

    m=read(render/"matched-native.json")
    f=m["frames"]
    all_names=list(f)
    varying={"file","seconds","amplitude_y_mm","depth_grid_sha256","material_override","actual_material_and_bump_enabled"}
    controls={k:v for k,v in f[all_names[0]].items() if k not in varying}
    assert all({k:v for k,v in q.items() if k not in varying}==controls for q in f.values()), "unmatched native comparison"
    assert set(f)=={"real-clay.png","flat-clay.png","real-material.png","flat-material.png"}
    assert abs(f["real-clay.png"]["amplitude_y_mm"]-exact_spread)<.001 and f["flat-clay.png"]["amplitude_y_mm"]==0
    stats={}
    for n in all_names:
        p=render/n
        im,meta=pic(p)
        assert sha(p)==f[n]["file"] and im.shape[:2]==(400,640) and meta.get("File")=="<untitled>"
        assert f[n]["actual_material_and_bump_enabled"]==("material" in n) and f[n]["material_override"]==("clay" in n)
        data=core(gaussian_filter(luma(im),1.05))
        q=np.percentile(data,[5,50,95])
        stats[n]={"luma_p05_p50_p95_codes":list(q),"luma_p05_to_p95_codes":float(q[2]-q[0]),
                  "file_sha256":sha(p),"bytes":p.stat().st_size,"native_png_px":[640,400]}
    cg=stats["real-clay.png"]["luma_p05_to_p95_codes"]
    cf=stats["flat-clay.png"]["luma_p05_to_p95_codes"]
    bf=stats["flat-material.png"]["luma_p05_to_p95_codes"]
    assert pixel_gate(range_mm,cg) and not pixel_gate(0,cf) and bf>20 and cf<3
    assert not pixel_gate(0,bf), "wrongly accepted colorful but geometrically flat counterfeit"
    assert not pixel_gate(range_mm,cf), "wrongly accepted a flat image with a real mesh attached"
    assert cg>10*cf

    s=read(render/"stock-native-ray-sample.json")
    s_int=s["interior_held_20mm_off_factory_edges"]
    s_edge=s["right_arris_including_original_bevel"]
    assert s["source_blend_sha256"]==RELAY and s["connected_panel_faces"]==54
    assert s_int["hits"]==3795 and s_int["rays_with_more_than_point2_mm_recession"]==0 and s_int["depth_spread_p05_to_p95_mm"]<.01
    assert s_edge["hits"]==19200 and 4.7<s_edge["depth_inward_mm"]["maximum"]<5

    side=workspace/"relay-scene/evidence"
    st=read(side/"registered/site-right-stock.json"); tr=read(side/"registered-r2/site-right-trial.json")
    assert st["settings"]==tr["settings"] and abs(st["settings"]["pos"][2]-1.55)<1e-5
    before=side/"registered/site-right-stock.png"
    after=side/"registered-r2/site-right-trial.png"
    im1,_=pic(before); im2,_=pic(after)
    assert sha(before)==st["png_sha256"] and sha(after)==tr["png_sha256"]
    channel_diff=np.max(np.abs(im1-im2),axis=2)
    region=np.zeros(channel_diff.shape,dtype=bool)
    region[248:348,458:495]=True
    vis=channel_diff>12

    report={
        "task":"G61","result":"reference positive reproduced; flattened texture false positive rejected; stock target panel face planar except designed edge bevel; entire scene not accepted",
        "upstream_commit":UPSTREAM,"source_files_git_pins":files,
        "archive_provenance":archived,"additional_connector_archived_images":read(qa/"extra-archive-provenance.json"),
        "master":{
            "actual_mesh_sha256":MASTER,"bytes":(g/"mesh.f32").stat().st_size,"vertices":info["mesh_vertices"],
            "quads":info["mesh_quads"],"authored_grid_mm":1,"fired_brick_faces":info["hosts"],
            "retained_chips":info["events"],"pinned_chip":marked["prior_event"],
            "height_5_to_95_mm":range_mm,"maximum_extent_mm":exact_spread,
            "median_inside_individual_brick_plane_removed_5_to_95_mm":info["interiors"]["residual_span_mm"]["median"],
            "exact_archive_model_and_geometry_reports":True,
            "archive_left_quasi_beam_occlusion_pct":info["occluded_pct_left"],
            "archive_right_quasi_beam_occlusion_pct":info["occluded_pct_right"],
            "archive_left_right_geometry_shadow_xor_pct":info["changed_direct_visibility_pct"],
            "archive_image_central_60pct_key_reversal_pct_plus_6_codes":float(100*np.mean(reversal>6)),
            "archive_image_central_60pct_key_reversal_pct_minus_6_codes":float(100*np.mean(reversal<-6)),
        },
        "native_matched_frames":{
            "all_geometry_behind_the_finish":stats,"unchanged_rig_topology_uv":controls,
            "clay_real_p05_to_p95_codes":cg,"clay_flat_p05_to_p95_codes":cf,
            "flattened_but_textured_p05_to_p95_codes":bf,
            "observed_gates":["real master geometry and native clay both pass",
                              "both fully flat native clay and falsely labeled flat beauty fail",
                              "copying a real mesh alongside a visually flat clay image does not pass"],
        },
        "stock_target":s,
        "existing_registered_player_eye":{
            "cam_and_lights_locked":True,"camera_pos_m":st["settings"]["pos"],"resolution_px":st["settings"]["resolution"],
            "stock_sha256":sha(before),"held_r2_sha256":sha(after),"target_crop_ltrb":[458,248,495,348],
            "pixels_gt12_rgb_target_crop":[int(np.sum(vis&region)),int(region.sum())],
            "pixels_gt12_rgb_whole_frame":[int(vis.sum()),int(vis.size)],
            "scope":"Previously recorded one hardware-side chip. Near-match panel width, look and lighting overall are not upgraded.",
        },
        "artifact_guardrails":[
            "The benchmark is original procedural v7 brick. It is not photogrammetry or a general material specification; cast concrete need not have brick amplitude.",
            "Neutral clay left/right and raking show light origin shifts around rims and recession persists. Material grazing also shows depth, but the deepest margins show slightly stretched/faceted synthetic grain.",
            "No material-only colour/normal contrast passes without actual measured world relief and matching textureless appearance.",
            "Stock full context has genuine bevels, housing and assembly seams. This particular source-regenerated panel is planar inside its border; a close scrape beside the unit is not substitute for a place-wide finish.",
            "The v7 high-density face is single-sided, not a finished game mesh, renderer/Godot proof, full geometry material, hardware/perf result, or AAA comparison.",
        ],
    }
    if a.output:
        with a.output.open("x") as f:
            json.dump(report,f,indent=2)
            f.write("\n")
    compact={key:report[key] for key in ("result","master","existing_registered_player_eye")}
    compact["luma_codes"]=[cg,cf,bf]
    print(json.dumps(compact,indent=2))
    if a.delivery:
        a.delivery.mkdir()
        for local,new in (("real-clay.png","Brick-Benchmark-Real-Geometry-Clay.png"),
                          ("flat-clay.png","Brick-Benchmark-Flat-Control-Clay.png")):
            source=render/local;dest=a.delivery/new
            shutil.copyfile(source,dest)
            assert sha(source)==sha(dest) and dest.stat().st_size<5*1024**2 and not dest.is_symlink()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--qa",type=Path,default=Path(__file__).resolve().parent)
    p.add_argument("--workspace",type=Path,default=Path(__file__).resolve().parent.parent.parent)
    p.add_argument("--output",type=Path)
    p.add_argument("--delivery",type=Path)
    main(p.parse_args())
