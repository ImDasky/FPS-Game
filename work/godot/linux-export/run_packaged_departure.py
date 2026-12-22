#!/usr/bin/env python3
"""G37: ordinary intermission exit inside the unchanged approved G35 diagnostic Linux export."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parent
import export_relay_linux as export

PIN="4b52935481f0c4940003588152e1b01cc5c7faeb3d2a5d8c25d70fff48814b73"
ELF="b82e14a8372e07ac58abf333459175bbe2c156e2c66258390dcc7adb4900a535"
PACK="6aec40124d706a1cae7a2f39735b62de6275415b436bec93584060dc29442cdd"
G33="d853a1dee44f68910eb38ae7a462f23a2d5d024236091e7f9f774625b2b89045"
MAIN="res://receiving/relay_game.tscn"
LINE="Round 1  |  Team 1  |  Score 0 : 1\nTeam 2 captured Relay."
PROMISE=LINE+"  Next round starts shortly."
CANCEL=LINE+"  Next round canceled because the other player left."


def wait_readback(g,procs,logs,when,label,timeout=15):
    g.wait_for(procs,logs,when,label,timeout)
    return [g.events(l) for l in logs]


def scenario(g,procs,logs,tmp):
    serial={}
    many=g.many
    single=g.single
    check=g.require
    def command(i,*actions):
        serial[i]=serial.get(i,0)+1
        dst=tmp/f"command{i}.json"
        staged=dst.with_suffix(".part")
        staged.write_text(json.dumps({"seq":serial[i],"actions":actions}))
        staged.replace(dst)
    def wait(when,label,timeout=15):
        return wait_readback(g,procs,logs,when,label,timeout)
    def feet(rows,peer):
        poses=many(rows[0],"authority_poses")
        return poses[-1]["positions"][str(peer)] if poses else {}
    entry=wait(lambda rows:all(many(r,"view_bound") for r in rows[1:]),"two actual package cameras join")
    ids={single(entry[i],"connected")["id"]:i for i in (1,2)}
    check(len(ids)==2,"two distinct clients required")
    left,right=sorted(ids)
    dl,sr=ids[left],ids[right]
    for i in (1,2):command(i,{"type":"click"},{"type":"aim_other"})
    wait(lambda rows:all(any(p["remote_in_view"] and p["mouse_events"]>0 for p in many(r,"client_poses")) for r in rows[1:]),
         "both owners can aim toward the actual other body")
    for i in (1,2):command(i,{"type":"look_forward"})
    wait(lambda rows:all(any(p["mouse_events"]>=2 for p in many(r,"client_poses")) for r in rows[1:]),"native cameras face forward")
    command(sr,{"type":"key","key":"D","down":True})
    wait(lambda r:feet(r,right).get("feet",[0,0,0])[0]>1.25,"right-side player used ordinary input")
    command(sr,{"type":"key","key":"D","down":False})
    wait(lambda r:len(many(r[0],"authority_axes"))==2 and feet(r,right).get("velocity")==[0,0,0],"right-side player stops")
    command(dl,{"type":"key","key":"W","down":True})
    wait(lambda r:feet(r,left).get("feet",[0,0,9])[2]<-2.78,"left-side player enters real Relay EndCenter")
    command(dl,{"type":"key","key":"W","down":False})
    def terminal(role):
        return any(e["data"]["session_phase"]=="ended" and e["data"]["winner"]==2 for e in many(role,"objective"))
    terminal_rows=wait(lambda rs:all(terminal(r) for r in rs) and any(e["text"]==PROMISE for e in many(rs[sr],"hud")),
                       "actual first capture/terminal and next-round HUD on survivor")
    entered_intermission=time.monotonic()
    award=single(terminal_rows[0],"award")
    data=award["data"]
    check(data["round_id"]==1 and data["winner"]==2 and data["score_team2"]==1 and data["score_team1"]==0 and data["hold_ticks"]==60,
          "not an ordinary completed first objective capture")
    check(award["positions"][str(left)]["grounded"] and abs(award["positions"][str(left)]["feet"][2]+3.1)<=.55,
          "no grounded actor at the real receiving marker")
    check(sorted(x["id"] for x in many(terminal_rows[0],"score_receipt"))==sorted(ids) and
          single(terminal_rows[0],"reset_confirmed")["data"]["receipt_ids"]==sorted(ids),
          "not a post-two-ACK intermission")
    check(all([x["new_round_id"] for x in many(r,"round_open")]==[1] for r in terminal_rows),
          "departure would occur after another round")
    command(dl,{"type":"quit"})
    receipt=None
    end=entered_intermission+1.0
    while time.monotonic()<end:
        if any(e["id"]==left for e in many(g.events(logs[0]),"peer_left")):
            receipt=time.monotonic();break
        time.sleep(.008)
    check(receipt is not None and procs[0].poll() is None,"normal exit did not reach authority within the intermission")
    procs[dl].wait(timeout=5)
    until=receipt+3.2
    while time.monotonic()<until:
        check(procs[0].poll() is None and procs[sr].poll() is None,"authority or surviving client terminated without command")
        time.sleep(.02)
    duration=time.monotonic()-receipt
    held=[g.events(p) for p in logs]
    host=held[0];survivor=held[sr]
    check(len(many(host,"round_prepared"))==1 and all([x["new_round_id"] for x in many(r,"round_open")]==[1] for r in held),
          "Round 2 was prepared or opened after cancellation")
    check(sorted(e["id"] for e in many(host,"removed"))==sorted(ids) and
          [e["id"] for e in many(host,"peer_left")]==[left],"unremoved round body or unexpected survivor loss")
    state=many(survivor,"session")
    check([e["phase"] for e in state]==["WAITING","ACTIVE","ENDED"] and state[-1]["ids"]==[],"surviving terminal roster not empty")
    scores=[e["data"] for e in many(survivor,"objective")]
    check(len(scores)==4 and scores==[e["data"] for e in many(host,"objective")] and
          scores[-1]["winner"]==2 and scores[-1]["score_team1"]==0 and scores[-1]["score_team2"]==1,
          "stored winning result did not survive departure")
    note=single(host,"intermission_cancelled")
    seen=single(survivor,"intermission_cancelled")
    check(note["departed_id"]==left and note["surviving_id"]==right and note["ended_round_id"]==seen["ended_round_id"]==1 and
          host.index(note)>next(i for i,e in enumerate(host) if e["event"]=="peer_left"),
          "no authority cancellation delivered to the correct surviving peer")
    huds=many(survivor,"hud")
    check(len(huds)>=2 and huds[-2]["text"]==PROMISE and huds[-1]["text"]==CANCEL and
          survivor.index(huds[-1])<survivor.index(seen),"runtime native HUD assignment did not replace the stale promise")
    command(sr,{"type":"quit"})
    procs[sr].wait(timeout=6)
    procs[0].wait(timeout=6)
    end_rows=[g.events(p) for p in logs]
    check([p.returncode for p in procs]==[0,0,0] and sorted(e["id"] for e in many(end_rows[0],"peer_left"))==sorted(ids) and
          single(end_rows[0],"exit")["code"]==0,"ordinary shutdown did not complete")
    return {"classification":"PASS exact G35 diagnostic Linux export",
            "default_scene":MAIN,"first_round_tick":data["server_tick"],"score_team1":0,"score_team2":1,"winner":2,
            "two_exact_score_and_checkpoint_confirmations":True,"departed_peer":left,"surviving_peer":right,
            "after_terminal_until_authority_received_ordinary_leave_s":round(receipt-entered_intermission,4),
            "survivor_observed_connected_beyond_timer_s":round(duration,4),"rounds_opened":[1],"remaining_roster":[],
            "authority_and_survivor_cancellation_notices_agree":True,
            "hud_previous":huds[-2]["text"],"hud_latest":huds[-1]["text"],
            "hud_evidence":"Actual compiled native app logs from the exact same G35 function that assigns RelayStatus Label.text; no separate getter/visual-pixel instrumentation in this artifact.",
            "notes":"Source-level G34/G35 QA independently polled the actual native Label property. Here only the scenario and observation are external to the unchanged diagnostic pack."}


def run(args):
    g,manifest,digest=export.load_g29(args.receiver)
    g.require(digest==PIN and len(manifest["files"])==16,"not exact reviewed G35 receiver")
    package=args.package.resolve()
    marker=package.parent/"G33-packaged-evidence.json"
    g.require(export.sha(marker)==G33 and package.name=="diagnostic-test-only","not the originally approved G35 diagnostic export")
    prior=json.loads(marker.read_text())
    n=prior["packs"]["diagnostic"]["native_pck_inventory"]
    g.require(prior["receiver_manifest_sha256"]==PIN and n["driver_present"] and n["autoload_keys"]==["autoload/RelayNativeDriver"],
              "unexpected diagnostic driver inventory")
    exe=package/"relay-diagnostic-linux";pack=package/"relay-diagnostic-linux.pck"
    # These hashes came from the approved, continuously scoped G33 native export run.
    g.require(export.sha(exe)==ELF and export.sha(pack)==PACK,"approved ELF or PCK byte drift")
    g.verification=lambda ps,logs,tmp:scenario(g,ps,logs,tmp)
    with tempfile.TemporaryDirectory(prefix="g37-packaged-ordinary-leave-") as name:
        proof=export.actual_pack_processes(g,exe,pack,Path(name),diagnostic=True)
    g.require(export.sha(exe)==ELF and export.sha(pack)==PACK,"original diagnostic artifacts were changed")
    return {"task":"G37","profile":"Diagnostic Linux release-template G35 existing artifacts (not production)","engine":export.ENGINE,
            "receiver_sha256":digest,"prior_approved_package_evidence_sha256":G33,
            "extra_sidecar":False,"package_sha_before_after_matches":True,"packaged":proof,
            "limits":["Native headless runtime HUD setter-transition readback, not a graphical capture or human review.",
                      "No additional package files, test observer, changed game bytes, public connectivity, or production execution."]}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receiver",type=Path,required=True)
    parser.add_argument("--package",type=Path,required=True)
    parser.add_argument("--report",type=Path,required=True)
    cfg=parser.parse_args()
    if cfg.report.exists():parser.error("choose a new evidence file")
    result=run(cfg)
    with cfg.report.open("x") as out:json.dump(result,out,indent=2);out.write("\n")
    print(json.dumps(result["packaged"]["summary"],indent=2))
